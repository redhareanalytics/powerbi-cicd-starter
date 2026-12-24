#!/usr/bin/env python3
"""Publish one report folder to its own Fabric workspace.

Used by .github/workflows/deploy-pump-reliability.yml. It never reads
STAGING_WORKSPACE_ID, so it can't publish to the staging workspace that feeds
the public demo embed.

Environment:
  TARGET_WORKSPACE_ID   workspace to publish to (required)
  STAGING_WORKSPACE_ID  optional; only used to refuse a deploy to staging
  WAREHOUSE_SERVER      SQL endpoint of the warehouse (required unless --dry-run).
                        It replaces the placeholder in the model's
                        expressions.tmdl inside a temporary copy, so the real
                        value never lands in the repository or the log.

Usage:
  python3 scripts/deploy_report.py "Pump Reliability"            # deploy
  python3 scripts/deploy_report.py "Pump Reliability" --dry-run  # show what would deploy
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ITEM_TYPES = ["SemanticModel", "Report"]
PLACEHOLDER = "your-warehouse-endpoint.datawarehouse.fabric.microsoft.com"


def fail(message: str) -> None:
    print(f"Deploy stopped: {message}", file=sys.stderr)
    raise SystemExit(1)


def report_folder(name: str) -> Path:
    folder = (ROOT / "report" / name).resolve()
    if folder.parent != (ROOT / "report").resolve() or not any(folder.glob("*.pbip")):
        fail(f"no report folder with a .pbip file at report/{name}")
    return folder


def items(folder: Path) -> list[Path]:
    found = [p for p in sorted(folder.iterdir()) if p.is_dir() and (p / ".platform").exists()]
    if not found:
        fail(f"no SemanticModel or Report items in {folder}")
    return found


def expressions_files(folder: Path) -> list[Path]:
    return sorted(folder.glob("*.SemanticModel/definition/expressions.tmdl"))


def target_workspace() -> str:
    target = os.environ.get("TARGET_WORKSPACE_ID", "").strip()
    if not target:
        fail("TARGET_WORKSPACE_ID is not set")
    staging = os.environ.get("STAGING_WORKSPACE_ID", "").strip()
    if staging and target.lower() == staging.lower():
        fail("TARGET_WORKSPACE_ID is the staging workspace; this report deploys to its own workspace only")
    return target


def stage_copy(folder: Path, server: str) -> Path:
    """Copy the report folder to a temp dir and put the real server in the copy."""
    temp_root = Path(tempfile.mkdtemp(prefix="deploy-report-"))
    copy = temp_root / folder.name
    shutil.copytree(folder, copy, ignore=shutil.ignore_patterns(".pbi", "*.abf", "cache.abf", "localSettings.json"))
    replaced = 0
    for expr in expressions_files(copy):
        text = expr.read_text(encoding="utf-8")
        if PLACEHOLDER in text:
            expr.write_text(text.replace(PLACEHOLDER, server), encoding="utf-8", newline="\n")
            replaced += 1
    if replaced == 0:
        fail("the warehouse placeholder was not found in expressions.tmdl")
    print(f"Warehouse address set in {replaced} expressions file(s) of the temporary copy.")
    return copy


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("report", help="folder name under report/")
    parser.add_argument("--dry-run", action="store_true", help="print what would deploy and stop")
    args = parser.parse_args()

    folder = report_folder(args.report)
    found = items(folder)
    print(f"Report folder: report/{folder.name}")
    for item in found:
        print(f"  - {item.name}")
    if not any(PLACEHOLDER in p.read_text(encoding="utf-8") for p in expressions_files(folder)):
        fail("expressions.tmdl in the repository no longer holds the placeholder; keep the real address out of the repo")

    if args.dry_run:
        target = os.environ.get("TARGET_WORKSPACE_ID", "").strip() or "(TARGET_WORKSPACE_ID not set)"
        staging = os.environ.get("STAGING_WORKSPACE_ID", "").strip()
        if staging and target.lower() == staging.lower():
            fail("TARGET_WORKSPACE_ID is the staging workspace")
        print(f"Dry run: would publish {', '.join(ITEM_TYPES)} items above to workspace {target}.")
        return

    target = target_workspace()
    server = os.environ.get("WAREHOUSE_SERVER", "").strip()
    if not server:
        fail("WAREHOUSE_SERVER is not set")

    from azure.identity import AzureCliCredential
    from fabric_cicd import FabricWorkspace, publish_all_items

    copy = stage_copy(folder, server)
    try:
        workspace = FabricWorkspace(
            workspace_id=target,
            repository_directory=str(copy),
            item_type_in_scope=ITEM_TYPES,
            token_credential=AzureCliCredential(),
            environment=os.environ.get("FABRIC_ENVIRONMENT", "pump-reliability"),
        )
        publish_all_items(workspace)
    finally:
        shutil.rmtree(copy.parent, ignore_errors=True)
    print(f"Published report/{folder.name} to https://app.fabric.microsoft.com/groups/{target}/list")


if __name__ == "__main__":
    main()

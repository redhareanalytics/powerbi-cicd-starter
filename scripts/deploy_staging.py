#!/usr/bin/env python3
"""Publish PBIP semantic models and reports to the staging Fabric workspace.

Requires fabric-cicd==1.6.0 and an Azure CLI login (`az login` or azure/login).
Reads STAGING_WORKSPACE_ID (or FABRIC_WORKSPACE_ID) from the environment.

Each report folder under report/ is published as its own repository directory so
SemanticModel and Report items land at the workspace root. That keeps deploys
working on a Power BI Pro workspace that has no Fabric capacity or workspace
folders.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from azure.identity import AzureCliCredential
from fabric_cicd import FabricWorkspace, publish_all_items

ROOT = Path(__file__).resolve().parents[1]
ITEM_TYPES = ["SemanticModel", "Report"]
# Reports that publish to their own workspace (see scripts/deploy_report.py and scripts/metal_shop.py)
# and must never be published to the staging workspace.
OWN_WORKSPACE_REPORTS = {"Pump Reliability", "Plant Reliability", "Metal Shop Margin"}


def workspace_id() -> str:
    value = os.environ.get("STAGING_WORKSPACE_ID") or os.environ.get("FABRIC_WORKSPACE_ID")
    if not value:
        raise SystemExit(
            "STAGING_WORKSPACE_ID is not set. Configure the GitHub Actions variable "
            "STAGING_WORKSPACE_ID before deploying to Fabric."
        )
    return value


def workspace_label() -> str:
    name = os.environ.get("STAGING_WORKSPACE_NAME", "").strip()
    target = workspace_id()
    if name:
        return f"{name} ({target})"
    return target


def discover_report_directories() -> list[Path]:
    configured = os.environ.get("FABRIC_REPOSITORY_DIRECTORY")
    if configured:
        path = Path(configured).resolve()
        if path.name in OWN_WORKSPACE_REPORTS:
            raise SystemExit(f"{path.name} publishes to its own workspace, not staging.")
        if not path.exists():
            raise SystemExit(f"Repository directory does not exist: {path}")
        return [path]

    report_root = ROOT / "report"
    if not report_root.exists():
        raise SystemExit(f"Repository directory does not exist: {report_root}")

    reports = [
        child
        for child in sorted(report_root.iterdir())
        if child.is_dir() and any(child.glob("*.pbip")) and child.name not in OWN_WORKSPACE_REPORTS
    ]
    if not reports:
        raise SystemExit("No report folders with a .pbip file were found under report/.")
    return reports


def item_directories(report_dir: Path) -> list[Path]:
    items = [
        path
        for path in sorted(report_dir.iterdir())
        if path.is_dir() and (path / ".platform").exists()
    ]
    if not items:
        raise SystemExit(f"No SemanticModel or Report items found in {report_dir}")
    return items


def publish_report(report_dir: Path, credential: AzureCliCredential) -> None:
    items = item_directories(report_dir)
    print(f"Deploying {report_dir.name} from {report_dir}")
    for item in items:
        print(f"  - {item.name}")

    target = FabricWorkspace(
        workspace_id=workspace_id(),
        repository_directory=str(report_dir.resolve()),
        item_type_in_scope=ITEM_TYPES,
        token_credential=credential,
        environment=os.environ.get("FABRIC_ENVIRONMENT", "staging"),
    )
    publish_all_items(target)
    print(f"Published SemanticModel and Report items from {report_dir}")


def main() -> None:
    reports = discover_report_directories()
    workspace_url = f"https://app.fabric.microsoft.com/groups/{workspace_id()}/list"
    print(f"Target staging workspace: {workspace_label()}")
    print(f"Workspace URL: {workspace_url}")

    credential = AzureCliCredential()
    for report_dir in reports:
        publish_report(report_dir, credential)

    print(f"Staging deploy completed for {len(reports)} report(s).")
    print(f"Open the workspace: {workspace_url}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - surface a clean CI failure
        print(f"Staging deploy failed: {exc}", file=sys.stderr)
        raise

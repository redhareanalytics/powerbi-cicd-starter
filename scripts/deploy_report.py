#!/usr/bin/env python3
"""Publish one report folder to its own Fabric workspace.

Used by .github/workflows/deploy-pump-reliability.yml. It never reads
STAGING_WORKSPACE_ID, so it can't publish to the staging workspace that feeds
the public demo embed.

Environment:
  TARGET_WORKSPACE_ID   workspace to publish to (required)
  TARGET_IS_STAGING     optional; "true" refuses the deploy. The workflow compares
                        the ids itself, so the staging id stays out of the log
  STAGING_WORKSPACE_ID  optional; the same check by id, for runs by hand
  WAREHOUSE_SERVER      SQL endpoint of the warehouse (required unless --dry-run).
                        It replaces the placeholder in the model's
                        expressions.tmdl inside a temporary copy, so the real
                        value never lands in the repository or the log.
  SETTINGS_WORKSPACE_ID optional; workspace that holds the user data functions
  SETTINGS_FUNCTION_ID  optional; id of the user data functions item behind the
                        Settings page. With both set, the Save buttons are wired
                        up and a second copy, "<report> Live", is published whose
                        settings tables are read live (DirectQuery). Without
                        them, only the everyday report is published and its
                        Settings page is read-only.

Usage:
  python3 scripts/deploy_report.py "Pump Reliability"            # deploy
  python3 scripts/deploy_report.py "Pump Reliability" --dry-run  # show what would deploy
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ITEM_TYPES = ["SemanticModel", "Report"]
PLACEHOLDER = "your-warehouse-endpoint.datawarehouse.fabric.microsoft.com"
SETTINGS_WORKSPACE_PLACEHOLDER = "00000000-0000-0000-0000-000000000001"
SETTINGS_FUNCTION_PLACEHOLDER = "00000000-0000-0000-0000-000000000002"
SETTINGS_SCHEMA = '[Schema = "cfg"'  # model tables that read the saved settings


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


def is_staging(target: str) -> bool:
    """True when the target is the staging workspace, by the workflow's own comparison or by id."""
    staging = os.environ.get("STAGING_WORKSPACE_ID", "").strip()
    return os.environ.get("TARGET_IS_STAGING", "") == "true" or bool(staging and target.lower() == staging.lower())


def target_workspace() -> str:
    target = os.environ.get("TARGET_WORKSPACE_ID", "").strip()
    if not target:
        fail("TARGET_WORKSPACE_ID is not set")
    if is_staging(target):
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


def settings_ids() -> tuple[str, str] | None:
    """The function's workspace and item ids, or None when the Settings page isn't set up yet.

    Problems are named by secret, never by value: this log is public.
    """
    names = ("SETTINGS_WORKSPACE_ID", "SETTINGS_FUNCTION_ID")
    found = {name: os.environ.get(name, "").strip() for name in names}
    if not any(found.values()):
        return None
    ids = []
    for name, value in found.items():
        if not value:
            fail(f"{name} is missing; set both {names[0]} and {names[1]}, or neither")
        try:
            ids.append(str(uuid.UUID(value)))
        except ValueError:
            fail(f"{name} doesn't look like an id from a Fabric web address (8-4-4-4-12 letters and digits)")
    if ids[0] == ids[1]:
        fail(f"{names[0]} and {names[1]} hold the same id; the function's own id comes after the workspace's in its web address")
    return ids[0], ids[1]


def check_settings_function(ids: tuple[str, str], credential) -> None:
    """Look the function up. Being unable to see it isn't an error: the deploy app may have no access there."""
    token = credential.get_token("https://api.fabric.microsoft.com/.default").token
    request = urllib.request.Request(
        f"https://api.fabric.microsoft.com/v1/workspaces/{ids[0]}/items/{ids[1]}",
        headers={"Authorization": f"Bearer {token}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            kind = json.load(response).get("type", "unknown")
    except urllib.error.HTTPError as error:
        print(f"Settings function: not confirmed, because the deploy app can't look it up (HTTP {error.code}).")
        return
    except (OSError, ValueError):
        print("Settings function: not confirmed, because the lookup didn't answer.")
        return
    if kind != "UserDataFunction":
        fail(f"SETTINGS_FUNCTION_ID belongs to a {kind} item, not to user data functions")
    print("Settings function: found, and it is a user data functions item.")


def wire_settings(copy: Path, ids: tuple[str, str] | None) -> None:
    """Point the Save buttons at the published functions, or take the editing controls out."""
    buttons = 0
    for visual in sorted(copy.glob("*.Report/definition/pages/*/visuals/edit*/visual.json")):
        if ids is None:
            shutil.rmtree(visual.parent)
            continue
        text = visual.read_text(encoding="utf-8")
        if SETTINGS_FUNCTION_PLACEHOLDER in text:
            text = text.replace(SETTINGS_WORKSPACE_PLACEHOLDER, ids[0]).replace(SETTINGS_FUNCTION_PLACEHOLDER, ids[1])
            visual.write_text(text, encoding="utf-8", newline="\n")
            buttons += 1
    if ids is None:
        print("Settings page: read-only, because the save function's ids aren't set.")
    elif buttons == 0:
        fail("no Save button was found to point at the settings function")
    else:
        print(f"Settings page: {buttons} button(s) pointed at the settings function.")


def add_live_copy(copy: Path) -> None:
    """Add "<report> Live" next to the everyday report: same report and model, settings tables read live."""
    name = copy.name
    for item in items(copy):
        kind = item.suffix
        live = copy / f"{name} Live{kind}"
        shutil.copytree(item, live)
        platform = live / ".platform"
        data = json.loads(platform.read_text(encoding="utf-8"))
        data["metadata"]["displayName"] = f"{name} Live"
        data["config"]["logicalId"] = str(uuid.uuid5(uuid.UUID(data["config"]["logicalId"]), "live"))
        platform.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        if kind == ".Report":
            pbir = live / "definition.pbir"
            data = json.loads(pbir.read_text(encoding="utf-8"))
            data["datasetReference"]["byPath"]["path"] = f"../{name} Live.SemanticModel"
            pbir.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        else:
            switched = 0
            for table in sorted((live / "definition" / "tables").glob("*.tmdl")):
                text = table.read_text(encoding="utf-8")
                if SETTINGS_SCHEMA in text:
                    text, count = re.subn(r"^(\t+mode: )import$", r"\1directQuery", text, flags=re.M)
                    if count != 1:
                        fail(f"expected one import partition in {table.name}, found {count}")
                    table.write_text(text, encoding="utf-8", newline="\n")
                    switched += 1
            if switched == 0:
                fail("no settings tables were found to read live")
            print(f"Live copy: {switched} settings table(s) switched to DirectQuery.")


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
        target = os.environ.get("TARGET_WORKSPACE_ID", "").strip()
        if is_staging(target):
            fail("TARGET_WORKSPACE_ID is the staging workspace")
        ids = settings_ids()
        print("Settings function set: " + ("yes, so a Live copy would be published too." if ids else "no, so the Settings page would be read-only."))
        print(f"Dry run: would publish {', '.join(ITEM_TYPES)} items above. Target workspace set: {'yes' if target else 'no'}.")
        return

    target = target_workspace()
    server = os.environ.get("WAREHOUSE_SERVER", "").strip()
    if not server:
        fail("WAREHOUSE_SERVER is not set")

    ids = settings_ids()
    from azure.identity import AzureCliCredential
    from fabric_cicd import FabricWorkspace, publish_all_items

    credential = AzureCliCredential()
    if ids:
        check_settings_function(ids, credential)
    copy = stage_copy(folder, server)
    try:
        wire_settings(copy, ids)
        if ids:
            add_live_copy(copy)
        workspace = FabricWorkspace(
            workspace_id=target,
            repository_directory=str(copy),
            item_type_in_scope=ITEM_TYPES,
            token_credential=credential,
            environment=os.environ.get("FABRIC_ENVIRONMENT", "pump-reliability"),
        )
        publish_all_items(workspace)
    finally:
        shutil.rmtree(copy.parent, ignore_errors=True)
    print(f"Published report/{folder.name} to its workspace.")  # no id: this log is public


if __name__ == "__main__":
    main()

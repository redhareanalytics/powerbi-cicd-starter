#!/usr/bin/env python3
"""Build and publish "Plant Reliability Public", the copy meant for Publish to web.

Publish to web lets anyone on the internet read every table in the model, shown
on a page or not. So this copy is made from report/Plant Reliability with the
Settings page, the save buttons and the change log taken out, and it reads the
starting values of the settings instead of the saved ones. Everything is
imported, so it works while the Fabric warehouse is paused.

Nothing here is edited by hand: change report/Plant Reliability, then raise
RELEASE below to publish the public copy again. The build stops when it finds
anything that must not be public, or when the source changed in a way it
doesn't know. deploy_report.py and its reports are not touched.

Environment: TARGET_WORKSPACE_ID, TARGET_IS_STAGING and WAREHOUSE_SERVER, as in deploy_report.py.

Usage:
  python3 scripts/deploy_public_report.py --build-only out   # write the copy to out/, with the placeholder address
  python3 scripts/deploy_public_report.py                    # publish it
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import uuid
from pathlib import Path

from deploy_report import ITEM_TYPES, PLACEHOLDER, fail, items, report_folder, stage_copy, target_workspace

RELEASE = 12  # raise by one to publish the public copy again
# Publish to web can keep showing the pages of the release before for up to an hour, on the new model. So never drop
# or rename a measure that those pages use: release 11 was checked against 10, and release 12 changes no measure.

SOURCE = "Plant Reliability"
PUBLIC = "Plant Reliability Public"
SETTINGS_PAGE = "a9d4e7b2c5f8a1d3e6b0"
DROPPED_TABLES = ("SettingHistory",)
DROPPED_COLUMNS = {"EquipmentSetting": "saved_settings", "AlertLimit": "is_saved"}
DROPPED_MEASURES = ("Setting Target", "Setting Target Label", "Setting Reading", "Setting Not Offered", "Piece Target", "Plant Target",
                    "Changed By Name", "Criticality Label", "Repeat Rule Label", "Hour Cost Label")  # only the Settings page used them

# The starting values, straight from the lists. The views the private reports use put saved values first.
STARTING_VALUES = {
    "EquipmentSetting": """
let
    Source = Sql.Database(WarehouseServer, WarehouseDatabase),
    Settings = Source{[Schema = "cfg", Item = "setting"]}[Data],
    RiskLimit = Settings{[setting = "risk_limit"]}[starting_value],
    DowntimeCost = Settings{[setting = "downtime_cost"]}[starting_value],
    Equipment = Source{[Schema = "cfg", Item = "v_equipment"]}[Data],
    Kept = Table.SelectColumns(Equipment, {"equipment_code", "criticality"}),
    AddedRisk = Table.AddColumn(Kept, "risk_limit", each RiskLimit),
    AddedCost = Table.AddColumn(AddedRisk, "downtime_cost_per_hour", each DowntimeCost),
    Typed = Table.TransformColumnTypes(AddedCost, {{"equipment_code", type text}, {"criticality", Int64.Type}, {"risk_limit", Int64.Type}, {"downtime_cost_per_hour", Currency.Type}}, "en-US")
in
    Typed""",
    "AlertLimit": """
let
    Source = Sql.Database(WarehouseServer, WarehouseDatabase),
    Data = Source{[Schema = "cfg", Item = "v_equipment_limit"]}[Data],
    Kept = Table.SelectColumns(Data, {"equipment_code", "reading", "unit", "alert_when", "limit_value"})
in
    Kept""",
    "PlantSetting": """
let
    Source = Sql.Database(WarehouseServer, WarehouseDatabase),
    Settings = Source{[Schema = "cfg", Item = "setting"]}[Data],
    Kept = Table.SelectRows(Settings, each [starting_value] <> null),
    Picked = Table.SelectColumns(Kept, {"setting", "label", "starting_value"}),
    Renamed = Table.RenameColumns(Picked, {{"starting_value", "value"}})
in
    Renamed""",
}

# Every warehouse table and view the public model may read. Anything new needs a look before it goes public.
ALLOWED_SOURCES = {
    "cfg.setting", "cfg.v_equipment", "cfg.v_equipment_limit",
    "dw.dim_date", "dw.dim_site", "dw.dim_work_type",
    "plant.dim_equipment", "plant.dim_failure_mode", "plant.dim_measure", "plant.equipment_measure",
    "plant.fact_alert", "plant.fact_downtime", "plant.fact_reading_day", "plant.fact_work_order",
}
PICTURES = {"hare.png"}  # the logo, the only file that isn't text
# Words that must not appear anywhere in the public copy.
FORBIDDEN = re.compile(
    r"SettingHistory|setting_history|setting_change|changed_by|v_setting_now|v_plant_setting|v_equipment_setting|v_alert_limit"
    r"|dataFunction|ItemLocation|textSlicer|directQuery|00000000-0000-0000-0000-|\bsave[ds]?\b|Settings page"
    r"|[\w.+-]+@[\w-]+\.\w+|" + SETTINGS_PAGE, re.I)


def once(text: str, pattern: str, replacement: str, what: str) -> str:
    text, count = re.subn(pattern, lambda _: replacement, text, flags=re.M | re.S)
    if count != 1:
        fail(f"expected {what} once in the source report, found {count}")
    return text


def drop_object(text: str, kind: str, name: str) -> str:
    """Take one column or measure out, with its description lines."""
    label = rf"(?:'{re.escape(name)}'|{re.escape(name)})"
    pattern = rf"(?:^\t///[^\n]*\n)*^\t{kind} {label}(?=[ \n])[^\n]*\n(?:(?:\t\t[^\n]*)?\n)*"
    return once(text, pattern, "", f"{kind} {name}")


def public_model(definition: Path) -> None:
    tables = definition / "tables"
    model = (definition / "model.tmdl").read_text(encoding="utf-8")
    for name in DROPPED_TABLES:
        (tables / f"{name}.tmdl").unlink()
        model = once(model, rf"^ref table {name}\n", "", f"table {name} in model.tmdl")
        model = once(model, rf',"{name}"', "", f"{name} in the query order")
    (definition / "model.tmdl").write_text(model, encoding="utf-8", newline="\n")
    layout = definition.parent / "diagramLayout.json"
    data = json.loads(layout.read_text(encoding="utf-8"))
    for diagram in data["diagrams"]:
        diagram["nodes"] = [n for n in diagram["nodes"] if n["nodeIndex"] not in DROPPED_TABLES]
    layout.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    for name, column in DROPPED_COLUMNS.items():
        path = tables / f"{name}.tmdl"
        path.write_text(drop_object(path.read_text(encoding="utf-8"), "column", column), encoding="utf-8", newline="\n")
    for name, query in STARTING_VALUES.items():
        path = tables / f"{name}.tmdl"
        body = "".join(f"\t\t\t\t{line}\n" for line in query.strip("\n").split("\n"))
        text = once(path.read_text(encoding="utf-8"), r"^\t\tsource =\n(?:\t\t\t\t[^\n]*\n?)+", "\t\tsource =\n" + body, f"the query of {name}")
        path.write_text(text, encoding="utf-8", newline="\n")

    path = tables / "_Measures.tmdl"
    text = path.read_text(encoding="utf-8")
    for name in DROPPED_MEASURES:
        text = drop_object(text, "measure", name)
    path.write_text(text, encoding="utf-8", newline="\n")

    # Descriptions that talk about saving make no sense here.
    for path in definition.rglob("*.tmdl"):
        text = path.read_text(encoding="utf-8")
        kept = re.sub(r"(?im)^(\t*/// )(.*)$", lambda m: m[1] + re.sub(r"(?i)[^.]*\b(?:saved?|save function|Settings page)\b[^.]*\.?", "", m[2]).strip(), text)
        kept = re.sub(r"(?m)^\t*/// *\n", "", kept)
        if kept != text:
            path.write_text(kept, encoding="utf-8", newline="\n")


def public_pages(definition: Path) -> None:
    pages = definition / "pages"
    shutil.rmtree(pages / SETTINGS_PAGE)
    order = json.loads((pages / "pages.json").read_text(encoding="utf-8"))
    order["pageOrder"].remove(SETTINGS_PAGE)
    (pages / "pages.json").write_text(json.dumps(order, indent=2) + "\n", encoding="utf-8")
    links = 0
    for visual in sorted(pages.glob("*/visuals/*/visual.json")):
        if SETTINGS_PAGE in visual.read_text(encoding="utf-8"):
            shutil.rmtree(visual.parent)
            links += 1
    if links != len(order["pageOrder"]):  # the page button on the left
        fail(f"expected one link to the Settings page on each of {len(order['pageOrder'])} pages, found {links}")


def rename(copy: Path) -> None:
    for item in items(copy):
        kind = item.suffix
        public = item.rename(copy / f"{PUBLIC}{kind}")
        platform = public / ".platform"
        data = json.loads(platform.read_text(encoding="utf-8"))
        data["metadata"]["displayName"] = PUBLIC
        data["metadata"]["description"] = "Public website copy of the whole-plant demo. All data is made up. Anyone can read everything in it."
        data["config"]["logicalId"] = str(uuid.uuid5(uuid.UUID(data["config"]["logicalId"]), "public"))
        platform.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        if kind == ".Report":
            pbir = public / "definition.pbir"
            data = json.loads(pbir.read_text(encoding="utf-8"))
            data["datasetReference"]["byPath"]["path"] = f"../{PUBLIC}.SemanticModel"
            pbir.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def check(copy: Path) -> None:
    """Stop unless the copy holds only what may be public."""
    problems = []
    for path in sorted(p for p in copy.rglob("*") if p.is_file()):
        if path.name in PICTURES:
            continue
        for match in FORBIDDEN.finditer(path.read_text(encoding="utf-8")):
            problems.append(f"{path.relative_to(copy)}: {match[0]}")
    sources, partitions, imported = set(), 0, 0
    for path in copy.glob("*.SemanticModel/definition/tables/*.tmdl"):
        text = path.read_text(encoding="utf-8")
        sources |= {f"{s}.{i}" for s, i in re.findall(r'\[Schema = "(\w+)", Item = "(\w+)"\]', text)}
        partitions += len(re.findall(r"^\tpartition ", text, re.M))
        imported += len(re.findall(r"^\t\tmode: import$", text, re.M))
    problems += [f"reads {name}, which isn't on the public list" for name in sorted(sources - ALLOWED_SOURCES)]
    if partitions != imported:
        problems.append(f"{partitions - imported} table(s) not imported")
    if problems:
        fail("the public copy holds things it must not:\n  " + "\n  ".join(problems))
    print(f"Public copy checked: {imported} tables, all imported, from {len(sources)} warehouse tables and views. Nothing private found.")


def build(server: str) -> Path:
    copy = stage_copy(report_folder(SOURCE), server)
    for loose in [p for p in copy.iterdir() if p.is_file()]:
        loose.unlink()
    public_model(next(copy.glob("*.SemanticModel")) / "definition")
    public_pages(next(copy.glob("*.Report")) / "definition")
    rename(copy)
    check(copy)
    return copy


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--build-only", metavar="FOLDER", type=Path, help="write the copy there and stop")
    args = parser.parse_args()

    if args.build_only:
        if args.build_only.exists():
            fail(f"{args.build_only} already exists")
        copy = build(PLACEHOLDER)
        shutil.copytree(copy, args.build_only)
        shutil.rmtree(copy.parent)
        print(f"Written to {args.build_only}")
        return

    target = target_workspace()
    server = os.environ.get("WAREHOUSE_SERVER", "").strip()
    if not server:
        fail("WAREHOUSE_SERVER is not set")
    from azure.identity import AzureCliCredential
    from fabric_cicd import FabricWorkspace, publish_all_items

    copy = build(server)
    try:
        publish_all_items(FabricWorkspace(
            workspace_id=target,
            repository_directory=str(copy),
            item_type_in_scope=ITEM_TYPES,
            token_credential=AzureCliCredential(),
            environment=os.environ.get("FABRIC_ENVIRONMENT", "pump-reliability"),
        ))
    finally:
        shutil.rmtree(copy.parent, ignore_errors=True)
    print(f"Published {PUBLIC}, release {RELEASE}.")  # no id: this log is public


if __name__ == "__main__":
    main()

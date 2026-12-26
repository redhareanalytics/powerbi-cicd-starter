#!/usr/bin/env python3
"""Build and publish "Metal Shop Margin Public", the copy meant for Publish to web.

Publish to web lets anyone on the internet read every table in the model, shown
on a page or not. So this copy of report/Metal Shop Margin keeps only the
tables, columns and measures its pages use, and it holds the two sample sheets
itself: it connects to nothing, so there is no address or sign-in in it. The
build stops when it finds anything that must not be public.

Nothing here is edited by hand: change report/Metal Shop Margin, then raise
RELEASE below to publish the public copy again.

  metal_shop_public.py build out   write the copy to out/
  metal_shop_public.py publish     publish it next to the private report
  metal_shop_public.py refresh     load it
  metal_shop_public.py check       compare its figures with the private report's
"""

from __future__ import annotations

import csv
import json
import re
import shutil
import sys
import tempfile
import uuid
from pathlib import Path

import metal_shop as private

RELEASE = 3  # raise by one to publish the public copy again

PUBLIC = "Metal Shop Margin Public"
ABOUT = "Public website copy of the machine shop demo. All data is made up. Anyone can read everything in it."
SHEETS = {"JobList": "job_list.csv", "DowntimeLog": "downtime_log.csv"}
DROPPED_FIELDS = {"DowntimeLog": ["By"]}  # who wrote the row: no page uses it
TABLES = {"Dates", "Downtime", "Jobs", "Machines", "MarginStep", "NextStep", "Shop hour cost", "_Measures"}
PICTURES = {"hare.png"}  # the logo, the only file that isn't text
# Words that must not appear anywhere in the public copy. A schema address and an item's own logicalId are fine.
FORBIDDEN = re.compile(
    r"[\w.+-]+@[\w-]+\.\w+|https?://|Web\.Contents|File\.Contents|Sql\.|SharePoint|github|powerbi-cicd|claude/|[A-Za-z]:\\|/home/|/mnt/"
    r"|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
    r"|central ?san|bp ?intel|mockup|workspace|client\b|password|TODO", re.I)
ALLOWED = re.compile(r'"\$schema": "https://developer\.microsoft\.com/json-schemas/[^"]+"|lineageTag: [0-9a-f-]{36}|^relationship [0-9a-f-]{36}$|"logicalId": "[0-9a-f-]{36}"', re.M)

OBJECT = re.compile(r"(?:^\t///[^\n]*\n)*^\t(column|measure) ('[^'\n]+'|[^\s=]+)([^\n]*)\n((?:(?:\t\t[^\n]*)?\n)*)", re.M)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")


def once(text: str, pattern: str, replacement: str, what: str) -> str:
    text, count = re.subn(pattern, lambda _: replacement, text, flags=re.M | re.S)
    if count != 1:
        private.fail(f"expected {what} once, found {count}")
    return text


def model_objects(definition: Path) -> dict[str, dict[str, tuple[str, str]]]:
    found = {}
    for path in (definition / "tables").glob("*.tmdl"):
        text = read(path)
        name = re.search(r"^table (.+)$", text, re.M)[1].strip("'")
        found[name] = {m[2].strip("'"): (m[1], m[0]) for m in OBJECT.finditer(text)}
    return found


def used_by_pages(report: Path, objects: dict) -> set[tuple[str, str]]:
    """Every column and measure a page names, matched by table where the page gives one."""
    used = set()

    def walk(node):
        if isinstance(node, dict):
            for kind in ("Column", "Measure"):
                ref = node.get(kind)
                if isinstance(ref, dict) and "Property" in ref:
                    table = ref["Expression"].get("SourceRef", {}).get("Entity")
                    owners = [table] if table else [t for t in objects if ref["Property"] in objects[t]]
                    used.update((t, ref["Property"]) for t in owners)
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    for path in report.rglob("*.json"):
        walk(json.loads(read(path)))
    return used


def needed(definition: Path, report: Path) -> set[tuple[str, str]]:
    objects = model_objects(definition)
    measures = {name: table for table, items in objects.items() for name, (kind, _) in items.items() if kind == "measure"}
    todo = list(used_by_pages(report, objects))
    todo += [(t.strip("'"), c.strip("'")) for t, c in re.findall(r"^\t(?:from|to)Column: (\S+)\.(.+)$", read(definition / "relationships.tmdl"), re.M)]
    todo += [(t, c) for t, items in objects.items() if t in TABLES for c, (kind, text) in items.items() if kind == "column" and re.search(r"^\t\tisKey$", text, re.M)]
    keep = set()
    while todo:
        key = todo.pop()
        if key in keep:
            continue
        table, name = key
        if table not in TABLES or name not in objects[table]:
            # a text run names its measure as "_Measures.Name" too
            if "." in name and tuple(name.split(".", 1)) in {(t, n) for t in objects for n in objects[t]}:
                todo.append(tuple(name.split(".", 1)))
                continue
            private.fail(f"a page or a measure needs {table}[{name}], which the public copy doesn't hold")
        keep.add(key)
        kind, text = objects[table][name]
        text = re.sub(r"///[^\n]*", "", text)
        if kind == "measure":
            for bare, quoted, column in re.findall(r"(?:\b(\w+)|'([^'\n]+)')\[([^\]\n]+)\]", text):
                todo.append((bare or quoted, column))
            for ref in re.findall(r"(?<![\w'])\[([^\]\n]+)\]", text):
                if ref in measures:
                    todo.append((measures[ref], ref))
        sort = re.search(r"^\t\tsortByColumn: (.+)$", text, re.M)
        if sort:
            todo.append((table, sort[1].strip("'")))
    return keep


def sheet(name: str) -> str:
    """One sample sheet as an M list of its lines, so the model connects to nothing."""
    with open(private.ROOT / "data" / "sample" / "metal-shop" / SHEETS[name], encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))
    kept = [i for i, head in enumerate(rows[0]) if head not in DROPPED_FIELDS.get(name, [])]
    lines = []
    for row in rows:
        cells = [row[i] for i in kept]
        line = ",".join('"' + c.replace('"', '""') + '"' if re.search(r'[",\n]', c) else c for c in cells)
        lines.append('"' + line.replace("#(", "#(#)(").replace('"', '""') + '"')
    pad = "\t\t    "
    index = ",\n" + pad + 'Rows = Table.AddIndexColumn(Headers, "Row", 2, 1, Int64.Type)' if name == "DowntimeLog" else ""
    return (f"expression {name} =\n\t\tlet\n{pad}Lines = {{\n" + ",\n".join(f"{pad}    {line}" for line in lines) + f"\n{pad}}},\n"
            + pad + 'Source = Csv.Document(Text.Combine(Lines, "#(lf)"), [Delimiter = ",", QuoteStyle = QuoteStyle.Csv]),\n'
            + pad + "Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true])" + index
            + f"\n\t\tin\n\t\t    {'Rows' if index else 'Headers'}\n")


def public_model(definition: Path, keep: set[tuple[str, str]]) -> None:
    model = read(definition / "model.tmdl")
    for path in (definition / "tables").glob("*.tmdl"):
        text = read(path)
        table = re.search(r"^table (.+)$", text, re.M)[1].strip("'")
        if table not in TABLES:
            path.unlink()
            model = once(model, rf"^ref table '?{re.escape(table)}'?\n", "", f"table {table} in model.tmdl")
            model = once(model, rf',"{re.escape(table)}"', "", f"{table} in the query order")
            continue
        gone = {m[2].strip("'") for m in OBJECT.finditer(text)} - {n for t, n in keep if t == table}
        text = OBJECT.sub(lambda m: "" if m[2].strip("'") in gone else m[0], text)
        for name in gone:  # what was typed isn't read into the model either
            if name.startswith("typed_"):
                text = re.sub(rf",?\s*\b{name} = r\[(?:#\"[^\"]+\"|[^\]]+)\]", "", text)
                text = re.sub(rf', \{{"{name}", type text\}}', "", text)
        write(path, text)
    model = once(model, r'"DataFolder",', "", "DataFolder in the query order")
    write(definition / "model.tmdl", model)

    path = definition / "expressions.tmdl"
    text = once(read(path), r"^///[^\n]*\nexpression DataFolder = .*?\n(?=///)", "", "the DataFolder setting")
    for name in SHEETS:
        text = once(text, rf"^expression {name} =\n.*?(?=^\tlineageTag)", sheet(name), f"the {name} query")
    write(path, text)
    # Notes to whoever builds the report, not to a visitor.
    for path in definition.rglob("*.tmdl"):
        write(path, re.sub(r"^\t*///[^\n]*\n", "", read(path), flags=re.M))


def rename(copy: Path) -> None:
    for item in [p for p in copy.iterdir() if p.suffix in (".Report", ".SemanticModel")]:
        public = item.rename(copy / f"{PUBLIC}{item.suffix}")
        data = json.loads(read(public / ".platform"))
        data["metadata"].update(displayName=PUBLIC, description=ABOUT)
        data["config"]["logicalId"] = str(uuid.uuid5(uuid.UUID(data["config"]["logicalId"]), "public"))
        write(public / ".platform", json.dumps(data, indent=2) + "\n")
        if item.suffix == ".Report":
            data = json.loads(read(public / "definition.pbir"))
            data["datasetReference"]["byPath"]["path"] = f"../{PUBLIC}.SemanticModel"
            write(public / "definition.pbir", json.dumps(data, indent=2) + "\n")


def hide_filter_pane(report: Path) -> None:
    """The pages have their own pickers, and an embedded report needs the width."""
    path = report / "definition" / "report.json"
    data = json.loads(read(path))
    if "objects" in data:
        private.fail("report.json already has settings of its own to merge with")
    data["objects"] = {"outspacePane": [{"properties": {"visible": {"expr": {"Literal": {"Value": "false"}}}}}]}
    write(path, json.dumps(data, indent=2) + "\n")


def inspect(copy: Path) -> None:
    """Stop unless the copy holds only what may be public."""
    problems, partitions, imported = [], 0, 0
    for path in sorted(p for p in copy.rglob("*") if p.is_file()):
        if path.name in PICTURES:
            continue
        text = ALLOWED.sub("", read(path))
        problems += [f"{path.relative_to(copy)}: {m[0]}" for m in FORBIDDEN.finditer(text)]
        partitions += len(re.findall(r"^\tpartition ", text, re.M))
        imported += len(re.findall(r"^\t\tmode: import$", text, re.M))
    if partitions != imported or partitions != len(TABLES):
        problems.append(f"{partitions} tables, {imported} imported, {len(TABLES)} expected")
    if problems:
        private.fail("the public copy holds things it must not:\n  " + "\n  ".join(problems))
    objects = model_objects(next(copy.glob("*.SemanticModel")) / "definition")
    kinds = [kind for items in objects.values() for kind, _ in items.values()]
    print(f"Public copy checked: {imported} tables, {kinds.count('column')} columns, {kinds.count('measure')} measures, no connection, nothing private found.")


def build() -> Path:
    copy = Path(tempfile.mkdtemp(prefix="metal-shop-public-")) / PUBLIC
    shutil.copytree(private.ROOT / "report" / private.NAME, copy, ignore=shutil.ignore_patterns(".pbi", "README.md", "*.pbip"))
    definition = next(copy.glob("*.SemanticModel")) / "definition"
    public_model(definition, needed(definition, next(copy.glob("*.Report"))))
    rename(copy)
    hide_filter_pane(next(copy.glob("*.Report")))
    inspect(copy)
    return copy


def publish(group: str) -> None:
    from azure.identity import AzureCliCredential
    from fabric_cicd import FabricWorkspace, publish_all_items

    copy = build()
    try:
        publish_all_items(FabricWorkspace(workspace_id=group, repository_directory=str(copy), item_type_in_scope=["SemanticModel", "Report"],
                                          token_credential=AzureCliCredential(), environment="metal-shop"))
    finally:
        shutil.rmtree(copy.parent, ignore_errors=True)
    print(f"Published {PUBLIC}, release {RELEASE}.")


def check(group: str) -> None:
    copy = build()
    measures = {name for items in model_objects(next(copy.glob("*.SemanticModel")) / "definition").values() for name, (kind, _) in items.items() if kind == "measure"}
    shutil.rmtree(copy.parent, ignore_errors=True)
    private.NAME = PUBLIC
    model = private.item(group, "datasets")["id"]
    if private.call("GET", f"groups/{group}/datasets/{model}/datasources")["value"]:
        private.fail("the public copy reads from somewhere")
    names = [name for name in private.EXPECTED if name in measures]
    row = private.query(group, model, "EVALUATE ROW(" + ", ".join(f'"{n}", [{n}]' for n in names) + ")")[0]
    wrong = 0
    for name in names:
        got, want = row[f"[{name}]"], private.EXPECTED[name]
        good = got is not None and abs(got - want) < 0.51
        wrong += not good
        print(f"{'ok   ' if good else 'WRONG'} {name}: {got} (expected {want})")
    # Every measure left must still work: a missing piece would show a visitor an error.
    for name in sorted(measures):
        private.query(group, model, f'EVALUATE ROW("x", [{name}])')
    print(f"All {len(measures)} measures answer.")
    if wrong or len(names) < 12:
        private.fail(f"{wrong} figure(s) differ, {len(names)} compared")


def main() -> None:
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step == "build" and len(sys.argv) == 3:
        copy = build()
        shutil.copytree(copy, sys.argv[2])
        shutil.rmtree(copy.parent)
        return
    if step not in ("publish", "refresh", "check"):
        raise SystemExit(__doc__)
    private.TOKEN = private.token()
    try:
        group = private.workspace()
        if step == "refresh":
            private.NAME = PUBLIC
            private.refresh(group)
        else:
            {"publish": publish, "check": check}[step](group)
    except RuntimeError as error:
        private.fail(str(error))


if __name__ == "__main__":
    main()

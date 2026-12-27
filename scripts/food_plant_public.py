#!/usr/bin/env python3
"""Build "Food Plant Maintenance Public", the copy of the food plant report meant for Publish to web.

Publish to web lets anyone read every table in the model, shown on a page or not.
So this copy holds the made-up sample files itself and connects to nothing: there
is no address or sign-in in it. The build stops when it finds anything else that
must not be public. All of its data is already in data/sample/food-plant.

Nothing here is edited by hand: change report/Food Plant Maintenance, then raise
RELEASE below to publish the public copy again.

  food_plant_public.py build out   write the copy to out/
  food_plant_public.py publish     publish it next to the private report (this doesn't make a public link)
  food_plant_public.py refresh     load it
  food_plant_public.py check       compare its figures with the sample files, and make sure it connects to nothing
"""

from __future__ import annotations

import re
import shutil
import sys
import tempfile
from pathlib import Path

import food_plant as private
import metal_shop as shared
import metal_shop_public as tools

RELEASE = 1  # raise by one to publish the public copy again

SOURCE = "Food Plant Maintenance"
PUBLIC = "Food Plant Maintenance Public"
tools.PUBLIC = PUBLIC
tools.ABOUT = "Public website copy of the food plant demo. All data is made up. Anyone can read everything in it."
READ = re.compile(r'Web\.Contents\(DataFolder & "/(\w+)\.csv"\)')


def file_query(name: str) -> str:
    """One sample file as an M list of its lines, so the model connects to nothing."""
    pad = "\t\t    "
    lines = (private.ROWS / f"{name}.csv").read_text(encoding="utf-8").splitlines()
    cells = ",\n".join(pad + '    "' + line.replace("#(", "#(#)(").replace('"', '""') + '"' for line in lines)
    return f'expression {name}_file =\n\t\tlet\n{pad}Lines = {{\n{cells}\n{pad}}}\n\t\tin\n{pad}Text.ToBinary(Text.Combine(Lines, "#(lf)"), TextEncoding.Utf8)\n\n'


def public_model(definition: Path) -> int:
    used: list[str] = []
    for path in (definition / "tables").glob("*.tmdl"):
        text = tools.read(path)
        used += [name for name in READ.findall(text) if name not in used]
        tools.write(path, READ.sub(lambda m: f"{m[1]}_file", text))
    path = definition / "expressions.tmdl"
    text = tools.once(tools.read(path), r"^///[^\n]*\nexpression DataFolder = .*?\n(?=///)", "", "the DataFolder setting")
    tools.write(path, text.rstrip("\n") + "\n\n" + "".join(file_query(name) for name in sorted(used)))
    path = definition / "model.tmdl"
    tools.write(path, tools.once(tools.read(path), r'"DataFolder",', "".join(f'"{n}_file",' for n in sorted(used)), "DataFolder in the query order"))
    for path in definition.rglob("*.tmdl"):   # notes to whoever builds the report, not to a visitor
        tools.write(path, re.sub(r"^\t*///[^\n]*\n", "", tools.read(path), flags=re.M))
    return len(used)


def build() -> Path:
    copy = Path(tempfile.mkdtemp(prefix="food-plant-public-")) / PUBLIC
    shutil.copytree(shared.ROOT / "report" / SOURCE, copy, ignore=shutil.ignore_patterns(".pbi", "README.md", "*.pbip"))
    definition = next(copy.glob("*.SemanticModel")) / "definition"
    files = public_model(definition)
    if files != len(list(private.ROWS.glob("*.csv"))):
        shared.fail(f"the model reads {files} sample files, and the folder holds {len(list(private.ROWS.glob('*.csv')))}")
    tools.rename(copy)
    if '"outspacePane"' not in tools.read(next(copy.glob("*.Report")) / "definition" / "report.json"):
        tools.hide_filter_pane(next(copy.glob("*.Report")))
    tools.TABLES = {p.stem for p in (next(copy.glob("*.SemanticModel")) / "definition" / "tables").glob("*.tmdl")}
    tools.inspect(copy)
    return copy


def publish(group: str) -> None:
    from azure.identity import AzureCliCredential
    from fabric_cicd import FabricWorkspace, publish_all_items

    copy = build()
    try:
        publish_all_items(FabricWorkspace(workspace_id=group, repository_directory=str(copy), item_type_in_scope=["SemanticModel", "Report"],
                                          token_credential=AzureCliCredential(), environment="food-plant"))
    finally:
        shutil.rmtree(copy.parent, ignore_errors=True)
    print(f"Published {PUBLIC}, release {RELEASE}.")


def check(group: str) -> None:
    model = shared.item(group, "datasets")["id"]
    if shared.call("GET", f"groups/{group}/datasets/{model}/datasources")["value"]:
        shared.fail("the public copy reads from somewhere")
    private.check(group)


def main() -> None:
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step == "build" and len(sys.argv) == 3:
        copy = build()
        shutil.copytree(copy, sys.argv[2])
        shutil.rmtree(copy.parent)
        return
    if step not in ("publish", "refresh", "check"):
        raise SystemExit(__doc__)
    shared.TOKEN = shared.token()
    try:
        group = shared.workspace()
        shared.NAME = PUBLIC
        {"publish": publish, "refresh": shared.refresh, "check": check}[step](group)
    except RuntimeError as error:
        shared.fail(str(error))


if __name__ == "__main__":
    main()

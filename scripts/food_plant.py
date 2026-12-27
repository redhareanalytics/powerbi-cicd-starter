#!/usr/bin/env python3
"""Publish report/Food Plant Maintenance to the private demo workspace, load its data and check its numbers.

Used by .github/workflows/deploy-food-plant.yml. It publishes and loads the way
scripts/metal_shop.py does, and prints no id or address, because the log is public.

  food_plant.py publish   publish the model and the report
  food_plant.py refresh   let the model read the public sample files, then load them
  food_plant.py check     compare the model's figures with the approved mockup
"""

from __future__ import annotations

import sys

import metal_shop as shared

shared.NAME = "Food Plant Maintenance"

# Figures on the approved mockup, at the starting costs and after two of them change.
START = {
    "Breakdown Cost": 124881, "Breakdown Cost Year Before": 128822, "Breakdown Count": 70, "Breakdown Count Year Before": 80, "Restart and Cleanup Cost": 24092, "Line Hours Lost": 243, "Hours Stopped": 179.1, "Hours Waiting": 84.3,
    "Next 90 Days": 17351, "Top Repeat 90 Days": 8407, "Top Repeat 30 Days": 2802, "Waiting on Parts Cost": 32760, "Healthy Machines": 7, "Machines to Watch": 5, "Machines That Need Action": 4, "Late Upkeep Jobs": 6,
    "Open Orders": 11, "Late Orders": 5, "Late Orders Waiting on a Part": 2, "Machines Without an Order": 3, "Critical Parts": 8, "Critical Parts Missing": 3, "Restock Cost": 1020, "Shelf Value": 13119, "Idle Value": 8776, "Part Kinds": 26,
}
CHANGED = {"Breakdown Cost": 192364, "Breakdown Cost Year Before": 200134, "Restart and Cleanup Cost": 56960, "Line Hours Lost": 278, "Top Repeat 90 Days": 10553, "Waiting on Parts Cost": 51065}
STORY = ["Summary Start", "Summary Amount", "Summary End", "Summary Detail", "Healthy Value", "Healthy Note", "Upkeep Note", "Late Orders Note", "Restock Note", "Equipment Start", "Equipment End", "Equipment Detail", "Breakdowns Start", "Breakdowns Amount", "Breakdowns Detail", "Cost Before Note", "Restart Note", "Hours Lost Note",
         "Waiting Start", "Waiting Amount", "Waiting Detail", "Waiting Title", "Waiting Do", "Upkeep Start", "Upkeep Amount", "Upkeep Detail", "Orders Start", "Orders End", "Orders Detail", "Parts Amount", "Parts Detail", "Critical Note", "Wait Hours Note", "Shelf Note", "Idle Note", "Line Hour Text", "Eyebrow"]
SETTINGS = "TREATAS({700}, CookieHour[Cookie line hour]), TREATAS({60}, RestartTime[Restart minutes])"
MACHINE = ["Machine Eyebrow", "Machine Amount", "Machine Pace Text", "Machine Count Note", "Next Upkeep", "Next Upkeep Note", "Machine Parts", "Machine Parts Note", "Reading Now", "Reading Note", "No Order Warning"]
row = lambda names: "ROW(" + ", ".join(f'"{m}", [{m}]' for m in names) + ")"


def show(title: str, rows: list[dict]) -> None:
    print(title)
    for r in rows:
        print("  ", " | ".join(str(round(v, 2) if isinstance(v, float) else v).replace("\n", " / ") for v in r.values()))


def check(group: str) -> None:
    model = shared.item(group, "datasets")["id"]
    ask = lambda dax: shared.query(group, model, "EVALUATE " + dax)
    wrong = 0
    for label, wanted, dax in (("start", START, row(START)), ("cookie line $700, restart 60 min", CHANGED, f"CALCULATETABLE({row(CHANGED)}, {SETTINGS})")):
        got = ask(dax)[0]
        for name, want in wanted.items():
            have = got[f"[{name}]"]
            good = have is not None and abs(have - want) < 0.51
            wrong += not good
            print(f"{'ok   ' if good else 'WRONG'} {name}: {have} (mockup {want}, {label})")
    for name, value in ask(row(STORY))[0].items():
        print(f"{name}: {value}")
    show("After the change", ask(f"CALCULATETABLE({row(['Summary Start', 'Summary Amount', 'Summary Detail', 'Waiting Start', 'Waiting Amount', 'Waiting Do'])}, {SETTINGS})"))
    show("Attention", ask('FILTER(ADDCOLUMNS(VALUES(Machines[Machine]), "Order", [Attention Order], "Cost", [Attention Cost], "What", [Attention What], "Do", [Attention Do]), [Order] > 0) ORDER BY [Order]'))
    show("Machines", ask('SELECTCOLUMNS(Machines, "Machine", Machines[Machine], "Health", Machines[Health], "Why", Machines[Why], "Cost", [Breakdown Cost], "Tile", [Health Tile]) ORDER BY [Cost] DESC'))
    show("Came back", ask('FILTER(SUMMARIZECOLUMNS(Machines[Machine], Breakdowns[What failed], "Times", [Breakdowns in 90 Days], "Next30", [Next 30 Days], "Next90", [Next 90 Days], "Do", [What To Do], "Color", [Next 90 Days Color]), [Next90] > 0) ORDER BY [Next90] DESC'))
    show("Where the money goes", ask('ADDCOLUMNS(VALUES(CostParts[Part of the cost]), "Top", [Top Repeat Part], "Year", [Cost Part])'))
    show("Upkeep by month", ask('SUMMARIZECOLUMNS(UpkeepHistory[Month number], UpkeepHistory[Month name], "Share", [Done on Time %], "Color", [Done on Time Color])'))
    show("Parts to order", ask('FILTER(ADDCOLUMNS(VALUES(Parts[Part]), "Stops", [Part Stops], "Cost", [Order Cost]), [Cost] > 0)'))
    show("Each machine's page", ask("ADDCOLUMNS(VALUES(Machines[Machine]), " + ", ".join(f'"{m}", [{m}]' for m in MACHINE) + ")"))
    for line in ("Rolls", "Cookies", "Both lines"):
        show(f"Only {line}", [{n: v} for n, v in ask(f'CALCULATETABLE({row(STORY[:-2] + ["Late Orders Color", "Missing Parts Color", "Upkeep Color"])}, Lines[Line] = "{line}")')[0].items()])
    if wrong:
        shared.fail(f"{wrong} figure(s) differ from the mockup")


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step not in ("publish", "refresh", "check"):
        raise SystemExit(__doc__)
    shared.TOKEN = shared.token()
    try:
        {"publish": shared.publish, "refresh": shared.refresh, "check": check}[step](shared.workspace())
    except RuntimeError as error:
        shared.fail(str(error))

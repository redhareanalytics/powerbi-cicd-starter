#!/usr/bin/env python3
"""Publish report/Food Plant Maintenance to the private demo workspace, load its data and check its numbers.

Used by .github/workflows/deploy-food-plant.yml. It publishes and loads the way
scripts/metal_shop.py does, and prints no id or address, because the log is public.

  food_plant.py publish   publish the model and the report
  food_plant.py refresh   let the model read the public sample files, then load them
  food_plant.py check     compare the model's figures with the same figures worked out here from the sample files
"""

from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

import metal_shop as shared

shared.NAME = "Food Plant Maintenance"

ROWS = Path(__file__).resolve().parent.parent / "data" / "sample" / "food-plant"
BASE = {"rolls": 350, "cookies": 350, "restart": 30, "cleanup": 25, "mechanic": 48, "product": 50}


def rows(name: str) -> list[dict]:
    with open(ROWS / f"{name}.csv", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def expected(line: str | None = None, **change: int) -> dict:
    """Work out every figure from the sample files alone, without the model, so the two can be compared."""
    s = {**BASE, **change}
    day = date.fromisoformat
    last = max(day(r["Week"]) for r in rows("readings"))
    machines = {m["Machine"]: m for m in rows("machines") if line in (None, m["Line"])}
    parts = {p["Part"]: p for p in rows("parts")}
    fits = defaultdict(set)
    for use in rows("part_use"):
        fits[use["Machine"]].add(use["Part"])
    minutes = lambda b, late, early: (datetime.fromisoformat(b[late]) - datetime.fromisoformat(b[early])).total_seconds() / 60 if b[late] and b[early] else 0
    everything = rows("breakdowns")
    for b in everything:
        b["day"] = datetime.fromisoformat(b["Line stopped"]).date()
        b["recent"] = b["day"] >= last - timedelta(364)
        b["wait"] = minutes(b, "Part arrived", "Part asked for") / 60
        b["fix"] = minutes(b, "Fixed", "Line stopped") / 60 - b["wait"]
        b["clean"], b["restart"] = minutes(b, "Cleaned", "Fixed"), minutes(b, "Back to full speed", "Cleaned")
    mean = lambda key: sum(b[key] for b in everything if b["recent"]) / sum(b["recent"] for b in everything)
    scale = {"clean": s["cleanup"] / mean("clean"), "restart": s["restart"] / mean("restart")}
    log = [b for b in everything if b["Machine"] in machines]
    for b in log:
        m = machines[b["Machine"]]
        hour = {"Rolls": s["rolls"], "Cookies": s["cookies"]}.get(m["Line"], (s["rolls"] + s["cookies"]) * int(m["Lines it stops"]) / 2)
        b["after"] = (b["clean"] * scale["clean"] + b["restart"] * scale["restart"]) / 60
        b["parts of cost"] = ((b["wait"] + b["fix"]) * hour, b["restart"] * scale["restart"] / 60 * hour, b["clean"] * scale["clean"] / 60 * hour,
                              b["fix"] * int(b["Mechanics"]) * s["mechanic"] + (int(parts[b["Part"]]["Price"]) if b["Part"] else 0) + int(b["Pounds thrown out"]) / 100 * s["product"])
        b["cost"], b["waited"] = sum(b["parts of cost"]), b["wait"] * hour
    year, before = [b for b in log if b["recent"]], [b for b in log if not b["recent"]]
    quarter = defaultdict(list)
    for b in log:
        if b["day"] >= last - timedelta(90):
            quarter[b["Machine"], b["What failed"]].append(b["cost"])
    back = {k: sum(v) for k, v in quarter.items() if len(v) >= 2}
    # upkeep: due again its days between after it was last done
    done = [(u["Job"], u["Machine"], day(u["Due"]), day(u["Done"])) for u in rows("upkeep_log") if u["Machine"] in machines]
    upkeep = [{"job": u["Job"], "machine": u["Machine"], "safety": u["Food safety"] == "1", "due": max(d for j, m, _, d in done if (j, m) == (u["Job"], u["Machine"])) + timedelta(int(u["Every days"]))} for u in rows("upkeep") if u["Machine"] in machines]
    months = defaultdict(lambda: [0, 0])
    for _, _, due, finished in done:
        months[due.month][0] += 1
        months[due.month][1] += finished <= due
    for u in upkeep:
        if u["due"] < last:
            months[u["due"].month][0] += 1
    orders = [o for o in rows("work_orders") if o["Machine"] in machines]
    late = [o for o in orders if day(o["Due"]) < last]
    readings = {}
    for r in sorted(rows("readings"), key=lambda r: r["Week"]):
        readings[r["Machine"]] = float(r["Value"])
    each = {}
    for name, m in machines.items():
        mine = [b for b in year if b["Machine"] == name]
        times = lambda log: max(Counter(b["What failed"] for b in log).values(), default=0)
        soon, often = times([b for b in log if b["Machine"] == name and b["day"] >= last - timedelta(90)]), times(mine)
        overdue = max([(last - u["due"]).days for u in upkeep if u["machine"] == name] + [0])
        safety = max([(last - u["due"]).days for u in upkeep if u["machine"] == name and u["safety"]] + [0])
        critical = [p for p in fits[name] if parts[p]["Critical"] == "1"]
        missing = [p for p in critical if parts[p]["On the shelf"] == "0"]
        limit, lowest, now = float(m["Limit"] or 0), float(m["Lowest allowed"] or 0), readings[name]
        off = bool(limit and now > limit) or now < lowest
        if soon >= 4 or off or safety > 5:
            health = "Act now"
        elif missing or often >= 5 or overdue > 7 or (limit and now > 0.85 * limit):
            health = "Watch"
        else:
            health = "Good"
        points = 2 * int(m["Lines it stops"]) + 2 * any(u["machine"] == name and u["safety"] for u in upkeep) + bool(critical) + (sum(b["wait"] + b["fix"] for b in mine) >= 2 * len(mine) > 0)
        each[name] = {"Breakdown Count": len(mine), "Breakdown Cost": sum(b["cost"] for b in mine), "Hours Waiting": sum(b["wait"] for b in mine), "Importance": min(5, points), "Health": health}
    act = [k for k, v in each.items() if v["Health"] == "Act now"]
    used = {p for name in machines for p in fits[name]} if line else {p for f in fits.values() for p in f}
    short = [parts[p] for p in used if parts[p]["Critical"] == "1" and parts[p]["On the shelf"] == "0"]
    last_use = {p: max([day(v["Last used"])] + [b["day"] for b in everything if b["Part"] == p]) for p, v in parts.items()}
    worth = lambda p: int(p["On the shelf"]) * int(p["Price"])
    top = max(back.values(), default=0)
    total = lambda log, key: sum(b[key] for b in log)
    figures = {
        "Breakdown Cost": total(year, "cost"), "Breakdown Cost Year Before": total(before, "cost"), "Breakdown Count": len(year), "Breakdown Count Year Before": len(before),
        "Restart and Cleanup Cost": sum(b["parts of cost"][1] + b["parts of cost"][2] for b in year), "Hours Waiting": total(year, "wait"), "Hours Stopped": total(year, "wait") + total(year, "fix"),
        "Line Hours Lost": total(year, "wait") + total(year, "fix") + total(year, "after"), "Waiting on Parts Cost": total(year, "waited"),
        "Repeat Cost 90 Days": sum(back.values()), "Top Repeat 90 Days": top, "Top Repeat 30 Days": top / 3,
        "Healthy Machines": sum(v["Health"] == "Good" for v in each.values()), "Machines to Watch": sum(v["Health"] == "Watch" for v in each.values()), "Machines That Need Action": len(act),
        "Late Upkeep Jobs": sum(u["due"] < last for u in upkeep), "Late Upkeep on Act Now": sum(u["due"] < last and u["machine"] in act for u in upkeep), "Done on Time Now": months[last.month][1] / months[last.month][0], "Best Month %": max(b / a for a, b in months.values()),
        "Open Orders": len(orders), "Late Orders": len(late), "Late Orders Waiting on a Part": sum(bool(o["Part"]) and parts[o["Part"]]["On the shelf"] == "0" for o in late), "Machines Without an Order": sum(name not in {o["Machine"] for o in orders} for name in act),
    }
    figures.update({"Critical Parts": sum(parts[p]["Critical"] == "1" for p in used), "Critical Parts Missing": len(short), "Restock Cost": sum((int(p["Keep"]) - int(p["On the shelf"])) * int(p["Price"]) for p in short)})
    if not line:   # the shelf has no line of its own
        figures.update({"Shelf Value": sum(map(worth, parts.values())), "Idle Value": sum(worth(parts[p]) for p, d in last_use.items() if (last - d).days > 730), "Part Kinds": len(parts)})
    return {"figures": figures, "machines": each, "months": {k: b / a for k, (a, b) in months.items()}, "cost": [sum(b["parts of cost"][i] for b in year) for i in range(4)], "back": back}


STORY = ["Summary Start", "Summary Amount", "Summary End", "Summary Detail", "Healthy Value", "Healthy Note", "Upkeep Note", "Late Orders Note", "Restock Note", "Equipment Start", "Equipment End", "Equipment Detail", "Breakdowns Start", "Breakdowns Amount", "Breakdowns Detail", "Cost Before Note", "Restart Note", "Hours Lost Note",
         "Waiting Start", "Waiting Amount", "Waiting Detail", "Waiting Title", "Waiting Do", "Upkeep Start", "Upkeep Amount", "Upkeep Detail", "Orders Start", "Orders End", "Orders Detail", "Parts Amount", "Parts Detail", "Critical Note", "Wait Hours Note", "Shelf Note", "Idle Note", "Line Hour Text", "Eyebrow"]
SLIDERS = {"rolls": "RollHour[Roll line hour]", "cookies": "CookieHour[Cookie line hour]", "restart": "RestartTime[Restart minutes]", "cleanup": "CleanupTime[Cleanup minutes]", "mechanic": "MechanicHour[Mechanic hour]", "product": "ProductCost[Product per 100 pounds]"}
CASES = [("starting costs", None, {}), ("cookie line $700, restart 60 min", None, {"cookies": 700, "restart": 60}), ("roll line $900, cleanup 45 min, mechanic $70, product $120", None, {"rolls": 900, "cleanup": 45, "mechanic": 70, "product": 120}),
         ("only Rolls", "Rolls", {}), ("only Cookies", "Cookies", {}), ("only Both lines", "Both lines", {})]
SETTINGS = f"TREATAS({{700}}, {SLIDERS['cookies']}), TREATAS({{60}}, {SLIDERS['restart']})"
MACHINE = ["Machine Eyebrow", "Machine Amount", "Machine Pace Text", "Machine Count Note", "Next Upkeep", "Next Upkeep Note", "Machine Parts", "Machine Parts Note", "Reading Now", "Reading Note", "No Order Warning"]
row = lambda names: "ROW(" + ", ".join(f'"{m}", [{m}]' for m in names) + ")"


def show(title: str, rows: list[dict]) -> None:
    print(title)
    for r in rows:
        print("  ", " | ".join(str(round(v, 2) if isinstance(v, float) else v).replace("\n", " / ") for v in r.values()))


def check(group: str) -> None:
    model = shared.item(group, "datasets")["id"]
    ask = lambda dax: shared.query(group, model, "EVALUATE " + dax)
    wrong = compared = 0

    def same(label: str, have, want) -> None:
        nonlocal wrong, compared
        compared += 1
        good = have == want if isinstance(want, str) else abs((have or 0) - want) < (0.0001 if 0 < want < 1 else 0.02)
        wrong += not good
        if not good:
            print(f"WRONG {label}: the report says {have}, the files say {want}")

    for label, line, change in CASES:
        want = expected(line, **change)
        where = [f"TREATAS({{{v}}}, {SLIDERS[k]})" for k, v in change.items()] + ([f'Lines[Line] = "{line}"'] if line else [])
        inside = lambda dax: f"CALCULATETABLE({dax}, {', '.join(where)})" if where else dax
        got = ask(inside(row(want["figures"])))[0]
        for name, value in want["figures"].items():
            same(f"{name}, {label}", got[f"[{name}]"], value)
        if not where:
            print("Figures at the starting costs, both ways:")
            for name, value in want["figures"].items():
                print(f"   {name}: {round(value, 3)}")
        for r in ask(inside('SELECTCOLUMNS(Machines, "Machine", Machines[Machine], "Breakdown Count", [Breakdown Count], "Breakdown Cost", [Breakdown Cost], "Hours Waiting", [Hours Waiting], "Importance", Machines[Importance], "Health", Machines[Health])')):
            for name, value in want["machines"][r["[Machine]"]].items():
                same(f"{name}, {r['[Machine]']}, {label}", r[f"[{name}]"], value)
        for r in ask(inside('SELECTCOLUMNS(VALUES(UpkeepLog[Month number]), "Month", UpkeepLog[Month number], "Share", [Done on Time %])')):
            same(f"upkeep in month {r['[Month]']}, {label}", r["[Share]"], want["months"][r["[Month]"]])
        for r in ask(inside('SELECTCOLUMNS(CostParts, "Part", CostParts[Part no], "Cost", [Cost Part])')):
            same(f"part {r['[Part]']} of the cost, {label}", r["[Cost]"], want["cost"][r["[Part]"] - 1])
        came = ask(inside('SELECTCOLUMNS(FILTER(SUMMARIZE(Breakdowns, Machines[Machine], Breakdowns[What failed]), [Repeat Cost 90 Days] > 0), "Machine", Machines[Machine], "Failure", Breakdowns[What failed], "Cost", [Repeat Cost 90 Days])'))
        same(f"failures that came back, {label}", len(came), len(want["back"]))
        for r in came:
            same(f"last 90 days, {r['[Failure]']}, {label}", r["[Cost]"], want["back"].get((r["[Machine]"], r["[Failure]"]), -1))
    print(f"{compared} figures compared, {wrong} differ")
    for name, value in ask(row(STORY))[0].items():
        print(f"{name}: {value}")
    show("After the change", ask(f"CALCULATETABLE({row(['Summary Start', 'Summary Amount', 'Summary Detail', 'Waiting Start', 'Waiting Amount', 'Waiting Do'])}, {SETTINGS})"))
    show("Attention", ask('FILTER(ADDCOLUMNS(VALUES(Machines[Machine]), "Order", [Attention Order], "Cost", [Attention Cost], "What", [Attention What], "Do", [Attention Do]), [Order] > 0) ORDER BY [Order]'))
    show("Machines", ask('SELECTCOLUMNS(Machines, "Machine", Machines[Machine], "Health", Machines[Health], "Why", Machines[Why], "Importance", Machines[Importance], "Cost", [Breakdown Cost], "Tile", [Health Tile]) ORDER BY [Cost] DESC'))
    show("Came back", ask('FILTER(SUMMARIZECOLUMNS(Machines[Machine], Breakdowns[What failed], "Times", [Breakdowns in 90 Days], "Per30", [Repeat Cost 30 Days], "Last90", [Repeat Cost 90 Days], "Do", [What To Do], "Color", [Repeat Cost 90 Days Color]), [Last90] > 0) ORDER BY [Last90] DESC'))
    show("Where the money goes", ask('ADDCOLUMNS(VALUES(CostParts[Part of the cost]), "Top", [Top Repeat Part], "Year", [Cost Part])'))
    show("Upkeep by month", ask('SUMMARIZECOLUMNS(UpkeepLog[Month number], UpkeepLog[Month name], "Jobs", COUNTROWS(UpkeepLog), "Share", [Done on Time %], "Color", [Done on Time Color])'))
    show("Parts to order", ask('FILTER(ADDCOLUMNS(VALUES(Parts[Part]), "Stops", [Part Stops], "Cost", [Order Cost]), [Cost] > 0)'))
    show("Sitting on the shelf", ask('SELECTCOLUMNS(FILTER(Parts, [Idle Value] > 0), "Part", Parts[Part], "Days", Parts[Days since used], "Why", Parts[Why it sits], "Worth", [Idle Value])'))
    show("Upkeep due", ask('SELECTCOLUMNS(FILTER(Jobs, Jobs[Kind] = "Upkeep"), "Job", Jobs[Job], "Machine", Jobs[Machine], "Due", FORMAT(Jobs[Due], "mmm d, yyyy"), "Every", Jobs[Every days])'))
    show("Each machine's page", ask("ADDCOLUMNS(VALUES(Machines[Machine]), " + ", ".join(f'"{m}", [{m}]' for m in MACHINE) + ")"))
    for line in ("Rolls", "Cookies", "Both lines"):
        show(f"Only {line}", [{n: v} for n, v in ask(f'CALCULATETABLE({row(STORY[:-2] + ["Late Orders Color", "Missing Parts Color", "Upkeep Color"])}, Lines[Line] = "{line}")')[0].items()])
    if wrong:
        shared.fail(f"{wrong} figure(s) differ from the sample files")


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step not in ("publish", "refresh", "check"):
        raise SystemExit(__doc__)
    shared.TOKEN = shared.token()
    try:
        {"publish": shared.publish, "refresh": shared.refresh, "check": check}[step](shared.workspace())
    except RuntimeError as error:
        shared.fail(str(error))

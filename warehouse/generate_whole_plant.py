#!/usr/bin/env python3
"""Make the fake data for the 45 pieces of equipment that aren't pumps.

    python3 warehouse/generate_whole_plant.py

It writes one folder, dist/plant-data/whole_plant/. Load it once, after the history and next_day folders.
The folder only adds to the pump data: new work orders start at 10001, so nothing already loaded changes.

This equipment sends one reading a day for each measure, not one an hour. Alerts work on daily averages anyway,
and it keeps the file small. Everything is invented. Python 3 standard library only, with a fixed seed.
"""

from __future__ import annotations

import argparse
import math
import random
from collections import defaultdict
from datetime import date, datetime, time, timedelta
from pathlib import Path

import equipment as plant
import generate_plant_data as base

FIRST_ORDER = 10000  # added to the ids of work orders and everything under them
UPTO = base.at(base.NEXT_DAY, 23.99)
at = base.at

# code, name, unit, the side that is bad
MEASURES = [
    ("vibration", "Vibration", "mm/s", "High"),
    ("pressure", "Pressure", "psi", "Low"),
    ("winding_temperature", "Winding temperature", "°C", "High"),
    ("current_imbalance", "Current imbalance", "%", "High"),
    ("head_loss", "Head loss", "ft", "High"),
    ("turbidity", "Turbidity", "NTU", "High"),
    ("air_temperature", "Discharge air temperature", "°C", "High"),
    ("motor_load", "Motor current, share of rating", "%", "High"),
    ("gearbox_temperature", "Gearbox temperature", "°C", "High"),
    ("drive_torque", "Drive torque, share of rating", "%", "High"),
    ("flow_error", "Flow off its setting", "%", "High"),
    ("travel_time", "Travel time", "s", "High"),
    ("lab_difference", "Difference from lab check", "%", "High"),
    ("battery_voltage", "Battery voltage", "V", "Low"),
    ("coolant_temperature", "Coolant temperature", "°C", "Low"),
]

# class: {measure: (normal low, normal high, limit)}. A limit of None is set per piece, 30% above its own normal.
# The limits are typical-looking demo values, not a standard. The report's settings page can change them.
LIMITS = {
    "Motor": {"winding_temperature": (78, 92, 130), "current_imbalance": (1.5, 3.0, 8)},
    "Filter": {"head_loss": (3.2, 4.4, 8), "turbidity": (0.05, 0.10, 0.3)},
    "Blower": {"vibration": (2.2, 3.2, 7.1), "air_temperature": (68, 80, 105)},
    "Mixer": {"motor_load": (52, 63, 90), "gearbox_temperature": (48, 58, 85)},
    "Sludge collector": {"drive_torque": (24, 32, 60)},
    "Chemical feed pump": {"flow_error": (1.5, 3.5, 10)},
    "Valve": {"drive_torque": (34, 45, 70), "travel_time": (42, 58, None)},
    "Analyzer": {"lab_difference": (2.5, 5.5, 15)},
    "Air compressor": {"air_temperature": (76, 86, 105), "pressure": (112, 118, 95)},
    "Generator": {"battery_voltage": (26.2, 26.9, 24.5), "coolant_temperature": (44, 49, 35)},
}

# failure mode: what each measure peaks at, as a share of its limit
SIGNATURES = {
    "Bearing wear": {"vibration": 1.4, "winding_temperature": 1.12},
    "Winding breakdown": {"winding_temperature": 1.16, "current_imbalance": 1.5},
    "Clogged media": {"head_loss": 1.35},
    "Media loss": {"turbidity": 1.45},
    "Clogged inlet filter": {"air_temperature": 1.14},
    "Gearbox wear": {"gearbox_temperature": 1.18, "motor_load": 1.08},
    "Jammed collector": {"drive_torque": 1.6},
    "Worn chain": {"drive_torque": 1.25},
    "Lost prime": {"flow_error": 3.0},
    "Torn diaphragm": {"flow_error": 2.0},
    "Worn seat": {"drive_torque": 1.2, "travel_time": 1.12},
    "Seized actuator": {"drive_torque": 1.35, "travel_time": 1.4},
    "Fouled sensor": {"lab_difference": 1.8},
    "Failed probe": {"lab_difference": 2.6},
    "Leaking valve": {"pressure": 0.88},
    "Clogged cooler": {"air_temperature": 1.1},
    "Weak battery": {"battery_voltage": 0.93},
    "Heater failure": {"coolant_temperature": 0.7},
}
ROOT_CAUSES = {
    "Bearing wear": ["Missed lubrication", "Contaminated grease"],
    "Winding breakdown": ["Moisture in windings", "Voltage imbalance"],
    "Clogged media": ["Backwash rate too low", "Coagulant dose too high"],
    "Media loss": ["Backwash rate too high"],
    "Clogged inlet filter": ["Filter change overdue"],
    "Gearbox wear": ["Low oil level", "Water in gear oil"],
    "Jammed collector": ["Debris in basin", "Sludge left too long"],
    "Worn chain": ["Chain past its life"],
    "Lost prime": ["Gas trapped in the line"],
    "Torn diaphragm": ["Diaphragm past its life", "Blocked injection point"],
    "Worn seat": ["Grit in the line"],
    "Seized actuator": ["Water in actuator housing", "Valve not exercised"],
    "Fouled sensor": ["Cleaning overdue"],
    "Failed probe": ["Probe past its life"],
    "Leaking valve": ["Worn intake valve"],
    "Clogged cooler": ["Dust on cooler fins"],
    "Weak battery": ["Battery past its life", "Charger fault"],
    "Heater failure": ["Burned-out block heater"],
}
PARTS = {
    "Winding breakdown": "Motor rewind kit", "Clogged media": "Filter media", "Media loss": "Filter media",
    "Clogged inlet filter": "Inlet filter", "Gearbox wear": "Gear set and seals", "Jammed collector": "Shear pin set",
    "Worn chain": "Drive chain", "Lost prime": "Degassing valve", "Torn diaphragm": "Diaphragm kit",
    "Worn seat": "Valve seat", "Seized actuator": "Actuator rebuild kit", "Fouled sensor": "Cleaning kit",
    "Failed probe": "Replacement probe", "Leaking valve": "Intake valve kit", "Clogged cooler": "Cooler cleaning kit",
    "Weak battery": "Battery set", "Heater failure": "Block heater",
}
# class: months between planned maintenance
PM_MONTHS = {"Motor": 6, "Filter": 12, "Blower": 3, "Mixer": 6, "Sludge collector": 6, "Chemical feed pump": 3,
             "Valve": 12, "Analyzer": 3, "Air compressor": 3, "Generator": 3}

# code, day it ends, failure mode, days of build-up, outcome (the same three outcomes as the pumps)
EVENTS = [
    ("CF-03", "2024-01-30", "Lost prime", 1, "Failed"),
    ("BL-01", "2024-02-27", "Bearing wear", 48, "Failed"),
    ("AN-04", "2024-03-26", "Fouled sensor", 16, "Failed"),
    ("MV-03", "2024-04-23", "Seized actuator", 12, "Failed"),
    ("SC-01", "2024-06-04", "Jammed collector", 3, "Failed"),
    ("RWM-02", "2024-07-09", "Winding breakdown", 34, "Failed"),
    ("FL-02", "2024-08-20", "Clogged media", 60, "Failed"),
    ("CF-01", "2024-09-10", "Torn diaphragm", 14, "Failed"),
    ("GN-02", "2024-10-15", "Weak battery", 40, "Failed"),
    ("AC-01", "2024-11-19", "Clogged cooler", 25, "Failed"),
    ("MX-02", "2025-01-14", "Gearbox wear", 70, "Failed"),
    ("CF-03", "2025-02-18", "Lost prime", 1, "Failed"),
    ("AN-01", "2025-03-25", "Failed probe", 6, "Failed"),
    ("MV-01", "2025-04-29", "Worn seat", 90, "Caught"),
    ("HSM-01", "2025-06-10", "Bearing wear", 45, "Failed"),
    ("BL-02", "2025-07-15", "Clogged inlet filter", 28, "Caught"),
    ("CF-04", "2025-08-05", "Lost prime", 1, "Failed"),
    ("SC-02", "2025-08-26", "Worn chain", 55, "Caught"),
    ("FL-03", "2025-09-30", "Media loss", 50, "Failed"),
    ("AN-05", "2025-10-21", "Fouled sensor", 18, "Caught"),
    ("GN-01", "2025-11-18", "Heater failure", 5, "Failed"),
    ("MV-06", "2025-12-09", "Seized actuator", 10, "Failed"),
    ("CF-02", "2026-01-13", "Torn diaphragm", 15, "Caught"),
    ("MX-04", "2026-02-24", "Gearbox wear", 75, "Caught"),
    ("AC-01", "2026-03-31", "Leaking valve", 30, "Failed"),
    ("HSM-02", "2026-05-05", "Winding breakdown", 38, "Caught"),
    ("CF-03", "2026-05-26", "Lost prime", 1, "Failed"),
    ("MV-08", "2026-06-23", "Worn seat", 85, "Caught"),
    ("BL-01", "2026-07-21", "Bearing wear", 46, "Caught"),
    ("FL-02", "2026-08-25", "Clogged media", 58, "Caught"),
    ("GN-02", "2026-09-22", "Weak battery", 42, "Caught"),
    ("AN-04", "2026-10-13", "Fouled sensor", 17, "Failed"),
    ("SC-01", "2026-11-03", "Jammed collector", 4, "Failed"),
    ("RWM-02", "2026-12-08", "Bearing wear", 44, "Caught"),
    ("BL-02", "2027-01-12", "Bearing wear", 50, "Open"),
    ("CF-05", "2027-01-05", "Torn diaphragm", 13, "Open"),
    ("MV-03", "2027-01-20", "Worn seat", 80, "Open"),
]

# Small jobs still open at the end: title, code, created, due, status
BACKLOG = [
    ("Replace position indicator", "MV-05", "2026-10-26", "2026-11-20", "On hold"),
    ("Fix oil weep on gearbox", "MX-03", "2026-11-16", "2026-12-04", "Open"),
    ("Replace sample line tubing", "AN-02", "2026-12-01", "2026-12-18", "Open"),
    ("Touch up basin rail paint", "SC-02", "2026-12-08", "2027-02-12", "Open"),
    ("Replace exhaust flap", "GN-01", "2026-12-15", "2027-01-15", "In progress"),
    ("Tighten belt guard", "BL-03", "2026-12-21", "2027-01-22", "Open"),
]

rng = random.Random(4565)


def make_limits(items: list[dict]) -> dict:
    """{code: {measure: (normal, limit)}} for everything, pumps included."""
    limits = {}
    for item in items:
        if item["class"] == "Pump":
            normal = item["normal_pressure_psi"]
            limits[item["code"]] = {
                "vibration": (round(item["normal_vibration"], 2), item["vibration_limit"]),
                "pressure": (normal, round(normal * (1 - item["pressure_drop_limit_pct"] / 100), 3)),
            }
            continue
        limits[item["code"]] = {}
        for measure, (low, high, limit) in LIMITS[item["class"]].items():
            normal = round(rng.uniform(low, high), 3)
            limits[item["code"]][measure] = (normal, limit if limit else round(normal * 1.3))
    return limits


def make_events(by_code: dict) -> list[dict]:
    events = []
    for code, ends, mode, build_days, outcome in EVENTS:
        item, failed = by_code[code], outcome == "Failed"
        share = rng.uniform(0.07, 0.15) if failed else rng.uniform(0.025, 0.05)
        events.append({
            "item": item, "ends": date.fromisoformat(ends), "mode": mode, "build_days": build_days, "outcome": outcome,
            "down_from": at(date.fromisoformat(ends), rng.randint(3, 20) if failed else 8),
            "down_hours": round(rng.uniform(8, 36) if failed else rng.uniform(2, 6), 1),
            "cost": max(rng.uniform(420, 700) if failed else rng.uniform(220, 380), item["replacement_cost"] * share),
            "root_cause": rng.choice(ROOT_CAUSES[mode]),
        })
    return events


def reading(measure: str, normal: float, limit: float, events: list[dict], day: date) -> float:
    """What the day's average would be, before noise."""
    value = normal
    if measure in ("winding_temperature", "air_temperature", "gearbox_temperature"):
        value += 3 * math.sin(2 * math.pi * (day.timetuple().tm_yday - 100) / 365)
    for event in events:
        begins = event["ends"] - timedelta(days=event["build_days"])
        peak = SIGNATURES[event["mode"]].get(measure)
        if peak is None or not begins <= day <= event["ends"]:
            continue
        # Caught: the load comes off once the repair is planned, so it stops getting worse for the last week
        last = event["ends"] - timedelta(days=min(7, event["build_days"] // 3) if event["outcome"] == "Caught" else 0)
        progress = min(((min(day, last) - begins).days + 1) / event["build_days"], 1)
        value += (peak * limit - normal) * progress ** 1.5
    return value


def past(side: str, value: float, limit: float) -> bool:
    return value > limit if side == "High" else value < limit


SIDE = {code: side for code, _, _, side in MEASURES}


def alert_start(event: dict, limits: dict) -> date | None:
    for back in range(event["build_days"], -1, -1):
        day = event["ends"] - timedelta(days=back)
        for measure, (normal, limit) in limits[event["item"]["code"]].items():
            if past(SIDE[measure], reading(measure, normal, limit, [event], day), limit):
                return day
    return None


def make_work_orders(items, events, by_code, limits) -> base.WorkOrders:
    jobs = []
    for event in events:
        if event["outcome"] == "Open":
            continue
        item, mode, down, hours = event["item"], event["mode"], event["down_from"], event["down_hours"]
        job = {"pump": item, "title": f"{mode}, {item['code']}", "category": mode, "cost": event["cost"],
               "root_cause": event["root_cause"], "down_from": down, "down_hours": hours,
               "completed": down + timedelta(hours=hours + 1)}
        if event["outcome"] == "Failed":
            urgent = item["criticality"] >= 4 and item["standby_role"] == "Duty"
            job.update(priority="High" if urgent else "Medium", created=down + timedelta(minutes=20),
                       started=down + timedelta(hours=1), planned=None, due=down + timedelta(days=2))
        else:
            first = alert_start(event, limits)
            assert first and (event["ends"] - first).days >= 3, (item["code"], mode, first)
            job.update(priority="Medium", created=at(first + timedelta(days=1), 14), started=down, planned=down,
                       due=down + timedelta(days=2))
        jobs.append(job)

    for item in items:
        months = PM_MONTHS[item["class"]]
        word = {3: "Quarterly", 6: "Half-yearly", 12: "Yearly"}[months]
        offset = item["id"] % months
        for step in range(offset, 37, months):
            first = date(2024 + step // 12, step % 12 + 1, 1)
            due = first + timedelta(days=rng.randint(4, 24))
            done = due + timedelta(days=rng.randint(3, 21) if rng.random() < 0.15 else -rng.randint(0, 4))
            hours, begin = round(rng.uniform(0.5, 2.0), 1), at(done, rng.choice([8, 10, 13]))
            jobs.append({"pump": item, "title": f"{word} PM, {item['code']}", "category": "Preventive maintenance",
                         "priority": "Low", "created": max(at(due - timedelta(days=14), 6), at(base.START, 6)),
                         "planned": at(due - timedelta(days=2), 8), "due": at(due, 17), "started": begin,
                         "completed": begin + timedelta(hours=hours + 0.5),
                         "cost": min(rng.uniform(120, 420), item["replacement_cost"] * 0.04),
                         "down_from": begin, "down_hours": hours})

    for title, code, created, due, status in BACKLOG:
        begin = at(date.fromisoformat(created), 15)
        jobs.append({"pump": by_code[code], "title": title, "category": "General repair", "priority": "Low",
                     "created": begin, "planned": at(date.fromisoformat(due) - timedelta(days=3), 8),
                     "due": at(date.fromisoformat(due), 17),
                     "started": begin + timedelta(days=5) if status != "Open" else None,
                     "hold": begin + timedelta(days=6) if status == "On hold" else None})

    book = base.WorkOrders()
    for job in sorted(jobs, key=lambda row: (row["created"], row["pump"]["id"])):
        if job["created"] <= UPTO:
            book.add(upto=UPTO, **job)
    for rows, keys in ((book.orders, ["id"]), (book.statuses, ["rev", "work_order_id"]), (book.downtime, ["id"]),
                       (book.labor, ["id", "work_order_id"]), (book.costs, ["id", "work_order_id"]),
                       (book.parts, ["id", "work_order_id"]), (book.causes, ["id", "work_order_id"])):
        for row in rows:
            row.update({key: row[key] + FIRST_ORDER for key in keys})
    return book


def reading_days(items, events, limits, downtime):
    down = defaultdict(float)  # hours lost by piece and day
    for row in downtime:
        moment, left = row["starts_on"], row["duration"] / 3600
        while left > 0:
            midnight = datetime.combine(moment.date() + timedelta(days=1), time())
            part = min(left, (midnight - moment).total_seconds() / 3600)
            down[row["asset_id"], moment.date()] += part
            moment, left = midnight, left - part
    day = base.START
    while day <= base.NEXT_DAY:
        for item in items:
            mine = [event for event in events if event["item"] is item]
            hours = max(0.0, 24 - down[item["id"], day])
            if item["class"] == "Generator" or item["standby_role"] == "Standby":
                run = 30 if day.weekday() == 0 else 0  # tested every Monday
            else:
                run = round(hours * 60)
            for measure, (normal, limit) in limits[item["code"]].items():
                lost, noise, spread = rng.random(), rng.gauss(0, 1), rng.uniform(0.02, 0.09)
                if lost < 0.002 or hours < 1:
                    continue  # nothing arrived that day
                value = max(0.0, reading(measure, normal, limit, mine, day) + noise * normal * 0.02)
                worst = value * (1 + spread if SIDE[measure] == "High" else 1 - spread / 2)
                bad = lost > 0.9985  # a sensor dropout: a zero that must not reach an average
                yield {"equipment_code": item["code"], "measure_code": measure, "date": day,
                       "avg_value": 0 if bad else round(value, 3), "worst_value": 0 if bad else round(worst, 3),
                       "run_minutes": run, "quality": "Bad" if bad else "Good"}
        day += timedelta(days=1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Make the fake data for the equipment that isn't a pump.")
    default = Path(__file__).resolve().parents[1] / "dist" / "plant-data"
    parser.add_argument("--out", type=Path, default=default, help="folder to write to")
    folder = parser.parse_args().out / "whole_plant"

    # The pumps as they stand after the next_day folder, so loading this one leaves them as they are
    pumps = base.make_pumps()
    pump_by_code = {pump["pump_code"]: pump for pump in pumps}
    _, later = base.make_daily_batch(pumps, base.make_events(pump_by_code), pump_by_code)
    deleted = base.change_one_day(later, pump_by_code)

    everything = plant.make_equipment(pumps)
    new = [item for item in everything if item["class"] != "Pump"]
    by_code = {item["code"]: item for item in new}
    limits = make_limits(everything)
    events = make_events(by_code)

    base.CATEGORY_ID.update({name: number for number, name in enumerate(
        (mode for mode in SIGNATURES if mode not in base.CATEGORY_ID), max(base.CATEGORY_ID.values()) + 1)})
    base.PARTS.update(PARTS)
    book = make_work_orders(new, events, by_code, limits)

    base.write_book(folder, book, None, set())
    base.write(folder, "work_order_id_list", "id",
               [r for r in later.orders if r["id"] not in deleted] + book.orders)
    base.write_lists(folder, pumps, datetime.combine(base.NEXT_DAY, time()))
    base.write(folder, "asset", base.COLUMNS["asset"], (
        {**item, "bar_code": item["code"], "location_id": base.SITES[item["site"]][0], "archived": 0}
        for item in everything))
    base.write(folder, "equipment", "equipment_code equipment_class equipment_type area parent_code standby_role "
                                    "criticality design_life_years replacement_cost", (
        {**item, "equipment_code": item["code"], "equipment_class": item["class"], "equipment_type": item["type"],
         "parent_code": item["parent"]} for item in everything))
    base.write(folder, "measure", "measure_code measure_name unit bad_side", (
        dict(zip(("measure_code", "measure_name", "unit", "bad_side"), row)) for row in MEASURES))
    base.write(folder, "equipment_measure", "equipment_code measure_code normal_value limit_value", (
        {"equipment_code": code, "measure_code": measure, "normal_value": normal, "limit_value": limit}
        for code, measures in limits.items() for measure, (normal, limit) in measures.items()))
    days = base.write(folder, "reading_day", "equipment_code measure_code date avg_value worst_value run_minutes quality",
                      reading_days(new, events, limits, book.downtime))
    print(f"Wrote {folder}")
    print(f"  {len(everything)} pieces of equipment, {days:,} daily readings and {len(book.orders)} new work orders")


if __name__ == "__main__":
    main()

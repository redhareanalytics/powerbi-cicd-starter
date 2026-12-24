#!/usr/bin/env python3
"""Make the fake plant data for the Fabric warehouse demo.

Run it with no options:

    python3 warehouse/generate_plant_data.py

It writes two folders of CSV files under dist/plant-data/ (git ignores dist/):

    history/    three years, January 1, 2024 to December 31, 2026
    next_day/   one daily batch for January 1, 2027, to prove a daily load works

Everything is invented: the utility, the pumps, the failures and every cost.
Python 3 standard library only, and the seed is fixed, so each run gives the same files.

The work order files use Atlas CMMS column names. Times are UTC.
"""

from __future__ import annotations

import argparse
import csv
import math
import random
from collections import defaultdict
from datetime import date, datetime, time, timedelta
from pathlib import Path

SEED = 2027
START, END = date(2024, 1, 1), date(2026, 12, 31)
NEXT_DAY = END + timedelta(days=1)
RESEND_DAYS = 3  # a daily batch sends the last days again, so a missed night repairs itself

SITES = {
    "INT": (1, "Thistledown Intake"),
    "PLT": (2, "Thistledown Plant"),
    "JKB": (3, "Juniper Knoll Booster"),
    "CKB": (4, "Copperkettle Booster"),
}

# code, site, pumps in the group (the last one is the standby), type, replacement cost, criticality 1 to 5, job
PUMP_GROUPS = [
    ("RW", "INT", 4, "Vertical Turbine", 48000, 5, "Raw water pump"),
    ("HS", "PLT", 4, "Split Case", 62000, 5, "High service pump"),
    ("BW", "PLT", 2, "Split Case", 41000, 3, "Backwash pump"),
    ("TR", "PLT", 2, "End Suction", 14000, 2, "Transfer pump"),
    ("BP", "JKB", 4, "End Suction", 18000, 4, "Booster pump"),
    ("BC", "CKB", 4, "End Suction", 16500, 3, "Booster pump"),
]

# How each failure shows up: peak vibration as a multiple of the limit, degrees C gained, share of pressure lost
SIGNATURES = {
    "Bearing wear": (1.5, 14, 0.0),
    "Misalignment": (1.35, 5, 0.0),
    "Impeller wear": (0, 1, -0.22),
    "Seal leak": (0, 1, -0.10),
    "Motor electrical": (0, 0, 0.0),
}
ROOT_CAUSES = {
    "Bearing wear": ["Missed lubrication", "Contaminated grease"],
    "Misalignment": ["Coupling not aligned after repair", "Loose base bolts"],
    "Impeller wear": ["Sand in raw water", "Cavitation"],
    "Seal leak": ["Seal ran dry", "Worn shaft sleeve"],
    "Motor electrical": ["Moisture in windings", "Voltage imbalance"],
}
PARTS = {
    "Bearing wear": "Bearing set",
    "Misalignment": "Coupling insert",
    "Impeller wear": "Impeller",
    "Seal leak": "Mechanical seal",
    "Motor electrical": "Motor rewind kit",
    "Preventive maintenance": "Grease and filters",
}

# pump, day it ends, failure mode, days of build-up, outcome
#   Failed  ran until it broke
#   Caught  repaired on purpose, because someone acted on the alert
#   Open    still getting worse when the history ends, with no work order yet
EVENTS = [
    ("HS-01", "2024-02-20", "Bearing wear", 42, "Failed"),
    ("RW-02", "2024-03-14", "Impeller wear", 120, "Failed"),
    ("BP-01", "2024-04-09", "Seal leak", 3, "Failed"),
    ("BC-02", "2024-05-22", "Seal leak", 2, "Failed"),
    ("HS-02", "2024-07-16", "Misalignment", 21, "Failed"),
    ("RW-01", "2024-08-08", "Impeller wear", 100, "Failed"),
    ("TR-01", "2024-09-19", "Seal leak", 4, "Failed"),
    ("BP-03", "2024-11-05", "Motor electrical", 0, "Failed"),
    ("HS-03", "2024-12-11", "Bearing wear", 38, "Failed"),
    ("BC-01", "2025-01-28", "Seal leak", 2, "Failed"),
    ("RW-03", "2025-03-06", "Bearing wear", 45, "Failed"),
    ("BP-02", "2025-04-17", "Seal leak", 3, "Failed"),
    ("HS-01", "2025-05-29", "Misalignment", 18, "Failed"),
    ("BW-01", "2025-07-10", "Seal leak", 3, "Failed"),
    ("RW-02", "2025-08-21", "Impeller wear", 110, "Failed"),
    ("BC-03", "2025-10-02", "Motor electrical", 0, "Failed"),
    ("HS-02", "2025-11-13", "Bearing wear", 40, "Failed"),
    ("TR-01", "2026-01-22", "Seal leak", 3, "Failed"),
    ("BP-01", "2026-03-12", "Misalignment", 20, "Failed"),
    ("RW-01", "2026-05-07", "Impeller wear", 105, "Failed"),
    ("BC-02", "2026-07-23", "Seal leak", 2, "Failed"),
    ("HS-02", "2026-09-17", "Bearing wear", 41, "Failed"),
    ("HS-03", "2025-09-08", "Bearing wear", 44, "Caught"),
    ("RW-01", "2025-12-01", "Impeller wear", 115, "Caught"),
    ("BP-02", "2026-02-16", "Misalignment", 22, "Caught"),
    ("HS-01", "2026-06-15", "Bearing wear", 43, "Caught"),
    ("BW-01", "2026-08-24", "Bearing wear", 39, "Caught"),
    ("RW-03", "2026-11-09", "Impeller wear", 112, "Caught"),
    ("HS-03", "2027-01-08", "Bearing wear", 42, "Open"),
]

# Small jobs that are still open when the history ends: title, pump, created, due, status
BACKLOG = [
    ("Replace coupling guard", "BP-02", "2026-10-19", "2026-11-13", "On hold"),
    ("Repair pump room light", "TR-01", "2026-11-04", "2026-11-25", "Open"),
    ("Replace suction gauge", "BC-03", "2026-11-23", "2026-12-11", "Open"),
    ("Repaint pump base", "BW-01", "2026-12-07", "2027-01-15", "Open"),
    ("Tighten cable gland", "RW-02", "2026-12-16", "2027-01-08", "In progress"),
]

# Atlas stores these as numbers. The numbers are an assumption until they are checked in Atlas,
# and ref.work_order_status and ref.work_order_priority in the warehouse must match them.
STATUS = {"Open": 0, "In progress": 1, "On hold": 2, "Complete": 3}
PRIORITY = {"None": 0, "Low": 1, "Medium": 2, "High": 3}
CATEGORIES = [*SIGNATURES, "Preventive maintenance", "General repair"]
CATEGORY_ID = {name: number for number, name in enumerate(CATEGORIES, 1)}

rng = random.Random(SEED)


def at(day: date, hours: float) -> datetime:
    return datetime.combine(day, time()) + timedelta(minutes=round(hours * 60))


def stamp(value):
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    return "" if value is None else value


def write(folder: Path, name: str, columns: str, rows) -> int:
    folder.mkdir(parents=True, exist_ok=True)
    fields = columns.split()
    count = 0
    with (folder / f"{name}.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(fields)
        for row in rows:
            writer.writerow([stamp(row[field]) for field in fields])
            count += 1
    return count


def make_pumps() -> list[dict]:
    pumps = []
    for prefix, site, size, kind, cost, criticality, job in PUMP_GROUPS:
        for number in range(1, size + 1):
            replacement = round(cost * rng.uniform(0.92, 1.1), -2)
            pumps.append({
                "id": len(pumps) + 1, "pump_code": f"{prefix}-{number:02d}", "group": prefix, "site": site,
                "name": f"{job} {number}", "pump_type": kind, "criticality": criticality,
                "in_service_date": datetime(rng.randint(2010, 2022), rng.randint(1, 12), 15),
                "design_life_years": 15, "replacement_cost": replacement,
                "acquisition_cost": round(replacement * rng.uniform(0.6, 0.85), -2),
                "manufacturer": rng.choice(["Kestrel Pumps", "Marlowe Flow", "Ironbrook"]),
                "model": f"{prefix}{rng.randint(100, 899)}",
                "standby_role": "Standby" if number == size else "Duty",
                "vibration_limit": 5.0 if kind == "Split Case" else 4.5,
                "normal_pressure_psi": rng.choice([70, 95, 120]),
                "pressure_drop_limit_pct": 12,
                "normal_vibration": rng.uniform(1.2, 2.2),
            })
    return pumps


def make_events(by_code: dict) -> list[dict]:
    events = []
    for code, ends, mode, build_days, outcome in EVENTS:
        size_factor = 1.6 if code[:2] in ("HS", "RW") else 1.0
        failed = outcome == "Failed"
        events.append({
            "pump": by_code[code], "ends": date.fromisoformat(ends), "mode": mode, "build_days": build_days,
            "outcome": outcome,
            "down_from": at(date.fromisoformat(ends), rng.randint(3, 20) if failed else 8),
            "down_hours": round((rng.uniform(14, 40) if failed else rng.uniform(3, 7)) * size_factor, 1),
            "cost": (rng.uniform(3200, 8800) if failed else rng.uniform(1200, 2600)) * size_factor,
            "root_cause": rng.choice(ROOT_CAUSES[mode]),
        })
    return events


def condition(pump: dict, events: list[dict], moment: datetime) -> tuple[float, float, float]:
    """What the sensors would read at this hour if the pump is running, before noise."""
    day = moment.date()
    vibration = pump["normal_vibration"]
    temperature = 34 + 3 * math.sin(2 * math.pi * (day.timetuple().tm_yday - 100) / 365)
    pressure = float(pump["normal_pressure_psi"])
    for event in events:
        begins = event["ends"] - timedelta(days=event["build_days"])
        if not event["build_days"] or not begins <= day <= event["ends"] or moment >= event["down_from"]:
            continue
        # A caught pump runs at lower load once the repair is planned, so it stops getting worse
        holds = event["outcome"] == "Caught" and event["mode"] != "Impeller wear"
        last = event["ends"] - timedelta(days=9 if holds else 0)
        progress = min(((min(day, last) - begins).days + moment.hour / 24) / event["build_days"], 1)
        peak, warmer, lost = SIGNATURES[event["mode"]]
        curve = 0.55 + 0.45 * progress if event["mode"] == "Misalignment" else progress ** 1.5
        vibration += max(0, peak * pump["vibration_limit"] - pump["normal_vibration"]) * curve
        temperature += warmer * curve
        pressure *= 1 + lost * progress
    return vibration, temperature, pressure


def alert_start(pump: dict, event: dict) -> date | None:
    """First day the noise-free signal passes the pump's limit. The warehouse finds alerts by itself;
    this only decides when somebody would have written the planned work order."""
    for back in range(event["build_days"], -1, -1):
        day = event["ends"] - timedelta(days=back)
        vibration, _, pressure = condition(pump, [event], at(day, 12) if back else at(day, 0))
        floor = pump["normal_pressure_psi"] * (1 - pump["pressure_drop_limit_pct"] / 100)
        if vibration > pump["vibration_limit"] or pressure < floor:
            return day
    return None


class WorkOrders:
    """Collects work orders and their child rows the way Atlas stores them."""

    def __init__(self):
        self.orders, self.statuses, self.downtime = [], [], []
        self.labor, self.costs, self.parts, self.causes = [], [], [], []

    def add(self, pump, title, category, priority, created, planned, due, started=None, completed=None,
            cost=0.0, root_cause=None, down_from=None, down_hours=0.0, hold=None, upto=None):
        started = started if started and started <= upto else None
        completed = completed if completed and completed <= upto else None
        number = len(self.orders) + 1
        history = [("Open", created), ("In progress", started), ("On hold", hold), ("Complete", completed)]
        history = [step for step in history if step[1]]
        for name, moment in history:
            self.statuses.append({"rev": len(self.statuses) + 1, "work_order_id": number,
                                  "status": STATUS[name], "changed_at": moment})
        self.orders.append({
            "id": number, "created_at": created, "updated_at": history[-1][1], "title": title,
            "status": STATUS[history[-1][0]], "priority": PRIORITY[priority], "asset_id": pump["id"],
            "location_id": SITES[pump["site"]][0], "category_id": CATEGORY_ID[category],
            "parent_preventive_maintenance_id": pump["id"] if category == "Preventive maintenance" else None,
            "estimated_start_date": planned, "due_date": due, "completed_on": completed, "archived": 0,
        })
        if root_cause:
            self.causes.append({"id": len(self.causes) + 1, "work_order_id": number,
                                "label": "Root cause", "value": root_cause})
        if down_from and started:
            self.downtime.append({"id": len(self.downtime) + 1, "asset_id": pump["id"], "starts_on": down_from,
                                  "duration": round(down_hours * 3600), "updated_at": history[-1][1]})
        if completed and cost:
            self._cost_rows(number, category, cost, started)
        return self.orders[-1]

    def _cost_rows(self, number, category, cost, started):
        routine = category == "Preventive maintenance"
        rate = 58 if routine else 65
        hours = max(0.5, round(cost * (0.7 if routine else 0.35) / rate * 4) / 4)
        self.labor.append({"id": len(self.labor) + 1, "work_order_id": number, "hourly_rate": rate,
                           "duration": round(hours * 3600), "started_at": started})
        self.parts.append({"id": len(self.parts) + 1, "work_order_id": number,
                           "part_name": PARTS.get(category, "Small parts"), "quantity": 1,
                           "unit_cost": round(cost * (0.3 if routine else 0.45), 2)})
        if not routine:
            self.costs.append({"id": len(self.costs) + 1, "work_order_id": number,
                               "cost": round(cost * 0.2, 2), "description": "Contractor and equipment hire"})


def make_work_orders(pumps, events, by_code, upto: datetime) -> WorkOrders:
    book = WorkOrders()
    jobs = []
    for event in events:
        pump, mode = event["pump"], event["mode"]
        if event["outcome"] == "Open":
            continue
        down, hours = event["down_from"], event["down_hours"]
        job = {"pump": pump, "title": f"{mode}, {pump['pump_code']}", "category": mode, "cost": event["cost"],
               "root_cause": event["root_cause"], "down_from": down, "down_hours": hours,
               "completed": down + timedelta(hours=hours + 1)}
        if event["outcome"] == "Failed":
            urgent = mode in ("Bearing wear", "Motor electrical")
            job.update(priority="High" if urgent else "Medium", created=down + timedelta(minutes=15),
                       started=down + timedelta(hours=1), planned=None, due=down + timedelta(days=2))
        else:
            job.update(priority="Medium", created=at(alert_start(pump, event) + timedelta(days=2), 14),
                       started=down, planned=down, due=down + timedelta(days=2))
        jobs.append(job)

    for pump in pumps:
        for quarter in range(13):
            first = date(2024 + quarter // 4, quarter % 4 * 3 + 1, 1)
            due = first + timedelta(days=rng.randint(4, 24))
            late = rng.random() < 0.18
            done = due + timedelta(days=rng.randint(4, 25) if late else -rng.randint(0, 4))
            hours, begin = round(rng.uniform(0.5, 2.5), 1), at(done, rng.choice([8, 10, 13]))
            jobs.append({"pump": pump, "title": f"Quarterly PM, {pump['pump_code']}",
                         "category": "Preventive maintenance", "priority": "Low",
                         "created": at(due - timedelta(days=14), 6), "planned": at(due - timedelta(days=2), 8),
                         "due": at(due, 17), "started": begin, "completed": begin + timedelta(hours=hours + 0.5),
                         "cost": rng.uniform(180, 520), "down_from": begin, "down_hours": hours})

    for title, code, created, due, status in BACKLOG:
        begin = at(date.fromisoformat(created), 15)
        jobs.append({"pump": by_code[code], "title": title, "category": "General repair", "priority": "Low",
                     "created": begin, "planned": at(date.fromisoformat(due) - timedelta(days=3), 8),
                     "due": at(date.fromisoformat(due), 17),
                     "started": begin + timedelta(days=5) if status != "Open" else None,
                     "hold": begin + timedelta(days=6) if status == "On hold" else None})

    for job in sorted(jobs, key=lambda row: (row["created"], row["pump"]["id"])):
        if job["created"] <= upto:
            book.add(upto=upto, **job)
    return book


def sensor_hours(pumps, events, downtime, last_day: date):
    """One row per pump per hour, with the flaws a real feed has."""
    down = defaultdict(set)
    for row in downtime:
        moment = row["starts_on"].replace(minute=0)
        while moment < row["starts_on"] + timedelta(seconds=row["duration"]):
            down[row["asset_id"]].add(moment)
            moment += timedelta(hours=1)
    mine = {pump["id"]: [event for event in events if event["pump"] is pump] for pump in pumps}
    duty = defaultdict(list)
    for pump in pumps:
        if pump["standby_role"] == "Duty":
            duty[pump["group"]].append(pump["id"])

    day = START
    while day <= last_day:
        for pump in pumps:
            for hour in range(24):
                moment = at(day, hour)
                chance, drop, spread = rng.random(), rng.random(), rng.uniform(1.03, 1.12)
                noise = rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)
                if chance < 0.002:
                    continue  # the hour never arrived
                running = moment not in down[pump["id"]]
                if running and pump["standby_role"] == "Standby":
                    # A standby pump gets a daily test hour, and covers when a duty pump is down
                    running = hour == 9 or any(moment in down[other] for other in duty[pump["group"]])
                vibration, temperature, pressure = condition(pump, mine[pump["id"]], moment)
                if not running:
                    vibration, temperature, pressure = 0.05, 22.0, pressure * 0.6
                row = {
                    "asset_id": pump["pump_code"], "site": pump["site"], "hour_utc": moment,
                    "vibration_avg": round(max(0.0, vibration + noise[0] * (0.10 if running else 0.01)), 3),
                    "temperature_avg_c": round(temperature + noise[1] * 0.8, 1),
                    "pressure_avg_psi": round(pressure + noise[2] * 1.5, 1),
                    "run_minutes": 60 if running else 0, "reading_count": 720, "quality": "Good",
                }
                if drop < 0.001:  # sensor dropout: a zero that must not reach an average
                    row.update(vibration_avg=0.0, reading_count=10 + int(drop * 200000), quality="Bad")
                row["vibration_max"] = round(row["vibration_avg"] * spread, 3)
                yield row
                if chance > 0.9997:
                    yield row  # the same hour sent twice
        if day >= date(2026, 12, 30):
            # A new sensor that nobody has mapped to a pump yet
            for hour in range(24):
                yield {"asset_id": "HS-05", "site": "PLT", "hour_utc": at(day, hour), "vibration_avg": 1.4,
                       "vibration_max": 1.5, "temperature_avg_c": 33.0, "pressure_avg_psi": 95.0,
                       "run_minutes": 60, "reading_count": 720, "quality": "Good"}
        day += timedelta(days=1)


COLUMNS = {
    "sensor_hour": "asset_id site hour_utc vibration_avg vibration_max temperature_avg_c pressure_avg_psi "
                   "run_minutes reading_count quality",
    "work_order": "id created_at updated_at title status priority asset_id location_id category_id "
                  "parent_preventive_maintenance_id estimated_start_date due_date completed_on archived",
    "work_order_status": "rev work_order_id status changed_at",
    "work_order_id_list": "id",
    "asset_downtime": "id asset_id starts_on duration updated_at",
    "labor": "id work_order_id hourly_rate duration started_at",
    "additional_cost": "id work_order_id cost description",
    "part_used": "id work_order_id part_name quantity unit_cost",
    "custom_field_value": "id work_order_id label value",
    "asset": "id name bar_code location_id acquisition_cost in_service_date manufacturer model archived",
    "location": "id name",
    "work_order_category": "id name",
    "pump_detail": "pump_code pump_type standby_role criticality design_life_years replacement_cost "
                   "vibration_limit normal_pressure_psi pressure_drop_limit_pct valid_from",
    "tag_map": "tag pump_code valid_from valid_to",
}


def write_lists(folder: Path, pumps, valid_from: datetime) -> None:
    write(folder, "asset", COLUMNS["asset"], (
        {**pump, "bar_code": pump["pump_code"], "location_id": SITES[pump["site"]][0], "archived": 0}
        for pump in pumps))
    write(folder, "location", COLUMNS["location"], ({"id": i, "name": name} for i, name in SITES.values()))
    write(folder, "work_order_category", COLUMNS["work_order_category"],
          ({"id": number, "name": name} for name, number in CATEGORY_ID.items()))
    write(folder, "pump_detail", COLUMNS["pump_detail"], ({**pump, "valid_from": valid_from} for pump in pumps))
    write(folder, "tag_map", COLUMNS["tag_map"], (
        {"tag": pump["pump_code"], "pump_code": pump["pump_code"], "valid_from": datetime(2000, 1, 1),
         "valid_to": datetime(9999, 12, 31)} for pump in pumps))


def write_book(folder: Path, book: WorkOrders, since: datetime | None, hidden: set[int]) -> int:
    """History sends everything. A daily batch sends only what changed since a moment."""
    changed = {row["id"] for row in book.orders if since is None or row["updated_at"] >= since}
    count = write(folder, "work_order", COLUMNS["work_order"], (r for r in book.orders if r["id"] in changed))
    write(folder, "work_order_status", COLUMNS["work_order_status"],
          (r for r in book.statuses if since is None or r["changed_at"] >= since))
    write(folder, "work_order_id_list", COLUMNS["work_order_id_list"],
          (r for r in book.orders if r["id"] not in hidden))
    write(folder, "asset_downtime", COLUMNS["asset_downtime"],
          (r for r in book.downtime if since is None or r["updated_at"] >= since))
    for name, rows in (("labor", book.labor), ("additional_cost", book.costs), ("part_used", book.parts),
                       ("custom_field_value", book.causes)):
        write(folder, name, COLUMNS[name], (r for r in rows if r["work_order_id"] in changed))
    return count


def make_daily_batch(pumps, events, by_code):
    """The work orders as they stood on December 31, and again after the changes of January 1."""
    cutoff, next_cutoff = at(END, 23.99), at(NEXT_DAY, 23.99)

    # The same random draws build both books, so the daily batch agrees with the history
    state = rng.getstate()
    book = make_work_orders(pumps, events, by_code, cutoff)
    rng.setstate(state)
    later = make_work_orders(pumps, events, by_code, next_cutoff)
    return book, later


def change_one_day(later, by_code) -> set[int]:
    """The daily batch: one job finished, one deleted in Atlas, one made live, and one pump limit lowered.
    Returns the ids of the deleted work orders."""
    finished = next(r for r in later.orders if r["title"] == "Tighten cable gland")
    finished.update(status=STATUS["Complete"], completed_on=at(NEXT_DAY, 11), updated_at=at(NEXT_DAY, 11))
    later.statuses.append({"rev": len(later.statuses) + 1, "work_order_id": finished["id"],
                           "status": STATUS["Complete"], "changed_at": at(NEXT_DAY, 11)})
    deleted = next(r["id"] for r in later.orders if r["title"] == "Repair pump room light")
    later.add(by_code["HS-03"], "Live demo: check vibration on HS-03", "Bearing wear", "High",
              at(NEXT_DAY, 15), at(NEXT_DAY + timedelta(days=3), 8), at(NEXT_DAY + timedelta(days=5), 17),
              upto=at(NEXT_DAY, 23.99))
    by_code["HS-02"]["vibration_limit"] = 4.7
    return {deleted}


def main() -> None:
    parser = argparse.ArgumentParser(description="Make the fake plant data for the Fabric warehouse demo.")
    default = Path(__file__).resolve().parents[1] / "dist" / "plant-data"
    parser.add_argument("--out", type=Path, default=default, help="folder to write to")
    out = parser.parse_args().out

    pumps = make_pumps()
    by_code = {pump["pump_code"]: pump for pump in pumps}
    events = make_events(by_code)
    book, later = make_daily_batch(pumps, events, by_code)

    first_resent = datetime.combine(NEXT_DAY - timedelta(days=RESEND_DAYS), time())
    history_rows, resent = 0, []

    def history():
        for row in sensor_hours(pumps, events, later.downtime, NEXT_DAY):
            if row["hour_utc"] >= first_resent:
                resent.append(row)
            if row["hour_utc"].date() <= END:
                yield row

    history_rows = write(out / "history", "sensor_hour", COLUMNS["sensor_hour"], history())
    orders = write_book(out / "history", book, None, set())
    write_lists(out / "history", pumps, datetime(2000, 1, 1))

    deleted = change_one_day(later, by_code)
    write(out / "next_day", "sensor_hour", COLUMNS["sensor_hour"], resent)
    changed = write_book(out / "next_day", later, datetime.combine(NEXT_DAY, time()), deleted)
    write_lists(out / "next_day", pumps, datetime.combine(NEXT_DAY, time()))

    print(f"Wrote {out}")
    print(f"  history:  {history_rows:,} sensor hours and {orders} work orders for {len(pumps)} pumps")
    print(f"  next_day: {len(resent):,} sensor hours and {changed} new or changed work orders")


if __name__ == "__main__":
    main()

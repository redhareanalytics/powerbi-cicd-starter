#!/usr/bin/env python3
"""Generate the synthetic industrial predictive-maintenance sample dataset.

Python 3 standard library only. Deterministic via random.Random(42).
Writes five CSV files under data/sample/.
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
SAMPLE_DIR = Path(__file__).resolve().parent / "sample"

SITES = [
    {
        "site_id": 1,
        "site_name": "North Ridge Treatment",
        "region": "North",
        "site_type": "Water Treatment",
    },
    {
        "site_id": 2,
        "site_name": "Cedar Creek Lift",
        "region": "East",
        "site_type": "Lift Station",
    },
    {
        "site_id": 3,
        "site_name": "Riverbend Intake",
        "region": "South",
        "site_type": "Intake",
    },
]

PUMP_TYPES = ["Centrifugal", "Vertical Turbine", "Split Case", "End Suction"]
MANUFACTURERS = ["Grundfos", "Flowserve", "Xylem", "Sulzer"]

# Pumps that develop a gradual vibration ramp before corrective work.
DEGRADING_PUMPS = {
    3: {"ramp_start": date(2026, 4, 12), "failure": date(2026, 5, 18), "order_type": "Corrective"},
    7: {"ramp_start": date(2026, 7, 3), "failure": date(2026, 8, 9), "order_type": "Emergency"},
    11: {"ramp_start": date(2026, 9, 20), "failure": date(2026, 10, 28), "order_type": "Corrective"},
}


def daterange(start: date, end: date):
    current = start
    while current <= end:
        yield current
        current += timedelta(days=1)


def iso_week(value: date) -> int:
    return int(value.strftime("%V"))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build_sites() -> list[dict]:
    return [dict(site) for site in SITES]


def build_assets(rng: random.Random) -> list[dict]:
    assets = []
    for index in range(1, 13):
        site_id = ((index - 1) // 4) + 1
        install = date(2016, 1, 1) + timedelta(days=rng.randint(0, 2800))
        rated = rng.choice([90, 110, 125, 140, 160, 180])
        threshold = rng.choice([4.5, 5.0, 6.3, 7.1])
        assets.append(
            {
                "asset_id": index,
                "site_id": site_id,
                "asset_name": f"Pump-{index:02d}",
                "pump_type": PUMP_TYPES[(index - 1) % len(PUMP_TYPES)],
                "manufacturer": MANUFACTURERS[(index - 1) % len(MANUFACTURERS)],
                "install_date": install.isoformat(),
                "rated_pressure_psi": rated,
                "vibration_threshold_rms": f"{threshold:.1f}",
            }
        )
    return assets


def build_dates() -> list[dict]:
    rows = []
    for day in daterange(date(2025, 1, 1), date(2026, 12, 31)):
        rows.append(
            {
                "date": day.isoformat(),
                "year": day.year,
                "quarter": (day.month - 1) // 3 + 1,
                "month_num": day.month,
                "month_name": day.strftime("%B"),
                "year_month": day.strftime("%Y-%m"),
                "week_of_year": iso_week(day),
            }
        )
    return rows


def vibration_for_day(
    rng: random.Random,
    asset: dict,
    day: date,
    baseline: float,
    repaired_on: date | None,
) -> float:
    spec = DEGRADING_PUMPS.get(asset["asset_id"])
    noise = rng.uniform(-0.12, 0.12)
    if spec and spec["ramp_start"] <= day <= spec["failure"]:
        span = (spec["failure"] - spec["ramp_start"]).days or 1
        progress = (day - spec["ramp_start"]).days / span
        threshold = float(asset["vibration_threshold_rms"])
        peak = threshold + 1.4 + rng.uniform(0.0, 0.4)
        value = baseline + (peak - baseline) * (progress ** 1.35)
        return round(max(0.4, value + noise), 3)
    if repaired_on and day >= repaired_on:
        return round(max(0.4, baseline * 0.92 + noise), 3)
    seasonal = 0.08 * ((day.timetuple().tm_yday % 30) / 30.0)
    return round(max(0.4, baseline + seasonal + noise), 3)


def build_sensor_readings(rng: random.Random, assets: list[dict]) -> list[dict]:
    rows = []
    baselines = {asset["asset_id"]: rng.uniform(1.15, 2.35) for asset in assets}
    elapsed = {asset["asset_id"]: rng.uniform(18000, 42000) for asset in assets}
    repair_dates = {
        asset_id: spec["failure"] + timedelta(days=1) for asset_id, spec in DEGRADING_PUMPS.items()
    }

    for day in daterange(date(2026, 1, 1), date(2026, 12, 31)):
        for asset in assets:
            asset_id = asset["asset_id"]
            elapsed[asset_id] += rng.uniform(18.0, 23.5)
            vibration = vibration_for_day(
                rng,
                asset,
                day,
                baselines[asset_id],
                repair_dates.get(asset_id),
            )
            rated = float(asset["rated_pressure_psi"])
            pressure = rated * rng.uniform(0.86, 1.04)
            temperature = 32.0 + (vibration * 3.4) + rng.uniform(-1.8, 2.4)
            rows.append(
                {
                    "reading_date": day.isoformat(),
                    "asset_id": asset_id,
                    "site_id": asset["site_id"],
                    "vibration_rms": f"{vibration:.3f}",
                    "temperature_c": f"{temperature:.2f}",
                    "pressure_psi": f"{pressure:.2f}",
                    "elapsed_hours": f"{elapsed[asset_id]:.1f}",
                }
            )
    return rows


def add_work_order(
    rows: list[dict],
    *,
    asset: dict,
    created: date,
    completed: date | None,
    order_type: str,
    priority: str,
    status: str,
    downtime: float,
    labor: float,
    parts: float,
) -> None:
    rows.append(
        {
            "work_order_id": f"WO-2026-{len(rows) + 1:04d}",
            "asset_id": asset["asset_id"],
            "site_id": asset["site_id"],
            "created_date": created.isoformat(),
            "completed_date": completed.isoformat() if completed else "",
            "order_type": order_type,
            "priority": priority,
            "status": status,
            "downtime_hours": f"{downtime:.1f}",
            "labor_cost": f"{labor:.2f}",
            "parts_cost": f"{parts:.2f}",
        }
    )


def build_work_orders(rng: random.Random, assets: list[dict]) -> list[dict]:
    rows: list[dict] = []
    assets_by_id = {asset["asset_id"]: asset for asset in assets}

    for asset in assets:
        for month in range(1, 13):
            created = date(2026, month, rng.randint(2, 8))
            duration = rng.randint(0, 2)
            completed = created + timedelta(days=duration)
            add_work_order(
                rows,
                asset=asset,
                created=created,
                completed=completed,
                order_type="Preventive",
                priority=rng.choice(["Low", "Medium"]),
                status="Completed",
                downtime=round(rng.uniform(0.5, 3.5), 1),
                labor=round(rng.uniform(180, 420), 2),
                parts=round(rng.uniform(40, 260), 2),
            )

    for asset_id, spec in DEGRADING_PUMPS.items():
        asset = assets_by_id[asset_id]
        created = spec["failure"]
        completed = created + timedelta(days=1 if spec["order_type"] == "Emergency" else 2)
        add_work_order(
            rows,
            asset=asset,
            created=created,
            completed=completed,
            order_type=spec["order_type"],
            priority="Critical" if spec["order_type"] == "Emergency" else "High",
            status="Completed",
            downtime=round(rng.uniform(6.0, 18.0), 1),
            labor=round(rng.uniform(640, 1280), 2),
            parts=round(rng.uniform(420, 1650), 2),
        )

    extra_events = [
        (1, date(2026, 2, 19), "Corrective", "High", "Completed", 2),
        (5, date(2026, 6, 11), "Emergency", "Critical", "Completed", 1),
        (9, date(2026, 11, 4), "Corrective", "High", "Completed", 3),
        (2, date(2026, 12, 8), "Corrective", "Medium", "In Progress", None),
        (8, date(2026, 12, 14), "Preventive", "Low", "Open", None),
        (12, date(2026, 12, 18), "Emergency", "Critical", "Open", None),
    ]
    for asset_id, created, order_type, priority, status, duration in extra_events:
        asset = assets_by_id[asset_id]
        completed = created + timedelta(days=duration) if duration is not None else None
        add_work_order(
            rows,
            asset=asset,
            created=created,
            completed=completed,
            order_type=order_type,
            priority=priority,
            status=status,
            downtime=round(rng.uniform(1.0, 12.0), 1) if status == "Completed" else round(rng.uniform(0.0, 4.0), 1),
            labor=round(rng.uniform(220, 980), 2),
            parts=round(rng.uniform(60, 900), 2),
        )

    rows.sort(key=lambda row: (row["created_date"], row["asset_id"], row["work_order_id"]))
    for index, row in enumerate(rows, start=1):
        row["work_order_id"] = f"WO-2026-{index:04d}"
    return rows


def main() -> None:
    rng = random.Random(SEED)
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)

    sites = build_sites()
    assets = build_assets(rng)
    dates = build_dates()
    readings = build_sensor_readings(rng, assets)
    work_orders = build_work_orders(rng, assets)

    write_csv(
        SAMPLE_DIR / "DimSite.csv",
        ["site_id", "site_name", "region", "site_type"],
        sites,
    )
    write_csv(
        SAMPLE_DIR / "DimAsset.csv",
        [
            "asset_id",
            "site_id",
            "asset_name",
            "pump_type",
            "manufacturer",
            "install_date",
            "rated_pressure_psi",
            "vibration_threshold_rms",
        ],
        assets,
    )
    write_csv(
        SAMPLE_DIR / "DimDate.csv",
        ["date", "year", "quarter", "month_num", "month_name", "year_month", "week_of_year"],
        dates,
    )
    write_csv(
        SAMPLE_DIR / "FactSensorReadings.csv",
        [
            "reading_date",
            "asset_id",
            "site_id",
            "vibration_rms",
            "temperature_c",
            "pressure_psi",
            "elapsed_hours",
        ],
        readings,
    )
    write_csv(
        SAMPLE_DIR / "FactWorkOrders.csv",
        [
            "work_order_id",
            "asset_id",
            "site_id",
            "created_date",
            "completed_date",
            "order_type",
            "priority",
            "status",
            "downtime_hours",
            "labor_cost",
            "parts_cost",
        ],
        work_orders,
    )

    print(f"Wrote synthetic sample data to {SAMPLE_DIR}")
    print(f"  DimSite: {len(sites)} rows")
    print(f"  DimAsset: {len(assets)} rows")
    print(f"  DimDate: {len(dates)} rows")
    print(f"  FactSensorReadings: {len(readings)} rows")
    print(f"  FactWorkOrders: {len(work_orders)} rows")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""The whole demo plant: 20 pumps plus 45 other pieces of equipment, and the file that loads them into Atlas CMMS.

    python3 warehouse/equipment.py

writes dist/demo-plant-equipment.csv with Atlas's own import column names.
Everything is invented. The code of each piece is also its barcode in Atlas, and it never changes.
"""

from __future__ import annotations

import argparse
import csv
import random
from datetime import datetime
from pathlib import Path

import generate_plant_data as pumps_data

SITES = pumps_data.SITES
FIRST_ID = 101  # new equipment ids start here, well clear of the 20 pumps

# class: (area, type, design life in years, replacement cost, criticality 1 to 5, maker, model prefix)
CLASSES = {
    "Motor": ("Pump room", "Induction motor", 15, 21000, 5, "Tallowmere Electric", "TM"),
    "Filter": ("Filter gallery", "Dual media gravity filter", 15, 95000, 5, "Fennimoor Process", "GF"),
    "Blower": ("Blower room", "Rotary lobe blower", 15, 32000, 3, "Dunmarrow Air", "LB"),
    "Mixer": ("Flocculation basin", "Vertical shaft mixer", 15, 24000, 3, "Fennimoor Process", "VM"),
    "Sludge collector": ("Settling basins", "Chain and flight collector", 15, 68000, 3, "Fennimoor Process", "CF"),
    "Chemical feed pump": ("Chemical room", "Diaphragm metering pump", 10, 5200, 4, "Larkspur Dosing", "DM"),
    "Valve": ("Pipe gallery", "Motorized butterfly valve", 35, 11500, 3, "Quillhaven Controls", "BV"),
    "Analyzer": ("Sample line", "Online analyzer", 7, 6800, 4, "Quillhaven Controls", "QA"),
    "Air compressor": ("Compressor room", "Rotary screw compressor", 15, 14500, 3, "Dunmarrow Air", "RS"),
    "Generator": ("Generator yard", "Diesel standby generator", 20, 88000, 5, "Tallowmere Electric", "SG"),
}

# code, class, name, site, role, code of the parent, power, and anything that differs from the class
NEW_EQUIPMENT = [
    *[(f"RWM-{n:02d}", "Motor", f"Raw water pump {n} motor", "INT", "Standby" if n == 4 else "Duty",
       f"RW-{n:02d}", "100 hp", {}) for n in range(1, 5)],
    *[(f"HSM-{n:02d}", "Motor", f"High service pump {n} motor", "PLT", "Standby" if n == 4 else "Duty",
       f"HS-{n:02d}", "150 hp", {"cost": 27000}) for n in range(1, 5)],
    *[(f"FL-{n:02d}", "Filter", f"Filter {n}", "PLT", "Duty", None, "", {}) for n in range(1, 5)],
    *[(f"BL-{n:02d}", "Blower", f"Air scour blower {n}", "PLT", "Standby" if n == 3 else "Duty", None, "40 hp", {})
      for n in range(1, 4)],
    ("MX-01", "Mixer", "Rapid mixer", "PLT", "Duty", None, "10 hp",
     {"criticality": 4, "area": "Rapid mix basin"}),
    *[(f"MX-{n + 1:02d}", "Mixer", f"Flocculator {n}", "PLT", "Duty", None, "3 hp", {}) for n in range(1, 4)],
    *[(f"SC-{n:02d}", "Sludge collector", f"Sludge collector {n}", "PLT", "Duty", None, "1 hp", {}) for n in (1, 2)],
    ("CF-01", "Chemical feed pump", "Coagulant feed pump 1", "PLT", "Duty", None, "0.5 hp", {}),
    ("CF-02", "Chemical feed pump", "Coagulant feed pump 2", "PLT", "Standby", None, "0.5 hp", {}),
    ("CF-03", "Chemical feed pump", "Hypochlorite feed pump 1", "PLT", "Duty", None, "0.5 hp", {"criticality": 5}),
    ("CF-04", "Chemical feed pump", "Hypochlorite feed pump 2", "PLT", "Standby", None, "0.5 hp", {"criticality": 5}),
    ("CF-05", "Chemical feed pump", "Corrosion inhibitor feed pump 1", "PLT", "Duty", None, "0.5 hp", {"criticality": 3}),
    ("CF-06", "Chemical feed pump", "Corrosion inhibitor feed pump 2", "PLT", "Standby", None, "0.5 hp",
     {"criticality": 3}),
    *[(f"MV-{n:02d}", "Valve", f"Filter {n} outlet valve", "PLT", "Duty", f"FL-{n:02d}", "0.75 hp", {"criticality": 4})
      for n in range(1, 5)],
    ("MV-05", "Valve", "Intake valve 1", "INT", "Duty", None, "1.5 hp", {"criticality": 4, "area": "Intake vault"}),
    ("MV-06", "Valve", "Intake valve 2", "INT", "Duty", None, "1.5 hp", {"criticality": 4, "area": "Intake vault"}),
    ("MV-07", "Valve", "Backwash supply valve", "PLT", "Duty", None, "1.5 hp", {}),
    ("MV-08", "Valve", "High service discharge valve", "PLT", "Duty", None, "2 hp", {"criticality": 5}),
    ("AN-01", "Analyzer", "Raw water turbidity analyzer", "INT", "Duty", None, "", {"criticality": 2}),
    ("AN-02", "Analyzer", "Settled water turbidity analyzer", "PLT", "Duty", None, "", {"criticality": 3}),
    ("AN-03", "Analyzer", "Finished water turbidity analyzer", "PLT", "Duty", None, "", {"criticality": 5}),
    ("AN-04", "Analyzer", "Finished water chlorine analyzer", "PLT", "Duty", None, "", {"criticality": 5}),
    ("AN-05", "Analyzer", "Juniper Knoll chlorine analyzer", "JKB", "Duty", None, "", {}),
    ("AN-06", "Analyzer", "Copperkettle chlorine analyzer", "CKB", "Duty", None, "", {}),
    ("AC-01", "Air compressor", "Air compressor 1", "PLT", "Duty", None, "15 hp", {}),
    ("AC-02", "Air compressor", "Air compressor 2", "PLT", "Standby", None, "15 hp", {}),
    ("GN-01", "Generator", "Plant generator", "PLT", "Standby", None, "350 kW", {}),
    ("GN-02", "Generator", "Intake generator", "INT", "Standby", None, "200 kW", {"cost": 61000}),
]


def make_equipment(pumps: list[dict]) -> list[dict]:
    """All 65 pieces with the same fields. The pumps keep the values the warehouse already holds."""
    rng = random.Random(65)
    rows = [{**pump, "code": pump["pump_code"], "class": "Pump", "type": pump["pump_type"], "parent": None,
             "area": "Pump room", "power": ""} for pump in pumps]
    for code, kind, name, site, role, parent, power, changes in NEW_EQUIPMENT:
        area, subtype, life, cost, criticality, maker, prefix = CLASSES[kind]
        replacement = round(changes.get("cost", cost) * rng.uniform(0.94, 1.08), -2)
        year = rng.randint(max(2008, 2024 - int(life * 0.95)), 2022)
        rows.append({
            "id": FIRST_ID + len(rows) - len(pumps), "code": code, "class": kind, "type": subtype, "name": name,
            "site": site, "area": changes.get("area", area), "parent": parent, "power": power, "standby_role": role,
            "criticality": changes.get("criticality", criticality), "design_life_years": life,
            "replacement_cost": replacement, "acquisition_cost": round(replacement * rng.uniform(0.6, 0.85), -2),
            "in_service_date": datetime(year, rng.randint(1, 12), 15), "manufacturer": maker,
            "model": f"{prefix}{rng.randint(100, 899)}",
        })
    return rows


ATLAS_COLUMNS = ["ID", "Name *", "Archived", "Description", "Location name", "Parent Asset", "Area", "Barcode", "Model",
                 "Power", "Manufacturer", "Category", "Additional Information", "Status", "Acquisition Cost"]


def atlas_rows(equipment: list[dict]):
    names = {row["code"]: row["name"] for row in equipment}
    for row in equipment:
        yield {
            "ID": "", "Name *": row["name"], "Archived": "No", "Description": f"{row['type']}, {row['code']}",
            "Location name": SITES[row["site"]][1], "Parent Asset": names.get(row["parent"], ""), "Area": row["area"],
            "Barcode": row["code"], "Model": row["model"], "Power": row["power"], "Manufacturer": row["manufacturer"],
            "Category": row["class"], "Status": "Operational", "Acquisition Cost": f"{row['acquisition_cost']:.0f}",
            "Additional Information": f"In service {row['in_service_date']:%Y-%m-%d}. {row['standby_role']} unit. "
                                      f"Criticality {row['criticality']} of 5. Design life {row['design_life_years']} years. "
                                      f"Replacement cost {row['replacement_cost']:.0f}. Made-up demo data.",
        }


def main() -> None:
    parser = argparse.ArgumentParser(description="Write the demo plant's equipment file for Atlas CMMS.")
    default = Path(__file__).resolve().parents[1] / "dist" / "demo-plant-equipment.csv"
    parser.add_argument("--out", type=Path, default=default, help="file to write")
    out = parser.parse_args().out
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = list(atlas_rows(make_equipment(pumps_data.make_pumps())))
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, ATLAS_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} pieces of equipment to {out}")


if __name__ == "__main__":
    main()

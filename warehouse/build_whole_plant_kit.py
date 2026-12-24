#!/usr/bin/env python3
"""Pack the whole-plant data and one ready-to-run script into dist/whole-plant-kit.zip.

    python3 warehouse/build_whole_plant_kit.py

add_whole_plant.sql in the kit is sql/05, 02, 06, 07 and 08 joined in that order, so there is one script to run.
"""

import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIST = HERE.parent / "dist"
PARTS = ["05_create_whole_plant_tables", "02_create_load_procedures", "06_create_whole_plant_load",
         "07_load_whole_plant", "08_check_the_whole_plant"]


def main() -> None:
    subprocess.run([sys.executable, HERE / "generate_whole_plant.py", "--out", DIST / "plant-data"], check=True)
    parts = [(HERE / "sql" / f"{name}.sql").read_text(encoding="utf-8").rstrip() for name in PARTS]
    script = "\n\n".join(part if part.endswith("\nGO") else part + "\nGO" for part in parts) + "\n"
    target = DIST / "whole-plant-kit.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as kit:
        kit.write(HERE / "WHOLE_PLANT.md", "whole-plant-kit/README.md")
        kit.writestr("whole-plant-kit/add_whole_plant.sql", script)
        for file in sorted((DIST / "plant-data" / "whole_plant").glob("*.csv")):
            kit.write(file, f"whole-plant-kit/whole_plant/{file.name}")
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()

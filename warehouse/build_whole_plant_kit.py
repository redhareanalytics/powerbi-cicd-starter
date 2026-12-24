#!/usr/bin/env python3
"""Pack the whole-plant data and one ready-to-run script into dist/whole-plant-kit.zip.

    python3 warehouse/build_whole_plant_kit.py

add_whole_plant.sql in the kit is sql/05, 02, 06, 10, 07 and 08 joined in that order, so there is one script to run.
It also writes dist/move_the_dates.sql, for a warehouse that is already loaded. That one needs no files and no address.
"""

import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIST = HERE.parent / "dist"
PARTS = ["05_create_whole_plant_tables", "02_create_load_procedures", "06_create_whole_plant_load",
         "10_move_the_dates", "07_load_whole_plant", "08_check_the_whole_plant"]
MOVE_INTRO = """/*
  Move the made-up dates so the newest day is always yesterday.

  Run the whole script in plant_warehouse. There is nothing to upload and nothing to fill in.
  Run it again any time you want the data to look current, such as before a sales call, then refresh the reports.
  A second run on the same day changes nothing. Settings saved from the report are left alone.

  It updates the load steps first, so files loaded later get the moved dates too. The checks at the end should all say OK.
*/
"""


def read(name: str) -> str:
    return (HERE / "sql" / f"{name}.sql").read_text(encoding="utf-8").rstrip()


def join(parts: list) -> str:
    return "\n\n".join(part if part.endswith("\nGO") else part + "\nGO" for part in parts) + "\n"


def move_script() -> str:
    settings = read("09_create_settings")
    settings = settings[settings.index("CREATE OR ALTER PROCEDURE cfg.apply_saved_settings"):]
    return MOVE_INTRO + "\n" + join([read("02_create_load_procedures"), read("06_create_whole_plant_load"), settings,
                                      read("10_move_the_dates"), read("08_check_the_whole_plant")])


def main() -> None:
    subprocess.run([sys.executable, HERE / "generate_whole_plant.py", "--out", DIST / "plant-data"], check=True)
    parts = {name: read(name) for name in PARTS}
    # In the kit the dates are moved at the end of 07, once there is something to move.
    run_now = "\n\nEXEC plant.update_dates;\nGO"
    assert parts["10_move_the_dates"].endswith(run_now)
    parts["10_move_the_dates"] = parts["10_move_the_dates"].removesuffix(run_now)
    script = join(list(parts.values()))
    (DIST / "move_the_dates.sql").write_text(move_script(), encoding="utf-8")
    target = DIST / "whole-plant-kit.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as kit:
        kit.write(HERE / "WHOLE_PLANT.md", "whole-plant-kit/README.md")
        kit.writestr("whole-plant-kit/add_whole_plant.sql", script)
        for file in sorted((DIST / "plant-data" / "whole_plant").glob("*.csv")):
            kit.write(file, f"whole-plant-kit/whole_plant/{file.name}")
    print(f"Wrote {target} and {DIST / 'move_the_dates.sql'}")


if __name__ == "__main__":
    main()

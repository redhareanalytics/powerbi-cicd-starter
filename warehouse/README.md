# Plant data warehouse for Microsoft Fabric

Three years of made-up pump data and the scripts that load it into a Fabric warehouse. It follows the usual plant pattern: hourly sensor summaries and maintenance work orders land in staging, then feed a star schema for Power BI.

Everything here is invented, including the utility, the pumps, the failures and the costs. The report in this repository doesn't use this data yet.

## What's here

| File | What it does |
| --- | --- |
| `generate_plant_data.py` | Makes the fake data. Python 3 only, nothing to install |
| `sql/01_create_tables.sql` | Creates the schemas, tables and lookup rows. Run once |
| `sql/02_create_load_procedures.sql` | Creates the two load procedures |
| `sql/03_load_files.sql` | Loads one folder of files |
| `sql/04_check_the_load.sql` | Checks the result. Changes nothing |
| `equipment.py` | The list of all 65 pieces, and the file that adds them to Atlas |
| `generate_whole_plant.py` | Makes the data for the 45 pieces that aren't pumps |
| `sql/05` to `sql/08` | Add the whole plant. Steps are in [WHOLE_PLANT.md](WHOLE_PLANT.md) |
| `build_whole_plant_kit.py` | Packs those scripts and data into one zip |

## Set up Fabric

You need a Fabric trial or a paid capacity.

1. Open [app.fabric.microsoft.com](https://app.fabric.microsoft.com). Select **Workspaces**, then **New workspace**.
2. Name it `Plant Data Warehouse`. Under **Advanced**, choose the **Fabric Trial** workspace type, then select **Apply**.
3. Open **Workspace settings** and look at the **Workspace type** page. Write down the region. A paid capacity must be in the same one later, because Fabric items can't move between regions.
4. Select **New item**, then **Lakehouse**. Name it `plant_files`. It only holds the files.
5. Go back to the workspace. Select **New item**, then **Warehouse**. Name it `plant_warehouse`.

## Upload the files

1. Get the data. Either unzip the copy you were given, or run `python3 warehouse/generate_plant_data.py` from the repository folder, which writes to `dist/plant-data`.
2. Open `plant_files`. Next to **Files**, select **...**, then **Upload** and **Upload folder**. Choose the `history` folder.
3. Do the same for the `next_day` folder.
4. With `plant_files` still open, look at the address bar. It holds the two ids you need:
   `.../groups/<workspace id>/lakehouses/<lakehouse id>`

## Load the warehouse

Open `plant_warehouse` and select **New SQL query** for each script, or connect with SSMS using the **SQL connection string** in the warehouse settings.

1. Run `01_create_tables.sql`.
2. Run `02_create_load_procedures.sql`.
3. Paste in `03_load_files.sql`. Press Ctrl+H and replace `FOLDER_URL` with this address, using your two ids:
   `https://onelake.dfs.fabric.microsoft.com/<workspace id>/<lakehouse id>/Files/history`
4. Run it, then run `04_check_the_load.sql`. Every check should say OK.
5. Prove a daily load works: run `03` again with `next_day` in place of `history`, then `04`.

The last line of `03` should match these numbers:

| After loading | Pump hours | Alerts | Work orders | Downtimes | Unmatched tags |
| --- | ---: | ---: | ---: | ---: | ---: |
| `history` | 525,064 | 19 | 280 | 268 | 1 |
| `next_day` | 525,544 | 19 | 282 | 268 | 1 |

The one unmatched tag, HS-05, is there on purpose. It shows that a sensor nobody has mapped goes on a list instead of disappearing.

The `next_day` batch also finishes one work order, deletes one, adds a "Live demo" one and lowers the vibration limit on HS-02.

## How the load works

- **inbox** holds the files as they arrived. **stg** keeps every row. **dw** is the star schema.
- **Safe to run again:** loading the same folder twice gives the same result.
- **Alerts** start when a pump's daily average vibration passes its limit, or its pressure falls more than 12% below normal. Hours when the pump was off or the sensor was bad don't count.
- **Pump history:** a changed limit starts a new row in `dw.dim_pump`, so old alerts keep the limit they were judged by.
- **Live demo:** a work order whose title starts with "Live demo" shows that day and drops out at the next day's load.

## Keep the dates current

The dates in the files are fixed, and some are later than today. `sql/10_move_the_dates.sql` moves every date by the same number of days so the newest day is yesterday. Run it once after `09`, then again whenever the data should look current, such as before a demo. After the first run, `EXEC plant.update_dates;` does the same.

- **Refresh the reports afterwards.** They read a copy of the data.
- **Safe to run again:** a second run on the same day changes nothing. `stg.date_move` keeps every move, and each load adds the total to the dates in the files.
- **What stays put:** the day each piece went into service, and the times people saved settings.
- **What can still be ahead:** planned start and due dates of open work.
- **Already loaded?** `build_whole_plant_kit.py` also writes `dist/move_the_dates.sql`, one script that adds all of this to a warehouse loaded earlier.

It is for made-up data only. Don't use it once real work orders or readings are in the warehouse.

## Settings a plant manager can change

Run `sql/09_create_settings.sql` once, after the whole plant is loaded. It adds the `cfg` schema:

- **`cfg.setting_change`** keeps every save, keyed by `equipment_code` (`ALL` for the whole plant), `setting` and `reading`. `reading` is the plant's `measure_code` for an alert limit, and empty otherwise.
- **`cfg.v_equipment_setting`** and **`cfg.v_alert_limit`** hold the values in force for every piece of equipment. With nothing saved, they come from the plant's own lists.
- **`cfg.apply_saved_settings`** runs in the daily load (`03` and `07`) and puts saved criticality and vibration limits into the pump tables. Limits saved for other equipment are stored and shown, but `plant.load_plant` doesn't use them yet.

`functions/function_app.py` is the Fabric function that saves from the report. The other scoring numbers, such as the share of design life that counts as worn, are rows in `cfg.setting`. Change them there.

To use a new limit without loading new files, run `EXEC cfg.apply_saved_settings;` and then `EXEC dw.load_warehouse;`.

## Before you load real work orders

The files use Atlas CMMS column names, but three things in `ref` are assumptions. Check them against your own system:

- `ref.work_order_status` and `ref.work_order_priority`: which number means what.
- `ref.duration_unit`: whether durations are in seconds or minutes.
- `ref.other_category`: which categories aren't failure modes.

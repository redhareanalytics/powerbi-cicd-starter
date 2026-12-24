# Add the whole plant to the Fabric warehouse

This adds 45 pieces of equipment to the made-up water plant that already holds 20 pumps. It is one folder to upload and one script to run. All the data is invented.

## What you need

- The Fabric workspace with the lakehouse `plant_files` and the warehouse `plant_warehouse`, with the `history` and `next_day` folders already loaded.
- The capacity turned on, and an account that can edit both items.
- VS Code with the MSSQL extension, SSMS, or the warehouse's own SQL editor.

## Steps

1. Unzip `whole-plant-kit.zip`.
2. In Fabric, open the lakehouse `plant_files`. Next to **Files**, select **...**, then **Upload** and **Upload folder**. Choose the `whole_plant` folder, so it sits beside `history` and `next_day`.
3. While the lakehouse is open, look at the address bar. It holds two ids: `.../groups/<workspace id>/lakehouses/<lakehouse id>`.
4. Open `add_whole_plant.sql` and connect it to `plant_warehouse`.
5. Press Ctrl+H and replace every `FOLDER_URL` with this address, using the two ids:
   `https://onelake.dfs.fabric.microsoft.com/<workspace id>/<lakehouse id>/Files/whole_plant`
6. Run the whole script.
7. Compare the last two results with the table below. Every one of the 15 checks should say OK. If the first one says LOOK, the load didn't finish.

| Equipment | Daily readings | Alerts | Work orders | Downtimes |
| ---: | ---: | ---: | ---: | ---: |
| 65 | 126,827 | 66 | 675 | 650 |

## If something goes wrong

- Fix the cause and run the whole script again. Nothing is loaded twice.
- The load stops at the first problem and shows an error. "Wrong shape" or "must end in" means the address from step 5 needs fixing. An error on a COPY line means the address points to a place without the files, or the account can't open the lakehouse.
- The checks still run after a failed load, so look at the first error under Messages, not only at the results.
- Copy the full error text, without the address, and send it back.
- Don't save the edited script in a public repository, because it now holds the two ids.

## What it changes

- **New schema `plant`:** one set of tables for all 65 pieces, pumps included.
- **Pump tables in `dw`:** the same rows as before, so the current pump report keeps working. The load procedure is replaced with one that leaves the new equipment out of the pump tables.
- **Old check script:** `04_check_the_load.sql` from the first kit would now say LOOK for 45 assets that aren't pumps. That line is expected. The copy in the repository is corrected.
- **Dates:** the load ends by moving every made-up date so the newest day is yesterday. To bring them up to date later, run `EXEC plant.update_dates;` and refresh the reports.

## How the tables fit every kind of equipment

- **One row per piece, measure and day** in `plant.fact_reading_day`. A pump has vibration and pressure, a filter has head loss and turbidity, and nothing has empty columns for measures it doesn't use.
- **`pct_of_limit`** puts them on one scale. 100 is the limit, and above 100 is past it, whether too high or too low is the bad side.
- **Keys:** `equipment_code` is the Atlas barcode and never changes. A limit belongs to an `equipment_code` and a `measure_code`.
- **Limits** are typical-looking demo values, not a standard.

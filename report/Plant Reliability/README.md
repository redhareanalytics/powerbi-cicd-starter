# Plant Reliability report

A reliability report for every piece of equipment in the made-up Thistledown Water District: 65 pieces, from raw water pumps to filters, chemical feed, analyzers and generators. It reads the `plant` schema of the Fabric warehouse built by the scripts in `warehouse/`. All data is invented.

| Page | The question it answers |
| --- | --- |
| Summary | What needs a decision this week? |
| Equipment | What is this piece telling us, and what did its earlier warnings cost? |
| Failures | What does waiting cost, and what keeps breaking? |
| Work | Is the crew on the right jobs? |
| Replace | What should we budget for? |
| Settings | What are the plant's own rules, and who changed them? |

A hidden **Equipment detail** page opens from the **See this piece** button for the row you clicked.

## How the figures work

- **Cost of failures.** The repairs of unplanned work orders plus their hours down, at the cost of an hour down set on the Settings page.
- **Averages count repairs, not alerts.** Two alerts can lead to one repair.
- **A year** runs to the last day of data, so the newest bar is always a full year. The Summary bars cover three months each, the same way.
- **Past a limit, no repair order.** An open alert that no work order answers. A quarterly PM doesn't count as an answer. A practice order, whose title starts with "Live demo", doesn't either.
- **Risk.** Demo scoring: criticality (1 to 5) times likelihood (1 to 5), where likelihood comes from design life used, repeat failures and open alerts. Every limit behind it is a setting in the warehouse, not a number in the model.

## Open it on your warehouse

1. Load the whole plant (`warehouse/WHOLE_PLANT.md`), then run `warehouse/sql/09_create_settings.sql`. The refresh fails without both.
2. In Power BI Desktop, open `Plant Reliability.pbip`.
3. Select **Transform data**, then **Edit parameters**. Set **WarehouseServer** to the SQL connection string from the warehouse settings in Fabric.
4. Select **Refresh**. When asked, sign in with your organizational account.

The connection string is kept out of source control: the repository holds a placeholder only.

The model imports `plant.dim_equipment`, `plant.dim_measure`, `plant.equipment_measure`, `plant.dim_failure_mode`, `plant.fact_reading_day`, `plant.fact_alert`, `plant.fact_work_order` and `plant.fact_downtime`, the shared `dw.dim_date`, `dw.dim_site` and `dw.dim_work_type`, and the settings views in `cfg`.

## Change settings from the report

The Settings page uses the same save function as the Pump Reliability report, set up once as described in [its README](../Pump%20Reliability/README.md#change-settings-from-the-report). To change an alert limit, click a piece in the table, pick which limit, type the new value and select **Save**.

A new risk limit, criticality, downtime cost or alert limit changes the report's numbers. New alerts are different: today the warehouse load uses a saved vibration limit for pumps only, and other equipment keeps the limit from the equipment list for raising alerts.

## Publish from GitHub

`.github/workflows/deploy-plant-reliability.yml` works like the Pump Reliability one and uses the same workspace, environment and settings. It publishes this folder as its own report and model, next to Pump Reliability, on a push to `main` or `claude/pump-reliability-report` that changes it. `scripts/deploy_staging.py` skips this folder, so the public demo is not touched.

## The public website copy

`scripts/deploy_public_report.py` makes **Plant Reliability Public** from this folder, for Power BI's Publish to web. Publish to web lets anyone read every table in the model, so the copy has no Settings page, no save buttons and no change log, and it reads the starting values of the settings, never the saved ones. All of its tables are imported. The script stops if it finds anything else, such as a new warehouse table nobody has looked at.

There is no second folder to edit. Change this report, then raise `RELEASE` in the script to publish the copy again (`.github/workflows/deploy-plant-reliability-public.yml`). Once the copy has a public link, publishing it changes the website.

# Plant Reliability report

A reliability report for every asset in the made-up Thistledown Water District: 65 assets, from raw water pumps to filters, chemical feed, analyzers and generators. It reads the `plant` schema of the Fabric warehouse built by the scripts in `warehouse/`. All data is invented.

| Page | The question it answers |
| --- | --- |
| Summary | What keeps failing, what does it cost, and what happened last week? |
| Assets | Why does this asset keep failing? |
| Failures | Which problems come back, and what causes them? |
| Work | Is the crew on the right jobs? |
| Replace | What should we budget for? |
| Settings | What are the plant's own rules, and who changed them? |

A hidden **Asset detail** page opens from the **See this asset** button for the row you clicked. On the Summary, each card opens its page, and each item under What to look into opens a hidden page of its own. Those pages work out the asset or the problem with the same rule as the Summary, so they follow the list.

## How the figures work

- **Cost of failures.** The repairs of unplanned work orders plus their hours down, at the cost of an hour down set on the Settings page.
- **A year** runs to the last day of data, so the newest bar is always a full year. The Summary bars cover three months each, the same way.
- **It looks back.** The pages show finished history: failures, repairs, hours down and what they cost. They don't show readings, limits or alarms. The measures for those are still in the model, hidden from the pages.
- **Failed more than once.** The Summary list shows the six assets that come first by failures times criticality; the higher cost breaks a tie. The repeat rule on the Settings page sets how many failures it takes, 2 to start with. Each dot is one failure over the last three years.
- **Last service before it.** The last preventive job finished before a failure, and how many days earlier.
- **Last week** is the seven days that end on the last day of data.
- **Risk.** Not on a page now. Demo scoring: criticality (1 to 5) times likelihood (1 to 5), where likelihood comes from design life used, repeat failures and open alerts. Every limit behind it is a setting in the warehouse, not a number in the model.

## Open it on your warehouse

1. Load the whole plant (`warehouse/WHOLE_PLANT.md`), then run `warehouse/sql/09_create_settings.sql`. The refresh fails without both.
2. In Power BI Desktop, open `Plant Reliability.pbip`.
3. Select **Transform data**, then **Edit parameters**. Set **WarehouseServer** to the SQL connection string from the warehouse settings in Fabric.
4. Select **Refresh**. When asked, sign in with your organizational account.

The connection string is kept out of source control: the repository holds a placeholder only.

The model imports `plant.dim_equipment`, `plant.dim_measure`, `plant.equipment_measure`, `plant.dim_failure_mode`, `plant.fact_reading_day`, `plant.fact_alert`, `plant.fact_work_order` and `plant.fact_downtime`, the shared `dw.dim_date`, `dw.dim_site` and `dw.dim_work_type`, and the settings views in `cfg`.

## Change settings from the report

The Settings page uses the same save function as the Pump Reliability report, set up once as described in [its README](../Pump%20Reliability/README.md#change-settings-from-the-report). This page offers criticality, for one asset, and two settings for the whole plant: how many failures it takes before an asset is flagged, and the cost of an hour down. The list on Summary is in order of failures times criticality, and the higher cost breaks a tie, so a saved change can move an asset up or down. The repeat rule is saved by `save_repeat_rule` in `warehouse/functions/function_app.py`; publish that version of the function first.

## Publish from GitHub

`.github/workflows/deploy-plant-reliability.yml` works like the Pump Reliability one and uses the same workspace, environment and settings. It publishes this folder as its own report and model, next to Pump Reliability, on a push to `main` or `claude/pump-reliability-report` that changes it. `scripts/deploy_staging.py` skips this folder, so the public demo is not touched.

## The public website copy

`scripts/deploy_public_report.py` makes **Plant Reliability Public** from this folder, for Power BI's Publish to web. Publish to web lets anyone read every table in the model, so the copy has no Settings page, no save buttons and no change log, and it reads the starting values of the settings, never the saved ones. All of its tables are imported. The script stops if it finds anything else, such as a new warehouse table nobody has looked at.

There is no second folder to edit. Change this report, then raise `RELEASE` in the script to publish the copy again (`.github/workflows/deploy-plant-reliability-public.yml`). Once the copy has a public link, publishing it changes the website.

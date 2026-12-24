# Plant Reliability report

A dark reliability report for every piece of equipment in the made-up Thistledown Water District: 65 pieces, from raw water pumps to filters, chemical feed, analyzers and generators. It reads the `plant` schema of the Fabric warehouse built by the scripts in `warehouse/`, and follows the Uptime® Elements™ domains (Reliabilityweb.com). All data is invented.

| Page | Domain | What it answers |
| --- | --- | --- |
| Plant briefing | Asset Management (AM) | What's at risk, why, and what to do next, with a risk map and the downtime trend |
| Risk register | Asset Management (AM) | Spend by year and work type, and every piece's life, failures, risk and suggested action |
| Why equipment fails | Reliability Engineering (REM), Asset Condition Management (ACM) | What happened after each alert, and which kinds of equipment and root causes cost the most |
| Alert log | Asset Condition Management (ACM) | The bad actors and every alert with the warning it gave and what it cost |
| What to do next | Work Execution Management (WEM) | The plan, PMs on time and the suggested action list |
| Work backlog | Work Execution Management (WEM) | Open and overdue work orders and how much work is planned |
| Equipment condition | All | One piece's risk, life left and readings on their way to the limit |
| Equipment history | All | One piece's alerts and work orders |
| Settings | Asset Management (AM) | What the plant accepts: risk limit, criticality, alert limits and the cost of an hour down, with a log of who changed what |

A hidden **Equipment detail** page opens from the **See detail** button for the row or dot you clicked.

## How different equipment shares one report

- **Drift to limit.** A pump has vibration in mm/s, a filter has turbidity in NTU, a generator has battery voltage. The report puts them on one scale: 0% is that piece's normal reading and 100% is its limit, whether high or low is the bad side.
- **Risk.** Demo scoring: criticality (1 to 5) times likelihood (1 to 5), where likelihood comes from design life used, repeat failures and open alerts. Every limit behind it is a setting in the warehouse, not a number in the model.
- **Availability and MTBF** use calendar hours, because a filter or a valve has no run hours.

## Open it on your warehouse

1. Load the whole plant (`warehouse/WHOLE_PLANT.md`), then run `warehouse/sql/09_create_settings.sql`. The refresh fails without both.
2. In Power BI Desktop, open `Plant Reliability.pbip`.
3. Select **Transform data**, then **Edit parameters**. Set **WarehouseServer** to the SQL connection string from the warehouse settings in Fabric.
4. Select **Refresh**. When asked, sign in with your organizational account.

The connection string is kept out of source control: the repository holds a placeholder only.

The model imports `plant.dim_equipment`, `plant.dim_measure`, `plant.equipment_measure`, `plant.dim_failure_mode`, `plant.fact_reading_day`, `plant.fact_alert`, `plant.fact_work_order` and `plant.fact_downtime`, the shared `dw.dim_date`, `dw.dim_site` and `dw.dim_work_type`, and the settings views in `cfg`.

## Change settings from the report

The Settings page uses the same save function as the Pump Reliability report, set up once as described in [its README](../Pump%20Reliability/README.md#change-settings-from-the-report). To change an alert limit, click a piece in the table, pick which limit, type the new value and select **Save**.

A new risk limit, criticality, downtime cost or alert limit changes the report's numbers and its drift to limit. New alerts are different: today the warehouse load uses a saved vibration limit for pumps only, and other equipment keeps the limit from the equipment list for raising alerts.

## Publish from GitHub

`.github/workflows/deploy-plant-reliability.yml` works like the Pump Reliability one and uses the same workspace, environment and settings. It publishes this folder as its own report and model, next to Pump Reliability, on a push to `main` or `claude/pump-reliability-report` that changes it. `scripts/deploy_staging.py` skips this folder, so the public demo is not touched.

## The public website copy

`scripts/deploy_public_report.py` makes **Plant Reliability Public** from this folder, for Power BI's Publish to web. Publish to web lets anyone read every table in the model, so the copy has no Settings page, no save buttons and no change log, and it reads the starting values of the settings, never the saved ones. All of its tables are imported. The script stops if it finds anything else, such as a new warehouse table nobody has looked at.

There is no second folder to edit. Change this report, then raise `RELEASE` in the script to publish the copy again (`.github/workflows/deploy-plant-reliability-public.yml`). Once the copy has a public link, publishing it changes the website.

# Pump Reliability report

A dark reliability report for the made-up Thistledown Water District. It reads the Fabric plant warehouse built by the scripts in `warehouse/`, and follows the Uptime® Elements™ domains (Reliabilityweb.com):

| Page | Domain | What it answers |
| --- | --- | --- |
| Fleet briefing | Asset Management (AM) | What's at risk, why, and what to do next, with a risk map and the downtime trend |
| Risk register | Asset Management (AM) | Spend by year and work type, and every pump's life, failures, risk and replacement value |
| Why pumps fail | Reliability Engineering (REM), Asset Condition Management (ACM) | What happened after each condition alert and the root causes that cost the most |
| Alert log | Asset Condition Management (ACM) | The bad actors and every alert with the warning it gave and what it cost |
| What to do next | Work Execution Management (WEM) | The plan, PMs on time and the suggested action list |
| Work backlog | Work Execution Management (WEM) | Open and overdue work orders and how much work is planned |
| Pump condition | All | One pump's risk, life left and vibration, pressure and temperature trends |
| Pump history | All | One pump's alerts and work orders |
| Settings | Asset Management (AM) | What the plant accepts: risk limit, criticality, alert limit and the cost of an hour down, with a log of who changed what |

All data is invented. Risk scoring is demo scoring: criticality (1 to 5) times likelihood (1 to 5), where likelihood comes from design life used, repeat failures and open alerts. Every limit behind it is a setting in the warehouse, not a number in the model.

## Open it on your warehouse

1. In Power BI Desktop, open `Pump Reliability.pbip`.
2. Select **Transform data**, then **Edit parameters**. Set **WarehouseServer** to the SQL connection string from the warehouse settings in Fabric, and leave **WarehouseDatabase** as `plant_warehouse` unless you named it differently.
3. Select **Refresh**. When asked, sign in with your organizational account.
4. Select **Publish** and pick the workspace for the report.

The connection string is kept out of source control: the repository holds a placeholder only.

The model imports these warehouse tables: `dw.dim_date`, `dw.dim_site`, `dw.dim_pump`, `dw.dim_alert_type`, `dw.dim_work_type`, `dw.dim_failure_mode`, `dw.fact_pump_hour`, `dw.fact_alert`, `dw.fact_work_order` and `dw.fact_downtime`, plus the settings views `cfg.v_equipment_setting`, `cfg.v_alert_limit`, `cfg.v_plant_setting` and `cfg.v_setting_history`. Run `warehouse/sql/09_create_settings.sql` before you refresh, or the refresh fails.

## Change settings from the report

The **Settings** page has input boxes and a **Save** button that calls a Fabric user data function (a translytical task flow). The function adds a row to `cfg.setting_change` in the warehouse, and the report's numbers follow.

| Copy | Settings tables | Shows a change | Opens while Fabric is paused |
| --- | --- | --- | --- |
| Pump Reliability | Imported | After its next refresh | Yes |
| Pump Reliability Live | Read live (DirectQuery) | Right after saving | No |

Both come from this folder. The deploy makes the Live copy, and only once the function's ids are set. Saving works while Fabric is on.

A new risk limit, criticality or downtime cost changes the report's numbers. A new vibration limit also shows on the Settings page, and the next warehouse load uses it to raise pump alerts. Alerts already raised keep the limit they were judged by.

### Set it up once

1. Load the whole plant (`warehouse/WHOLE_PLANT.md`), then run `warehouse/sql/09_create_settings.sql` in the warehouse.
2. In the warehouse's workspace, select **New item**, then **User data functions**. Name it `plant_settings`.
3. Select **Manage connections**, then **Add data connection**, and pick the warehouse. Edit its alias to `PlantWarehouse`.
4. Replace the sample code with `warehouse/functions/function_app.py` and select **Publish**.
5. Run `save_settings` once from the portal with `equipmentCode` = `ALL` and `riskLimit` = `20`. It should answer "Saved for the whole plant: risk limit 20."
6. Add two Actions secrets: `SETTINGS_WORKSPACE_ID` and `SETTINGS_FUNCTION_ID`, the two ids in the function's web address.
7. Run the deploy, then sign in to the new model's data source and refresh it.

Anyone else who saves needs **Execute** permission on the function (its **Share** button).

## Publish from GitHub

`.github/workflows/deploy-pump-reliability.yml` checks this report (Tabular Editor BPA and Fab Inspector) and publishes this folder, and only this folder, to its own workspace on every push to `main` or `claude/pump-reliability-report` that changes it. It never uses the staging workspace, and `scripts/deploy_staging.py` skips this folder. If a setting is missing the deploy step is skipped.

Settings it needs:

| Setting | Kind | Value |
| --- | --- | --- |
| `PUMP_RELIABILITY_WORKSPACE_ID` | Actions secret | The id in the workspace URL (`/groups/<id>/`). A variable of the same name still works, but its value shows in the public log |
| `PLANT_WAREHOUSE_SERVER` | Actions secret | The warehouse SQL connection string from its settings in Fabric |
| `SETTINGS_WORKSPACE_ID`, `SETTINGS_FUNCTION_ID` | Actions secrets | Optional. The ids of the workspace and the `plant_settings` function. Without them the Settings page is read-only and there is no Live copy |
| `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` | Actions secrets | Already set for the staging deploy |

The deploy job runs in the GitHub environment `pump-reliability`, so the app registration needs a federated credential for that environment (entity type Environment, name `pump-reliability`). The app needs the Contributor role (or higher) on the workspace.

The deploy puts the warehouse address into a temporary copy of the model, so it never lands in the repository or the log. After a deploy, refresh the semantic model. If the Service asks for credentials, open the model's settings, select **Take over** if offered, sign in under **Data source credentials** (OAuth2) and refresh.

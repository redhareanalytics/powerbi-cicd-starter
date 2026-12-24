# Pump Reliability report

A dark, four-page reliability report for the made-up Thistledown Water District. It reads the Fabric plant warehouse built by the scripts in `warehouse/`, and follows the Uptime® Elements™ domains (Reliabilityweb.com):

| Page | Domain | What it answers |
| --- | --- | --- |
| Fleet briefing | Asset Management (AM) | What's at risk, why, and what to do next, with a risk map and an asset risk register |
| Why pumps fail | Reliability Engineering (REM), Asset Condition Management (ACM) | What happened after each condition alert, the root causes that cost the most, and the bad actors |
| What to do next | Work Execution Management (WEM) | PMs on time, planned work, the suggested action list and open work orders |
| Pump drill-down | All | One pump's risk, vibration, pressure and temperature trends, alerts and work history |

All data is invented. Risk scoring is demo scoring: criticality (1 to 5) times likelihood (1 to 5), where likelihood comes from design life used, repeat failures and open alerts.

## Open it on your warehouse

1. In Power BI Desktop, open `Pump Reliability.pbip`.
2. Select **Transform data**, then **Edit parameters**. Set **WarehouseServer** to the SQL connection string from the warehouse settings in Fabric, and leave **WarehouseDatabase** as `plant_warehouse` unless you named it differently.
3. Select **Refresh**. When asked, sign in with your organizational account.
4. Select **Publish** and pick the workspace for the report.

The connection string is kept out of source control: the repository holds a placeholder only.

The model imports these warehouse tables: `dw.dim_date`, `dw.dim_site`, `dw.dim_pump`, `dw.dim_alert_type`, `dw.dim_work_type`, `dw.dim_failure_mode`, `dw.fact_pump_hour`, `dw.fact_alert`, `dw.fact_work_order` and `dw.fact_downtime`.

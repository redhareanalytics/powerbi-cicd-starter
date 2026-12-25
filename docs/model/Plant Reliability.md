# Plant Reliability model

Auto-generated from `report/Plant Reliability/Plant Reliability.SemanticModel`.

## Entity relationship diagram

```mermaid
erDiagram
    DimSite ||--o{ DimEquipment : "site_key"
    DimEquipment ||--o{ EquipmentMeasure : "equipment_key"
    DimMeasure ||--o{ EquipmentMeasure : "measure_key"
    DimEquipment ||--o{ FactReadingDay : "equipment_key"
    DimMeasure ||--o{ FactReadingDay : "measure_key"
    DimDate ||--o{ FactReadingDay : "date"
    DimEquipment ||--o{ FactAlert : "equipment_key"
    DimMeasure ||--o{ FactAlert : "measure_key"
    DimDate ||--o{ FactAlert : "start_date"
    DimEquipment ||--o{ FactWorkOrder : "equipment_key"
    DimDate ||--o{ FactWorkOrder : "created_date"
    DimWorkType ||--o{ FactWorkOrder : "work_type_key"
    DimFailureMode ||--o{ FactWorkOrder : "failure_mode_key"
    DimEquipment ||--o{ FactDowntime : "equipment_key"
    DimDate ||--o{ FactDowntime : "start_date"
    DimFailureMode ||--o{ FactDowntime : "failure_mode_key"
    AlertLimit {
        string equipment_code
        string reading
        string unit
        string alert_when
        decimal limit_value
        int64 is_saved
    }
    DimDate {
        dateTime date "PK"
        int64 year
        int64 quarter
        int64 month "hidden"
        string month_name
        dateTime week_start
        string day_name
        dateTime month_start
    }
    DimEquipment {
        int64 equipment_key "PK, hidden"
        string equipment_code
        string equipment_name
        string equipment_class
        string equipment_group
        string equipment_type
        int64 site_key "hidden"
        string area
        string parent_code
        string standby_role
        int64 criticality
        string manufacturer
        string model
        dateTime in_service_date
        int64 design_life_years
        decimal purchase_cost
        decimal replacement_cost
        string equipment_label
    }
    DimFailureMode {
        int64 failure_mode_key "PK, hidden"
        string failure_mode
        string root_cause
        boolean is_failure
    }
    DimMeasure {
        int64 measure_key "PK, hidden"
        string measure_code "hidden"
        string measure_name
        string unit
        string bad_side
    }
    DimSite {
        int64 site_key "PK, hidden"
        string site_name
    }
    DimWorkType {
        int64 work_type_key "PK, hidden"
        string work_type
        string priority_name
    }
    EquipmentMeasure {
        int64 equipment_key "hidden"
        int64 measure_key "hidden"
        decimal normal_value
        decimal limit_value
    }
    EquipmentSetting {
        string equipment_code "PK"
        int64 risk_limit
        int64 criticality
        decimal downtime_cost_per_hour
        int64 saved_settings
    }
    FactAlert {
        int64 alert_key "PK, hidden"
        int64 equipment_key "hidden"
        int64 measure_key "hidden"
        dateTime start_date "hidden"
        dateTime last_date
        boolean is_open
        int64 days_in_alert
        decimal limit_value
        decimal worst_value
        int64 work_order_id
        int64 days_to_work_order
        int64 days_of_warning
        string outcome
    }
    FactDowntime {
        int64 downtime_id "PK, hidden"
        int64 equipment_key "hidden"
        int64 failure_mode_key "hidden"
        int64 work_order_id
        dateTime start_date "hidden"
        decimal downtime_hours
        boolean is_planned
    }
    FactReadingDay {
        int64 equipment_key "hidden"
        int64 measure_key "hidden"
        dateTime date "hidden"
        decimal avg_value
        decimal worst_value
        decimal limit_value
        boolean is_past_limit
    }
    FactWorkOrder {
        int64 work_order_id "PK"
        string title
        string status_name
        int64 equipment_key "hidden"
        int64 work_type_key "hidden"
        int64 failure_mode_key "hidden"
        dateTime created_date "hidden"
        dateTime due_date
        dateTime completed_date
        boolean is_planned
        boolean is_complete
        int64 days_late
        decimal labor_hours
        decimal labor_cost
        decimal parts_cost
        decimal other_cost
        decimal total_cost
    }
    PlantSetting {
        string setting "PK"
        string label
        decimal value
    }
    SettingHistory {
        string change_id "PK, hidden"
        dateTime changed_at_utc
        string changed_by
        string changed_for
        string setting_label
        decimal from_value
        decimal to_value
    }
    _Measures {
        int64 Value "hidden"
    }
```

## Tables and columns

### AlertLimit

The alert limit in force for each piece of equipment and kind of reading.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| equipment_code | string |  |  |  | Equipment code, the same as DimEquipment[equipment_code]. |
| reading | string |  |  |  | What is measured, such as vibration. |
| unit | string |  |  |  | Unit of the limit. |
| alert_when | string |  |  |  | Whether an alert starts above or below the limit. |
| limit_value | decimal | #,##0.0## |  |  | The limit. |
| is_saved | int64 | 0 |  |  | 1 when the limit was saved from the report, 0 when it comes from the equipment list. |

### DimDate

Calendar from the warehouse, one row per day.

Data category: `Time`

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| date | dateTime | yyyy-mm-dd |  | yes | Calendar date and key for the date table. |
| year | int64 | 0 |  |  | Calendar year. |
| quarter | int64 | 0 |  |  | Calendar quarter, 1 to 4. |
| month | int64 | 0 | yes |  | Month number. Sorts month_name. |
| month_name | string |  |  |  | Month name. |
| week_start | dateTime | yyyy-mm-dd |  |  | Monday that starts the week. |
| day_name | string |  |  |  | Day of the week. |
| month_start | dateTime | mmm yyyy |  |  | First day of the month, for monthly charts. |

### DimEquipment

Every piece of equipment in the plant, one row each.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| equipment_key | int64 | 0 | yes | yes | Equipment key. |
| equipment_code | string |  |  |  | Equipment code, such as HS-03. The same code as the barcode in the CMMS. |
| equipment_name | string |  |  |  | Equipment name. |
| equipment_class | string |  |  |  | Kind of equipment, such as Pump, Filter or Generator. |
| equipment_group | string |  |  |  | What the equipment is for: Moving water, Treating water, or Controls and power. |
| equipment_type | string |  |  |  | Construction type. |
| site_key | int64 | 0 | yes |  | Site of the equipment. |
| area | string |  |  |  | Room or area where it stands. |
| parent_code | string |  |  |  | Code of the equipment it belongs to, such as the pump a motor drives. |
| standby_role | string |  |  |  | Duty or Standby. |
| criticality | int64 | 0 |  |  | Consequence of failure, 1 to 5. |
| manufacturer | string |  |  |  | Manufacturer. |
| model | string |  |  |  | Model number. |
| in_service_date | dateTime | yyyy-mm-dd |  |  | Date it went into service. |
| design_life_years | int64 | 0 |  |  | Design life in years. |
| purchase_cost | decimal | $#,##0 |  |  | Original purchase cost. |
| replacement_cost | decimal | $#,##0 |  |  | Cost to replace it today. |
| equipment_label | string |  |  |  | Code and name together, for the equipment picker. |

### DimFailureMode

How equipment failed and why.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| failure_mode_key | int64 | 0 | yes | yes | Failure mode key. |
| failure_mode | string |  |  |  | Failure mode, such as Bearing wear. |
| root_cause | string |  |  |  | Root cause recorded on the work order. |
| is_failure | boolean |  |  |  | False for preventive and general work. |

### DimMeasure

What the plant measures on its equipment, such as vibration or turbidity.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| measure_key | int64 | 0 | yes | yes | Measure key. |
| measure_code | string |  | yes |  | Short code the settings use, such as vibration. |
| measure_name | string |  |  |  | What is measured. |
| unit | string |  |  |  | Unit of the reading. |
| bad_side | string |  |  |  | High when a reading above the limit is bad, Low when a reading below it is. |

### DimSite

Sites of the made-up Thistledown Water District.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| site_key | int64 | 0 | yes | yes | Site key, the CMMS location id. |
| site_name | string |  |  |  | Site name. |

### DimWorkType

Work order type and priority.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| work_type_key | int64 | 0 | yes | yes | Work type key. |
| work_type | string |  |  |  | Preventive, Corrective or Emergency. |
| priority_name | string |  |  |  | Priority. |

### EquipmentMeasure

Which readings each piece of equipment is judged by, with its normal reading and its limit from the equipment list.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| equipment_key | int64 | 0 | yes |  | The piece of equipment. |
| measure_key | int64 | 0 | yes |  | The reading. |
| normal_value | decimal | #,##0.0## |  |  | Normal reading for this equipment. |
| limit_value | decimal | #,##0.0## |  |  | Limit from the equipment list. |

### EquipmentSetting

The risk limit, criticality and downtime cost in force for each piece of equipment. Reads the values saved from the Settings page. No relationship: measures match it on the equipment code, so it can be live or imported.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| equipment_code | string |  |  | yes | Equipment code, the same as DimEquipment[equipment_code]. |
| risk_limit | int64 | 0 |  |  | Risk score at which this equipment counts as high risk. |
| criticality | int64 | 0 |  |  | Consequence of failure, 1 to 5. |
| downtime_cost_per_hour | decimal | $#,##0.## |  |  | What an hour down costs. |
| saved_settings | int64 | 0 |  |  | How many settings were saved for this equipment itself. |

### FactAlert

Condition alerts and what came of them.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| alert_key | int64 | 0 | yes | yes | Alert key. |
| equipment_key | int64 | 0 | yes |  | The piece of equipment. |
| measure_key | int64 | 0 | yes |  | The reading that went past its limit. |
| start_date | dateTime | yyyy-mm-dd | yes |  | First day in alert. |
| last_date | dateTime | yyyy-mm-dd |  |  | Last day in alert. |
| is_open | boolean |  |  |  | True while the alert is still open. |
| days_in_alert | int64 | 0 |  |  | Days the equipment stayed in alert. |
| limit_value | decimal | #,##0.0## |  |  | The limit it was judged by. |
| worst_value | decimal | #,##0.0## |  |  | Worst daily value during the alert. |
| work_order_id | int64 | 0 |  |  | Work order that answered the alert. |
| days_to_work_order | int64 | 0 |  |  | Days from the alert to its work order. |
| days_of_warning | int64 | 0 |  |  | Days from the alert to the equipment stopping. |
| outcome | string |  |  |  | Ran to failure, Repaired before failure, Repair planned, No work order yet or Cleared on its own. |

### FactDowntime

Equipment downtime events.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| downtime_id | int64 | 0 | yes | yes | Downtime id. |
| equipment_key | int64 | 0 | yes |  | The piece of equipment. |
| failure_mode_key | int64 | 0 | yes |  | Failure mode. |
| work_order_id | int64 | 0 |  |  | Work order that explains the downtime. |
| start_date | dateTime | yyyy-mm-dd | yes |  | Date the downtime started. |
| downtime_hours | decimal | #,##0.0 |  |  | Hours down. |
| is_planned | boolean |  |  |  | True when planned work explains it. |

### FactReadingDay

Daily readings: one row per piece of equipment, reading and day.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| equipment_key | int64 | 0 | yes |  | The piece of equipment. |
| measure_key | int64 | 0 | yes |  | The reading. |
| date | dateTime | yyyy-mm-dd | yes |  | Day of the reading. |
| avg_value | decimal | #,##0.0## |  |  | Average for the day. |
| worst_value | decimal | #,##0.0## |  |  | Worst value of the day. |
| limit_value | decimal | #,##0.0## |  |  | Limit the day was judged by. |
| is_past_limit | boolean |  |  |  | True when the day's average was past the limit. |

### FactWorkOrder

CMMS work orders with labor, parts and other cost.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| work_order_id | int64 | 0 |  | yes | Work order id from the CMMS. |
| title | string |  |  |  | Work order title. |
| status_name | string |  |  |  | Open, In progress, On hold or Complete. |
| equipment_key | int64 | 0 | yes |  | The piece of equipment. |
| work_type_key | int64 | 0 | yes |  | Work type and priority. |
| failure_mode_key | int64 | 0 | yes |  | Failure mode. |
| created_date | dateTime | yyyy-mm-dd | yes |  | Date created. |
| due_date | dateTime | yyyy-mm-dd |  |  | Due date. |
| completed_date | dateTime | yyyy-mm-dd |  |  | Date completed. |
| is_planned | boolean |  |  |  | True for planned work, false for unplanned failures. |
| is_complete | boolean |  |  |  | True once complete. |
| days_late | int64 | 0 |  |  | Days past due when finished. 0 when on time, blank while open. |
| labor_hours | decimal | #,##0.0 |  |  | Labor hours. |
| labor_cost | decimal | $#,##0 |  |  | Labor cost. |
| parts_cost | decimal | $#,##0 |  |  | Parts cost. |
| other_cost | decimal | $#,##0 |  |  | Other cost. |
| total_cost | decimal | $#,##0 |  |  | Labor, parts and other cost. |

### PlantSetting

Settings with one value for the whole plant, and the plant-wide starting values.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| setting | string |  |  | yes | Setting key. |
| label | string |  |  |  | Setting name. |
| value | decimal | #,##0.### |  |  | Value in force for the whole plant. |

### SettingHistory

Every change saved from the Settings page: who, when and what.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| change_id | string |  | yes | yes | Change id. |
| changed_at_utc | dateTime | yyyy-mm-dd hh:nn |  |  | When it was saved, in UTC. |
| changed_by | string |  |  |  | Who saved it. |
| changed_for | string |  |  |  | The equipment, or the whole plant. |
| setting_label | string |  |  |  | The setting. |
| from_value | decimal | #,##0.### |  |  | Value before. Blank means the normal value. |
| to_value | decimal | #,##0.### |  |  | Value after. Blank means put back to normal. |

### _Measures

Measures for the whole-plant reliability report, grouped by Uptime Elements domain.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Value | int64 |  | yes |  |  |

## Measures

| Measure | Table | Folder | Format | Description |
| --- | --- | --- | --- | --- |
| As Of Date | _Measures | Dates | yyyy-mm-dd | Last day with readings in the model, whatever the filters. Ages and windows count from it. |
| Downtime Hours | _Measures | Reliability | #,##0.0 | All downtime hours, planned and unplanned. |
| Unplanned Downtime Hours | _Measures | Reliability | #,##0.0 | Downtime hours with no planned work behind them. |
| Unplanned Failures | _Measures | Reliability | #,##0 | Unplanned corrective and emergency work orders, counted as failures. |
| MTBF Hours | _Measures | Reliability | #,##0 | Mean time between failures: calendar hours of all equipment in context per unplanned failure. |
| MTTR Hours | _Measures | Reliability | #,##0.0 | Mean time to repair: unplanned downtime hours per unplanned failure. |
| Availability % | _Measures | Reliability | 0.0% | Share of equipment hours not lost to downtime. |
| Equipment Hours | _Measures | Reliability | #,##0 | Calendar hours times pieces of equipment, over the days that have readings. |
| Maintenance Cost | _Measures | Cost | $#,##0 | Labor, parts and other cost of work orders created in context. |
| Unplanned Cost | _Measures | Cost | $#,##0 | Cost of unplanned work orders. |
| Planned Cost | _Measures | Cost | $#,##0 | Cost of planned work orders. |
| Reactive Cost % | _Measures | Cost | 0.0% | Share of maintenance spend that went to unplanned work. |
| Replacement Value | _Measures | Cost | $#,##0 | What it would cost to replace the equipment in context today. |
| Cost % of Replacement Value | _Measures | Cost | 0.0% | Maintenance cost in context as a share of replacement value. |
| Unplanned Downtime Cost | _Measures | Cost | $#,##0 | Unplanned downtime hours times each piece's cost of an hour down. |
| Last 12 Months Downtime Cost | _Measures | Cost | $#,##0 | Unplanned Downtime Cost in the 12 months up to the as-of date. |
| Alerts | _Measures | Condition | #,##0 | Condition alerts that started in context. |
| Alerts Ran To Failure | _Measures | Condition | #,##0 | Alerts where the equipment failed before it was repaired. |
| Alerts Repaired Early | _Measures | Condition | #,##0 | Alerts answered by a repair before the equipment failed. |
| Open Alerts | _Measures | Condition | #,##0 | Alerts still open. |
| Early Repair % | _Measures | Condition | 0% | Share of closed alerts that were repaired before the equipment failed. |
| Avg Days of Warning | _Measures | Condition | 0 | Average days from an alert to the equipment stopping. |
| Min Days of Warning | _Measures | Condition | 0 | Fewest days of warning an alert gave. |
| Max Days of Warning | _Measures | Condition | 0 | Most days of warning an alert gave. |
| Alert Work Order Cost | _Measures | Condition | $#,##0 | Cost of the work orders that answered the alerts in context, whenever they were created. |
| Alert Downtime Hours | _Measures | Condition | #,##0.0 | Downtime explained by the work orders that answered the alerts in context. |
| Cost per Run-to-Failure | _Measures | Condition | $#,##0 | Average work order cost when alerted equipment ran to failure. |
| Cost per Early Repair | _Measures | Condition | $#,##0 | Average work order cost when an alert was repaired before failure. |
| Downtime per Run-to-Failure | _Measures | Condition | #,##0.0 | Average downtime hours when alerted equipment ran to failure. |
| Downtime per Early Repair | _Measures | Condition | #,##0.0 | Average downtime hours when an alert was repaired before failure. |
| Alert Repair Cost | _Measures | Condition | $#,##0 | For alert tables: cost of the work orders that answered the alerts in context, 0 when none is recorded yet. Blank when no alert is in context. |
| Alert Repair Downtime Hours | _Measures | Condition | #,##0.0 | For alert tables: downtime booked against the work orders that answered the alerts in context. Blank when no alert is in context. |
| Reading | _Measures | Condition | #,##0.0## | Average reading, for one kind of reading at a time. Blank when several are in context, because their units differ. |
| Normal Reading | _Measures | Condition | #,##0.0## | Normal reading, for one kind of reading at a time. |
| Drift to Limit % | _Measures | Condition | 0% | How far a reading has moved from normal toward its limit, worst in context: 0% is normal, 100% is the limit. Puts every kind of equipment on one scale, whether high or low is bad. A reading past its limit always shows more than 100%. |
| Last 7 Days Reading | _Measures | Condition | #,##0.0## | Average reading over the last 7 days of data, for one kind of reading at a time. |
| Last 7 Days Drift % | _Measures | Condition | 0% | Drift to Limit % over the last 7 days of data, worst in context. |
| Closest to Limit % | _Measures | Condition | 0% | Last 7 Days Drift % of the reading closest to its limit, whichever reading is picked. |
| Equipment Past a Limit | _Measures | Condition | #,##0 | Equipment with at least one reading past its limit over the last 7 days of data. Returns 0 when none are. |
| Work Orders | _Measures | Work Execution | #,##0 | Work orders created in context. |
| Planned Work % | _Measures | Work Execution | 0.0% | Share of work orders that were planned. |
| Planned Labor % | _Measures | Work Execution | 0.0% | Share of labor hours spent on planned work. |
| PMs Completed | _Measures | Work Execution | #,##0 | Completed preventive work orders. |
| PM On-Time % | _Measures | Work Execution | 0.0% | Share of completed preventive work finished by its due date. |
| Avg PM Days Late | _Measures | Work Execution | 0.0 | Average days past due for completed preventive work. |
| Open Work Orders | _Measures | Work Execution | #,##0 | Work orders not yet complete. |
| Overdue Work Orders | _Measures | Work Execution | #,##0 | Open work orders past their due date on the as-of date. Returns 0 when work orders exist but none are overdue. |
| Days Open | _Measures | Work Execution | 0 | For one open work order: days from creation to the as-of date. |
| Days Overdue | _Measures | Work Execution | 0 | For one open work order: days past its due date on the as-of date. Blank when not overdue. |
| WO Cost | _Measures | Work Execution | $#,##0 | For work order tables: cost of the work orders in context, 0 when none is recorded yet. Blank when no work order is in context, so a table row only shows for a real work order. |
| WO Unplanned Downtime Hours | _Measures | Work Execution | #,##0.0 | For work order tables: unplanned downtime booked against the work orders in context. Blank when no work order is in context. |
| Equipment Count | _Measures | Asset Management | #,##0 | Pieces of equipment in context. |
| Equipment Age Years | _Measures | Asset Management | 0.0 | Average equipment age in years on the as-of date. |
| Design Life Used % | _Measures | Asset Management | 0% | Average share of design life used on the as-of date. |
| Remaining Life Years | _Measures | Asset Management | 0.0 | Average years of design life left on the as-of date. |
| Equipment Near End of Life | _Measures | Asset Management | #,##0 | Equipment at or past the replacement life setting. Returns 0 when none are. |
| Criticality | _Measures | Asset Management | 0 | Highest consequence-of-failure score in context, 1 to 5. Saved on the Settings page, or from the equipment list when nothing is saved. |
| Likelihood Score | _Measures | Asset Management | 0 | Demo scoring, 1 to 5, highest in context: 1 to 4 for design life used, plus 1 for repeat failures in context, plus 1 for an open alert. The life bands and the repeat count are plant settings. |
| Risk Score | _Measures | Asset Management | 0 | Criticality times likelihood, 1 to 25, highest piece in context. |
| High Risk Equipment | _Measures | Asset Management | #,##0 | Equipment whose Risk Score is at or over its own high-risk score setting. Returns 0 when none are. |
| Setting High Risk Score | _Measures | Settings | 0 | Risk score at or above which a piece of equipment counts as high risk, lowest in context. Saved for the equipment, or for the whole plant. |
| Setting Replace Life % | _Measures | Settings | 0% | Share of design life used at which a piece of equipment should be budgeted for replacement. |
| Setting Worn Life % | _Measures | Settings | 0% | Share of design life used from which repeat failures point to replacement rather than repair. |
| Setting Repeat Failures | _Measures | Settings | 0 | Unplanned failures in context that count as repeat failures. |
| Setting Watch Score | _Measures | Settings | 0 | Risk score that turns equipment amber. |
| Setting Mid Life % | _Measures | Settings | 0% | Share of design life used that scores 2 for likelihood. |
| Downtime Cost per Hour | _Measures | Settings | $#,##0 | What an hour down costs, highest in context. Saved for the equipment, or for the whole plant. |
| Setting Target | _Measures | Settings |  | Sent to the save function: the one piece in context, ALL when nothing is picked, or SEVERAL, which the function refuses. |
| Setting Target Label | _Measures | Settings |  | Report text: what a save will change. |
| Reading Limit Now | _Measures | Settings | #,##0.0## | Limit in force today, for one kind of reading at a time, lowest in context. Alerts already raised keep the limit they were judged by. |
| Setting Reading | _Measures | Settings |  | Sent to the save function: which alert limit to change. Empty until one reading is picked on the Settings page. |
| Last 12 Months Downtime | _Measures | Story | #,##0.0 | Unplanned Downtime Hours in the 12 months up to the as-of date. |
| Prior 12 Months Downtime | _Measures | Story | #,##0.0 | Unplanned Downtime Hours in the 12 months before that. |
| Last 12 Months Unplanned Cost | _Measures | Story | $#,##0 | Unplanned Cost in the 12 months up to the as-of date. |
| Prior 12 Months Unplanned Cost | _Measures | Story | $#,##0 | Unplanned Cost in the 12 months before that. |
| Last 12 Months Failures | _Measures | Story | #,##0.0 | Unplanned Failures in the 12 months up to the as-of date. |
| Prior 12 Months Failures | _Measures | Story | #,##0.0 | Unplanned Failures in the 12 months before that. |
| Last 12 Months PM On-Time | _Measures | Story | 0.0% | PM On-Time % in the 12 months up to the as-of date. |
| Prior 12 Months PM On-Time | _Measures | Story | 0.0% | PM On-Time % in the 12 months before that. |
| Last 12 Months Early Repair | _Measures | Story | 0.0% | Early Repair % in the 12 months up to the as-of date. |
| Prior 12 Months Early Repair | _Measures | Story | 0.0% | Early Repair % in the 12 months before that. |
| Unplanned Downtime Change % | _Measures | Story | +0%;-0%;0% | Change in unplanned downtime, last 12 months against the 12 before. |
| Unplanned Cost Change % | _Measures | Story | +0%;-0%;0% | Change in unplanned cost, last 12 months against the 12 before. |
| Story Risk | _Measures | Story |  | Report text: what's at risk. |
| Story Why | _Measures | Story |  | Report text: why equipment fails. |
| Story Trend | _Measures | Story |  | Report text: what changed in the last 12 months. |
| Story Next | _Measures | Story |  | Report text: what to do next. |
| Equipment Summary | _Measures | Story |  | Report text: the equipment in context with its kind, site, role and criticality. Asks for a pick when more than one piece is in context. |
| Suggested Action | _Measures | Story |  | Report text, one piece of equipment: what to do with it. Open alert: repair now. 90% or more of design life used: budget a replacement. Two or more unplanned failures: budget a replacement when 75% or more of life is used, otherwise find and fix the cause. Overdue work: clear it. Otherwise watch. |
| Next Step | _Measures | Story |  | Report text, one piece of equipment: the suggested action when it calls for work now. Blank for equipment to watch. |
| Action Priority | _Measures | Story |  | Risk score for equipment that has a next step, blank otherwise, so the action list shows only that equipment. |
| Closest Reading | _Measures | Story |  | Report text, one piece of equipment: the reading that is closest to its limit. |
| Equipment Name | _Measures | Story |  | Report text: the name of the one piece of equipment in context, for tooltips. |
| Risk Color | _Measures | Formatting |  | Report formatting helper: red at or over its risk limit, amber from the watch score, blue otherwise. |
| Outcome Color | _Measures | Formatting |  | Report formatting helper: color for an alert outcome. |
| Priority Color | _Measures | Formatting |  | Report formatting helper: color for a work order priority. |
| Overdue Color | _Measures | Formatting |  | Report formatting helper: red when a work order is overdue. |
| Drift Color | _Measures | Formatting |  | Report formatting helper: red past the limit, amber from halfway to it. |
| Closest Color | _Measures | Formatting |  | Report formatting helper: red when a reading is past its limit, amber from halfway to it. |
| Card Alerts | _Measures | Cards |  | KPI card display of [Alerts]: the value as text, or a dash when it is blank. |
| Card Availability % | _Measures | Cards |  | KPI card display of [Availability %]: the value as text, or a dash when it is blank. |
| Card Avg Days of Warning | _Measures | Cards |  | KPI card display of [Avg Days of Warning]: the value as text, or a dash when it is blank. |
| Card Avg PM Days Late | _Measures | Cards |  | KPI card display of [Avg PM Days Late]: the value as text, or a dash when it is blank. |
| Card Closest to Limit % | _Measures | Cards |  | KPI card display of [Closest to Limit %]: the value as text, or a dash when it is blank. |
| Card Cost per Early Repair | _Measures | Cards |  | KPI card display of [Cost per Early Repair]: the value as text, or a dash when it is blank. |
| Card Cost per Run-to-Failure | _Measures | Cards |  | KPI card display of [Cost per Run-to-Failure]: the value as text, or a dash when it is blank. |
| Card Design Life Used % | _Measures | Cards |  | KPI card display of [Design Life Used %]: the value as text, or a dash when it is blank. |
| Card Downtime Cost per Hour | _Measures | Cards |  | KPI card display of [Downtime Cost per Hour]: the value as text, or a dash when it is blank. |
| Card Early Repair % | _Measures | Cards |  | KPI card display of [Early Repair %]: the value as text, or a dash when it is blank. |
| Card Equipment Near End of Life | _Measures | Cards |  | KPI card display of [Equipment Near End of Life]: the value as text, or a dash when it is blank. |
| Card Equipment Past a Limit | _Measures | Cards |  | KPI card display of [Equipment Past a Limit]: the value as text, or a dash when it is blank. |
| Card High Risk Equipment | _Measures | Cards |  | KPI card display of [High Risk Equipment]: the value as text, or a dash when it is blank. |
| Card Last 12 Months Downtime Cost | _Measures | Cards |  | KPI card display of [Last 12 Months Downtime Cost]: the value as text, or a dash when it is blank. |
| Card MTBF Hours | _Measures | Cards |  | KPI card display of [MTBF Hours]: the value as text, or a dash when it is blank. |
| Card MTTR Hours | _Measures | Cards |  | KPI card display of [MTTR Hours]: the value as text, or a dash when it is blank. |
| Card Maintenance Cost | _Measures | Cards |  | KPI card display of [Maintenance Cost]: the value as text, or a dash when it is blank. |
| Card Open Alerts | _Measures | Cards |  | KPI card display of [Open Alerts]: the value as text, or a dash when it is blank. |
| Card Open Work Orders | _Measures | Cards |  | KPI card display of [Open Work Orders]: the value as text, or a dash when it is blank. |
| Card Overdue Work Orders | _Measures | Cards |  | KPI card display of [Overdue Work Orders]: the value as text, or a dash when it is blank. |
| Card PM On-Time % | _Measures | Cards |  | KPI card display of [PM On-Time %]: the value as text, or a dash when it is blank. |
| Card Planned Labor % | _Measures | Cards |  | KPI card display of [Planned Labor %]: the value as text, or a dash when it is blank. |
| Card Planned Work % | _Measures | Cards |  | KPI card display of [Planned Work %]: the value as text, or a dash when it is blank. |
| Card Reactive Cost % | _Measures | Cards |  | KPI card display of [Reactive Cost %]: the value as text, or a dash when it is blank. |
| Card Remaining Life Years | _Measures | Cards |  | KPI card display of [Remaining Life Years]: the value as text, or a dash when it is blank. |
| Card Replacement Value | _Measures | Cards |  | KPI card display of [Replacement Value]: the value as text, or a dash when it is blank. |
| Card Risk Score | _Measures | Cards |  | KPI card display of [Risk Score]: the value as text, or a dash when it is blank. |
| Card Unplanned Downtime Hours | _Measures | Cards |  | KPI card display of [Unplanned Downtime Hours]: the value as text, or a dash when it is blank. |
| Card Unplanned Failures | _Measures | Cards |  | KPI card display of [Unplanned Failures]: the value as text, or a dash when it is blank. |

## Measure expressions

### As Of Date

Last day with readings in the model, whatever the filters. Ages and windows count from it.

```dax
CALCULATE ( MAX ( FactReadingDay[date] ), REMOVEFILTERS () )
```

### Downtime Hours

All downtime hours, planned and unplanned.

```dax
SUM ( FactDowntime[downtime_hours] )
```

### Unplanned Downtime Hours

Downtime hours with no planned work behind them.

```dax
CALCULATE ( [Downtime Hours], FactDowntime[is_planned] = FALSE () )
```

### Unplanned Failures

Unplanned corrective and emergency work orders, counted as failures.

```dax
CALCULATE ( COUNTROWS ( FactWorkOrder ), FactWorkOrder[is_planned] = FALSE () )
```

### MTBF Hours

Mean time between failures: calendar hours of all equipment in context per unplanned failure.

```dax
DIVIDE ( [Equipment Hours], [Unplanned Failures] )
```

### MTTR Hours

Mean time to repair: unplanned downtime hours per unplanned failure.

```dax
DIVIDE ( [Unplanned Downtime Hours], [Unplanned Failures] )
```

### Availability %

Share of equipment hours not lost to downtime.

```dax
DIVIDE ( [Equipment Hours] - [Downtime Hours], [Equipment Hours] )
```

### Equipment Hours

Calendar hours times pieces of equipment, over the days that have readings.

```dax
VAR __AsOf = [As Of Date]
			VAR __FirstDay = CALCULATE ( MIN ( FactReadingDay[date] ), REMOVEFILTERS () )
			VAR __DayCount = COUNTROWS ( FILTER ( VALUES ( DimDate[date] ), DimDate[date] >= __FirstDay && DimDate[date] <= __AsOf ) )
			RETURN
			    __DayCount * 24 * [Equipment Count]
```

### Maintenance Cost

Labor, parts and other cost of work orders created in context.

```dax
SUM ( FactWorkOrder[total_cost] )
```

### Unplanned Cost

Cost of unplanned work orders.

```dax
CALCULATE ( [Maintenance Cost], FactWorkOrder[is_planned] = FALSE () )
```

### Planned Cost

Cost of planned work orders.

```dax
CALCULATE ( [Maintenance Cost], FactWorkOrder[is_planned] = TRUE () )
```

### Reactive Cost %

Share of maintenance spend that went to unplanned work.

```dax
DIVIDE ( [Unplanned Cost], [Maintenance Cost] )
```

### Replacement Value

What it would cost to replace the equipment in context today.

```dax
SUMX ( VALUES ( DimEquipment[equipment_code] ), CALCULATE ( MAX ( DimEquipment[replacement_cost] ) ) )
```

### Cost % of Replacement Value

Maintenance cost in context as a share of replacement value.

```dax
DIVIDE ( [Maintenance Cost], [Replacement Value] )
```

### Unplanned Downtime Cost

Unplanned downtime hours times each piece's cost of an hour down.

```dax
SUMX ( VALUES ( DimEquipment[equipment_code] ), [Unplanned Downtime Hours] * [Downtime Cost per Hour] )
```

### Last 12 Months Downtime Cost

Unplanned Downtime Cost in the 12 months up to the as-of date.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [Unplanned Downtime Cost], DATESINPERIOD ( DimDate[date], __AsOf, -12, MONTH ) )
```

### Alerts

Condition alerts that started in context.

```dax
COUNTROWS ( FactAlert )
```

### Alerts Ran To Failure

Alerts where the equipment failed before it was repaired.

```dax
CALCULATE ( [Alerts], FactAlert[outcome] = "Ran to failure" )
```

### Alerts Repaired Early

Alerts answered by a repair before the equipment failed.

```dax
CALCULATE ( [Alerts], FactAlert[outcome] = "Repaired before failure" )
```

### Open Alerts

Alerts still open.

```dax
CALCULATE ( [Alerts], FactAlert[is_open] = TRUE () )
```

### Early Repair %

Share of closed alerts that were repaired before the equipment failed.

```dax
DIVIDE ( [Alerts Repaired Early], [Alerts Repaired Early] + [Alerts Ran To Failure] )
```

### Avg Days of Warning

Average days from an alert to the equipment stopping.

```dax
AVERAGE ( FactAlert[days_of_warning] )
```

### Min Days of Warning

Fewest days of warning an alert gave.

```dax
MIN ( FactAlert[days_of_warning] )
```

### Max Days of Warning

Most days of warning an alert gave.

```dax
MAX ( FactAlert[days_of_warning] )
```

### Alert Work Order Cost

Cost of the work orders that answered the alerts in context, whenever they were created.

```dax
CALCULATE (
			    [Maintenance Cost],
			    TREATAS ( VALUES ( FactAlert[work_order_id] ), FactWorkOrder[work_order_id] ),
			    REMOVEFILTERS ( DimDate )
			)
```

### Alert Downtime Hours

Downtime explained by the work orders that answered the alerts in context.

```dax
CALCULATE (
			    [Downtime Hours],
			    TREATAS ( VALUES ( FactAlert[work_order_id] ), FactDowntime[work_order_id] ),
			    REMOVEFILTERS ( DimDate )
			)
```

### Cost per Run-to-Failure

Average work order cost when alerted equipment ran to failure.

```dax
DIVIDE ( CALCULATE ( [Alert Work Order Cost], FactAlert[outcome] = "Ran to failure" ), [Alerts Ran To Failure] )
```

### Cost per Early Repair

Average work order cost when an alert was repaired before failure.

```dax
DIVIDE ( CALCULATE ( [Alert Work Order Cost], FactAlert[outcome] = "Repaired before failure" ), [Alerts Repaired Early] )
```

### Downtime per Run-to-Failure

Average downtime hours when alerted equipment ran to failure.

```dax
DIVIDE ( CALCULATE ( [Alert Downtime Hours], FactAlert[outcome] = "Ran to failure" ), [Alerts Ran To Failure] )
```

### Downtime per Early Repair

Average downtime hours when an alert was repaired before failure.

```dax
DIVIDE ( CALCULATE ( [Alert Downtime Hours], FactAlert[outcome] = "Repaired before failure" ), [Alerts Repaired Early] )
```

### Alert Repair Cost

For alert tables: cost of the work orders that answered the alerts in context, 0 when none is recorded yet. Blank when no alert is in context.

```dax
IF ( ISEMPTY ( FactAlert ), BLANK (), COALESCE ( [Alert Work Order Cost], 0 ) )
```

### Alert Repair Downtime Hours

For alert tables: downtime booked against the work orders that answered the alerts in context. Blank when no alert is in context.

```dax
IF ( ISEMPTY ( FactAlert ), BLANK (), [Alert Downtime Hours] )
```

### Reading

Average reading, for one kind of reading at a time. Blank when several are in context, because their units differ.

```dax
IF ( HASONEVALUE ( DimMeasure[measure_key] ), AVERAGE ( FactReadingDay[avg_value] ) )
```

### Normal Reading

Normal reading, for one kind of reading at a time.

```dax
IF ( HASONEVALUE ( DimMeasure[measure_key] ), AVERAGE ( EquipmentMeasure[normal_value] ) )
```

### Drift to Limit %

How far a reading has moved from normal toward its limit, worst in context: 0% is normal, 100% is the limit. Puts every kind of equipment on one scale, whether high or low is bad. A reading past its limit always shows more than 100%.

```dax
MAXX (
			    SUMMARIZE ( EquipmentMeasure, DimEquipment[equipment_code], DimMeasure[measure_key], DimMeasure[bad_side] ),
			    VAR __Actual = [Reading]
			    VAR __Normal = [Normal Reading]
			    VAR __LimitNow = [Reading Limit Now]
			    VAR __PastLimit = IF ( DimMeasure[bad_side] = "Low", __Actual < __LimitNow, __Actual > __LimitNow )
			    VAR __Drift = MAX ( 0, DIVIDE ( __Actual - __Normal, __LimitNow - __Normal ) )
			    RETURN
			        IF ( NOT ISBLANK ( __Actual ) && NOT ISBLANK ( __LimitNow ), IF ( __PastLimit, MAX ( 1.01, __Drift ), MIN ( 1, __Drift ) ) )
			)
```

### Last 7 Days Reading

Average reading over the last 7 days of data, for one kind of reading at a time.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [Reading], DATESINPERIOD ( DimDate[date], __AsOf, -7, DAY ) )
```

### Last 7 Days Drift %

Drift to Limit % over the last 7 days of data, worst in context.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [Drift to Limit %], DATESINPERIOD ( DimDate[date], __AsOf, -7, DAY ) )
```

### Closest to Limit %

Last 7 Days Drift % of the reading closest to its limit, whichever reading is picked.

```dax
CALCULATE ( [Last 7 Days Drift %], REMOVEFILTERS ( DimMeasure ) )
```

### Equipment Past a Limit

Equipment with at least one reading past its limit over the last 7 days of data. Returns 0 when none are.

```dax
VAR __Past =
			    COUNTROWS ( FILTER ( VALUES ( DimEquipment[equipment_code] ), [Closest to Limit %] > 1 ) )
			RETURN
			    COALESCE ( __Past, 0 )
```

### Work Orders

Work orders created in context.

```dax
COUNTROWS ( FactWorkOrder )
```

### Planned Work %

Share of work orders that were planned.

```dax
DIVIDE ( CALCULATE ( [Work Orders], FactWorkOrder[is_planned] = TRUE () ), [Work Orders] )
```

### Planned Labor %

Share of labor hours spent on planned work.

```dax
DIVIDE (
			    CALCULATE ( SUM ( FactWorkOrder[labor_hours] ), FactWorkOrder[is_planned] = TRUE () ),
			    SUM ( FactWorkOrder[labor_hours] )
			)
```

### PMs Completed

Completed preventive work orders.

```dax
CALCULATE ( [Work Orders], DimWorkType[work_type] = "Preventive", FactWorkOrder[is_complete] = TRUE () )
```

### PM On-Time %

Share of completed preventive work finished by its due date.

```dax
DIVIDE ( CALCULATE ( [PMs Completed], FactWorkOrder[days_late] = 0 ), [PMs Completed] )
```

### Avg PM Days Late

Average days past due for completed preventive work.

```dax
CALCULATE (
			    AVERAGE ( FactWorkOrder[days_late] ),
			    DimWorkType[work_type] = "Preventive",
			    FactWorkOrder[is_complete] = TRUE ()
			)
```

### Open Work Orders

Work orders not yet complete.

```dax
CALCULATE ( [Work Orders], FactWorkOrder[is_complete] = FALSE () )
```

### Overdue Work Orders

Open work orders past their due date on the as-of date. Returns 0 when work orders exist but none are overdue.

```dax
VAR __AsOf = [As Of Date]
			VAR __Overdue =
			    CALCULATE (
			        [Work Orders],
			        FactWorkOrder[is_complete] = FALSE (),
			        FactWorkOrder[due_date] < __AsOf
			    )
			RETURN
			    IF ( ISEMPTY ( FactWorkOrder ), BLANK (), COALESCE ( __Overdue, 0 ) )
```

### Days Open

For one open work order: days from creation to the as-of date.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    IF (
			        NOT ISEMPTY ( FactWorkOrder )
			            && HASONEVALUE ( FactWorkOrder[work_order_id] )
			            && NOT SELECTEDVALUE ( FactWorkOrder[is_complete] ),
			        DATEDIFF ( SELECTEDVALUE ( FactWorkOrder[created_date] ), __AsOf, DAY )
			    )
```

### Days Overdue

For one open work order: days past its due date on the as-of date. Blank when not overdue.

```dax
VAR __AsOf = [As Of Date]
			VAR __Due = SELECTEDVALUE ( FactWorkOrder[due_date] )
			RETURN
			    IF (
			        NOT ISEMPTY ( FactWorkOrder )
			            && HASONEVALUE ( FactWorkOrder[work_order_id] )
			            && NOT SELECTEDVALUE ( FactWorkOrder[is_complete] )
			            && NOT ISBLANK ( __Due )
			            && __Due < __AsOf,
			        DATEDIFF ( __Due, __AsOf, DAY )
			    )
```

### WO Cost

For work order tables: cost of the work orders in context, 0 when none is recorded yet. Blank when no work order is in context, so a table row only shows for a real work order.

```dax
IF ( ISEMPTY ( FactWorkOrder ), BLANK (), COALESCE ( [Maintenance Cost], 0 ) )
```

### WO Unplanned Downtime Hours

For work order tables: unplanned downtime booked against the work orders in context. Blank when no work order is in context.

```dax
IF (
			    ISEMPTY ( FactWorkOrder ),
			    BLANK (),
			    CALCULATE (
			        [Unplanned Downtime Hours],
			        TREATAS ( VALUES ( FactWorkOrder[work_order_id] ), FactDowntime[work_order_id] ),
			        REMOVEFILTERS ( DimDate )
			    )
			)
```

### Equipment Count

Pieces of equipment in context.

```dax
DISTINCTCOUNT ( DimEquipment[equipment_code] )
```

### Equipment Age Years

Average equipment age in years on the as-of date.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    AVERAGEX (
			        VALUES ( DimEquipment[equipment_code] ),
			        YEARFRAC ( CALCULATE ( MAX ( DimEquipment[in_service_date] ) ), __AsOf )
			    )
```

### Design Life Used %

Average share of design life used on the as-of date.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    AVERAGEX (
			        VALUES ( DimEquipment[equipment_code] ),
			        DIVIDE (
			            YEARFRAC ( CALCULATE ( MAX ( DimEquipment[in_service_date] ) ), __AsOf ),
			            CALCULATE ( MAX ( DimEquipment[design_life_years] ) )
			        )
			    )
```

### Remaining Life Years

Average years of design life left on the as-of date.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    AVERAGEX (
			        VALUES ( DimEquipment[equipment_code] ),
			        MAX (
			            0,
			            CALCULATE ( MAX ( DimEquipment[design_life_years] ) )
			                - YEARFRAC ( CALCULATE ( MAX ( DimEquipment[in_service_date] ) ), __AsOf )
			        )
			    )
```

### Equipment Near End of Life

Equipment at or past the replacement life setting. Returns 0 when none are.

```dax
VAR __Near =
			    COUNTROWS ( FILTER ( VALUES ( DimEquipment[equipment_code] ), [Design Life Used %] >= [Setting Replace Life %] ) )
			RETURN
			    COALESCE ( __Near, 0 )
```

### Criticality

Highest consequence-of-failure score in context, 1 to 5. Saved on the Settings page, or from the equipment list when nothing is saved.

```dax
VAR __Setting =
			    CALCULATE ( MAX ( EquipmentSetting[criticality] ), TREATAS ( VALUES ( DimEquipment[equipment_code] ), EquipmentSetting[equipment_code] ) )
			RETURN
			    COALESCE ( __Setting, MAX ( DimEquipment[criticality] ) )
```

### Likelihood Score

Demo scoring, 1 to 5, highest in context: 1 to 4 for design life used, plus 1 for repeat failures in context, plus 1 for an open alert. The life bands and the repeat count are plant settings.

```dax
VAR __MidLife = [Setting Mid Life %]
			VAR __WornAt = [Setting Worn Life %]
			VAR __ReplaceAt = [Setting Replace Life %]
			VAR __RepeatCount = [Setting Repeat Failures]
			RETURN
			    MAXX (
			        VALUES ( DimEquipment[equipment_code] ),
			        VAR __LifeUsed = [Design Life Used %]
			        VAR __LifeBand =
			            SWITCH ( TRUE (), __LifeUsed >= __ReplaceAt, 4, __LifeUsed >= __WornAt, 3, __LifeUsed >= __MidLife, 2, 1 )
			        VAR __FailureBump = IF ( [Unplanned Failures] >= __RepeatCount, 1, 0 )
			        VAR __AlertBump = IF ( [Open Alerts] > 0, 1, 0 )
			        RETURN
			            MIN ( 5, __LifeBand + __FailureBump + __AlertBump )
			    )
```

### Risk Score

Criticality times likelihood, 1 to 25, highest piece in context.

```dax
MAXX ( VALUES ( DimEquipment[equipment_code] ), [Criticality] * [Likelihood Score] )
```

### High Risk Equipment

Equipment whose Risk Score is at or over its own high-risk score setting. Returns 0 when none are.

```dax
VAR __HighRisk =
			    COUNTROWS ( FILTER ( VALUES ( DimEquipment[equipment_code] ), NOT ISBLANK ( [Setting High Risk Score] ) && [Risk Score] >= [Setting High Risk Score] ) )
			RETURN
			    COALESCE ( __HighRisk, 0 )
```

### Setting High Risk Score

Risk score at or above which a piece of equipment counts as high risk, lowest in context. Saved for the equipment, or for the whole plant.

```dax
CALCULATE ( MIN ( EquipmentSetting[risk_limit] ), TREATAS ( VALUES ( DimEquipment[equipment_code] ), EquipmentSetting[equipment_code] ) )
```

### Setting Replace Life %

Share of design life used at which a piece of equipment should be budgeted for replacement.

```dax
CALCULATE ( MAX ( PlantSetting[value] ), PlantSetting[setting] = "end_of_life" )
```

### Setting Worn Life %

Share of design life used from which repeat failures point to replacement rather than repair.

```dax
CALCULATE ( MAX ( PlantSetting[value] ), PlantSetting[setting] = "late_life" )
```

### Setting Repeat Failures

Unplanned failures in context that count as repeat failures.

```dax
CALCULATE ( MAX ( PlantSetting[value] ), PlantSetting[setting] = "repeat_failures" )
```

### Setting Watch Score

Risk score that turns equipment amber.

```dax
CALCULATE ( MAX ( PlantSetting[value] ), PlantSetting[setting] = "watch_level" )
```

### Setting Mid Life %

Share of design life used that scores 2 for likelihood.

```dax
CALCULATE ( MAX ( PlantSetting[value] ), PlantSetting[setting] = "mid_life" )
```

### Downtime Cost per Hour

What an hour down costs, highest in context. Saved for the equipment, or for the whole plant.

```dax
CALCULATE ( MAX ( EquipmentSetting[downtime_cost_per_hour] ), TREATAS ( VALUES ( DimEquipment[equipment_code] ), EquipmentSetting[equipment_code] ) )
```

### Setting Target

Sent to the save function: the one piece in context, ALL when nothing is picked, or SEVERAL, which the function refuses.

```dax
VAR __InView = DISTINCTCOUNT ( DimEquipment[equipment_code] )
			VAR __Everything = CALCULATE ( DISTINCTCOUNT ( DimEquipment[equipment_code] ), REMOVEFILTERS () )
			RETURN
			    SWITCH ( __InView, 1, MAX ( DimEquipment[equipment_code] ), __Everything, "ALL", "SEVERAL" )
		isHidden
```

### Setting Target Label

Report text: what a save will change.

```dax
VAR __Target = [Setting Target]
			VAR __PickedReading = IF ( HASONEFILTER ( DimMeasure[measure_name] ), SELECTEDVALUE ( DimMeasure[measure_name] ) )
			RETURN
			    SWITCH (
			        __Target,
			        "ALL", "Changing the whole plant. Click a row to change just that piece.",
			        "SEVERAL", "Pick one piece of equipment, or clear the selection.",
			        "Changing " & __Target & " only. "
			            & IF ( ISBLANK ( __PickedReading ), "Pick a reading to change its limit.", "Alert limit: " & __PickedReading & "." )
			    )
		isHidden
```

### Reading Limit Now

Limit in force today, for one kind of reading at a time, lowest in context. Alerts already raised keep the limit they were judged by.

```dax
IF (
			    HASONEVALUE ( DimMeasure[measure_code] ),
			    CALCULATE (
			        MIN ( AlertLimit[limit_value] ),
			        TREATAS ( VALUES ( DimEquipment[equipment_code] ), AlertLimit[equipment_code] ),
			        TREATAS ( VALUES ( DimMeasure[measure_code] ), AlertLimit[reading] )
			    )
			)
```

### Setting Reading

Sent to the save function: which alert limit to change. Empty until one reading is picked on the Settings page.

```dax
IF ( HASONEFILTER ( DimMeasure[measure_name] ), SELECTEDVALUE ( DimMeasure[measure_code], "" ), "" )
		isHidden
```

### Last 12 Months Downtime

Unplanned Downtime Hours in the 12 months up to the as-of date.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [Unplanned Downtime Hours], DATESINPERIOD ( DimDate[date], __AsOf, -12, MONTH ) )
```

### Prior 12 Months Downtime

Unplanned Downtime Hours in the 12 months before that.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [Unplanned Downtime Hours], DATESINPERIOD ( DimDate[date], EDATE ( __AsOf, -12 ), -12, MONTH ) )
```

### Last 12 Months Unplanned Cost

Unplanned Cost in the 12 months up to the as-of date.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [Unplanned Cost], DATESINPERIOD ( DimDate[date], __AsOf, -12, MONTH ) )
```

### Prior 12 Months Unplanned Cost

Unplanned Cost in the 12 months before that.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [Unplanned Cost], DATESINPERIOD ( DimDate[date], EDATE ( __AsOf, -12 ), -12, MONTH ) )
```

### Last 12 Months Failures

Unplanned Failures in the 12 months up to the as-of date.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [Unplanned Failures], DATESINPERIOD ( DimDate[date], __AsOf, -12, MONTH ) )
```

### Prior 12 Months Failures

Unplanned Failures in the 12 months before that.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [Unplanned Failures], DATESINPERIOD ( DimDate[date], EDATE ( __AsOf, -12 ), -12, MONTH ) )
```

### Last 12 Months PM On-Time

PM On-Time % in the 12 months up to the as-of date.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [PM On-Time %], DATESINPERIOD ( DimDate[date], __AsOf, -12, MONTH ) )
```

### Prior 12 Months PM On-Time

PM On-Time % in the 12 months before that.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [PM On-Time %], DATESINPERIOD ( DimDate[date], EDATE ( __AsOf, -12 ), -12, MONTH ) )
```

### Last 12 Months Early Repair

Early Repair % in the 12 months up to the as-of date.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [Early Repair %], DATESINPERIOD ( DimDate[date], __AsOf, -12, MONTH ) )
```

### Prior 12 Months Early Repair

Early Repair % in the 12 months before that.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [Early Repair %], DATESINPERIOD ( DimDate[date], EDATE ( __AsOf, -12 ), -12, MONTH ) )
```

### Unplanned Downtime Change %

Change in unplanned downtime, last 12 months against the 12 before.

```dax
DIVIDE ( [Last 12 Months Downtime] - [Prior 12 Months Downtime], [Prior 12 Months Downtime] )
```

### Unplanned Cost Change %

Change in unplanned cost, last 12 months against the 12 before.

```dax
DIVIDE ( [Last 12 Months Unplanned Cost] - [Prior 12 Months Unplanned Cost], [Prior 12 Months Unplanned Cost] )
```

### Story Risk

Report text: what's at risk.

```dax
VAR __High = [High Risk Equipment]
			VAR __NearEnd = [Equipment Near End of Life]
			VAR __OpenA = COALESCE ( [Open Alerts], 0 )
			RETURN
			    FORMAT ( __High, "0" ) & IF ( __High = 1, " piece of equipment is", " pieces of equipment are" ) & " at or over the risk limit. "
			        & FORMAT ( __NearEnd, "0" ) & IF ( __NearEnd = 1, " has", " have" ) & " used " & FORMAT ( [Setting Replace Life %], "0%" ) & " of design life, and "
			        & FORMAT ( __OpenA, "0" ) & IF ( __OpenA = 1, " alert is", " alerts are" ) & " still open."
		isHidden
```

### Story Why

Report text: why equipment fails.

```dax
VAR __RanToFailure = COALESCE ( [Alerts Ran To Failure], 0 )
			VAR __Early = COALESCE ( [Alerts Repaired Early], 0 )
			VAR __Closed = __RanToFailure + __Early
			VAR __Fewest = FORMAT ( [Min Days of Warning], "0" )
			VAR __Most = FORMAT ( [Max Days of Warning], "0" )
			VAR __Days = IF ( __Fewest = __Most, __Fewest, __Fewest & " to " & __Most ) & IF ( __Most = "1", " day", " days" )
			VAR __Lead = IF ( ISBLANK ( [Max Days of Warning] ), "", "Alerts gave " & __Days & " of warning, yet " )
			VAR __FailureHours = FORMAT ( [Downtime per Run-to-Failure], "0" )
			VAR __FailureText = FORMAT ( [Cost per Run-to-Failure], "$#,##0" ) & " and " & __FailureHours & IF ( __FailureHours = "1", " hour", " hours" ) & " down"
			VAR __EarlyHours = FORMAT ( [Downtime per Early Repair], "0" )
			VAR __EarlyText = FORMAT ( [Cost per Early Repair], "$#,##0" ) & " and " & __EarlyHours & IF ( __EarlyHours = "1", " hour", " hours" )
			RETURN
			    IF (
			        __Closed = 0,
			        "No closed alerts in this selection.",
			        __Lead & FORMAT ( __RanToFailure, "0" ) & " of " & FORMAT ( __Closed, "0" ) & " closed alerts ended in failure. "
			            & SWITCH (
			                TRUE (),
			                __Early = 0, "Each failure cost " & __FailureText & ".",
			                __RanToFailure = 0, "Each early repair cost " & __EarlyText & " down.",
			                "Each failure cost " & __FailureText & ", against " & __EarlyText & " when repaired early."
			            )
			    )
		isHidden
```

### Story Trend

Report text: what changed in the last 12 months.

```dax
VAR __Chg = [Unplanned Downtime Change %]
			RETURN
			    IF (
			        ISBLANK ( __Chg ),
			        "Not enough history for a 12-month comparison.",
			        "Unplanned downtime is " & IF ( __Chg <= 0, "down ", "up " ) & FORMAT ( ABS ( __Chg ), "0%" )
			            & " on the 12 months before (" & FORMAT ( [Last 12 Months Downtime], "#,##0" ) & " h against "
			            & FORMAT ( [Prior 12 Months Downtime], "#,##0" ) & " h). Alerts repaired early: "
			            & FORMAT ( [Last 12 Months Early Repair], "0%" ) & " against " & FORMAT ( [Prior 12 Months Early Repair], "0%" ) & " the 12 months before."
			    )
		isHidden
```

### Story Next

Report text: what to do next.

```dax
VAR __OnTimeNow = [Last 12 Months PM On-Time]
			VAR __OnTimeBefore = [Prior 12 Months PM On-Time]
			VAR __Overdue = COALESCE ( [Overdue Work Orders], 0 )
			RETURN
			    "PMs finished on time " & IF ( FORMAT ( __OnTimeNow, "0%" ) = FORMAT ( __OnTimeBefore, "0%" ), "held at " & FORMAT ( __OnTimeNow, "0%" ), IF ( __OnTimeNow < __OnTimeBefore, "slipped to ", "rose to " ) & FORMAT ( __OnTimeNow, "0%" ) & " from " & FORMAT ( __OnTimeBefore, "0%" ) )
			        & ". Plan work at the first alert, clear the " & FORMAT ( __Overdue, "0" )
			        & IF ( __Overdue = 1, " overdue order", " overdue orders" ) & ", and plan replacements for equipment near end of life."
		isHidden
```

### Equipment Summary

Report text: the equipment in context with its kind, site, role and criticality. Asks for a pick when more than one piece is in context.

```dax
IF (
			    HASONEVALUE ( DimEquipment[equipment_code] ),
			    VALUES ( DimEquipment[equipment_code] ) & "   ·   " & MAX ( DimEquipment[equipment_name] ) & "   ·   " & MAX ( DimEquipment[equipment_type] )
			        & "   ·   " & MAX ( DimSite[site_name] ) & "   ·   " & MAX ( DimEquipment[standby_role] ) & "   ·   Criticality " & FORMAT ( [Criticality], "0" ),
			    "Pick a piece of equipment"
			)
		isHidden
```

### Suggested Action

Report text, one piece of equipment: what to do with it. Open alert: repair now. 90% or more of design life used: budget a replacement. Two or more unplanned failures: budget a replacement when 75% or more of life is used, otherwise find and fix the cause. Overdue work: clear it. Otherwise watch.

```dax
IF (
			    HASONEVALUE ( DimEquipment[equipment_code] ) && NOT ISEMPTY ( DimEquipment ),
			    VAR __LifeUsed = [Design Life Used %]
			    VAR __LifeText = FORMAT ( __LifeUsed, "0%" ) & " of life used"
			    VAR __Failures = COALESCE ( [Unplanned Failures], 0 )
			    VAR __Overdue = COALESCE ( [Overdue Work Orders], 0 )
			    VAR __OpenA = COALESCE ( [Open Alerts], 0 )
			    VAR __ReplaceAt = [Setting Replace Life %]
			    VAR __WornAt = [Setting Worn Life %]
			    VAR __Repeat = [Setting Repeat Failures]
			    VAR __Risk = [Risk Score]
			    VAR __RiskLimit = [Setting High Risk Score]
			    RETURN
			        SWITCH (
			            TRUE (),
			            __OpenA > 0 && __LifeUsed >= __ReplaceAt, "Repair now, then budget a replacement: " & __LifeText,
			            __OpenA > 0, "Repair now: a condition alert is open",
			            __LifeUsed >= __ReplaceAt, "Budget a replacement: " & __LifeText,
			            __Failures >= __Repeat && __LifeUsed >= __WornAt, "Budget a replacement: " & FORMAT ( __Failures, "0" ) & " failures and " & __LifeText,
			            __Failures >= __Repeat, "Find and fix the cause: " & FORMAT ( __Failures, "0" ) & " unplanned failures",
			            __Overdue > 0, "Clear " & FORMAT ( __Overdue, "0" ) & IF ( __Overdue = 1, " overdue work order", " overdue work orders" ),
			            NOT ISBLANK ( __RiskLimit ) && __Risk >= __RiskLimit, "Plan work to lower its risk: score " & FORMAT ( __Risk, "0" ) & ", limit " & FORMAT ( __RiskLimit, "0" ),
			            __LifeUsed >= __WornAt, "Watch: " & __LifeText & ", plan its replacement",
			            "Watch: keep PMs on schedule"
			        )
			)
		isHidden
```

### Next Step

Report text, one piece of equipment: the suggested action when it calls for work now. Blank for equipment to watch.

```dax
VAR __Action = [Suggested Action]
			RETURN
			    IF ( NOT ISBLANK ( __Action ) && LEFT ( __Action, 6 ) <> "Watch:", __Action )
		isHidden
```

### Action Priority

Risk score for equipment that has a next step, blank otherwise, so the action list shows only that equipment.

```dax
IF ( NOT ISBLANK ( [Next Step] ), [Risk Score] )
		isHidden
```

### Closest Reading

Report text, one piece of equipment: the reading that is closest to its limit.

```dax
IF (
			    HASONEVALUE ( DimEquipment[equipment_code] ),
			    VAR __Scored =
			        CALCULATETABLE (
			            ADDCOLUMNS (
			                SUMMARIZE ( EquipmentMeasure, DimMeasure[measure_key], DimMeasure[measure_name] ),
			                "@Score", [Last 7 Days Drift %]
			            ),
			            REMOVEFILTERS ( DimMeasure )
			        )
			    RETURN
			        MAXX ( TOPN ( 1, __Scored, [@Score], DESC, DimMeasure[measure_key], ASC ), DimMeasure[measure_name] )
			)
		isHidden
```

### Equipment Name

Report text: the name of the one piece of equipment in context, for tooltips.

```dax
SELECTEDVALUE ( DimEquipment[equipment_name] )
		isHidden
```

### Risk Color

Report formatting helper: red at or over its risk limit, amber from the watch score, blue otherwise.

```dax
VAR __Risk = [Risk Score]
			RETURN
			    SWITCH ( TRUE (), ISBLANK ( __Risk ), BLANK (), [High Risk Equipment] > 0, "#F87171", __Risk >= [Setting Watch Score], "#FBBF24", "#60A5FA" )
		isHidden
```

### Outcome Color

Report formatting helper: color for an alert outcome.

```dax
SWITCH (
			    SELECTEDVALUE ( FactAlert[outcome] ),
			    "Ran to failure", "#F87171",
			    "Repaired before failure", "#60A5FA",
			    "Repair planned", "#FBBF24",
			    "Cleared on its own", "#94A3B8",
			    "#CBD5E1"
			)
		isHidden
```

### Priority Color

Report formatting helper: color for a work order priority.

```dax
SWITCH ( SELECTEDVALUE ( DimWorkType[priority_name] ), "High", "#F87171", "Medium", "#FBBF24", "#CBD5E1" )
		isHidden
```

### Overdue Color

Report formatting helper: red when a work order is overdue.

```dax
IF ( NOT ISBLANK ( [Days Overdue] ), "#F87171", "#CBD5E1" )
		isHidden
```

### Drift Color

Report formatting helper: red past the limit, amber from halfway to it.

```dax
VAR __Drift = [Last 7 Days Drift %]
			RETURN
			    SWITCH ( TRUE (), __Drift > 1, "#F87171", __Drift >= 0.5, "#FBBF24", "#CBD5E1" )
		isHidden
```

### Closest Color

Report formatting helper: red when a reading is past its limit, amber from halfway to it.

```dax
VAR __Drift = [Closest to Limit %]
			RETURN
			    SWITCH ( TRUE (), __Drift > 1, "#F87171", __Drift >= 0.5, "#FBBF24", "#CBD5E1" )
		isHidden
```

### Card Alerts

KPI card display of [Alerts]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Alerts] ), "–", FORMAT ( [Alerts], "#,##0" ) )
		isHidden
```

### Card Availability %

KPI card display of [Availability %]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Availability %] ), "–", FORMAT ( [Availability %], "0.0%" ) )
		isHidden
```

### Card Avg Days of Warning

KPI card display of [Avg Days of Warning]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Avg Days of Warning] ), "–", FORMAT ( [Avg Days of Warning], "0" ) )
		isHidden
```

### Card Avg PM Days Late

KPI card display of [Avg PM Days Late]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Avg PM Days Late] ), "–", FORMAT ( [Avg PM Days Late], "0.0" ) )
		isHidden
```

### Card Closest to Limit %

KPI card display of [Closest to Limit %]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Closest to Limit %] ), "–", FORMAT ( [Closest to Limit %], "0%" ) )
		isHidden
```

### Card Cost per Early Repair

KPI card display of [Cost per Early Repair]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Cost per Early Repair] ), "–", FORMAT ( [Cost per Early Repair], "$#,##0" ) )
		isHidden
```

### Card Cost per Run-to-Failure

KPI card display of [Cost per Run-to-Failure]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Cost per Run-to-Failure] ), "–", FORMAT ( [Cost per Run-to-Failure], "$#,##0" ) )
		isHidden
```

### Card Design Life Used %

KPI card display of [Design Life Used %]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Design Life Used %] ), "–", FORMAT ( [Design Life Used %], "0%" ) )
		isHidden
```

### Card Downtime Cost per Hour

KPI card display of [Downtime Cost per Hour]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Downtime Cost per Hour] ), "–", FORMAT ( [Downtime Cost per Hour], "$#,##0" ) )
		isHidden
```

### Card Early Repair %

KPI card display of [Early Repair %]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Early Repair %] ), "–", FORMAT ( [Early Repair %], "0%" ) )
		isHidden
```

### Card Equipment Near End of Life

KPI card display of [Equipment Near End of Life]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Equipment Near End of Life] ), "–", FORMAT ( [Equipment Near End of Life], "#,##0" ) )
		isHidden
```

### Card Equipment Past a Limit

KPI card display of [Equipment Past a Limit]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Equipment Past a Limit] ), "–", FORMAT ( [Equipment Past a Limit], "#,##0" ) )
		isHidden
```

### Card High Risk Equipment

KPI card display of [High Risk Equipment]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [High Risk Equipment] ), "–", FORMAT ( [High Risk Equipment], "#,##0" ) )
		isHidden
```

### Card Last 12 Months Downtime Cost

KPI card display of [Last 12 Months Downtime Cost]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Last 12 Months Downtime Cost] ), "–", FORMAT ( [Last 12 Months Downtime Cost], "$#,##0" ) )
		isHidden
```

### Card MTBF Hours

KPI card display of [MTBF Hours]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [MTBF Hours] ), "–", FORMAT ( [MTBF Hours], "#,##0" ) )
		isHidden
```

### Card MTTR Hours

KPI card display of [MTTR Hours]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [MTTR Hours] ), "–", FORMAT ( [MTTR Hours], "#,##0.0" ) )
		isHidden
```

### Card Maintenance Cost

KPI card display of [Maintenance Cost]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Maintenance Cost] ), "–", FORMAT ( [Maintenance Cost], "$#,##0" ) )
		isHidden
```

### Card Open Alerts

KPI card display of [Open Alerts]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Open Alerts] ), "–", FORMAT ( [Open Alerts], "#,##0" ) )
		isHidden
```

### Card Open Work Orders

KPI card display of [Open Work Orders]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Open Work Orders] ), "–", FORMAT ( [Open Work Orders], "#,##0" ) )
		isHidden
```

### Card Overdue Work Orders

KPI card display of [Overdue Work Orders]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Overdue Work Orders] ), "–", FORMAT ( [Overdue Work Orders], "#,##0" ) )
		isHidden
```

### Card PM On-Time %

KPI card display of [PM On-Time %]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [PM On-Time %] ), "–", FORMAT ( [PM On-Time %], "0.0%" ) )
		isHidden
```

### Card Planned Labor %

KPI card display of [Planned Labor %]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Planned Labor %] ), "–", FORMAT ( [Planned Labor %], "0.0%" ) )
		isHidden
```

### Card Planned Work %

KPI card display of [Planned Work %]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Planned Work %] ), "–", FORMAT ( [Planned Work %], "0.0%" ) )
		isHidden
```

### Card Reactive Cost %

KPI card display of [Reactive Cost %]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Reactive Cost %] ), "–", FORMAT ( [Reactive Cost %], "0.0%" ) )
		isHidden
```

### Card Remaining Life Years

KPI card display of [Remaining Life Years]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Remaining Life Years] ), "–", FORMAT ( [Remaining Life Years], "0.0" ) )
		isHidden
```

### Card Replacement Value

KPI card display of [Replacement Value]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Replacement Value] ), "–", FORMAT ( [Replacement Value], "$#,##0" ) )
		isHidden
```

### Card Risk Score

KPI card display of [Risk Score]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Risk Score] ), "–", FORMAT ( [Risk Score], "0" ) )
		isHidden
```

### Card Unplanned Downtime Hours

KPI card display of [Unplanned Downtime Hours]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Unplanned Downtime Hours] ), "–", FORMAT ( [Unplanned Downtime Hours], "#,##0.0" ) )
		isHidden
```

### Card Unplanned Failures

KPI card display of [Unplanned Failures]: the value as text, or a dash when it is blank.

```dax
IF ( ISBLANK ( [Unplanned Failures] ), "–", FORMAT ( [Unplanned Failures], "#,##0" ) )
		isHidden
```

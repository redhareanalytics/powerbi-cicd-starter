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
    EquipmentSetting ||--o{ DimEquipment : "equipment_code"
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
        string equipment_code "hidden"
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
| date | dateTime | mmm d, yyyy |  | yes | Calendar date and key for the date table. |
| year | int64 | 0 |  |  | Calendar year. |
| quarter | int64 | 0 |  |  | Calendar quarter, 1 to 4. |
| month | int64 | 0 | yes |  | Month number. Sorts month_name. |
| month_name | string |  |  |  | Month name. |
| week_start | dateTime | mmm d, yyyy |  |  | Monday that starts the week. |
| day_name | string |  |  |  | Day of the week. |
| month_start | dateTime | mmm yyyy |  |  | First day of the month, for monthly charts. |

### DimEquipment

Every piece of equipment in the plant, one row each.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| equipment_key | int64 | 0 | yes | yes | Equipment key. |
| equipment_code | string |  | yes |  | Equipment code, such as HS-03. The same code as the barcode in the CMMS. |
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
| in_service_date | dateTime | mmm d, yyyy |  |  | Date it went into service. |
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

The risk limit, criticality and downtime cost in force for each piece of equipment. Reads the values saved from the Settings page. Filters DimEquipment on the equipment code, so a picker on the saved criticality works whether this table is live or imported.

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
| start_date | dateTime | mmm d, yyyy | yes |  | First day in alert. |
| last_date | dateTime | mmm d, yyyy |  |  | Last day in alert. |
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
| start_date | dateTime | mmm d, yyyy | yes |  | Date the downtime started. |
| downtime_hours | decimal | #,##0.0 |  |  | Hours down. |
| is_planned | boolean |  |  |  | True when planned work explains it. |

### FactReadingDay

Daily readings: one row per piece of equipment, reading and day.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| equipment_key | int64 | 0 | yes |  | The piece of equipment. |
| measure_key | int64 | 0 | yes |  | The reading. |
| date | dateTime | mmm d, yyyy | yes |  | Day of the reading. |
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
| created_date | dateTime | mmm d, yyyy | yes |  | Date created. |
| due_date | dateTime | mmm d, yyyy |  |  | Due date. |
| completed_date | dateTime | mmm d, yyyy |  |  | Date completed. |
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

Measures for the whole-plant reliability report.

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
| Cost per Run-to-Failure | _Measures | Condition | $#,##0 | Average repair cost when alerted assets ran to failure. Two alerts can share one repair, so it counts repairs, not alerts. |
| Cost per Early Repair | _Measures | Condition | $#,##0 | Average repair cost when an alert was repaired before failure. It counts repairs, not alerts. |
| Downtime per Run-to-Failure | _Measures | Condition | #,##0.0 | Average downtime hours when alerted assets ran to failure. It counts repairs, not alerts. |
| Downtime per Early Repair | _Measures | Condition | #,##0.0 | Average downtime hours when an alert was repaired before failure. It counts repairs, not alerts. |
| Reading | _Measures | Condition | #,##0.0## | Average reading, for one kind of reading at a time. Blank when several are in context, because their units differ. |
| Normal Reading | _Measures | Condition | #,##0.0## | Normal reading, for one kind of reading at a time. |
| Drift to Limit % | _Measures | Condition | 0% | How far a reading has moved from normal toward its limit, worst in context: 0% is normal, 100% is the limit. Puts every kind of equipment on one scale, whether high or low is bad. A reading past its limit always shows more than 100%. |
| Last 7 Days Reading | _Measures | Condition | #,##0.0## | Average reading over the last 7 days of data, for one kind of reading at a time. |
| Last 7 Days Drift % | _Measures | Condition | 0% | Drift to Limit % over the last 7 days of data, worst in context. |
| Closest to Limit % | _Measures | Condition | 0% | Last 7 Days Drift % of the reading closest to its limit, whichever reading is picked. |
| Equipment Past a Limit | _Measures | Condition | #,##0 | Equipment with at least one reading past its limit over the last 7 days of data. Returns 0 when none are. |
| Work Orders | _Measures | Work Execution | #,##0 | Work orders created in context. Leaves out practice orders, whose title starts with Live demo. |
| Planned Work % | _Measures | Work Execution | 0.0% | Share of work orders that were planned. |
| Planned Labor % | _Measures | Work Execution | 0.0% | Share of labor hours spent on planned work. |
| PMs Completed | _Measures | Work Execution | #,##0 | Completed preventive work orders. |
| PM On-Time % | _Measures | Work Execution | 0.0% | Share of completed preventive work finished by its due date. |
| Avg PM Days Late | _Measures | Work Execution | 0.0 | Average days past due for completed preventive work. |
| Open Work Orders | _Measures | Work Execution | #,##0 | Work orders not yet complete. |
| Overdue Work Orders | _Measures | Work Execution | #,##0 | Open work orders past their due date on the as-of date. Returns 0 when work orders exist but none are overdue. |
| Days Overdue | _Measures | Work Execution | 0 | For one open work order: days past its due date on the as-of date. Blank when not overdue. |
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
| Setting Mid Life % | _Measures | Settings | 0% | Share of design life used that scores 2 for likelihood. |
| Downtime Cost per Hour | _Measures | Settings | $#,##0 | What an hour down costs, highest in context. Saved for the equipment, or for the whole plant. |
| Setting Target | _Measures | Settings |  | Sent to the save function: the one piece in context, ALL when nothing is picked, or SEVERAL, which the function refuses. |
| Setting Target Label | _Measures | Settings |  | Which asset the Settings page will change. |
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
| Job Cost | _Measures | Failures | $#,##0 | Repair cost plus hours down, at each asset's cost of an hour down, for the work orders in context. |
| Failure Hours | _Measures | Failures | #,##0.0 | Hours down booked against the failures in context. |
| Failure Cost | _Measures | Failures | $#,##0 | What failures cost: their repairs plus their hours down, at each asset's cost of an hour down. |
| Failures After a Warning | _Measures | Failures | #,##0 | Failures that an alert came before. |
| Repaired on the Warning | _Measures | Failures | #,##0 | Alerts answered by a repair before the asset failed, counted by repair. |
| Cost After a Warning | _Measures | Failures | $#,##0 | Repairs plus hours down of failures that an alert came before. |
| Cost on the Warning | _Measures | Failures | $#,##0 | Repairs plus hours down of jobs done on the warning. |
| Failures With No Warning | _Measures | Failures | #,##0 | Failures that no alert came before. |
| Average Failure Cost | _Measures | Failures | $#,##0 | Average cost of a failure that came after a warning, repair and hours down. |
| Average Early Cost | _Measures | Failures | $#,##0 | Average cost of a repair done on the warning, repair and hours down. |
| Last 12 Months Failure Cost | _Measures | Failures | $#,##0 | Failure Cost in the 12 months up to the as-of date. |
| Prior 12 Months Failure Cost | _Measures | Failures | $#,##0 | Failure Cost in the 12 months before that. |
| Waiting Alerts | _Measures | Condition | #,##0 | Open alerts with no repair order. A practice order, whose title starts with Live demo, doesn't count as one. |
| Pieces Waiting | _Measures | Condition | #,##0 | Assets past a limit with no repair order. Returns 0 when there is none. |
| Is Waiting | _Measures | Condition | 0 | Report helper: 1 for an asset past a limit with no repair order. |
| Planned Alerts | _Measures | Condition | #,##0 | Open alerts with a repair order. |
| Drift Now | _Measures | Condition | 0% | Drift to Limit % on the last day of data, or over the last 7 days when that day has no reading. |
| Shown Reading Key | _Measures | Condition | 0 | Report helper, one asset: the reading to show. The one picked, else the open alert furthest past its limit, else the reading closest to its limit. |
| Shown Reading | _Measures | Condition | #,##0.0## | The reading a page shows for one asset, averaged over the days in context. |
| Shown Limit | _Measures | Condition | #,##0.0## | The limit in force for the reading a page shows. |
| Shown Limit Line | _Measures | Condition | #,##0.0## | Shown Limit on days that have a reading, for the chart. |
| Shown Normal | _Measures | Condition | #,##0.0## | The normal value of the reading a page shows. |
| Shown Reading Past Limit | _Measures | Condition | #,##0.0## | Shown Reading on days it is past the limit in force, blank on other days, for the chart. |
| Reading Now | _Measures | Condition | #,##0.0## | The reading a page shows, on the last day of data. |
| Reading Name | _Measures | Story |  | Report text: the name of the reading a page shows. |
| Reading Format | _Measures | Story |  | Report helper: how many decimals the reading needs. |
| Reading Unit | _Measures | Story |  | Report text: the unit, with its leading space. |
| Reading Now Text | _Measures | Story |  | Report text: the reading now, with its unit. |
| Reading Limit Text | _Measures | Story |  | Report text: the limit in force, with no unit. |
| Days Past Limit | _Measures | Condition | 0 | Days since the reading a page shows went past its limit. 0 on the first day, blank when it isn't past it. |
| Days Past Text | _Measures | Story |  | Report text: days past the limit, or Today. |
| Last Failure Cost | _Measures | Failures | $#,##0 | What the most recent failure cost, repair and hours down. |
| Last Warned Failure Cost | _Measures | Failures | $#,##0 | What the most recent failure after a warning cost, repair and hours down. |
| Last Warned Failure Order | _Measures | Failures | 0 | Report helper: work order of the most recent failure after a warning. |
| Last Early Cost | _Measures | Failures | $#,##0 | What the most recent repair on the warning cost, repair and hours down. |
| Last Warned Failure Year | _Measures | Failures | 0 | Report helper: year of the most recent failure after a warning. |
| Last Warned Failure Day | _Measures | Failures | 0 | Report helper: days from the alert to that failure. |
| Last Failure Text | _Measures | Story |  | Report text: what the asset's last failure cost. |
| Waiting Rank | _Measures | Condition | 0 | Report helper: sorts assets that wait on a repair order, most critical first, then longest past its limit. |
| Top Waiting | _Measures | Condition |  | Report helper: the asset to act on first. |
| Summary Start | _Measures | Story |  | Report text: the headline, before the amount. |
| Summary Amount | _Measures | Story |  | Report text: the amount in the headline. |
| Summary End | _Measures | Story |  | Report text: the headline, after the amount. |
| Data Through | _Measures | Story |  | Report text: the last day of data. |
| Header Line | _Measures | Story |  | Report text: the plant and the last day of data. |
| Failure Cost Before | _Measures | Story |  | Report text: last year's cost of failures, for comparison. |
| Failures Before | _Measures | Story |  | Report text: last year's failures, for comparison. |
| Failures This Year | _Measures | Failures | #,##0 | Unplanned Failures in the 12 months up to the as-of date. Returns 0 when there are none. |
| Warnings Repaired Text | _Measures | Story |  | Report text: warnings repaired in time, of all that ended, over the last 12 months. |
| Warnings Repaired Before | _Measures | Story |  | Report text: the same for the 12 months before. |
| Waiting Row Color | _Measures | Formatting |  | Report formatting helper: tints the asset to act on first. |
| Attention Color | _Measures | Formatting |  | Report formatting helper: red, for figures that need someone. |
| Step One | _Measures | Story |  | Report text: the first thing to look into, the asset at the top of the list. |
| Step One Worth | _Measures | Story |  | Report text: what that asset's failures cost. |
| Step One Label | _Measures | Story |  | Report text: its failures and whether they share a cause. |
| Step Two | _Measures | Story |  | Report text: the second thing to look into, the costliest problem that came back. |
| Step Two Worth | _Measures | Story |  | Report text: what that problem cost. |
| Step Two Label | _Measures | Story |  | Report text: how often it came back, and on how many assets. |
| Step Three | _Measures | Story |  | Report text: the third thing to look into, another asset that keeps failing for one cause. |
| Step Three Worth | _Measures | Story |  | Report text: what that asset's failures cost. |
| Step Three Label | _Measures | Story |  | Report text: its cause, and how often it came back. |
| Trend Title | _Measures | Story |  | Report text: what failures cost in a year, against the year before. |
| Failure Cost 3 Months | _Measures | Failures | $#,##0 | Failure Cost over three months that end on the as-of day of the month in context. Shows for every third month back from the last day of data, so the bars are whole and the last four make a year. |
| Trend Color | _Measures | Formatting |  | Report formatting helper: ink for the last year, sand before it. |
| Year Failed After a Warning | _Measures | Failures | #,##0 | Failures After a Warning in the year ending on the as-of day. |
| Year Failed With No Warning | _Measures | Failures | #,##0 | Failures With No Warning in the year ending on the as-of day. |
| Year Repaired on the Warning | _Measures | Failures | #,##0 | Repaired on the Warning in the year ending on the as-of day. |
| Failure Labor % | _Measures | Work Execution | 0% | Share of labor hours spent on failures. |
| Year Failure Labor % | _Measures | Work Execution | 0% | Failure Labor % in the year ending on the as-of day. |
| Year Color | _Measures | Formatting |  | Report formatting helper: ink for the last year, sand before it. |
| Years Note | _Measures | Story |  | Report text: what a year means on the chart. |
| Failures Ratio | _Measures | Story |  | Report text: the amount in the headline. |
| Failures Start | _Measures | Story |  | Report text: the headline, before the amount. |
| Failures End | _Measures | Story |  | Report text: the causes behind that problem. |
| Average Warning Days | _Measures | Failures | 0 | Average days from the first alert to the failure, counted by failure. |
| Failures Detail | _Measures | Story |  | Report text: how much warning the failures gave. |
| Failures Subtitle | _Measures | Story |  | Report text: failures and what they cost. |
| Average Repair Part | _Measures | Failures | $#,##0 | Average repair cost of one job, by how the warning ended. |
| Average Down Part | _Measures | Failures | $#,##0 | Average cost of the hours down on one job, by how the warning ended. |
| Two Prices Note | _Measures | Story |  | Report text: both averages. |
| Early Title | _Measures | Story |  | Report text: whether more warnings are being answered in time. |
| Cause Equipment | _Measures | Story |  | Report text: the kinds of asset a cause has failed. |
| Alert Came First | _Measures | Story |  | Report text: how often an alert came before this cause of failure. |
| No Warning Color | _Measures | Formatting |  | Report formatting helper: red for a cause that no alert has come before. |
| Failure Cost Bar | _Measures | Failures | $#,##0 | Failure Cost again, for the bar beside it. |
| Causes Title | _Measures | Story |  | Report text: which causes come with no warning. |
| Work Start | _Measures | Story |  | Report text: repairs opened last week. |
| Work End | _Measures | Story |  | Report text: the headline about overdue work. |
| Work Detail | _Measures | Story |  | Report text: the job that is latest. |
| Open Orders | _Measures | Work Execution | #,##0 | Work orders not yet complete. Returns 0 when there are none. |
| Overdue Orders | _Measures | Work Execution | #,##0 | Open work orders past their due date. Returns 0 when there are none. |
| Open Orders Note | _Measures | Story |  | Report text: what the open orders are. |
| Overdue Note | _Measures | Story |  | Report text: how urgent the overdue orders are. |
| PM On Time Before | _Measures | Story |  | Report text: last year's share of preventive work done on time. |
| PM On Time Now | _Measures | Work Execution | 0% | Share of preventive work done by its due date over the last 12 months. |
| Order Sort | _Measures | Work Execution | 0 | Report helper: open orders, high priority first, then longest overdue, then soonest due. |
| Late Text | _Measures | Story |  | Report text: how late an open order is. |
| Labor Title | _Measures | Story |  | Report text: whether failures take less of the crew's time. |
| Life End Year | _Measures | Asset Management | 0 | Year the design life of one asset ends. |
| Life End Text | _Measures | Story |  | Report text: the month the design life ends. |
| Is Due | _Measures | Asset Management | 0 | Report helper: 1 when the design life ends by the end of next year. |
| Pieces Due | _Measures | Asset Management | #,##0 | Assets whose design life ends by the end of next year. |
| Cost Due | _Measures | Asset Management | $#,##0 | Cost to replace the assets whose design life ends by the end of next year. |
| Replacement Cost by Year | _Measures | Asset Management | $#,##0 | Cost to replace the assets whose design life ends in the year on the axis. The current year includes everything already past it. |
| Pieces by Year | _Measures | Asset Management | #,##0 | Assets in Replacement Cost by Year. |
| Peak Title | _Measures | Story |  | Report text: the year with the most to replace. |
| Peak Color | _Measures | Formatting |  | Report formatting helper: ink for the year with the most to replace. |
| Replace Note | _Measures | Story |  | Report text: what the first bar holds. |
| Cause Text | _Measures | Story |  | Report text: why an asset has failed. |
| Worse Than New Color | _Measures | Formatting |  | Report formatting helper: red when an asset's failures have cost more than a new one. |
| Risk Ink | _Measures | Formatting |  | Report formatting helper: red at or over the risk limit. |
| Replace Pick | _Measures | Asset Management |  | Report helper: the asset due for replacement whose failures cost more than a new one, two or more times for the same cause, costliest first. |
| Replace Start | _Measures | Story |  | Report text: the headline, before the amount. |
| Replace Amount | _Measures | Story |  | Report text: the amount in the headline. |
| Replace End | _Measures | Story |  | Report text: the headline, after the amount. |
| Replace Detail | _Measures | Story |  | Report text: why a new one alone may not help. |
| Due Title | _Measures | Story |  | Report text: how many assets are due. |
| Due Note | _Measures | Story |  | Report text: what they cost. |
| Equipment Title | _Measures | Story |  | Report text: the name of the asset in context. |
| Equipment Line | _Measures | Story |  | Report text: code, type, site, role and criticality. |
| Equipment Headline | _Measures | Story |  | Report text: how often one asset failed, and what it cost. |
| Equipment Detail | _Measures | Story |  | Report text: whether its failures share a cause, and whether one came soon after a service. |
| Reading Label | _Measures | Story |  | Report text: the label over the reading now. |
| Reading Note | _Measures | Story |  | Report text: the limit and the normal value. |
| Reading Color | _Measures | Formatting |  | Report formatting helper: red past the limit. |
| Drift Now Shown | _Measures | Condition | 0% | Drift Now for the reading a page shows. |
| Days Past Value | _Measures | Story |  | Report text: days past the limit, or a dash. |
| Days Past Note | _Measures | Story |  | Report text: how many days it took to fail before. |
| Order Value | _Measures | Story |  | Report text: whether a repair order is open. |
| Order Note | _Measures | Story |  | Report text: about that order. |
| Order Color | _Measures | Formatting |  | Report formatting helper: red when an alert has no order. |
| Replace Text | _Measures | Story |  | Report text: what a new one costs. |
| Chart Title | _Measures | Story |  | Report text: what the reading chart shows. |
| Chart Note | _Measures | Story |  | Report text: the unit of the chart. |
| Order Day Text | _Measures | Story |  | Report text, one alert: how fast a repair order went in. |
| What Happened | _Measures | Story |  | Report text, one alert: how it ended. |
| Warning Cost | _Measures | Failures | $#,##0 | What one warning ended up costing, repair and hours down. Blank while it is open. |
| Warning Repair | _Measures | Failures | $#,##0 | What the repair for one warning cost. Blank while it is open. |
| Warning Hours | _Measures | Failures | #,##0.0 | Hours down for one warning. Blank while it is open. |
| Warning Cost Bar | _Measures | Failures | $#,##0 | Warning Cost again, for the bar beside it. |
| Warning Color | _Measures | Formatting |  | Report formatting helper: red for a warning that ended in failure or has no order yet. |
| Hour Down Note | _Measures | Story |  | Report text: the cost of an hour down used on the page. |
| Order Cost | _Measures | Work Execution | $#,##0 | For work order tables: cost of the work orders in context. Blank for practice orders. |
| Hour Down Text | _Measures | Story |  | Report text: the cost of an hour down, or a range when assets differ. |
| Alert Limit Text | _Measures | Story |  | Report text, one asset: the reading a page shows and its limit. |
| Effect Year Note | _Measures | Story |  | Report text: what the last 12 months' cost is made of. |
| Effect Failure Note | _Measures | Story |  | Report text: what the average failure is made of. |
| Effect Early Note | _Measures | Story |  | Report text: what the average early repair is made of. |
| Order Number | _Measures | Story |  | Report text: the order number, written as Atlas writes it for orders that came from there. The load adds 1,000,000 to those, so they can't clash with the sample orders. |
| Failure Causes | _Measures | Failures | #,##0 | Different causes behind the failures in context. |
| Failed Pieces | _Measures | Failures | #,##0 | Assets with at least one failure in context. |
| Repeat Pieces | _Measures | Failures | #,##0 | Assets flagged by the repeat rule. Returns 0 when there is none. |
| Repeat Cost | _Measures | Failures | $#,##0 | What the assets flagged by the repeat rule cost in failures. |
| Repeat Share | _Measures | Failures | 0% | Share of the cost of failures that comes from assets flagged by the repeat rule. |
| Repeat Score | _Measures | Failures | 0 | Report helper: sorts flagged assets by failures times criticality, and by the higher cost in a tie. |
| Top Repeat | _Measures | Failures |  | Report helper: the flagged asset that comes first. |
| Is Top Repeat | _Measures | Failures | 0 | Report helper: 1 for the six assets at the top of the repeat list. |
| Repeat Row Color | _Measures | Formatting |  | Report formatting helper: tints the asset that comes first. |
| Repeat Cost Color | _Measures | Formatting |  | Report formatting helper: red for the asset that comes first. |
| Repeat Title | _Measures | Story |  | Report text: how many assets the repeat rule flags, and how many of them the list shows. Counts past the list's own six-row filter. |
| Failure Dots | _Measures | Story |  | Report picture: one dot for each failure over the three years that end on the last day of data. |
| Week Label | _Measures | Story |  | Report text: the seven days that end on the last day of data. |
| Week Failures | _Measures | Failures | #,##0 | Failures in the last seven days of data. Returns 0 when there are none. |
| Week Failures Note | _Measures | Story |  | Report text: the day of the last failure. |
| Week Repairs | _Measures | Work Execution | #,##0 | Repair orders opened in the last seven days of data. Leaves out preventive work. |
| Week Repairs Note | _Measures | Story |  | Report text: the repair opened last week, when there is one. |
| Week Opened | _Measures | Work Execution | #,##0 | Work orders opened in the last seven days of data. |
| Week Closed | _Measures | Work Execution | #,##0 | Work orders finished in the last seven days of data. |
| Week Closed Note | _Measures | Story |  | Report text: work orders opened in the same week. |
| Cause Pattern | _Measures | Story |  | Report text: whether the failures in context share a cause. |
| Failure Count | _Measures | Failures | #,##0 | Unplanned Failures, with 0 when there are none. |
| Failure Count Note | _Measures | Story |  | Report text: the day of the last failure. |
| Failure Cost Shown | _Measures | Failures | $#,##0 | Failure Cost, with 0 when there are no failures. |
| Repair Part Note | _Measures | Story |  | Report text: how much of the cost of failures is repairs. |
| Failure Hours Shown | _Measures | Failures | #,##0.0 | Failure Hours, with 0 when there are none. |
| Failure Hours Note | _Measures | Story |  | Report text: what an hour down costs here. |
| Service Before | _Measures | Work Execution | mmm d, yyyy | For one failure: the day the last preventive job before it was finished. |
| Service Gap | _Measures | Work Execution | 0 | For one failure: days from the last preventive job to the failure. |
| Service Text | _Measures | Story |  | Report text, one failure: the last service before it, and how long before. |
| Failure Cost 3 Months Label | _Measures | Failures | $#,##0;; | Failure Cost 3 Months, with no label on a bar that is 0. |
| Year Failures | _Measures | Failures | #,##0 | Failures in the year ending on the as-of day. |
| Week Change | _Measures | Story |  | Report text, one repair order: whether it was opened or closed last week. |
| Setting Not Offered | _Measures | Settings |  | Report helper: an empty value for the settings this page no longer shows, so a save leaves them as they are. |
| Cost per Failure | _Measures | Failures | $#,##0 | Average cost of a failure, repair and hours down. |
| Cost per Failure Note | _Measures | Story |  | Report text: what the average is made of. |
| Top Repeat Label | _Measures | Story |  | Report text: the asset that failed most. |
| Top Repeat Cost | _Measures | Failures | $#,##0 | What the failures of the asset that failed most cost. |
| Top Repeat Note | _Measures | Story |  | Report text: how much of that is repairs. |
| Changed By Name | _Measures | Story |  | Report text, one saved change: who saved it, as a first name. The page never shows an email address. |
| Repeat Rule | _Measures | Failures | 0 | Failures it takes before an asset is flagged. Saved on the Settings page; 2 to start with. |
| Repeat Rule Text | _Measures | Story |  | Report text: the repeat rule in words. |
| Attention Score | _Measures | Failures | 0 | Failures times criticality, for an asset flagged by the repeat rule. The list is in this order. |
| Piece Target | _Measures | Settings |  | The asset the Settings page will change. NONE makes the save ask for one. |
| Plant Target | _Measures | Settings |  | Report helper: the code the save uses for the whole plant. |
| Criticality Label | _Measures | Settings |  | Report text: the box for criticality, with the value in force. |
| Repeat Rule Label | _Measures | Settings |  | Report text: the box for the repeat rule, with the value in force. |
| Hour Cost Label | _Measures | Settings |  | Report text: the box for the cost of an hour down, with the value in force. |
| Third Asset | _Measures | Story |  | Report helper: the asset behind Step Three. |
| Top Problem | _Measures | Story |  | Report helper: the problem behind Step Two. |
| Look 1 Equipment Title | _Measures | Summary links |  | Report helper: Equipment Title for item 1 under What to look into. |
| Look 1 Equipment Line | _Measures | Summary links |  | Report helper: Equipment Line for item 1 under What to look into. |
| Look 1 Equipment Headline | _Measures | Summary links |  | Report helper: Equipment Headline for item 1 under What to look into. |
| Look 1 Equipment Detail | _Measures | Summary links |  | Report helper: Equipment Detail for item 1 under What to look into. |
| Look 1 Failure Count | _Measures | Summary links | #,##0 | Report helper: Failure Count for item 1 under What to look into. |
| Look 1 Failure Count Note | _Measures | Summary links |  | Report helper: Failure Count Note for item 1 under What to look into. |
| Look 1 Failure Cost Shown | _Measures | Summary links | $#,##0 | Report helper: Failure Cost Shown for item 1 under What to look into. |
| Look 1 Repair Part Note | _Measures | Summary links |  | Report helper: Repair Part Note for item 1 under What to look into. |
| Look 1 Failure Hours Shown | _Measures | Summary links | #,##0.0 | Report helper: Failure Hours Shown for item 1 under What to look into. |
| Look 1 Failure Hours Note | _Measures | Summary links |  | Report helper: Failure Hours Note for item 1 under What to look into. |
| Look 1 Life End Text | _Measures | Summary links |  | Report helper: Life End Text for item 1 under What to look into. |
| Look 1 Replace Text | _Measures | Summary links |  | Report helper: Replace Text for item 1 under What to look into. |
| Look 1 Service Text | _Measures | Summary links |  | Report helper: Service Text for item 1 under What to look into. |
| Look 1 Failure Hours | _Measures | Summary links | #,##0.0 | Report helper: Failure Hours for item 1 under What to look into. |
| Look 1 Failure Cost | _Measures | Summary links | $#,##0 | Report helper: Failure Cost for item 1 under What to look into. |
| Look 1 Failure Cost Bar | _Measures | Summary links | $#,##0 | Report helper: Failure Cost Bar for item 1 under What to look into. |
| Look 1 Unplanned Failures | _Measures | Summary links | #,##0 | Report helper: Unplanned Failures for item 1 under What to look into. |
| Look 1 Failure Cost 3 Months Label | _Measures | Summary links | $#,##0;; | Report helper: Failure Cost 3 Months Label for item 1 under What to look into. |
| Look 1 Order Number | _Measures | Summary links |  | Report helper: Order Number for item 1 under What to look into. |
| Look 1 Order Cost | _Measures | Summary links | $#,##0 | Report helper: Order Cost for item 1 under What to look into. |
| Look 2 Unplanned Failures | _Measures | Summary links | #,##0 | Report helper: Unplanned Failures for item 2 under What to look into. |
| Look 2 Failure Hours | _Measures | Summary links | #,##0.0 | Report helper: Failure Hours for item 2 under What to look into. |
| Look 2 Failure Cost | _Measures | Summary links | $#,##0 | Report helper: Failure Cost for item 2 under What to look into. |
| Look 2 Failure Cost Bar | _Measures | Summary links | $#,##0 | Report helper: Failure Cost Bar for item 2 under What to look into. |
| Look 2 Year Failures | _Measures | Summary links | #,##0 | Report helper: Year Failures for item 2 under What to look into. |
| Look 3 Equipment Title | _Measures | Summary links |  | Report helper: Equipment Title for item 3 under What to look into. |
| Look 3 Equipment Line | _Measures | Summary links |  | Report helper: Equipment Line for item 3 under What to look into. |
| Look 3 Equipment Headline | _Measures | Summary links |  | Report helper: Equipment Headline for item 3 under What to look into. |
| Look 3 Equipment Detail | _Measures | Summary links |  | Report helper: Equipment Detail for item 3 under What to look into. |
| Look 3 Failure Count | _Measures | Summary links | #,##0 | Report helper: Failure Count for item 3 under What to look into. |
| Look 3 Failure Count Note | _Measures | Summary links |  | Report helper: Failure Count Note for item 3 under What to look into. |
| Look 3 Failure Cost Shown | _Measures | Summary links | $#,##0 | Report helper: Failure Cost Shown for item 3 under What to look into. |
| Look 3 Repair Part Note | _Measures | Summary links |  | Report helper: Repair Part Note for item 3 under What to look into. |
| Look 3 Failure Hours Shown | _Measures | Summary links | #,##0.0 | Report helper: Failure Hours Shown for item 3 under What to look into. |
| Look 3 Failure Hours Note | _Measures | Summary links |  | Report helper: Failure Hours Note for item 3 under What to look into. |
| Look 3 Life End Text | _Measures | Summary links |  | Report helper: Life End Text for item 3 under What to look into. |
| Look 3 Replace Text | _Measures | Summary links |  | Report helper: Replace Text for item 3 under What to look into. |
| Look 3 Service Text | _Measures | Summary links |  | Report helper: Service Text for item 3 under What to look into. |
| Look 3 Failure Hours | _Measures | Summary links | #,##0.0 | Report helper: Failure Hours for item 3 under What to look into. |
| Look 3 Failure Cost | _Measures | Summary links | $#,##0 | Report helper: Failure Cost for item 3 under What to look into. |
| Look 3 Failure Cost Bar | _Measures | Summary links | $#,##0 | Report helper: Failure Cost Bar for item 3 under What to look into. |
| Look 3 Unplanned Failures | _Measures | Summary links | #,##0 | Report helper: Unplanned Failures for item 3 under What to look into. |
| Look 3 Failure Cost 3 Months Label | _Measures | Summary links | $#,##0;; | Report helper: Failure Cost 3 Months Label for item 3 under What to look into. |
| Look 3 Order Number | _Measures | Summary links |  | Report helper: Order Number for item 3 under What to look into. |
| Look 3 Order Cost | _Measures | Summary links | $#,##0 | Report helper: Order Cost for item 3 under What to look into. |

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

Average repair cost when alerted assets ran to failure. Two alerts can share one repair, so it counts repairs, not alerts.

```dax
CALCULATE ( DIVIDE ( [Alert Work Order Cost], DISTINCTCOUNT ( FactAlert[work_order_id] ) ), FactAlert[outcome] = "Ran to failure" )
```

### Cost per Early Repair

Average repair cost when an alert was repaired before failure. It counts repairs, not alerts.

```dax
CALCULATE ( DIVIDE ( [Alert Work Order Cost], DISTINCTCOUNT ( FactAlert[work_order_id] ) ), FactAlert[outcome] = "Repaired before failure" )
```

### Downtime per Run-to-Failure

Average downtime hours when alerted assets ran to failure. It counts repairs, not alerts.

```dax
CALCULATE ( DIVIDE ( [Alert Downtime Hours], DISTINCTCOUNT ( FactAlert[work_order_id] ) ), FactAlert[outcome] = "Ran to failure" )
```

### Downtime per Early Repair

Average downtime hours when an alert was repaired before failure. It counts repairs, not alerts.

```dax
CALCULATE ( DIVIDE ( [Alert Downtime Hours], DISTINCTCOUNT ( FactAlert[work_order_id] ) ), FactAlert[outcome] = "Repaired before failure" )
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

Work orders created in context. Leaves out practice orders, whose title starts with Live demo.

```dax
CALCULATE ( COUNTROWS ( FactWorkOrder ), KEEPFILTERS ( FILTER ( ALL ( FactWorkOrder[title] ), LEFT ( FactWorkOrder[title], 9 ) <> "Live demo" ) ) )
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

Which asset the Settings page will change.

```dax
VAR __Target = [Setting Target]
			RETURN
			    SWITCH (
			        __Target,
			        "ALL", "Changing the whole plant. Click a row to change just that asset.",
			        "SEVERAL", "Pick one asset, or clear the selection.",
			        "Changing " & __Target & " only."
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

### Job Cost

Repair cost plus hours down, at each asset's cost of an hour down, for the work orders in context.

```dax
SUMX (
			    VALUES ( DimEquipment[equipment_code] ),
			    [Maintenance Cost] + COALESCE ( CALCULATE ( [Downtime Hours], TREATAS ( VALUES ( FactWorkOrder[work_order_id] ), FactDowntime[work_order_id] ), REMOVEFILTERS ( DimDate ) ), 0 ) * [Downtime Cost per Hour]
			)
```

### Failure Hours

Hours down booked against the failures in context.

```dax
CALCULATE ( [Unplanned Downtime Hours], TREATAS ( VALUES ( FactWorkOrder[work_order_id] ), FactDowntime[work_order_id] ), REMOVEFILTERS ( DimDate ) )
```

### Failure Cost

What failures cost: their repairs plus their hours down, at each asset's cost of an hour down.

```dax
IF ( [Unplanned Failures] > 0, SUMX ( VALUES ( DimEquipment[equipment_code] ), [Unplanned Cost] + COALESCE ( [Failure Hours], 0 ) * [Downtime Cost per Hour] ) )
```

### Failures After a Warning

Failures that an alert came before.

```dax
VAR __Ids =
			    CALCULATETABLE (
			        VALUES ( FactAlert[work_order_id] ),
			        FactAlert[outcome] = "Ran to failure",
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( DimMeasure )
			    )
			RETURN
			    CALCULATE ( [Work Orders], KEEPFILTERS ( TREATAS ( __Ids, FactWorkOrder[work_order_id] ) ) )
```

### Repaired on the Warning

Alerts answered by a repair before the asset failed, counted by repair.

```dax
VAR __Ids =
			    CALCULATETABLE (
			        VALUES ( FactAlert[work_order_id] ),
			        FactAlert[outcome] = "Repaired before failure",
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( DimMeasure )
			    )
			RETURN
			    CALCULATE ( [Work Orders], KEEPFILTERS ( TREATAS ( __Ids, FactWorkOrder[work_order_id] ) ) )
```

### Cost After a Warning

Repairs plus hours down of failures that an alert came before.

```dax
VAR __Ids =
			    CALCULATETABLE (
			        VALUES ( FactAlert[work_order_id] ),
			        FactAlert[outcome] = "Ran to failure",
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( DimMeasure )
			    )
			RETURN
			    CALCULATE ( [Job Cost], KEEPFILTERS ( TREATAS ( __Ids, FactWorkOrder[work_order_id] ) ) )
```

### Cost on the Warning

Repairs plus hours down of jobs done on the warning.

```dax
VAR __Ids =
			    CALCULATETABLE (
			        VALUES ( FactAlert[work_order_id] ),
			        FactAlert[outcome] = "Repaired before failure",
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( DimMeasure )
			    )
			RETURN
			    CALCULATE ( [Job Cost], KEEPFILTERS ( TREATAS ( __Ids, FactWorkOrder[work_order_id] ) ) )
```

### Failures With No Warning

Failures that no alert came before.

```dax
VAR __Rest = COALESCE ( [Unplanned Failures], 0 ) - COALESCE ( [Failures After a Warning], 0 )
			RETURN
			    IF ( __Rest > 0, __Rest )
```

### Average Failure Cost

Average cost of a failure that came after a warning, repair and hours down.

```dax
DIVIDE ( [Cost After a Warning], [Failures After a Warning] )
```

### Average Early Cost

Average cost of a repair done on the warning, repair and hours down.

```dax
DIVIDE ( [Cost on the Warning], [Repaired on the Warning] )
```

### Last 12 Months Failure Cost

Failure Cost in the 12 months up to the as-of date.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [Failure Cost], DATESINPERIOD ( DimDate[date], __AsOf, -12, MONTH ) )
```

### Prior 12 Months Failure Cost

Failure Cost in the 12 months before that.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    CALCULATE ( [Failure Cost], DATESINPERIOD ( DimDate[date], EDATE ( __AsOf, -12 ), -12, MONTH ) )
```

### Waiting Alerts

Open alerts with no repair order. A practice order, whose title starts with Live demo, doesn't count as one.

```dax
VAR __Practice =
			    CALCULATETABLE (
			        VALUES ( FactWorkOrder[work_order_id] ),
			        FILTER ( ALL ( FactWorkOrder[title] ), LEFT ( FactWorkOrder[title], 9 ) = "Live demo" ),
			        REMOVEFILTERS ( DimDate )
			    )
			RETURN
			    CALCULATE (
			        [Alerts],
			        FactAlert[is_open] = TRUE (),
			        FILTER ( VALUES ( FactAlert[work_order_id] ), ISBLANK ( FactAlert[work_order_id] ) || FactAlert[work_order_id] IN __Practice ),
			        REMOVEFILTERS ( DimDate )
			    )
```

### Pieces Waiting

Assets past a limit with no repair order. Returns 0 when there is none.

```dax
COALESCE ( COUNTROWS ( FILTER ( VALUES ( DimEquipment[equipment_code] ), [Waiting Alerts] > 0 ) ), 0 )
```

### Is Waiting

Report helper: 1 for an asset past a limit with no repair order.

```dax
IF ( [Waiting Alerts] > 0, 1 )
```

### Planned Alerts

Open alerts with a repair order.

```dax
VAR __Rest = CALCULATE ( [Open Alerts], REMOVEFILTERS ( DimDate ) ) - COALESCE ( [Waiting Alerts], 0 )
			RETURN
			    IF ( __Rest > 0, __Rest )
```

### Drift Now

Drift to Limit % on the last day of data, or over the last 7 days when that day has no reading.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    COALESCE (
			        CALCULATE ( [Drift to Limit %], REMOVEFILTERS ( DimDate ), DimDate[date] = __AsOf ),
			        CALCULATE ( [Last 7 Days Drift %], REMOVEFILTERS ( DimDate ) )
			    )
```

### Shown Reading Key

Report helper, one asset: the reading to show. The one picked, else the open alert furthest past its limit, else the reading closest to its limit.

```dax
IF (
			    HASONEVALUE ( DimEquipment[equipment_code] ),
			    VAR __Picked = IF ( ISFILTERED ( DimMeasure[measure_name] ) && HASONEVALUE ( DimMeasure[measure_name] ) && NOT ISEMPTY ( EquipmentMeasure ), MAX ( DimMeasure[measure_key] ) )
			    VAR __Open =
			        CALCULATETABLE (
			            ADDCOLUMNS ( SUMMARIZE ( FactAlert, DimMeasure[measure_key] ), "@Drift", [Drift Now] ),
			            FactAlert[is_open] = TRUE (),
			            REMOVEFILTERS ( DimDate ),
			            REMOVEFILTERS ( DimMeasure )
			        )
			    VAR __Any =
			        CALCULATETABLE (
			            ADDCOLUMNS ( SUMMARIZE ( EquipmentMeasure, DimMeasure[measure_key] ), "@Drift", [Drift Now] ),
			            REMOVEFILTERS ( DimMeasure )
			        )
			    RETURN
			        COALESCE (
			            __Picked,
			            MAXX ( TOPN ( 1, __Open, [@Drift], DESC, DimMeasure[measure_key], ASC ), DimMeasure[measure_key] ),
			            MAXX ( TOPN ( 1, __Any, [@Drift], DESC, DimMeasure[measure_key], ASC ), DimMeasure[measure_key] )
			        )
			)
```

### Shown Reading

The reading a page shows for one asset, averaged over the days in context.

```dax
VAR __Key = [Shown Reading Key]
			RETURN
			    IF ( NOT ISBLANK ( __Key ), CALCULATE ( AVERAGE ( FactReadingDay[avg_value] ), REMOVEFILTERS ( DimMeasure ), DimMeasure[measure_key] = __Key ) )
```

### Shown Limit

The limit in force for the reading a page shows.

```dax
VAR __Key = [Shown Reading Key]
			RETURN
			    IF ( NOT ISBLANK ( __Key ), CALCULATE ( [Reading Limit Now], REMOVEFILTERS ( DimMeasure ), DimMeasure[measure_key] = __Key ) )
```

### Shown Limit Line

Shown Limit on days that have a reading, for the chart.

```dax
IF ( NOT ISBLANK ( [Shown Reading] ), [Shown Limit] )
```

### Shown Normal

The normal value of the reading a page shows.

```dax
VAR __Key = [Shown Reading Key]
			RETURN
			    IF ( NOT ISBLANK ( __Key ), CALCULATE ( [Normal Reading], REMOVEFILTERS ( DimMeasure ), DimMeasure[measure_key] = __Key ) )
```

### Shown Reading Past Limit

Shown Reading on days it is past the limit in force, blank on other days, for the chart.

```dax
VAR __Value = [Shown Reading]
			VAR __Limit = [Shown Limit]
			VAR __Key = [Shown Reading Key]
			VAR __Low = CALCULATE ( MAX ( DimMeasure[bad_side] ), REMOVEFILTERS ( DimMeasure ), DimMeasure[measure_key] = __Key ) = "Low"
			RETURN
			    IF ( NOT ISBLANK ( __Value ) && IF ( __Low, __Value < __Limit, __Value > __Limit ), __Value )
```

### Reading Now

The reading a page shows, on the last day of data.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    COALESCE (
			        CALCULATE ( [Shown Reading], REMOVEFILTERS ( DimDate ), DimDate[date] = __AsOf ),
			        CALCULATE ( [Shown Reading], REMOVEFILTERS ( DimDate ), DATESINPERIOD ( DimDate[date], __AsOf, -7, DAY ) )
			    )
```

### Reading Name

Report text: the name of the reading a page shows.

```dax
VAR __Key = [Shown Reading Key]
			VAR __Name = CALCULATE ( MAX ( DimMeasure[measure_name] ), REMOVEFILTERS ( DimMeasure ), DimMeasure[measure_key] = __Key )
			VAR __Comma = SEARCH ( ",", __Name, 1, 0 )
			RETURN
			    IF ( NOT ISBLANK ( __Key ), IF ( __Comma > 0, LEFT ( __Name, __Comma - 1 ), __Name ) )
		isHidden
```

### Reading Format

Report helper: how many decimals the reading needs.

```dax
IF ( ABS ( [Shown Limit] ) < 1, "#,##0.00", "#,##0.0" )
		isHidden
```

### Reading Unit

Report text: the unit, with its leading space.

```dax
VAR __Key = [Shown Reading Key]
			VAR __Unit = CALCULATE ( MAX ( DimMeasure[unit] ), REMOVEFILTERS ( DimMeasure ), DimMeasure[measure_key] = __Key )
			RETURN
			    IF ( LEFT ( __Unit, 1 ) = "%", "%", IF ( ISBLANK ( __Unit ) || __Unit = "", "", " " & __Unit ) )
		isHidden
```

### Reading Now Text

Report text: the reading now, with its unit.

```dax
IF ( NOT ISBLANK ( [Reading Now] ), FORMAT ( [Reading Now], [Reading Format] ) & [Reading Unit] )
		isHidden
```

### Reading Limit Text

Report text: the limit in force, with no unit.

```dax
IF ( NOT ISBLANK ( [Shown Limit] ), FORMAT ( [Shown Limit], [Reading Format] ) )
		isHidden
```

### Days Past Limit

Days since the reading a page shows went past its limit. 0 on the first day, blank when it isn't past it.

```dax
VAR __AsOf = [As Of Date]
			VAR __Key = [Shown Reading Key]
			VAR __Start = CALCULATE ( MIN ( FactAlert[start_date] ), FactAlert[is_open] = TRUE (), REMOVEFILTERS ( DimDate ), REMOVEFILTERS ( DimMeasure ), DimMeasure[measure_key] = __Key )
			RETURN
			    IF ( NOT ISBLANK ( __Start ) && NOT ISBLANK ( __Key ), DATEDIFF ( __Start, __AsOf, DAY ) )
```

### Days Past Text

Report text: days past the limit, or Today.

```dax
VAR __Days = [Days Past Limit]
			RETURN
			    IF ( NOT ISBLANK ( __Days ), IF ( __Days = 0, "Today", FORMAT ( __Days, "0" ) & IF ( __Days = 1, " day", " days" ) ) )
		isHidden
```

### Last Failure Cost

What the most recent failure cost, repair and hours down.

```dax
VAR __Jobs = CALCULATETABLE ( ADDCOLUMNS ( VALUES ( FactWorkOrder[work_order_id] ), "@Day", CALCULATE ( MAX ( FactWorkOrder[created_date] ) ) ), REMOVEFILTERS ( DimDate ), FactWorkOrder[is_planned] = FALSE () )
			VAR __Last = MAXX ( TOPN ( 1, __Jobs, [@Day], DESC, FactWorkOrder[work_order_id], DESC ), FactWorkOrder[work_order_id] )
			RETURN
			    IF ( NOT ISBLANK ( __Last ), CALCULATE ( [Job Cost], REMOVEFILTERS ( DimDate ), FactWorkOrder[work_order_id] = __Last ) )
```

### Last Warned Failure Cost

What the most recent failure after a warning cost, repair and hours down.

```dax
VAR __Jobs = CALCULATETABLE ( ADDCOLUMNS ( VALUES ( FactWorkOrder[work_order_id] ), "@Day", CALCULATE ( MAX ( FactWorkOrder[created_date] ) ) ), REMOVEFILTERS ( DimDate ), TREATAS ( CALCULATETABLE ( VALUES ( FactAlert[work_order_id] ), FactAlert[outcome] = "Ran to failure", REMOVEFILTERS ( DimDate ), REMOVEFILTERS ( DimMeasure ) ), FactWorkOrder[work_order_id] ) )
			VAR __Last = MAXX ( TOPN ( 1, __Jobs, [@Day], DESC, FactWorkOrder[work_order_id], DESC ), FactWorkOrder[work_order_id] )
			RETURN
			    IF ( NOT ISBLANK ( __Last ), CALCULATE ( [Job Cost], REMOVEFILTERS ( DimDate ), FactWorkOrder[work_order_id] = __Last ) )
```

### Last Warned Failure Order

Report helper: work order of the most recent failure after a warning.

```dax
VAR __Jobs = CALCULATETABLE ( ADDCOLUMNS ( VALUES ( FactWorkOrder[work_order_id] ), "@Day", CALCULATE ( MAX ( FactWorkOrder[created_date] ) ) ), REMOVEFILTERS ( DimDate ), TREATAS ( CALCULATETABLE ( VALUES ( FactAlert[work_order_id] ), FactAlert[outcome] = "Ran to failure", REMOVEFILTERS ( DimDate ), REMOVEFILTERS ( DimMeasure ) ), FactWorkOrder[work_order_id] ) )
			VAR __Last = MAXX ( TOPN ( 1, __Jobs, [@Day], DESC, FactWorkOrder[work_order_id], DESC ), FactWorkOrder[work_order_id] )
			RETURN
			    IF ( NOT ISBLANK ( __Last ), CALCULATE ( MAX ( FactWorkOrder[work_order_id] ), REMOVEFILTERS ( DimDate ), FactWorkOrder[work_order_id] = __Last ) )
```

### Last Early Cost

What the most recent repair on the warning cost, repair and hours down.

```dax
VAR __Jobs = CALCULATETABLE ( ADDCOLUMNS ( VALUES ( FactWorkOrder[work_order_id] ), "@Day", CALCULATE ( MAX ( FactWorkOrder[created_date] ) ) ), REMOVEFILTERS ( DimDate ), TREATAS ( CALCULATETABLE ( VALUES ( FactAlert[work_order_id] ), FactAlert[outcome] = "Repaired before failure", REMOVEFILTERS ( DimDate ), REMOVEFILTERS ( DimMeasure ) ), FactWorkOrder[work_order_id] ) )
			VAR __Last = MAXX ( TOPN ( 1, __Jobs, [@Day], DESC, FactWorkOrder[work_order_id], DESC ), FactWorkOrder[work_order_id] )
			RETURN
			    IF ( NOT ISBLANK ( __Last ), CALCULATE ( [Job Cost], REMOVEFILTERS ( DimDate ), FactWorkOrder[work_order_id] = __Last ) )
```

### Last Warned Failure Year

Report helper: year of the most recent failure after a warning.

```dax
VAR __Id = [Last Warned Failure Order]
			RETURN
			    IF ( NOT ISBLANK ( __Id ), YEAR ( CALCULATE ( MAX ( FactWorkOrder[created_date] ), REMOVEFILTERS ( DimDate ), FactWorkOrder[work_order_id] = __Id ) ) )
```

### Last Warned Failure Day

Report helper: days from the alert to that failure.

```dax
VAR __Id = [Last Warned Failure Order]
			RETURN
			    IF ( NOT ISBLANK ( __Id ), CALCULATE ( MAX ( FactAlert[days_of_warning] ), REMOVEFILTERS ( DimDate ), REMOVEFILTERS ( DimMeasure ), FactAlert[work_order_id] = __Id ) )
```

### Last Failure Text

Report text: what the asset's last failure cost.

```dax
IF (
			    HASONEVALUE ( DimEquipment[equipment_code] ),
			    IF ( ISBLANK ( [Last Failure Cost] ), "Hasn't failed", FORMAT ( [Last Failure Cost], "$#,##0" ) )
			)
		isHidden
```

### Waiting Rank

Report helper: sorts assets that wait on a repair order, most critical first, then longest past its limit.

```dax
IF ( [Waiting Alerts] > 0, [Criticality] * 10000 + COALESCE ( [Days Past Limit], 0 ) )
```

### Top Waiting

Report helper: the asset to act on first.

```dax
VAR __Waiting = ADDCOLUMNS ( FILTER ( VALUES ( DimEquipment[equipment_code] ), [Waiting Alerts] > 0 ), "@Rank", [Waiting Rank] )
			RETURN
			    MAXX ( TOPN ( 1, __Waiting, [@Rank], DESC, DimEquipment[equipment_code], ASC ), DimEquipment[equipment_code] )
		isHidden
```

### Summary Start

Report text: the headline, before the amount.

```dax
VAR __Top = [Top Repeat]
			VAR __First = CALCULATE ( MIN ( FactWorkOrder[created_date] ), FactWorkOrder[is_planned] = FALSE (), KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) )
			RETURN
			    IF (
			        ISBLANK ( __Top ),
			        "Nothing here has failed " & [Repeat Rule Text] & ".",
			        CALCULATE ( MAX ( DimEquipment[equipment_name] ), KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) ) & " has failed " & FORMAT ( CALCULATE ( [Unplanned Failures], KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) ), "0" ) & IF ( CALCULATE ( [Unplanned Failures], KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) ) = 1, " time since ", " times since " ) & FORMAT ( YEAR ( __First ), "0" ) & ", for"
			    )
		isHidden
```

### Summary Amount

Report text: the amount in the headline.

```dax
VAR __Top = [Top Repeat]
			RETURN
			    IF ( ISBLANK ( __Top ), "", FORMAT ( CALCULATE ( [Failure Cost], KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) ), "$#,##0" ) & "." )
		isHidden
```

### Summary End

Report text: the headline, after the amount.

```dax
IF ( ISBLANK ( [Top Repeat] ), "", "It needs a closer look." )
		isHidden
```

### Data Through

Report text: the last day of data.

```dax
FORMAT ( [As Of Date], "mmm d, yyyy" )
		isHidden
```

### Header Line

Report text: the plant and the last day of data.

```dax
"Thistledown Water District  ·  data to " & [Data Through]
		isHidden
```

### Failure Cost Before

Report text: last year's cost of failures, for comparison.

```dax
"was " & FORMAT ( COALESCE ( [Prior 12 Months Failure Cost], 0 ), "$#,##0" ) & " the year before"
		isHidden
```

### Failures Before

Report text: last year's failures, for comparison.

```dax
"was " & FORMAT ( COALESCE ( [Prior 12 Months Failures], 0 ), "0" ) & " the year before"
		isHidden
```

### Failures This Year

Unplanned Failures in the 12 months up to the as-of date. Returns 0 when there are none.

```dax
COALESCE ( [Last 12 Months Failures], 0 )
```

### Warnings Repaired Text

Report text: warnings repaired in time, of all that ended, over the last 12 months.

```dax
VAR __AsOf = [As Of Date]
			VAR __Early = CALCULATE ( [Repaired on the Warning], DATESINPERIOD ( DimDate[date], __AsOf, -12, MONTH ) )
			VAR __Late = CALCULATE ( [Failures After a Warning], DATESINPERIOD ( DimDate[date], __AsOf, -12, MONTH ) )
			RETURN
			    FORMAT ( COALESCE ( __Early, 0 ), "0" ) & " of " & FORMAT ( COALESCE ( __Early, 0 ) + COALESCE ( __Late, 0 ), "0" )
		isHidden
```

### Warnings Repaired Before

Report text: the same for the 12 months before.

```dax
VAR __AsOf = [As Of Date]
			VAR __Early = CALCULATE ( [Repaired on the Warning], DATESINPERIOD ( DimDate[date], EDATE ( __AsOf, -12 ), -12, MONTH ) )
			VAR __Late = CALCULATE ( [Failures After a Warning], DATESINPERIOD ( DimDate[date], EDATE ( __AsOf, -12 ), -12, MONTH ) )
			RETURN
			    "was " & FORMAT ( COALESCE ( __Early, 0 ), "0" ) & " of " & FORMAT ( COALESCE ( __Early, 0 ) + COALESCE ( __Late, 0 ), "0" ) & " the year before"
		isHidden
```

### Waiting Row Color

Report formatting helper: tints the asset to act on first.

```dax
VAR __Top = CALCULATE ( [Top Waiting], ALLSELECTED ( DimEquipment ) )
			RETURN
			    IF ( SELECTEDVALUE ( DimEquipment[equipment_code] ) = __Top, "#f6e4df", "#ffffff" )
		isHidden
```

### Attention Color

Report formatting helper: red, for figures that need someone.

```dax
"#b92b27"
		isHidden
```

### Step One

Report text: the first thing to look into, the asset at the top of the list.

```dax
VAR __Top = [Top Repeat]
			RETURN
			    IF ( ISBLANK ( __Top ), "No asset is flagged", CALCULATE ( MAX ( DimEquipment[equipment_name] ), KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) ) )
		isHidden
```

### Step One Worth

Report text: what that asset's failures cost.

```dax
VAR __Top = [Top Repeat]
			RETURN
			    IF ( ISBLANK ( __Top ), "", FORMAT ( CALCULATE ( [Failure Cost], KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) ), "$#,##0" ) )
		isHidden
```

### Step One Label

Report text: its failures and whether they share a cause.

```dax
VAR __Top = [Top Repeat]
			RETURN
			    IF ( ISBLANK ( __Top ), "", FORMAT ( CALCULATE ( [Unplanned Failures], KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) ), "0" ) & IF ( CALCULATE ( [Unplanned Failures], KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) ) = 1, " failure", " failures, " ) & CALCULATE ( [Cause Pattern], KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) ) )
		isHidden
```

### Step Two

Report text: the second thing to look into, the costliest problem that came back.

```dax
VAR __Modes = FILTER ( ADDCOLUMNS ( VALUES ( DimFailureMode[failure_mode] ), "@Cost", [Failure Cost], "@All", [Unplanned Failures] ), [@All] > 1 )
			VAR __Pick = TOPN ( 1, __Modes, [@Cost], DESC, DimFailureMode[failure_mode], ASC )
			VAR __Mode = MAXX ( __Pick, DimFailureMode[failure_mode] )
			RETURN
			    IF ( ISBLANK ( __Mode ), "No problem has come back", __Mode )
		isHidden
```

### Step Two Worth

Report text: what that problem cost.

```dax
VAR __Modes = FILTER ( ADDCOLUMNS ( VALUES ( DimFailureMode[failure_mode] ), "@Cost", [Failure Cost], "@All", [Unplanned Failures] ), [@All] > 1 )
			VAR __Pick = TOPN ( 1, __Modes, [@Cost], DESC, DimFailureMode[failure_mode], ASC )
			VAR __Mode = MAXX ( __Pick, DimFailureMode[failure_mode] )
			RETURN
			    IF ( ISBLANK ( __Mode ), "", FORMAT ( MAXX ( __Pick, [@Cost] ), "$#,##0" ) )
		isHidden
```

### Step Two Label

Report text: how often it came back, and on how many assets.

```dax
VAR __Modes = FILTER ( ADDCOLUMNS ( VALUES ( DimFailureMode[failure_mode] ), "@Cost", [Failure Cost], "@All", [Unplanned Failures] ), [@All] > 1 )
			VAR __Pick = TOPN ( 1, __Modes, [@Cost], DESC, DimFailureMode[failure_mode], ASC )
			VAR __Mode = MAXX ( __Pick, DimFailureMode[failure_mode] )
			VAR __Pieces = CALCULATE ( [Failed Pieces], KEEPFILTERS ( DimFailureMode[failure_mode] = __Mode ) )
			RETURN
			    IF ( ISBLANK ( __Mode ), "", FORMAT ( MAXX ( __Pick, [@All] ), "0" ) & " failures on " & IF ( __Pieces = 1, "one asset", FORMAT ( __Pieces, "0" ) & " assets" ) )
		isHidden
```

### Step Three

Report text: the third thing to look into, another asset that keeps failing for one cause.

```dax
VAR __Rule = MAX ( 2, [Repeat Rule] )
			VAR __Top = [Top Repeat]
			VAR __Rows = FILTER ( ADDCOLUMNS ( VALUES ( DimEquipment[equipment_code] ), "@N", [Unplanned Failures], "@Kinds", [Failure Causes], "@Cost", [Failure Cost] ), [@N] >= __Rule && [@Kinds] = 1 && DimEquipment[equipment_code] <> __Top )
			VAR __Pick = TOPN ( 1, __Rows, [@N], DESC, [@Cost], DESC, DimEquipment[equipment_code], ASC )
			VAR __Piece = MAXX ( __Pick, DimEquipment[equipment_code] )
			RETURN
			    IF ( ISBLANK ( __Piece ), "No other cause has come back", CALCULATE ( MAX ( DimEquipment[equipment_name] ), KEEPFILTERS ( DimEquipment[equipment_code] = __Piece ) ) )
		isHidden
```

### Step Three Worth

Report text: what that asset's failures cost.

```dax
VAR __Rule = MAX ( 2, [Repeat Rule] )
			VAR __Top = [Top Repeat]
			VAR __Rows = FILTER ( ADDCOLUMNS ( VALUES ( DimEquipment[equipment_code] ), "@N", [Unplanned Failures], "@Kinds", [Failure Causes], "@Cost", [Failure Cost] ), [@N] >= __Rule && [@Kinds] = 1 && DimEquipment[equipment_code] <> __Top )
			VAR __Pick = TOPN ( 1, __Rows, [@N], DESC, [@Cost], DESC, DimEquipment[equipment_code], ASC )
			VAR __Piece = MAXX ( __Pick, DimEquipment[equipment_code] )
			RETURN
			    IF ( ISBLANK ( __Piece ), "", FORMAT ( MAXX ( __Pick, [@Cost] ), "$#,##0" ) )
		isHidden
```

### Step Three Label

Report text: its cause, and how often it came back.

```dax
VAR __Rule = MAX ( 2, [Repeat Rule] )
			VAR __Top = [Top Repeat]
			VAR __Rows = FILTER ( ADDCOLUMNS ( VALUES ( DimEquipment[equipment_code] ), "@N", [Unplanned Failures], "@Kinds", [Failure Causes], "@Cost", [Failure Cost] ), [@N] >= __Rule && [@Kinds] = 1 && DimEquipment[equipment_code] <> __Top )
			VAR __Pick = TOPN ( 1, __Rows, [@N], DESC, [@Cost], DESC, DimEquipment[equipment_code], ASC )
			VAR __Piece = MAXX ( __Pick, DimEquipment[equipment_code] )
			RETURN
			    IF ( ISBLANK ( __Piece ), "", CALCULATE ( [Cause Text], KEEPFILTERS ( DimEquipment[equipment_code] = __Piece ) ) )
		isHidden
```

### Trend Title

Report text: what failures cost in a year, against the year before.

```dax
VAR __Now = COALESCE ( [Last 12 Months Failure Cost], 0 )
			VAR __Ratio = DIVIDE ( __Now, [Prior 12 Months Failure Cost] )
			RETURN
			    "Failures cost " & FORMAT ( __Now, "$#,##0" ) & " in 12 months"
			        & SWITCH (
			            TRUE (),
			            ISBLANK ( __Ratio ), "",
			            __Ratio >= 0.45 && __Ratio <= 0.55, ", half of the year before",
			            __Ratio < 1, ", " & FORMAT ( 1 - __Ratio, "0%" ) & " less than the year before",
			            ", " & FORMAT ( __Ratio - 1, "0%" ) & " more than the year before"
			        )
		isHidden
```

### Failure Cost 3 Months

Failure Cost over three months that end on the as-of day of the month in context. Shows for every third month back from the last day of data, so the bars are whole and the last four make a year.

```dax
VAR __AsOf = [As Of Date]
			VAR __Month = SELECTEDVALUE ( DimDate[month_start] )
			VAR __Back = IF ( NOT ISBLANK ( __Month ), ( YEAR ( __AsOf ) - YEAR ( __Month ) ) * 12 + MONTH ( __AsOf ) - MONTH ( __Month ) )
			VAR __End = EDATE ( __AsOf, -__Back )
			VAR __Start = EDATE ( __AsOf, -__Back - 3 )
			RETURN
			    IF (
			        NOT ISBLANK ( __Back ) && __Back >= 0 && __Back < 36 && MOD ( __Back, 3 ) = 0,
			        COALESCE ( CALCULATE ( [Failure Cost], REMOVEFILTERS ( DimDate ), DimDate[date] > __Start && DimDate[date] <= __End ), 0 )
			    )
```

### Trend Color

Report formatting helper: ink for the last year, sand before it.

```dax
VAR __AsOf = [As Of Date]
			VAR __Month = SELECTEDVALUE ( DimDate[month_start] )
			RETURN
			    IF ( ( YEAR ( __AsOf ) - YEAR ( __Month ) ) * 12 + MONTH ( __AsOf ) - MONTH ( __Month ) < 12, "#1f1712", "#d3c7ba" )
		isHidden
```

### Year Failed After a Warning

Failures After a Warning in the year ending on the as-of day.

```dax
VAR __AsOf = [As Of Date]
			VAR __First = CALCULATE ( MIN ( FactReadingDay[date] ), REMOVEFILTERS () )
			VAR __Year = SELECTEDVALUE ( DimDate[year] )
			VAR __End = EDATE ( __AsOf, 12 * ( __Year - YEAR ( __AsOf ) ) )
			VAR __Start = EDATE ( __End, -12 )
			RETURN
			    IF ( NOT ISBLANK ( __Year ) && __End <= __AsOf && __Start >= __First, CALCULATE ( [Failures After a Warning], REMOVEFILTERS ( DimDate ), DimDate[date] > __Start && DimDate[date] <= __End ) )
```

### Year Failed With No Warning

Failures With No Warning in the year ending on the as-of day.

```dax
VAR __AsOf = [As Of Date]
			VAR __First = CALCULATE ( MIN ( FactReadingDay[date] ), REMOVEFILTERS () )
			VAR __Year = SELECTEDVALUE ( DimDate[year] )
			VAR __End = EDATE ( __AsOf, 12 * ( __Year - YEAR ( __AsOf ) ) )
			VAR __Start = EDATE ( __End, -12 )
			RETURN
			    IF ( NOT ISBLANK ( __Year ) && __End <= __AsOf && __Start >= __First, CALCULATE ( [Failures With No Warning], REMOVEFILTERS ( DimDate ), DimDate[date] > __Start && DimDate[date] <= __End ) )
```

### Year Repaired on the Warning

Repaired on the Warning in the year ending on the as-of day.

```dax
VAR __AsOf = [As Of Date]
			VAR __First = CALCULATE ( MIN ( FactReadingDay[date] ), REMOVEFILTERS () )
			VAR __Year = SELECTEDVALUE ( DimDate[year] )
			VAR __End = EDATE ( __AsOf, 12 * ( __Year - YEAR ( __AsOf ) ) )
			VAR __Start = EDATE ( __End, -12 )
			RETURN
			    IF ( NOT ISBLANK ( __Year ) && __End <= __AsOf && __Start >= __First, CALCULATE ( [Repaired on the Warning], REMOVEFILTERS ( DimDate ), DimDate[date] > __Start && DimDate[date] <= __End ) )
```

### Failure Labor %

Share of labor hours spent on failures.

```dax
DIVIDE ( CALCULATE ( SUM ( FactWorkOrder[labor_hours] ), FactWorkOrder[is_planned] = FALSE () ), SUM ( FactWorkOrder[labor_hours] ) )
```

### Year Failure Labor %

Failure Labor % in the year ending on the as-of day.

```dax
VAR __AsOf = [As Of Date]
			VAR __First = CALCULATE ( MIN ( FactReadingDay[date] ), REMOVEFILTERS () )
			VAR __Year = SELECTEDVALUE ( DimDate[year] )
			VAR __End = EDATE ( __AsOf, 12 * ( __Year - YEAR ( __AsOf ) ) )
			VAR __Start = EDATE ( __End, -12 )
			RETURN
			    IF ( NOT ISBLANK ( __Year ) && __End <= __AsOf && __Start >= __First, CALCULATE ( [Failure Labor %], REMOVEFILTERS ( DimDate ), DimDate[date] > __Start && DimDate[date] <= __End ) )
```

### Year Color

Report formatting helper: ink for the last year, sand before it.

```dax
IF ( SELECTEDVALUE ( DimDate[year] ) = YEAR ( [As Of Date] ), "#1f1712", "#d3c7ba" )
		isHidden
```

### Years Note

Report text: what a year means on the chart.

```dax
"Years ending " & FORMAT ( [As Of Date], "mmmm d" )
		isHidden
```

### Failures Ratio

Report text: the amount in the headline.

```dax
VAR __Modes = FILTER ( ADDCOLUMNS ( VALUES ( DimFailureMode[failure_mode] ), "@Cost", [Failure Cost], "@All", [Unplanned Failures] ), [@All] > 1 )
			VAR __Pick = TOPN ( 1, __Modes, [@Cost], DESC, DimFailureMode[failure_mode], ASC )
			VAR __Mode = MAXX ( __Pick, DimFailureMode[failure_mode] )
			RETURN
			    IF ( ISBLANK ( __Mode ), "", FORMAT ( MAXX ( __Pick, [@Cost] ), "$#,##0" ) & "." )
		isHidden
```

### Failures Start

Report text: the headline, before the amount.

```dax
VAR __Modes = FILTER ( ADDCOLUMNS ( VALUES ( DimFailureMode[failure_mode] ), "@Cost", [Failure Cost], "@All", [Unplanned Failures] ), [@All] > 1 )
			VAR __Pick = TOPN ( 1, __Modes, [@Cost], DESC, DimFailureMode[failure_mode], ASC )
			VAR __Mode = MAXX ( __Pick, DimFailureMode[failure_mode] )
			VAR __Pieces = CALCULATE ( [Failed Pieces], KEEPFILTERS ( DimFailureMode[failure_mode] = __Mode ) )
			RETURN
			    IF ( ISBLANK ( __Mode ), "No problem here has come back.", __Mode & " caused " & FORMAT ( MAXX ( __Pick, [@All] ), "0" ) & " failures on " & IF ( __Pieces = 1, "one asset", FORMAT ( __Pieces, "0" ) & " assets" ) & ", for" )
		isHidden
```

### Failures End

Report text: the causes behind that problem.

```dax
VAR __Modes = FILTER ( ADDCOLUMNS ( VALUES ( DimFailureMode[failure_mode] ), "@Cost", [Failure Cost], "@All", [Unplanned Failures] ), [@All] > 1 )
			VAR __Pick = TOPN ( 1, __Modes, [@Cost], DESC, DimFailureMode[failure_mode], ASC )
			VAR __Mode = MAXX ( __Pick, DimFailureMode[failure_mode] )
			RETURN
			    IF (
			        ISBLANK ( __Mode ),
			        "",
			        "Causes: "
			            & CONCATENATEX (
			                CALCULATETABLE ( SUMMARIZE ( FactWorkOrder, DimFailureMode[root_cause] ), FactWorkOrder[is_planned] = FALSE (), KEEPFILTERS ( DimFailureMode[failure_mode] = __Mode ) ),
			                LOWER ( DimFailureMode[root_cause] ),
			                ", ",
			                DimFailureMode[root_cause], ASC
			            ) & "."
			    )
		isHidden
```

### Average Warning Days

Average days from the first alert to the failure, counted by failure.

```dax
VAR __Jobs =
			    ADDCOLUMNS (
			        CALCULATETABLE ( VALUES ( FactAlert[work_order_id] ), FactAlert[outcome] = "Ran to failure" ),
			        "@Days", CALCULATE ( MAX ( FactAlert[days_of_warning] ) )
			    )
			RETURN
			    AVERAGEX ( __Jobs, [@Days] )
```

### Failures Detail

Report text: how much warning the failures gave.

```dax
IF ( [Failures After a Warning] > 0, FORMAT ( [Failures After a Warning], "0" ) & IF ( [Failures After a Warning] = 1, " failure", " failures" ) & " came after a warning, with " & FORMAT ( [Average Warning Days], "0" ) & " days to plan the repair on average.", "No failure here came after a warning." )
		isHidden
```

### Failures Subtitle

Report text: failures and what they cost.

```dax
FORMAT ( COALESCE ( [Unplanned Failures], 0 ), "0" ) & IF ( [Unplanned Failures] = 1, " failure", " failures" ) & " in three years, " & FORMAT ( COALESCE ( [Failure Cost], 0 ), "$#,##0" ) & " in repairs and hours down"
		isHidden
```

### Average Repair Part

Average repair cost of one job, by how the warning ended.

```dax
DIVIDE ( [Alert Work Order Cost], DISTINCTCOUNT ( FactAlert[work_order_id] ) )
```

### Average Down Part

Average cost of the hours down on one job, by how the warning ended.

```dax
VAR __Cost =
			    SUMX ( VALUES ( DimEquipment[equipment_code] ), COALESCE ( [Alert Downtime Hours], 0 ) * [Downtime Cost per Hour] )
			RETURN
			    DIVIDE ( __Cost, DISTINCTCOUNT ( FactAlert[work_order_id] ) )
```

### Two Prices Note

Report text: both averages.

```dax
IF ( ISBLANK ( [Average Failure Cost] ) || ISBLANK ( [Average Early Cost] ), "Average cost of one job", FORMAT ( [Average Failure Cost], "$#,##0" ) & " after a failure, " & FORMAT ( [Average Early Cost], "$#,##0" ) & " on the warning" )
		isHidden
```

### Early Title

Report text: whether more warnings are being answered in time.

```dax
VAR __Now = [Last 12 Months Early Repair]
			VAR __Before = [Prior 12 Months Early Repair]
			RETURN
			    IF ( ISBLANK ( __Now ) || ISBLANK ( __Before ), "How each warning ended", IF ( __Now > __Before, "More warnings are being acted on", "Fewer warnings are being acted on" ) )
		isHidden
```

### Cause Equipment

Report text: the kinds of asset a cause has failed.

```dax
VAR __Kinds = CALCULATETABLE ( SUMMARIZE ( FactWorkOrder, DimEquipment[equipment_class] ), FactWorkOrder[is_planned] = FALSE () )
			RETURN
			    IF ( [Unplanned Failures] > 0, CONCATENATEX ( __Kinds, DimEquipment[equipment_class], ", ", DimEquipment[equipment_class], ASC ) )
		isHidden
```

### Alert Came First

Report text: how often an alert came before this cause of failure.

```dax
VAR __All = [Unplanned Failures]
			VAR __Warned = COALESCE ( [Failures After a Warning], 0 )
			RETURN
			    IF (
			        __All > 0,
			        SWITCH ( TRUE (), __Warned = 0, "No, never", __Warned = __All && __All = 1, "Yes", __Warned = __All, "Yes, every time", FORMAT ( __Warned, "0" ) & " of " & FORMAT ( __All, "0" ) & " times" )
			    )
		isHidden
```

### No Warning Color

Report formatting helper: red for a cause that no alert has come before.

```dax
IF ( [Unplanned Failures] > 0 && ISBLANK ( [Failures After a Warning] ), "#b92b27", "#1f1712" )
		isHidden
```

### Failure Cost Bar

Failure Cost again, for the bar beside it.

```dax
[Failure Cost]
```

### Causes Title

Report text: which causes come with no warning.

```dax
VAR __Cause = [Step Two]
			VAR __Never = COUNTROWS ( FILTER ( VALUES ( DimFailureMode[root_cause] ), [Unplanned Failures] > 0 && ISBLANK ( [Failures After a Warning] ) ) )
			RETURN
			    IF ( __Cause = "Check seal water on pump rounds", "Seals fail without warning. Most other causes don't.", IF ( ISBLANK ( __Never ), "Every cause here gave a warning", "What failures cost, by cause" ) )
		isHidden
```

### Work Start

Report text: repairs opened last week.

```dax
VAR __N = [Week Repairs]
			RETURN
			    SWITCH ( __N, 0, "No repair was opened last week.", 1, "One repair was opened last week: " & [Week Repairs Note] & ".", FORMAT ( __N, "0" ) & " repairs were opened last week." )
		isHidden
```

### Work End

Report text: the headline about overdue work.

```dax
VAR __Late = COALESCE ( [Overdue Work Orders], 0 )
			VAR __High = COALESCE ( CALCULATE ( [Overdue Work Orders], DimWorkType[priority_name] IN { "High", "Medium" } ), 0 )
			RETURN
			    SWITCH (
			        TRUE (),
			        __Late = 0, "No job is overdue.",
			        __High = 0, IF ( __Late = 1, "The one overdue job is low priority.", "The " & FORMAT ( __Late, "0" ) & " overdue jobs are all low priority." ),
			        __Late = 1, "The one overdue job is more than low priority.",
			        FORMAT ( __High, "0" ) & " of the " & FORMAT ( __Late, "0" ) & IF ( __High = 1, " overdue jobs matters", " overdue jobs matter" ) & " more than low priority."
			    )
		isHidden
```

### Work Detail

Report text: the job that is latest.

```dax
VAR __AsOf = [As Of Date]
			VAR __Late = CALCULATETABLE ( SUMMARIZE ( FactWorkOrder, FactWorkOrder[title], FactWorkOrder[due_date], DimEquipment[equipment_code] ), FactWorkOrder[is_complete] = FALSE (), FactWorkOrder[due_date] < __AsOf )
			VAR __Worst = TOPN ( 1, __Late, FactWorkOrder[due_date], ASC, FactWorkOrder[title], ASC )
			VAR __Title = MAXX ( __Worst, FactWorkOrder[title] )
			RETURN
			    IF ( ISBLANK ( __Title ), "", "Longest overdue: " & LOWER ( __Title ) & " on " & MAXX ( __Worst, DimEquipment[equipment_code] ) & ", " & FORMAT ( DATEDIFF ( MAXX ( __Worst, FactWorkOrder[due_date] ), __AsOf, DAY ), "0" ) & " days late." )
		isHidden
```

### Open Orders

Work orders not yet complete. Returns 0 when there are none.

```dax
COALESCE ( [Open Work Orders], 0 )
```

### Overdue Orders

Open work orders past their due date. Returns 0 when there are none.

```dax
COALESCE ( [Overdue Work Orders], 0 )
```

### Open Orders Note

Report text: what the open orders are.

```dax
VAR __Pm = COALESCE ( CALCULATE ( [Open Work Orders], DimWorkType[work_type] = "Preventive" ), 0 )
			VAR __Rest = [Open Orders] - __Pm
			RETURN
			    FORMAT ( __Pm, "0" ) & " preventive, " & FORMAT ( __Rest, "0" ) & IF ( __Rest = 1, " repair", " repairs" )
		isHidden
```

### Overdue Note

Report text: how urgent the overdue orders are.

```dax
VAR __Late = [Overdue Orders]
			VAR __High = COALESCE ( CALCULATE ( [Overdue Work Orders], DimWorkType[priority_name] = "High" ), 0 )
			RETURN
			    IF ( __Late = 0, "nothing late", IF ( __High = 0, "none high priority", FORMAT ( __High, "0" ) & " high priority" ) )
		isHidden
```

### PM On Time Before

Report text: last year's share of preventive work done on time.

```dax
VAR __Before = [Prior 12 Months PM On-Time]
			RETURN
			    IF ( ISBLANK ( __Before ), "none the year before", "was " & FORMAT ( __Before, "0%" ) & " the year before" )
		isHidden
```

### PM On Time Now

Share of preventive work done by its due date over the last 12 months.

```dax
[Last 12 Months PM On-Time]
```

### Order Sort

Report helper: open orders, high priority first, then longest overdue, then soonest due.

```dax
VAR __AsOf = [As Of Date]
			VAR __Due = SELECTEDVALUE ( FactWorkOrder[due_date] )
			RETURN
			    IF (
			        [Open Work Orders] > 0,
			        SWITCH ( SELECTEDVALUE ( DimWorkType[priority_name] ), "High", 20000, "Medium", 10000, 0 ) + 5000
			            + IF ( ISBLANK ( __Due ), -4000, DATEDIFF ( __Due, __AsOf, DAY ) )
			    )
```

### Late Text

Report text: how late an open order is.

```dax
IF ( [Open Work Orders] > 0 && [Days Overdue] > 0, FORMAT ( [Days Overdue], "0" ) & IF ( [Days Overdue] = 1, " day", " days" ) )
		isHidden
```

### Labor Title

Report text: whether failures take less of the crew's time.

```dax
VAR __AsOf = [As Of Date]
			VAR __Now = CALCULATE ( [Failure Labor %], DATESINPERIOD ( DimDate[date], __AsOf, -12, MONTH ) )
			VAR __Before = CALCULATE ( [Failure Labor %], DATESINPERIOD ( DimDate[date], EDATE ( __AsOf, -12 ), -12, MONTH ) )
			RETURN
			    IF ( ISBLANK ( __Now ) || ISBLANK ( __Before ), "Crew time spent on failures", IF ( __Now < __Before, "Failures take less of the crew's time", "Failures take more of the crew's time" ) )
		isHidden
```

### Life End Year

Year the design life of one asset ends.

```dax
IF ( HASONEVALUE ( DimEquipment[equipment_code] ), YEAR ( EDATE ( MAX ( DimEquipment[in_service_date] ), 12 * MAX ( DimEquipment[design_life_years] ) ) ) )
```

### Life End Text

Report text: the month the design life ends.

```dax
IF ( HASONEVALUE ( DimEquipment[equipment_code] ), FORMAT ( EDATE ( MAX ( DimEquipment[in_service_date] ), 12 * MAX ( DimEquipment[design_life_years] ) ), "mmm yyyy" ) )
		isHidden
```

### Is Due

Report helper: 1 when the design life ends by the end of next year.

```dax
IF ( NOT ISBLANK ( [Life End Year] ) && [Life End Year] <= YEAR ( [As Of Date] ) + 1, 1 )
```

### Pieces Due

Assets whose design life ends by the end of next year.

```dax
COALESCE ( COUNTROWS ( FILTER ( VALUES ( DimEquipment[equipment_code] ), [Is Due] = 1 ) ), 0 )
```

### Cost Due

Cost to replace the assets whose design life ends by the end of next year.

```dax
SUMX ( FILTER ( VALUES ( DimEquipment[equipment_code] ), [Is Due] = 1 ), [Replacement Value] )
```

### Replacement Cost by Year

Cost to replace the assets whose design life ends in the year on the axis. The current year includes everything already past it.

```dax
VAR __Now = YEAR ( [As Of Date] )
			VAR __Year = SELECTEDVALUE ( DimDate[year] )
			RETURN
			    IF (
			        NOT ISBLANK ( __Year ) && __Year >= __Now,
			        SUMX ( FILTER ( VALUES ( DimEquipment[equipment_code] ), [Life End Year] = __Year || ( __Year = __Now && [Life End Year] < __Now ) ), [Replacement Value] )
			    )
```

### Pieces by Year

Assets in Replacement Cost by Year.

```dax
VAR __Now = YEAR ( [As Of Date] )
			VAR __Year = SELECTEDVALUE ( DimDate[year] )
			RETURN
			    IF ( NOT ISBLANK ( __Year ) && __Year >= __Now, COUNTROWS ( FILTER ( VALUES ( DimEquipment[equipment_code] ), [Life End Year] = __Year || ( __Year = __Now && [Life End Year] < __Now ) ) ) )
```

### Peak Title

Report text: the year with the most to replace.

```dax
VAR __Years = ADDCOLUMNS ( FILTER ( ALL ( DimDate[year] ), DimDate[year] >= YEAR ( [As Of Date] ) ), "@Cost", [Replacement Cost by Year] )
			VAR __Pick = TOPN ( 1, __Years, [@Cost], DESC, DimDate[year], ASC )
			VAR __Peak = MAXX ( __Pick, DimDate[year] )
			VAR __Cost = MAXX ( __Pick, [@Cost] )
			RETURN
			    IF ( ISBLANK ( __Cost ), "Nothing here is due in these years", FORMAT ( __Peak, "0" ) & " is the year to budget for: " & FORMAT ( __Cost, "$#,##0" ) )
		isHidden
```

### Peak Color

Report formatting helper: ink for the year with the most to replace.

```dax
VAR __Years = ADDCOLUMNS ( FILTER ( ALL ( DimDate[year] ), DimDate[year] >= YEAR ( [As Of Date] ) ), "@Cost", [Replacement Cost by Year] )
			VAR __Pick = TOPN ( 1, __Years, [@Cost], DESC, DimDate[year], ASC )
			VAR __Peak = MAXX ( __Pick, DimDate[year] )
			RETURN
			    IF ( SELECTEDVALUE ( DimDate[year] ) = __Peak, "#1f1712", "#d3c7ba" )
		isHidden
```

### Replace Note

Report text: what the first bar holds.

```dax
"Replacement cost by the year design life ends. " & FORMAT ( YEAR ( [As Of Date] ), "0" ) & " includes what is already past it."
		isHidden
```

### Cause Text

Report text: why an asset has failed.

```dax
VAR __N = COALESCE ( [Unplanned Failures], 0 )
			VAR __Causes = CALCULATETABLE ( SUMMARIZE ( FactWorkOrder, DimFailureMode[root_cause] ), FactWorkOrder[is_planned] = FALSE () )
			VAR __Kinds = COUNTROWS ( __Causes )
			RETURN
			    IF (
			        HASONEVALUE ( DimEquipment[equipment_code] ),
			        SWITCH (
			            TRUE (),
			            __N = 0, "No failures",
			            __Kinds > 1, FORMAT ( __Kinds, "0" ) & " different causes",
			            __N = 1, MAXX ( __Causes, DimFailureMode[root_cause] ),
			            MAXX ( __Causes, DimFailureMode[root_cause] ) & ", " & FORMAT ( __N, "0" ) & " of " & FORMAT ( __N, "0" )
			        )
			    )
		isHidden
```

### Worse Than New Color

Report formatting helper: red when an asset's failures have cost more than a new one.

```dax
IF ( [Failure Cost] > [Replacement Value], "#b92b27", "#1f1712" )
		isHidden
```

### Risk Ink

Report formatting helper: red at or over the risk limit.

```dax
IF ( [High Risk Equipment] > 0, "#b92b27", "#5a4b3e" )
		isHidden
```

### Replace Pick

Report helper: the asset due for replacement whose failures cost more than a new one, two or more times for the same cause, costliest first.

```dax
VAR __Rows =
			    ADDCOLUMNS (
			        FILTER ( VALUES ( DimEquipment[equipment_code] ), [Is Due] = 1 && [Unplanned Failures] >= 2 && [Failure Cost] > [Replacement Value] && COUNTROWS ( CALCULATETABLE ( SUMMARIZE ( FactWorkOrder, DimFailureMode[root_cause] ), FactWorkOrder[is_planned] = FALSE () ) ) = 1 ),
			        "@Cost", [Failure Cost]
			    )
			RETURN
			    MAXX ( TOPN ( 1, __Rows, [@Cost], DESC, DimEquipment[equipment_code], ASC ), DimEquipment[equipment_code] )
		isHidden
```

### Replace Start

Report text: the headline, before the amount.

```dax
VAR __Top = [Replace Pick]
			VAR __Due = [Pieces Due]
			VAR __By = FORMAT ( YEAR ( [As Of Date] ) + 1, "0" )
			RETURN
			    SWITCH (
			        TRUE (),
			        NOT ISBLANK ( __Top ), CALCULATE ( MAX ( DimEquipment[equipment_name] ), KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) ) & " has cost",
			        __Due = 0, "Nothing here reaches the end of its design life by the end of " & __By & ".",
			        __Due = 1, "One asset reaches the end of its design life by the end of " & __By & ". Replacing it costs",
			        FORMAT ( __Due, "0" ) & " assets reach the end of their design life by the end of " & __By & ". Replacing them costs"
			    )
		isHidden
```

### Replace Amount

Report text: the amount in the headline.

```dax
VAR __Top = [Replace Pick]
			RETURN
			    IF ( ISBLANK ( __Top ) && [Pieces Due] = 0, "", FORMAT ( IF ( ISBLANK ( __Top ), COALESCE ( [Cost Due], 0 ), CALCULATE ( [Failure Cost], KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) ) ), "$#,##0" ) & IF ( ISBLANK ( __Top ) && [Pieces Due] = 1, ".", "" ) )
		isHidden
```

### Replace End

Report text: the headline, after the amount.

```dax
VAR __Top = [Replace Pick]
			RETURN
			    IF ( ISBLANK ( __Top ), IF ( [Pieces Due] > 1, "in all.", "" ), "in failures over three years. A new one costs " & FORMAT ( CALCULATE ( [Replacement Value], KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) ), "$#,##0" ) & "." )
		isHidden
```

### Replace Detail

Report text: why a new one alone may not help.

```dax
VAR __Top = [Replace Pick]
			VAR __N = CALCULATE ( [Unplanned Failures], KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) )
			VAR __Cause = CALCULATE ( MAXX ( CALCULATETABLE ( SUMMARIZE ( FactWorkOrder, DimFailureMode[root_cause] ), FactWorkOrder[is_planned] = FALSE () ), DimFailureMode[root_cause] ), KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) )
			RETURN
			    IF ( ISBLANK ( __Top ), "", IF ( __N = 2, "Both failures", "All " & FORMAT ( __N, "0" ) & " failures" ) & " had one cause: " & LOWER ( __Cause ) & ". Fix that first, or the new one inherits it." )
		isHidden
```

### Due Title

Report text: how many assets are due.

```dax
SWITCH ( [Pieces Due], 0, "Nothing here reaches", 1, "One asset reaches", FORMAT ( [Pieces Due], "0" ) & " assets reach" ) & " the end of design life by the end of " & FORMAT ( YEAR ( [As Of Date] ) + 1, "0" )
		isHidden
```

### Due Note

Report text: what they cost.

```dax
SWITCH ( [Pieces Due], 0, "", 1, FORMAT ( [Cost Due], "$#,##0" ) & " to replace it.", FORMAT ( [Cost Due], "$#,##0" ) & " to replace them all." )
		isHidden
```

### Equipment Title

Report text: the name of the asset in context.

```dax
IF ( HASONEVALUE ( DimEquipment[equipment_code] ), MAX ( DimEquipment[equipment_name] ), "Pick an asset" )
		isHidden
```

### Equipment Line

Report text: code, type, site, role and criticality.

```dax
IF (
			    HASONEVALUE ( DimEquipment[equipment_code] ),
			    MAX ( DimEquipment[equipment_code] ) & "  ·  " & MAX ( DimEquipment[equipment_type] ) & "  ·  " & CALCULATE ( MAX ( DimSite[site_name] ), DimEquipment ) & "  ·  " & MAX ( DimEquipment[standby_role] ) & "  ·  Criticality " & FORMAT ( [Criticality], "0" ) & " of 5",
			    ""
			)
		isHidden
```

### Equipment Headline

Report text: how often one asset failed, and what it cost.

```dax
VAR __N = [Failure Count]
			VAR __First = CALCULATE ( MIN ( FactWorkOrder[created_date] ), FactWorkOrder[is_planned] = FALSE () )
			RETURN
			    SWITCH (
			        TRUE (),
			        NOT HASONEVALUE ( DimEquipment[equipment_code] ), "Pick an asset at the top.",
			        __N = 0, "It hasn't failed in three years.",
			        __N = 1, "One failure in three years, for " & FORMAT ( [Failure Cost], "$#,##0" ) & ".",
			        "Failed " & FORMAT ( __N, "0" ) & " times since " & FORMAT ( YEAR ( __First ), "0" ) & ", for " & FORMAT ( [Failure Cost], "$#,##0" ) & "."
			    )
		isHidden
```

### Equipment Detail

Report text: whether its failures share a cause, and whether one came soon after a service.

```dax
VAR __Pattern = [Cause Pattern]
			VAR __Jobs = CALCULATETABLE ( VALUES ( FactWorkOrder[work_order_id] ), FactWorkOrder[is_planned] = FALSE () )
			VAR __Gap = MINX ( __Jobs, [Service Gap] )
			RETURN
			    IF (
			        HASONEVALUE ( DimEquipment[equipment_code] ) && [Failure Count] > 0,
			        IF ( __Pattern = "", "", UPPER ( LEFT ( __Pattern, 1 ) ) & MID ( __Pattern, 2, 60 ) & ". " )
			            & IF ( NOT ISBLANK ( __Gap ) && __Gap <= 30, IF ( [Failure Count] = 1, "It", "One" ) & " came " & FORMAT ( __Gap, "0" ) & IF ( __Gap = 1, " day", " days" ) & " after a service.", "" ),
			        ""
			    )
		isHidden
```

### Reading Label

Report text: the label over the reading now.

```dax
[Reading Name] & " now"
		isHidden
```

### Reading Note

Report text: the limit and the normal value.

```dax
"Limit " & [Reading Limit Text] & ", normal " & FORMAT ( [Shown Normal], [Reading Format] )
		isHidden
```

### Reading Color

Report formatting helper: red past the limit.

```dax
IF ( [Drift Now Shown] > 1, "#b92b27", "#1f1712" )
		isHidden
```

### Drift Now Shown

Drift Now for the reading a page shows.

```dax
VAR __Key = [Shown Reading Key]
			RETURN
			    IF ( NOT ISBLANK ( __Key ), CALCULATE ( [Drift Now], REMOVEFILTERS ( DimMeasure ), DimMeasure[measure_key] = __Key ) )
```

### Days Past Value

Report text: days past the limit, or a dash.

```dax
VAR __Days = [Days Past Limit]
			RETURN
			    IF ( ISBLANK ( __Days ), "–", FORMAT ( __Days, "0" ) )
		isHidden
```

### Days Past Note

Report text: how many days it took to fail before.

```dax
IF ( ISBLANK ( [Days Past Limit] ), "Within its limit", IF ( ISBLANK ( [Last Warned Failure Day] ), "No earlier failure to compare", "It failed on day " & FORMAT ( [Last Warned Failure Day], "0" ) & " in " & FORMAT ( [Last Warned Failure Year], "0" ) ) )
		isHidden
```

### Order Value

Report text: whether a repair order is open.

```dax
SWITCH ( TRUE (), [Waiting Alerts] > 0, "None", [Planned Alerts] > 0, "Open", "Not needed" )
		isHidden
```

### Order Note

Report text: about that order.

```dax
SWITCH ( TRUE (), [Waiting Alerts] > 0, "Nobody has answered the alert", [Planned Alerts] > 0, "Opened on day " & FORMAT ( CALCULATE ( MIN ( FactAlert[days_to_work_order] ), FactAlert[is_open] = TRUE (), REMOVEFILTERS ( DimDate ), REMOVEFILTERS ( DimMeasure ) ), "0" ), "No open alert" )
		isHidden
```

### Order Color

Report formatting helper: red when an alert has no order.

```dax
IF ( [Waiting Alerts] > 0, "#b92b27", "#1f1712" )
		isHidden
```

### Replace Text

Report text: what a new one costs.

```dax
IF ( HASONEVALUE ( DimEquipment[equipment_code] ), FORMAT ( [Replacement Value], "$#,##0" ) & " to replace" )
		isHidden
```

### Chart Title

Report text: what the reading chart shows.

```dax
[Reading Name] & " over three years, red where it passed the limit"
		isHidden
```

### Chart Note

Report text: the unit of the chart.

```dax
"Daily average," & IF ( [Reading Unit] = "%", " percent", [Reading Unit] )
		isHidden
```

### Order Day Text

Report text, one alert: how fast a repair order went in.

```dax
IF (
			    NOT ISEMPTY ( FactAlert ),
			    IF ( [Waiting Alerts] > 0, "None yet", IF ( ISBLANK ( MAX ( FactAlert[days_to_work_order] ) ), "None", "Day " & FORMAT ( MAX ( FactAlert[days_to_work_order] ), "0" ) ) )
			)
		isHidden
```

### What Happened

Report text, one alert: how it ended.

```dax
VAR __Outcome = MAX ( FactAlert[outcome] )
			RETURN
			    IF (
			        NOT ISEMPTY ( FactAlert ),
			        IF (
			            [Waiting Alerts] > 0,
			            "Still open",
			            SWITCH ( __Outcome, "Ran to failure", "Failed on day " & FORMAT ( MAX ( FactAlert[days_of_warning] ), "0" ), "Repaired before failure", "Repaired in time", __Outcome )
			        )
			    )
		isHidden
```

### Warning Cost

What one warning ended up costing, repair and hours down. Blank while it is open.

```dax
IF (
			    NOT ISEMPTY ( FactAlert ) && CALCULATE ( [Open Alerts], REMOVEFILTERS ( DimDate ) ) = 0 && NOT ISBLANK ( MAX ( FactAlert[work_order_id] ) ),
			    COALESCE ( [Alert Work Order Cost], 0 ) + SUMX ( VALUES ( DimEquipment[equipment_code] ), COALESCE ( [Alert Downtime Hours], 0 ) * [Downtime Cost per Hour] )
			)
```

### Warning Repair

What the repair for one warning cost. Blank while it is open.

```dax
IF ( NOT ISBLANK ( [Warning Cost] ), COALESCE ( [Alert Work Order Cost], 0 ) )
```

### Warning Hours

Hours down for one warning. Blank while it is open.

```dax
IF ( NOT ISBLANK ( [Warning Cost] ), COALESCE ( [Alert Downtime Hours], 0 ) )
```

### Warning Cost Bar

Warning Cost again, for the bar beside it.

```dax
[Warning Cost]
```

### Warning Color

Report formatting helper: red for a warning that ended in failure or has no order yet.

```dax
IF ( MAX ( FactAlert[outcome] ) = "Ran to failure" || [Waiting Alerts] > 0, "#b92b27", "#1f1712" )
		isHidden
```

### Hour Down Note

Report text: the cost of an hour down used on the page.

```dax
"Repair plus hours down at " & [Hour Down Text] & " an hour"
		isHidden
```

### Order Cost

For work order tables: cost of the work orders in context. Blank for practice orders.

```dax
IF ( [Work Orders] > 0, COALESCE ( [Maintenance Cost], 0 ) )
```

### Hour Down Text

Report text: the cost of an hour down, or a range when assets differ.

```dax
VAR __Codes = VALUES ( DimEquipment[equipment_code] )
			VAR __Low = CALCULATE ( MIN ( EquipmentSetting[downtime_cost_per_hour] ), TREATAS ( __Codes, EquipmentSetting[equipment_code] ) )
			VAR __High = CALCULATE ( MAX ( EquipmentSetting[downtime_cost_per_hour] ), TREATAS ( __Codes, EquipmentSetting[equipment_code] ) )
			RETURN
			    FORMAT ( __Low, "$#,##0" ) & IF ( __Low = __High, "", " to " & FORMAT ( __High, "$#,##0" ) )
		isHidden
```

### Alert Limit Text

Report text, one asset: the reading a page shows and its limit.

```dax
IF ( HASONEVALUE ( DimEquipment[equipment_code] ), [Reading Name] & ", " & [Reading Limit Text] & [Reading Unit] )
		isHidden
```

### Effect Year Note

Report text: what the last 12 months' cost is made of.

```dax
FORMAT ( COALESCE ( [Last 12 Months Unplanned Cost], 0 ), "$#,##0" ) & " in repairs, the rest is hours down"
		isHidden
```

### Effect Failure Note

Report text: what the average failure is made of.

```dax
IF ( ISBLANK ( [Average Failure Cost] ), "", FORMAT ( [Cost per Run-to-Failure], "$#,##0" ) & " repair and " & FORMAT ( [Downtime per Run-to-Failure], "0" ) & " hours down" )
		isHidden
```

### Effect Early Note

Report text: what the average early repair is made of.

```dax
IF ( ISBLANK ( [Average Early Cost] ), "", FORMAT ( [Cost per Early Repair], "$#,##0" ) & " repair and " & FORMAT ( [Downtime per Early Repair], "0" ) & " hours down" )
		isHidden
```

### Order Number

Report text: the order number, written as Atlas writes it for orders that came from there. The load adds 1,000,000 to those, so they can't clash with the sample orders.

```dax
VAR __Id = SELECTEDVALUE ( FactWorkOrder[work_order_id] )
			RETURN
			    IF (
			        [Work Orders] > 0 && NOT ISBLANK ( __Id ),
			        IF ( __Id >= 1000000, "WO" & FORMAT ( __Id - 1000000, "000000" ), FORMAT ( __Id, "0" ) )
			    )
		isHidden
```

### Failure Causes

Different causes behind the failures in context.

```dax
COUNTROWS ( CALCULATETABLE ( SUMMARIZE ( FactWorkOrder, DimFailureMode[root_cause] ), FactWorkOrder[is_planned] = FALSE () ) )
```

### Failed Pieces

Assets with at least one failure in context.

```dax
COUNTROWS ( FILTER ( VALUES ( DimEquipment[equipment_code] ), [Unplanned Failures] > 0 ) )
```

### Repeat Pieces

Assets flagged by the repeat rule. Returns 0 when there is none.

```dax
VAR __Rule = [Repeat Rule]
			RETURN
			    COALESCE ( COUNTROWS ( FILTER ( VALUES ( DimEquipment[equipment_code] ), [Unplanned Failures] >= __Rule ) ), 0 )
```

### Repeat Cost

What the assets flagged by the repeat rule cost in failures.

```dax
VAR __Rule = [Repeat Rule]
			RETURN
			    SUMX ( FILTER ( VALUES ( DimEquipment[equipment_code] ), [Unplanned Failures] >= __Rule ), [Failure Cost] )
```

### Repeat Share

Share of the cost of failures that comes from assets flagged by the repeat rule.

```dax
DIVIDE ( [Repeat Cost], [Failure Cost] )
```

### Repeat Score

Report helper: sorts flagged assets by failures times criticality, and by the higher cost in a tie.

```dax
VAR __Score = [Attention Score]
			RETURN
			    IF ( NOT ISBLANK ( __Score ), __Score * 100000000 + [Failure Cost] )
```

### Top Repeat

Report helper: the flagged asset that comes first.

```dax
VAR __Rows = FILTER ( ADDCOLUMNS ( VALUES ( DimEquipment[equipment_code] ), "@Score", [Repeat Score] ), NOT ISBLANK ( [@Score] ) )
			RETURN
			    MAXX ( TOPN ( 1, __Rows, [@Score], DESC, DimEquipment[equipment_code], ASC ), DimEquipment[equipment_code] )
		isHidden
```

### Is Top Repeat

Report helper: 1 for the six assets at the top of the repeat list.

```dax
VAR __Mine = [Repeat Score]
			RETURN
			    IF ( NOT ISBLANK ( __Mine ) && COUNTROWS ( FILTER ( ALLSELECTED ( DimEquipment ), [Repeat Score] > __Mine ) ) < 6, 1 )
```

### Repeat Row Color

Report formatting helper: tints the asset that comes first.

```dax
VAR __Top = CALCULATE ( [Top Repeat], ALLSELECTED ( DimEquipment ) )
			RETURN
			    IF ( SELECTEDVALUE ( DimEquipment[equipment_code] ) = __Top, "#f6e4df", "#ffffff" )
		isHidden
```

### Repeat Cost Color

Report formatting helper: red for the asset that comes first.

```dax
VAR __Top = CALCULATE ( [Top Repeat], ALLSELECTED ( DimEquipment ) )
			RETURN
			    IF ( SELECTEDVALUE ( DimEquipment[equipment_code] ) = __Top, "#b92b27", "#1f1712" )
		isHidden
```

### Repeat Title

Report text: how many assets the repeat rule flags, and how many of them the list shows. Counts past the list's own six-row filter.

```dax
VAR __All = CALCULATE ( [Repeat Pieces], REMOVEFILTERS ( DimEquipment[equipment_code] ), REMOVEFILTERS ( DimEquipment[equipment_name] ) )
			VAR __How = [Repeat Rule Text]
			RETURN
			    SWITCH (
			        TRUE (),
			        __All = 0, "Nothing here has failed " & __How,
			        __All = 1, "One asset has failed " & __How,
			        FORMAT ( __All, "0" ) & " assets have failed " & __How & IF ( __All > 6, ". Here are the top 6." )
			    )
		isHidden
```

### Failure Dots

Report picture: one dot for each failure over the three years that end on the last day of data.

```dax
VAR __AsOf = [As Of Date]
			VAR __From = EDATE ( __AsOf, -36 )
			VAR __Span = DATEDIFF ( __From, __AsOf, DAY )
			VAR __Top = CALCULATE ( [Top Repeat], ALLSELECTED ( DimEquipment ) )
			VAR __Color = IF ( SELECTEDVALUE ( DimEquipment[equipment_code] ) = __Top, "%23b92b27", "%231f1712" )
			VAR __Days = CALCULATETABLE ( VALUES ( FactWorkOrder[created_date] ), FactWorkOrder[is_planned] = FALSE (), REMOVEFILTERS ( DimDate ) )
			VAR __Dots =
			    CONCATENATEX (
			        __Days,
			        "<circle cx='" & FORMAT ( 8 + 174 * DIVIDE ( DATEDIFF ( __From, FactWorkOrder[created_date], DAY ), __Span ), "0" ) & "' cy='12' r='5' fill='" & __Color & "'/>",
			        "",
			        FactWorkOrder[created_date], ASC
			    )
			RETURN
			    IF (
			        [Unplanned Failures] > 0,
			        "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='190' height='24' viewBox='0 0 190 24'><line x1='1' y1='12' x2='189' y2='12' stroke='%23d3c7ba' stroke-width='1.5'/>" & __Dots & "</svg>"
			    )
		isHidden
		dataCategory: ImageUrl
```

### Week Label

Report text: the seven days that end on the last day of data.

```dax
VAR __AsOf = [As Of Date]
			VAR __From = __AsOf - 6
			RETURN
			    "Last week, " & FORMAT ( __From, "mmm d" ) & " to " & IF ( MONTH ( __From ) = MONTH ( __AsOf ), FORMAT ( DAY ( __AsOf ), "0" ), FORMAT ( __AsOf, "mmm d" ) )
		isHidden
```

### Week Failures

Failures in the last seven days of data. Returns 0 when there are none.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    COALESCE ( CALCULATE ( [Unplanned Failures], DATESINPERIOD ( DimDate[date], __AsOf, -7, DAY ) ), 0 )
```

### Week Failures Note

Report text: the day of the last failure.

```dax
VAR __Last = CALCULATE ( MAX ( FactWorkOrder[created_date] ), FactWorkOrder[is_planned] = FALSE () )
			RETURN
			    IF ( ISBLANK ( __Last ), "none in three years", "last one " & FORMAT ( __Last, "mmm d" ) )
		isHidden
```

### Week Repairs

Repair orders opened in the last seven days of data. Leaves out preventive work.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    COALESCE ( CALCULATE ( [Work Orders], DATESINPERIOD ( DimDate[date], __AsOf, -7, DAY ), DimWorkType[work_type] <> "Preventive" ), 0 )
```

### Week Repairs Note

Report text: the repair opened last week, when there is one.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    SWITCH (
			        [Week Repairs],
			        0, "none opened",
			        1, CALCULATE ( MAX ( FactWorkOrder[title] ), DATESINPERIOD ( DimDate[date], __AsOf, -7, DAY ), DimWorkType[work_type] <> "Preventive", LEFT ( FactWorkOrder[title], 9 ) <> "Live demo" ),
			        "opened last week"
			    )
		isHidden
```

### Week Opened

Work orders opened in the last seven days of data.

```dax
VAR __AsOf = [As Of Date]
			RETURN
			    COALESCE ( CALCULATE ( [Work Orders], DATESINPERIOD ( DimDate[date], __AsOf, -7, DAY ) ), 0 )
```

### Week Closed

Work orders finished in the last seven days of data.

```dax
VAR __AsOf = [As Of Date]
			VAR __From = __AsOf - 6
			RETURN
			    COALESCE ( CALCULATE ( [Work Orders], REMOVEFILTERS ( DimDate ), FactWorkOrder[completed_date] >= __From && FactWorkOrder[completed_date] <= __AsOf ), 0 )
```

### Week Closed Note

Report text: work orders opened in the same week.

```dax
FORMAT ( [Week Opened], "0" ) & " opened"
		isHidden
```

### Cause Pattern

Report text: whether the failures in context share a cause.

```dax
VAR __N = [Unplanned Failures]
			VAR __Kinds = [Failure Causes]
			RETURN
			    SWITCH ( TRUE (), __N < 2, "", __Kinds = 1, "the same cause every time", __Kinds = __N, "a different cause each time", FORMAT ( __Kinds, "0" ) & " different causes" )
		isHidden
```

### Failure Count

Unplanned Failures, with 0 when there are none.

```dax
COALESCE ( [Unplanned Failures], 0 )
```

### Failure Count Note

Report text: the day of the last failure.

```dax
VAR __Last = CALCULATE ( MAX ( FactWorkOrder[created_date] ), FactWorkOrder[is_planned] = FALSE () )
			RETURN
			    IF ( ISBLANK ( __Last ), "in three years", "last one " & FORMAT ( __Last, "mmm d, yyyy" ) )
		isHidden
```

### Failure Cost Shown

Failure Cost, with 0 when there are no failures.

```dax
COALESCE ( [Failure Cost], 0 )
```

### Repair Part Note

Report text: how much of the cost of failures is repairs.

```dax
FORMAT ( COALESCE ( [Unplanned Cost], 0 ), "$#,##0" ) & " in repairs, the rest is hours down"
		isHidden
```

### Failure Hours Shown

Failure Hours, with 0 when there are none.

```dax
COALESCE ( [Failure Hours], 0 )
```

### Failure Hours Note

Report text: what an hour down costs here.

```dax
"at " & [Hour Down Text] & " an hour"
		isHidden
```

### Service Before

For one failure: the day the last preventive job before it was finished.

```dax
VAR __Failed = CALCULATE ( MAX ( FactWorkOrder[created_date] ), FactWorkOrder[is_planned] = FALSE () )
			VAR __Service =
			    CALCULATE (
			        MAX ( FactWorkOrder[completed_date] ),
			        REMOVEFILTERS ( FactWorkOrder ),
			        REMOVEFILTERS ( DimDate ),
			        VALUES ( DimEquipment[equipment_code] ),
			        DimWorkType[work_type] = "Preventive",
			        FactWorkOrder[completed_date] <= __Failed
			    )
			RETURN
			    IF ( NOT ISBLANK ( __Failed ), __Service )
```

### Service Gap

For one failure: days from the last preventive job to the failure.

```dax
VAR __Failed = CALCULATE ( MAX ( FactWorkOrder[created_date] ), FactWorkOrder[is_planned] = FALSE () )
			VAR __Service = [Service Before]
			RETURN
			    IF ( NOT ISBLANK ( __Service ), DATEDIFF ( __Service, __Failed, DAY ) )
```

### Service Text

Report text, one failure: the last service before it, and how long before.

```dax
VAR __Gap = [Service Gap]
			RETURN
			    IF ( [Unplanned Failures] > 0, IF ( ISBLANK ( __Gap ), "None on record", FORMAT ( [Service Before], "mmm d, yyyy" ) & ", " & FORMAT ( __Gap, "0" ) & IF ( __Gap = 1, " day before", " days before" ) ) )
		isHidden
```

### Failure Cost 3 Months Label

Failure Cost 3 Months, with no label on a bar that is 0.

```dax
[Failure Cost 3 Months]
```

### Year Failures

Failures in the year ending on the as-of day.

```dax
VAR __AsOf = [As Of Date]
			VAR __First = CALCULATE ( MIN ( FactReadingDay[date] ), REMOVEFILTERS () )
			VAR __Year = SELECTEDVALUE ( DimDate[year] )
			VAR __End = EDATE ( __AsOf, 12 * ( __Year - YEAR ( __AsOf ) ) )
			VAR __Start = EDATE ( __End, -12 )
			RETURN
			    IF ( NOT ISBLANK ( __Year ) && __End <= __AsOf && __Start >= __First, CALCULATE ( [Unplanned Failures], REMOVEFILTERS ( DimDate ), DimDate[date] > __Start && DimDate[date] <= __End ) )
```

### Week Change

Report text, one repair order: whether it was opened or closed last week.

```dax
VAR __AsOf = [As Of Date]
			VAR __From = __AsOf - 6
			VAR __Closed = CALCULATE ( [Work Orders], DimWorkType[work_type] <> "Preventive", FactWorkOrder[completed_date] >= __From && FactWorkOrder[completed_date] <= __AsOf )
			VAR __Opened = CALCULATE ( [Work Orders], DimWorkType[work_type] <> "Preventive", FactWorkOrder[created_date] >= __From && FactWorkOrder[created_date] <= __AsOf )
			RETURN
			    SWITCH ( TRUE (), __Closed > 0, "Closed", __Opened > 0, "Opened" )
		isHidden
```

### Setting Not Offered

Report helper: an empty value for the settings this page no longer shows, so a save leaves them as they are.

```dax
""
		isHidden
```

### Cost per Failure

Average cost of a failure, repair and hours down.

```dax
DIVIDE ( [Failure Cost], [Unplanned Failures] )
```

### Cost per Failure Note

Report text: what the average is made of.

```dax
IF ( [Unplanned Failures] > 0, FORMAT ( DIVIDE ( [Unplanned Cost], [Unplanned Failures] ), "$#,##0" ) & " repair and " & FORMAT ( DIVIDE ( [Failure Hours], [Unplanned Failures] ), "0" ) & " hours down", "" )
		isHidden
```

### Top Repeat Label

Report text: the asset that failed most.

```dax
IF ( ISBLANK ( [Top Repeat] ), "No repeat failures", [Step One] & ", all failures" )
		isHidden
```

### Top Repeat Cost

What the failures of the asset that failed most cost.

```dax
VAR __Top = [Top Repeat]
			RETURN
			    IF ( ISBLANK ( __Top ), 0, CALCULATE ( [Failure Cost], KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) ) )
```

### Top Repeat Note

Report text: how much of that is repairs.

```dax
VAR __Top = [Top Repeat]
			RETURN
			    IF ( ISBLANK ( __Top ), "", CALCULATE ( [Repair Part Note], KEEPFILTERS ( DimEquipment[equipment_code] = __Top ) ) )
		isHidden
```

### Changed By Name

Report text, one saved change: who saved it, as a first name. The page never shows an email address.

```dax
VAR __Email = SELECTEDVALUE ( SettingHistory[changed_by] )
			VAR __At = SEARCH ( "@", __Email, 1, 0 )
			VAR __User = SUBSTITUTE ( IF ( __At > 0, LEFT ( __Email, __At - 1 ), __Email ), ".", " " )
			VAR __Space = SEARCH ( " ", __User, 1, 0 )
			VAR __First = IF ( __Space > 0, LEFT ( __User, __Space - 1 ), __User )
			RETURN
			    IF ( NOT ISBLANK ( __Email ), UPPER ( LEFT ( __First, 1 ) ) & MID ( __First, 2, 100 ) )
		isHidden
```

### Repeat Rule

Failures it takes before an asset is flagged. Saved on the Settings page; 2 to start with.

```dax
COALESCE ( [Setting Repeat Failures], 2 )
```

### Repeat Rule Text

Report text: the repeat rule in words.

```dax
SWITCH ( [Repeat Rule], 1, "at least once", 2, "more than once", "at least " & FORMAT ( [Repeat Rule], "0" ) & " times" )
		isHidden
```

### Attention Score

Failures times criticality, for an asset flagged by the repeat rule. The list is in this order.

```dax
VAR __Rule = [Repeat Rule]
			VAR __N = [Unplanned Failures]
			RETURN
			    IF ( __N >= __Rule, __N * [Criticality] )
```

### Piece Target

The asset the Settings page will change. NONE makes the save ask for one.

```dax
SELECTEDVALUE ( DimEquipment[equipment_code], "NONE" )
		isHidden
```

### Plant Target

Report helper: the code the save uses for the whole plant.

```dax
"ALL"
		isHidden
```

### Criticality Label

Report text: the box for criticality, with the value in force.

```dax
"Criticality, 1 to 5" & IF ( HASONEVALUE ( DimEquipment[equipment_code] ), " (now " & FORMAT ( [Criticality], "0" ) & ")" )
		isHidden
```

### Repeat Rule Label

Report text: the box for the repeat rule, with the value in force.

```dax
"Failures before an asset is flagged (now " & FORMAT ( [Repeat Rule], "0" ) & ")"
		isHidden
```

### Hour Cost Label

Report text: the box for the cost of an hour down, with the value in force.

```dax
"Cost of an hour down (now " & [Hour Down Text] & ")"
		isHidden
```

### Third Asset

Report helper: the asset behind Step Three.

```dax
VAR __Rule = MAX ( 2, [Repeat Rule] )
			VAR __Top = [Top Repeat]
			VAR __Rows = FILTER ( ADDCOLUMNS ( VALUES ( DimEquipment[equipment_code] ), "@N", [Unplanned Failures], "@Kinds", [Failure Causes], "@Cost", [Failure Cost] ), [@N] >= __Rule && [@Kinds] = 1 && DimEquipment[equipment_code] <> __Top )
			VAR __Pick = TOPN ( 1, __Rows, [@N], DESC, [@Cost], DESC, DimEquipment[equipment_code], ASC )
			VAR __Piece = MAXX ( __Pick, DimEquipment[equipment_code] )
			RETURN
			    __Piece
		isHidden
```

### Top Problem

Report helper: the problem behind Step Two.

```dax
VAR __Modes = FILTER ( ADDCOLUMNS ( VALUES ( DimFailureMode[failure_mode] ), "@Cost", [Failure Cost], "@All", [Unplanned Failures] ), [@All] > 1 )
			VAR __Pick = TOPN ( 1, __Modes, [@Cost], DESC, DimFailureMode[failure_mode], ASC )
			VAR __Mode = MAXX ( __Pick, DimFailureMode[failure_mode] )
			RETURN
			    __Mode
		isHidden
```

### Look 1 Equipment Title

Report helper: Equipment Title for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), "Nothing to look into", CALCULATE ( [Equipment Title], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 1 Equipment Line

Report helper: Equipment Line for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Equipment Line], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 1 Equipment Headline

Report helper: Equipment Headline for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Equipment Headline], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 1 Equipment Detail

Report helper: Equipment Detail for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Equipment Detail], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 1 Failure Count

Report helper: Failure Count for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Count], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 1 Failure Count Note

Report helper: Failure Count Note for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Count Note], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 1 Failure Cost Shown

Report helper: Failure Cost Shown for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Cost Shown], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 1 Repair Part Note

Report helper: Repair Part Note for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Repair Part Note], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 1 Failure Hours Shown

Report helper: Failure Hours Shown for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Hours Shown], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 1 Failure Hours Note

Report helper: Failure Hours Note for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Hours Note], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 1 Life End Text

Report helper: Life End Text for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Life End Text], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 1 Replace Text

Report helper: Replace Text for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Replace Text], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 1 Service Text

Report helper: Service Text for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Service Text], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 1 Failure Hours

Report helper: Failure Hours for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Hours], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 1 Failure Cost

Report helper: Failure Cost for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Cost], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 1 Failure Cost Bar

Report helper: Failure Cost Bar for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Cost Bar], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 1 Unplanned Failures

Report helper: Unplanned Failures for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Unplanned Failures], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 1 Failure Cost 3 Months Label

Report helper: Failure Cost 3 Months Label for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Cost 3 Months Label], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 1 Order Number

Report helper: Order Number for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Order Number], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 1 Order Cost

Report helper: Order Cost for item 1 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Repeat],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Order Cost], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 2 Unplanned Failures

Report helper: Unplanned Failures for item 2 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Problem],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Unplanned Failures], KEEPFILTERS ( DimFailureMode[failure_mode] = __This ) ) )
```

### Look 2 Failure Hours

Report helper: Failure Hours for item 2 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Problem],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Hours], KEEPFILTERS ( DimFailureMode[failure_mode] = __This ) ) )
```

### Look 2 Failure Cost

Report helper: Failure Cost for item 2 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Problem],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Cost], KEEPFILTERS ( DimFailureMode[failure_mode] = __This ) ) )
```

### Look 2 Failure Cost Bar

Report helper: Failure Cost Bar for item 2 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Problem],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Cost Bar], KEEPFILTERS ( DimFailureMode[failure_mode] = __This ) ) )
```

### Look 2 Year Failures

Report helper: Year Failures for item 2 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Top Problem],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Year Failures], KEEPFILTERS ( DimFailureMode[failure_mode] = __This ) ) )
```

### Look 3 Equipment Title

Report helper: Equipment Title for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), "Nothing to look into", CALCULATE ( [Equipment Title], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 3 Equipment Line

Report helper: Equipment Line for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Equipment Line], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 3 Equipment Headline

Report helper: Equipment Headline for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Equipment Headline], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 3 Equipment Detail

Report helper: Equipment Detail for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Equipment Detail], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 3 Failure Count

Report helper: Failure Count for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Count], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 3 Failure Count Note

Report helper: Failure Count Note for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Count Note], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 3 Failure Cost Shown

Report helper: Failure Cost Shown for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Cost Shown], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 3 Repair Part Note

Report helper: Repair Part Note for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Repair Part Note], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 3 Failure Hours Shown

Report helper: Failure Hours Shown for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Hours Shown], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 3 Failure Hours Note

Report helper: Failure Hours Note for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Hours Note], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 3 Life End Text

Report helper: Life End Text for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Life End Text], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 3 Replace Text

Report helper: Replace Text for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Replace Text], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 3 Service Text

Report helper: Service Text for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Service Text], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 3 Failure Hours

Report helper: Failure Hours for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Hours], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 3 Failure Cost

Report helper: Failure Cost for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Cost], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 3 Failure Cost Bar

Report helper: Failure Cost Bar for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Cost Bar], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 3 Unplanned Failures

Report helper: Unplanned Failures for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Unplanned Failures], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 3 Failure Cost 3 Months Label

Report helper: Failure Cost 3 Months Label for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Failure Cost 3 Months Label], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

### Look 3 Order Number

Report helper: Order Number for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Order Number], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
		isHidden
```

### Look 3 Order Cost

Report helper: Order Cost for item 3 under What to look into.

```dax
VAR __This =
			    CALCULATE (
			        [Third Asset],
			        REMOVEFILTERS ( DimFailureMode ),
			        REMOVEFILTERS ( DimDate ),
			        REMOVEFILTERS ( FactWorkOrder[created_date], FactWorkOrder[work_order_id], FactWorkOrder[title], FactWorkOrder[status_name] ),
			        REMOVEFILTERS ( DimEquipment[equipment_code], DimEquipment[equipment_name] )
			    )
			RETURN
			    IF ( ISBLANK ( __This ), BLANK (), CALCULATE ( [Order Cost], KEEPFILTERS ( DimEquipment[equipment_code] = __This ) ) )
```

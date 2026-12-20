# Pump Health model

Auto-generated from `report/Pump Health/Pump Health Dashboard.SemanticModel`.

## Entity relationship diagram

```mermaid
erDiagram
    DimAsset ||--o{ FactSensorReadings : "asset_id"
    DimSite ||--o{ FactSensorReadings : "site_id"
    DimDate ||--o{ FactSensorReadings : "reading_date"
    DimAsset ||--o{ FactWorkOrders : "asset_id"
    DimSite ||--o{ FactWorkOrders : "site_id"
    DimDate ||--o{ FactWorkOrders : "created_date"
    DimAsset {
        int64 asset_id "PK"
        int64 site_id
        string asset_name
        string pump_type
        string manufacturer
        dateTime install_date
        int64 rated_pressure_psi
        decimal vibration_threshold_rms
    }
    DimDate {
        dateTime date "PK"
        int64 year
        int64 quarter
        int64 month_num
        string month_name
        string year_month
        int64 week_of_year
    }
    DimSite {
        int64 site_id "PK"
        string site_name
        string region
        string site_type
    }
    FactSensorReadings {
        dateTime reading_date "hidden"
        int64 asset_id "hidden"
        int64 site_id "hidden"
        decimal vibration_rms
        decimal temperature_c
        decimal pressure_psi
        decimal elapsed_hours
    }
    FactWorkOrders {
        string work_order_id
        int64 asset_id "hidden"
        int64 site_id "hidden"
        dateTime created_date "hidden"
        dateTime completed_date
        string order_type
        string priority
        string status
        decimal downtime_hours
        decimal labor_cost
        decimal parts_cost
    }
    _Measures {
        int64 Value "hidden"
    }
```

## Tables and columns

### DimAsset

Industrial pumps monitored by daily SCADA summaries.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| asset_id | int64 | 0 |  | yes |  |
| site_id | int64 | 0 |  |  |  |
| asset_name | string |  |  |  |  |
| pump_type | string |  |  |  |  |
| manufacturer | string |  |  |  |  |
| install_date | dateTime | yyyy-mm-dd |  |  |  |
| rated_pressure_psi | int64 | #,##0 |  |  |  |
| vibration_threshold_rms | decimal | 0.0 |  |  |  |

### DimDate

Daily calendar covering 2025-01-01 through 2026-12-31.

Data category: `Time`

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| date | dateTime | yyyy-mm-dd |  | yes |  |
| year | int64 | 0 |  |  |  |
| quarter | int64 | 0 |  |  |  |
| month_num | int64 | 0 |  |  |  |
| month_name | string |  |  |  |  |
| year_month | string |  |  |  |  |
| week_of_year | int64 | 0 |  |  |  |

### DimSite

Water and industrial operating sites in the synthetic sample.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| site_id | int64 | 0 |  | yes |  |
| site_name | string |  |  |  |  |
| region | string |  |  |  |  |
| site_type | string |  |  |  |  |

### FactSensorReadings

Daily pump sensor summaries for calendar year 2026.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| reading_date | dateTime | yyyy-mm-dd | yes |  |  |
| asset_id | int64 | 0 | yes |  |  |
| site_id | int64 | 0 | yes |  |  |
| vibration_rms | decimal | 0.000 |  |  |  |
| temperature_c | decimal | 0.00 |  |  |  |
| pressure_psi | decimal | 0.00 |  |  |  |
| elapsed_hours | decimal | #,##0.0 |  |  |  |

### FactWorkOrders

CMMS work orders for preventive, corrective, and emergency pump maintenance.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| work_order_id | string |  |  |  |  |
| asset_id | int64 | 0 | yes |  |  |
| site_id | int64 | 0 | yes |  |  |
| created_date | dateTime | yyyy-mm-dd | yes |  |  |
| completed_date | dateTime | yyyy-mm-dd |  |  |  |
| order_type | string |  |  |  |  |
| priority | string |  |  |  |  |
| status | string |  |  |  |  |
| downtime_hours | decimal | #,##0.0 |  |  |  |
| labor_cost | decimal | $#,##0.00 |  |  |  |
| parts_cost | decimal | $#,##0.00 |  |  |  |

### _Measures

Dedicated measure table for maintenance, reliability, and sensor-health KPIs.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Value | int64 |  | yes |  |  |

## Measures

| Measure | Table | Folder | Format | Description |
| --- | --- | --- | --- | --- |
| Total Work Orders | _Measures | Maintenance | #,##0 | Count of CMMS work orders in the current filter context. |
| Open Work Orders | _Measures | Maintenance | #,##0 | Work orders that are still Open or In Progress. |
| Emergency Work Orders | _Measures | Maintenance | #,##0 | Work orders classified as Emergency. |
| Emergency WO % | _Measures | Reliability | 0.0% | Share of work orders that are Emergency. |
| Total Maintenance Cost | _Measures | Maintenance | $#,##0.00 | Combined labor and parts cost for work orders in context. |
| Total Downtime Hours | _Measures | Reliability | #,##0.0 | Total recorded downtime hours from work orders. |
| Avg Vibration RMS | _Measures | Sensor Health | 0.000 | Average daily vibration RMS across sensor readings in context. |
| Max Vibration RMS | _Measures | Sensor Health | 0.000 | Maximum daily vibration RMS across sensor readings in context. |
| Pumps Above Threshold | _Measures | Sensor Health | #,##0 | Count of pumps whose maximum vibration RMS exceeds the asset threshold. |

## Measure expressions

### Total Work Orders

Count of CMMS work orders in the current filter context.

```dax
COUNTROWS ( FactWorkOrders )
```

### Open Work Orders

Work orders that are still Open or In Progress.

```dax
CALCULATE (
			    [Total Work Orders],
			    FactWorkOrders[status] IN { "Open", "In Progress" }
			)
```

### Emergency Work Orders

Work orders classified as Emergency.

```dax
CALCULATE (
			    [Total Work Orders],
			    FactWorkOrders[order_type] = "Emergency"
			)
```

### Emergency WO %

Share of work orders that are Emergency.

```dax
DIVIDE ( [Emergency Work Orders], [Total Work Orders] )
```

### Total Maintenance Cost

Combined labor and parts cost for work orders in context.

```dax
SUM ( FactWorkOrders[labor_cost] ) + SUM ( FactWorkOrders[parts_cost] )
```

### Total Downtime Hours

Total recorded downtime hours from work orders.

```dax
SUM ( FactWorkOrders[downtime_hours] )
```

### Avg Vibration RMS

Average daily vibration RMS across sensor readings in context.

```dax
AVERAGE ( FactSensorReadings[vibration_rms] )
```

### Max Vibration RMS

Maximum daily vibration RMS across sensor readings in context.

```dax
MAX ( FactSensorReadings[vibration_rms] )
```

### Pumps Above Threshold

Count of pumps whose maximum vibration RMS exceeds the asset threshold.

```dax
VAR AssetStatus =
			    ADDCOLUMNS (
			        VALUES ( DimAsset[asset_id] ),
			        "@MaxVibration", [Max Vibration RMS],
			        "@Threshold", CALCULATE ( MAX ( DimAsset[vibration_threshold_rms] ) )
			    )
			RETURN
			    COUNTROWS (
			        FILTER (
			            AssetStatus,
			            NOT ISBLANK ( [@MaxVibration] )
			                && [@MaxVibration] > [@Threshold]
			        )
			    )
```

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
| asset_id | int64 | 0 |  | yes | Surrogate key for the pump asset. |
| site_id | int64 | 0 |  |  | Site that owns the pump. Used for reference; fact tables carry the site relationship. |
| asset_name | string |  |  |  | Pump display name, Pump-01 through Pump-12 in the sample. |
| pump_type | string |  |  |  | Pump construction type, such as Centrifugal or Vertical Turbine. |
| manufacturer | string |  |  |  | Manufacturer of the pump. |
| install_date | dateTime | yyyy-mm-dd |  |  | Date the pump was installed. |
| rated_pressure_psi | int64 | #,##0 |  |  | Rated discharge pressure in psi. |
| vibration_threshold_rms | decimal | 0.0 |  |  | Vibration RMS threshold that flags the pump as above limit. |

### DimDate

Daily calendar covering 2025-01-01 through 2026-12-31.

Data category: `Time`

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| date | dateTime | yyyy-mm-dd |  | yes | Calendar date and key for the date table. |
| year | int64 | 0 |  |  | Calendar year. |
| quarter | int64 | 0 |  |  | Calendar quarter, 1 through 4. |
| month_num | int64 | 0 |  |  | Month number, 1 through 12. Sorts month_name. |
| month_name | string |  |  |  | Month name, sorted by month_num. |
| year_month | string |  |  |  | Year and month label used by the Overview month slicer, formatted YYYY-MM. |
| week_of_year | int64 | 0 |  |  | ISO-style week number of the year. |

### DimSite

Water and industrial operating sites in the synthetic sample.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| site_id | int64 | 0 |  | yes | Surrogate key for the operating site. |
| site_name | string |  |  |  | Display name of the site, used by slicers and site comparisons. |
| region | string |  |  |  | Operating region for the site. |
| site_type | string |  |  |  | Site classification such as Water Treatment, Lift Station, or Intake. |

### FactSensorReadings

Daily pump sensor summaries for calendar year 2026.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| reading_date | dateTime | yyyy-mm-dd | yes |  | Reading date. Hidden because DimDate carries the calendar relationship. |
| asset_id | int64 | 0 | yes |  | Pump key. Hidden because DimAsset carries the asset attributes. |
| site_id | int64 | 0 | yes |  | Site key. Hidden because DimSite carries the site attributes. |
| vibration_rms | decimal | 0.000 |  |  | Daily vibration RMS for the pump. |
| temperature_c | decimal | 0.00 |  |  | Daily average bearing or casing temperature in Celsius. |
| pressure_psi | decimal | 0.00 |  |  | Daily average discharge pressure in psi. |
| elapsed_hours | decimal | #,##0.0 |  |  | Cumulative runtime hours recorded for the pump on the reading date. |

### FactWorkOrders

CMMS work orders for preventive, corrective, and emergency pump maintenance.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| work_order_id | string |  |  |  | Work order identifier from the CMMS extract. |
| asset_id | int64 | 0 | yes |  | Pump key. Hidden because DimAsset carries the asset attributes. |
| site_id | int64 | 0 | yes |  | Site key. Hidden because DimSite carries the site attributes. |
| created_date | dateTime | yyyy-mm-dd | yes |  | Date the work order was created. Hidden because DimDate carries the calendar relationship. |
| completed_date | dateTime | yyyy-mm-dd |  |  | Date the work order was completed, blank while the order is still open. |
| order_type | string |  |  |  | Work order type: Preventive, Corrective, or Emergency. |
| priority | string |  |  |  | Work order priority. |
| status | string |  |  |  | Work order status, including Open, In Progress, and Completed. |
| downtime_hours | decimal | #,##0.0 |  |  | Downtime hours recorded against the work order. |
| labor_cost | decimal | $#,##0.00 |  |  | Labor cost recorded against the work order. |
| parts_cost | decimal | $#,##0.00 |  |  | Parts cost recorded against the work order. |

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

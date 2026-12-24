/*
  01  Create the schemas and tables. Run once in a new, empty warehouse.

  inbox  the files exactly as they arrived. Emptied before every load.
  stg    every row ever received, one row per key. Never emptied.
  ref    small lookup tables you can edit.
  dw     the star schema that Power BI reads.

  Written for Microsoft Fabric Data Warehouse. Three differences from SQL Server:
  varchar only (no nvarchar), datetime2 needs a precision, and keys are NOT ENFORCED,
  so the load procedures and 04_check_the_load.sql guard against duplicates.
*/

CREATE SCHEMA inbox;
GO
CREATE SCHEMA stg;
GO
CREATE SCHEMA ref;
GO
CREATE SCHEMA dw;
GO

/* ---------- inbox: one table per file ---------- */

CREATE TABLE inbox.sensor_hour (
    asset_id           varchar(50)   NOT NULL,
    site               varchar(20)   NULL,
    hour_utc           datetime2(0)  NOT NULL,
    vibration_avg      decimal(9,3)  NULL,
    vibration_max      decimal(9,3)  NULL,
    temperature_avg_c  decimal(9,1)  NULL,
    pressure_avg_psi   decimal(9,1)  NULL,
    run_minutes        smallint      NULL,
    reading_count      int           NULL,
    quality            varchar(10)   NULL
);

CREATE TABLE inbox.work_order (
    id                                bigint        NOT NULL,
    created_at                        datetime2(0)  NOT NULL,
    updated_at                        datetime2(0)  NOT NULL,
    title                             varchar(400)  NULL,
    status                            smallint      NULL,
    priority                          smallint      NULL,
    asset_id                          bigint        NULL,
    location_id                       bigint        NULL,
    category_id                       bigint        NULL,
    parent_preventive_maintenance_id  bigint        NULL,
    estimated_start_date              datetime2(0)  NULL,
    due_date                          datetime2(0)  NULL,
    completed_on                      datetime2(0)  NULL,
    archived                          bit           NULL
);

CREATE TABLE inbox.work_order_status (
    rev            bigint        NOT NULL,
    work_order_id  bigint        NOT NULL,
    status         smallint      NULL,
    changed_at     datetime2(0)  NOT NULL
);

CREATE TABLE inbox.asset_downtime (
    id          bigint        NOT NULL,
    asset_id    bigint        NOT NULL,
    starts_on   datetime2(0)  NOT NULL,
    duration    bigint        NULL,
    updated_at  datetime2(0)  NULL
);

CREATE TABLE inbox.labor (
    id             bigint         NOT NULL,
    work_order_id  bigint         NOT NULL,
    hourly_rate    decimal(12,2)  NULL,
    duration       bigint         NULL,
    started_at     datetime2(0)   NULL
);

CREATE TABLE inbox.additional_cost (
    id             bigint         NOT NULL,
    work_order_id  bigint         NOT NULL,
    cost           decimal(12,2)  NULL,
    description    varchar(400)   NULL
);

CREATE TABLE inbox.part_used (
    id             bigint         NOT NULL,
    work_order_id  bigint         NOT NULL,
    part_name      varchar(200)   NULL,
    quantity       decimal(12,2)  NULL,
    unit_cost      decimal(12,2)  NULL
);

CREATE TABLE inbox.custom_field_value (
    id             bigint        NOT NULL,
    work_order_id  bigint        NOT NULL,
    label          varchar(200)  NOT NULL,
    value          varchar(400)  NULL
);

/* These six arrive as full lists every time, so they need no history in stg. */

CREATE TABLE inbox.work_order_id_list (
    id  bigint  NOT NULL
);

CREATE TABLE inbox.asset (
    id                bigint         NOT NULL,
    name              varchar(200)   NULL,
    bar_code          varchar(50)    NULL,
    location_id       bigint         NULL,
    acquisition_cost  decimal(12,2)  NULL,
    in_service_date   datetime2(0)   NULL,
    manufacturer      varchar(200)   NULL,
    model             varchar(200)   NULL,
    archived          bit            NULL
);

CREATE TABLE inbox.location (
    id    bigint        NOT NULL,
    name  varchar(200)  NULL
);

CREATE TABLE inbox.work_order_category (
    id    bigint        NOT NULL,
    name  varchar(200)  NULL
);

CREATE TABLE inbox.pump_detail (
    pump_code                varchar(50)    NOT NULL,
    pump_type                varchar(50)    NULL,
    standby_role             varchar(20)    NULL,
    criticality              smallint       NULL,
    design_life_years        smallint       NULL,
    replacement_cost         decimal(12,2)  NULL,
    vibration_limit          decimal(9,3)   NULL,
    normal_pressure_psi      decimal(9,1)   NULL,
    pressure_drop_limit_pct  decimal(5,2)   NULL,
    valid_from               datetime2(0)   NOT NULL
);

CREATE TABLE inbox.tag_map (
    tag         varchar(50)   NOT NULL,
    pump_code   varchar(50)   NOT NULL,
    valid_from  datetime2(0)  NOT NULL,
    valid_to    datetime2(0)  NOT NULL
);
GO

/* ---------- stg: the same columns, plus when each row was loaded ---------- */

CREATE TABLE stg.sensor_hour (
    asset_id           varchar(50)   NOT NULL,
    site               varchar(20)   NULL,
    hour_utc           datetime2(0)  NOT NULL,
    vibration_avg      decimal(9,3)  NULL,
    vibration_max      decimal(9,3)  NULL,
    temperature_avg_c  decimal(9,1)  NULL,
    pressure_avg_psi   decimal(9,1)  NULL,
    run_minutes        smallint      NULL,
    reading_count      int           NULL,
    quality            varchar(10)   NULL,
    loaded_at_utc      datetime2(0)  NOT NULL
);

CREATE TABLE stg.work_order (
    id                                bigint        NOT NULL,
    created_at                        datetime2(0)  NOT NULL,
    updated_at                        datetime2(0)  NOT NULL,
    title                             varchar(400)  NULL,
    status                            smallint      NULL,
    priority                          smallint      NULL,
    asset_id                          bigint        NULL,
    location_id                       bigint        NULL,
    category_id                       bigint        NULL,
    parent_preventive_maintenance_id  bigint        NULL,
    estimated_start_date              datetime2(0)  NULL,
    due_date                          datetime2(0)  NULL,
    completed_on                      datetime2(0)  NULL,
    archived                          bit           NULL,
    is_deleted                        bit           NOT NULL,
    loaded_at_utc                     datetime2(0)  NOT NULL
);

CREATE TABLE stg.work_order_status (
    rev            bigint        NOT NULL,
    work_order_id  bigint        NOT NULL,
    status         smallint      NULL,
    changed_at     datetime2(0)  NOT NULL,
    loaded_at_utc  datetime2(0)  NOT NULL
);

CREATE TABLE stg.asset_downtime (
    id             bigint        NOT NULL,
    asset_id       bigint        NOT NULL,
    starts_on      datetime2(0)  NOT NULL,
    duration       bigint        NULL,
    updated_at     datetime2(0)  NULL,
    loaded_at_utc  datetime2(0)  NOT NULL
);

CREATE TABLE stg.labor (
    id             bigint         NOT NULL,
    work_order_id  bigint         NOT NULL,
    hourly_rate    decimal(12,2)  NULL,
    duration       bigint         NULL,
    started_at     datetime2(0)   NULL,
    loaded_at_utc  datetime2(0)   NOT NULL
);

CREATE TABLE stg.additional_cost (
    id             bigint         NOT NULL,
    work_order_id  bigint         NOT NULL,
    cost           decimal(12,2)  NULL,
    description    varchar(400)   NULL,
    loaded_at_utc  datetime2(0)   NOT NULL
);

CREATE TABLE stg.part_used (
    id             bigint         NOT NULL,
    work_order_id  bigint         NOT NULL,
    part_name      varchar(200)   NULL,
    quantity       decimal(12,2)  NULL,
    unit_cost      decimal(12,2)  NULL,
    loaded_at_utc  datetime2(0)   NOT NULL
);

CREATE TABLE stg.custom_field_value (
    id             bigint        NOT NULL,
    work_order_id  bigint        NOT NULL,
    label          varchar(200)  NOT NULL,
    value          varchar(400)  NULL,
    loaded_at_utc  datetime2(0)  NOT NULL
);
GO

/* Two scratch tables the warehouse load fills and empties by itself. */

CREATE TABLE stg.pump_now (
    pump_code                varchar(50)    NOT NULL,
    pump_name                varchar(200)   NULL,
    site_key                 bigint         NULL,
    pump_type                varchar(50)    NULL,
    standby_role             varchar(20)    NULL,
    criticality              smallint       NULL,
    manufacturer             varchar(200)   NULL,
    model                    varchar(200)   NULL,
    in_service_date          date           NULL,
    design_life_years        smallint       NULL,
    purchase_cost            decimal(12,2)  NULL,
    replacement_cost         decimal(12,2)  NULL,
    vibration_limit          decimal(9,3)   NULL,
    normal_pressure_psi      decimal(9,1)   NULL,
    pressure_drop_limit_pct  decimal(5,2)   NULL,
    is_archived              bit            NOT NULL,
    changed_from             datetime2(0)   NOT NULL,
    version_text             varchar(2000)  NOT NULL
);

CREATE TABLE stg.order_cause (
    work_order_id  bigint        NOT NULL,
    failure_mode   varchar(200)  NOT NULL,
    root_cause     varchar(400)  NOT NULL,
    is_failure     bit           NOT NULL
);
GO

/* ---------- ref: check these against your own Atlas ---------- */

CREATE TABLE ref.work_order_status (
    status       smallint     NOT NULL,
    status_name  varchar(30)  NOT NULL
);

CREATE TABLE ref.work_order_priority (
    priority       smallint     NOT NULL,
    priority_name  varchar(30)  NOT NULL
);

/* Categories that aren't a way a pump fails. Every other category counts as a failure mode. */
CREATE TABLE ref.other_category (
    category_name  varchar(200)  NOT NULL
);

/* How many seconds one unit of an Atlas duration is: 1 for seconds, 60 for minutes. */
CREATE TABLE ref.duration_unit (
    source_table      varchar(50)  NOT NULL,
    seconds_per_unit  int          NOT NULL
);

/* ASSUMPTION: these numbers match the fake data. Confirm them in Atlas before loading real work orders. */
INSERT INTO ref.work_order_status (status, status_name)
SELECT 0, 'Open'        UNION ALL
SELECT 1, 'In progress' UNION ALL
SELECT 2, 'On hold'     UNION ALL
SELECT 3, 'Complete';

INSERT INTO ref.work_order_priority (priority, priority_name)
SELECT 0, 'None'   UNION ALL
SELECT 1, 'Low'    UNION ALL
SELECT 2, 'Medium' UNION ALL
SELECT 3, 'High';

INSERT INTO ref.other_category (category_name)
SELECT 'Preventive maintenance' UNION ALL
SELECT 'General repair';

INSERT INTO ref.duration_unit (source_table, seconds_per_unit)
SELECT 'asset_downtime', 1 UNION ALL
SELECT 'labor', 1;
GO

/* ---------- dw: dimensions ---------- */

CREATE TABLE dw.dim_date (
    date          date         NOT NULL,
    year          smallint     NOT NULL,
    quarter       smallint     NOT NULL,
    month         smallint     NOT NULL,
    month_name    varchar(20)  NOT NULL,
    week_start    date         NOT NULL,  -- Monday
    day_name      varchar(20)  NOT NULL
);

CREATE TABLE dw.dim_site (
    site_key   bigint        NOT NULL,    -- the Atlas location id
    site_name  varchar(200)  NOT NULL
);

/* One row per version of a pump (Type 2). A changed limit starts a new row, so old alerts keep the old limit. */
CREATE TABLE dw.dim_pump (
    pump_key                 int            NOT NULL,
    pump_code                varchar(50)    NOT NULL,
    pump_name                varchar(200)   NULL,
    site_key                 bigint         NULL,
    pump_type                varchar(50)    NULL,
    standby_role             varchar(20)    NULL,
    criticality              smallint       NULL,
    manufacturer             varchar(200)   NULL,
    model                    varchar(200)   NULL,
    in_service_date          date           NULL,
    design_life_years        smallint       NULL,
    purchase_cost            decimal(12,2)  NULL,
    replacement_cost         decimal(12,2)  NULL,
    vibration_limit          decimal(9,3)   NULL,
    normal_pressure_psi      decimal(9,1)   NULL,
    pressure_drop_limit_pct  decimal(5,2)   NULL,
    is_archived              bit            NOT NULL,
    version_text             varchar(2000)  NOT NULL,  -- every tracked column joined up, to spot a change
    valid_from               datetime2(0)   NOT NULL,
    valid_to                 datetime2(0)   NOT NULL,
    is_current               bit            NOT NULL
);

CREATE TABLE dw.dim_alert_type (
    alert_type_key  int          NOT NULL,
    alert_type      varchar(30)  NOT NULL
);

CREATE TABLE dw.dim_work_type (
    work_type_key  int          NOT NULL,
    work_type      varchar(30)  NOT NULL,
    priority_name  varchar(30)  NOT NULL
);

CREATE TABLE dw.dim_failure_mode (
    failure_mode_key  int           NOT NULL,
    failure_mode      varchar(200)  NOT NULL,
    root_cause        varchar(400)  NOT NULL,
    is_failure        bit           NOT NULL
);

/* ---------- dw: facts ---------- */

/* One row per pump per hour. Readings are blank when the pump was off or the sensor was bad. */
CREATE TABLE dw.fact_pump_hour (
    pump_key           int           NOT NULL,
    site_key           bigint        NULL,
    date               date          NOT NULL,
    hour_utc           datetime2(0)  NOT NULL,
    vibration_avg      decimal(9,3)  NULL,
    vibration_max      decimal(9,3)  NULL,
    temperature_avg_c  decimal(9,1)  NULL,
    pressure_avg_psi   decimal(9,1)  NULL,
    run_minutes        smallint      NULL,
    reading_count      int           NULL,
    is_good_quality    bit           NOT NULL
);

/* One row per run of days when a pump's daily average was past its limit. */
CREATE TABLE dw.fact_alert (
    alert_key             int            NOT NULL,
    pump_key              int            NOT NULL,
    site_key              bigint         NULL,
    alert_type_key        int            NOT NULL,
    start_date            date           NOT NULL,
    last_date             date           NOT NULL,
    is_open               bit            NOT NULL,
    days_in_alert         int            NOT NULL,
    limit_value           decimal(9,3)   NULL,
    worst_value           decimal(9,3)   NULL,
    work_order_id         bigint         NULL,
    days_to_work_order    int            NULL,
    pump_stopped_at       datetime2(0)   NULL,
    days_of_warning       int            NULL,
    outcome               varchar(30)    NOT NULL
);

/* One row per work order, filled in as the job moves along. */
CREATE TABLE dw.fact_work_order (
    work_order_id     bigint         NOT NULL,
    title             varchar(400)   NULL,
    status_name       varchar(30)    NOT NULL,
    pump_key          int            NULL,
    site_key          bigint         NULL,
    work_type_key     int            NOT NULL,
    failure_mode_key  int            NOT NULL,
    created_date      date           NOT NULL,
    scheduled_date    date           NULL,
    started_date      date           NULL,
    due_date          date           NULL,
    completed_date    date           NULL,
    created_at        datetime2(0)   NOT NULL,
    started_at        datetime2(0)   NULL,
    completed_at      datetime2(0)   NULL,
    is_planned        bit            NOT NULL,
    is_complete       bit            NOT NULL,
    days_late         int            NULL,       -- 0 when finished on time, blank while open
    labor_hours       decimal(12,2)  NOT NULL,
    labor_cost        decimal(12,2)  NOT NULL,
    parts_cost        decimal(12,2)  NOT NULL,
    other_cost        decimal(12,2)  NOT NULL,
    total_cost        decimal(12,2)  NOT NULL
);

/* One row per time a pump was out of service. */
CREATE TABLE dw.fact_downtime (
    downtime_id       bigint         NOT NULL,
    pump_key          int            NULL,
    site_key          bigint         NULL,
    failure_mode_key  int            NULL,
    work_order_id     bigint         NULL,
    start_date        date           NOT NULL,
    started_at        datetime2(0)   NOT NULL,
    ended_at          datetime2(0)   NULL,
    downtime_hours    decimal(12,2)  NULL,
    is_planned        bit            NULL        -- blank when no work order explains it
);

/* ---------- dw: housekeeping ---------- */

/* Sensor tags that match no pump. Fix these in tag_map and the next load picks the rows up. */
CREATE TABLE dw.unmatched_tag (
    tag         varchar(50)   NOT NULL,
    first_hour  datetime2(0)  NOT NULL,
    last_hour   datetime2(0)  NOT NULL,
    hours       int           NOT NULL
);

CREATE TABLE dw.load_log (
    loaded_at_utc     datetime2(0)  NOT NULL,
    data_up_to_utc    datetime2(0)  NOT NULL,
    pump_hours        bigint        NOT NULL,
    alerts            int           NOT NULL,
    work_orders       int           NOT NULL,
    downtimes         int           NOT NULL,
    unmatched_tags    int           NOT NULL
);
GO

/* ---------- keys: Fabric records them for the query planner but doesn't enforce them ---------- */

ALTER TABLE dw.dim_date         ADD CONSTRAINT pk_dim_date         PRIMARY KEY NONCLUSTERED (date)             NOT ENFORCED;
ALTER TABLE dw.dim_site         ADD CONSTRAINT pk_dim_site         PRIMARY KEY NONCLUSTERED (site_key)         NOT ENFORCED;
ALTER TABLE dw.dim_pump         ADD CONSTRAINT pk_dim_pump         PRIMARY KEY NONCLUSTERED (pump_key)         NOT ENFORCED;
ALTER TABLE dw.dim_alert_type   ADD CONSTRAINT pk_dim_alert_type   PRIMARY KEY NONCLUSTERED (alert_type_key)   NOT ENFORCED;
ALTER TABLE dw.dim_work_type    ADD CONSTRAINT pk_dim_work_type    PRIMARY KEY NONCLUSTERED (work_type_key)    NOT ENFORCED;
ALTER TABLE dw.dim_failure_mode ADD CONSTRAINT pk_dim_failure_mode PRIMARY KEY NONCLUSTERED (failure_mode_key) NOT ENFORCED;
GO

/* ---------- rows that never change ---------- */

INSERT INTO dw.dim_date (date, year, quarter, month, month_name, week_start, day_name)
SELECT d.date,
       YEAR(d.date),
       DATEPART(quarter, d.date),
       MONTH(d.date),
       DATENAME(month, d.date),
       DATEADD(day, -(DATEDIFF(day, CAST('2024-01-01' AS date), d.date) % 7), d.date),  -- 2024-01-01 was a Monday
       DATENAME(weekday, d.date)
FROM (
    SELECT DATEADD(day, s.value, CAST('2024-01-01' AS date)) AS date
    FROM GENERATE_SERIES(0, 2921, 1) AS s        -- through December 31, 2031
) AS d;

INSERT INTO dw.dim_alert_type (alert_type_key, alert_type)
SELECT 1, 'Vibration' UNION ALL
SELECT 2, 'Pressure';

INSERT INTO dw.dim_work_type (work_type_key, work_type, priority_name)
SELECT w.first_key + p.priority, w.work_type, p.priority_name
FROM (
    SELECT 10 AS first_key, 'Preventive' AS work_type UNION ALL
    SELECT 20, 'Corrective' UNION ALL
    SELECT 30, 'Emergency'
) AS w
CROSS JOIN ref.work_order_priority AS p;
GO

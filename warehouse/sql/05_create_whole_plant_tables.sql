/*
  05  Create the tables for the whole plant. Needs scripts 01 to 04 first.

  The pump star in dw stays as it is, and the pump report keeps reading it. The new schema, plant, holds every
  piece of equipment, pumps included, with one set of tables that fits them all.
  Safe to run again: it rebuilds these tables, and 06 and 07 fill them.
*/

IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'plant') EXEC('CREATE SCHEMA plant');
GO

DROP TABLE IF EXISTS inbox.equipment;
DROP TABLE IF EXISTS inbox.measure;
DROP TABLE IF EXISTS inbox.equipment_measure;
DROP TABLE IF EXISTS inbox.reading_day;
DROP TABLE IF EXISTS stg.reading_day;
DROP TABLE IF EXISTS stg.equipment_key;
DROP TABLE IF EXISTS stg.plant_order_cause;
DROP TABLE IF EXISTS plant.dim_equipment;
DROP TABLE IF EXISTS plant.dim_measure;
DROP TABLE IF EXISTS plant.dim_failure_mode;
DROP TABLE IF EXISTS plant.equipment_measure;
DROP TABLE IF EXISTS plant.fact_reading_day;
DROP TABLE IF EXISTS plant.fact_work_order;
DROP TABLE IF EXISTS plant.fact_downtime;
DROP TABLE IF EXISTS plant.fact_alert;
DROP TABLE IF EXISTS plant.load_log;
GO

/* ---------- inbox: full lists, except reading_day, which can be one day or three years ---------- */

CREATE TABLE inbox.equipment (
    equipment_code     varchar(50)    NOT NULL,   -- the barcode in Atlas
    equipment_class    varchar(50)    NOT NULL,
    equipment_type     varchar(50)    NULL,
    area               varchar(50)    NULL,
    parent_code        varchar(50)    NULL,
    standby_role       varchar(20)    NULL,
    criticality        smallint       NULL,
    design_life_years  smallint       NULL,
    replacement_cost   decimal(12,2)  NULL
);

CREATE TABLE inbox.measure (
    measure_code  varchar(50)   NOT NULL,
    measure_name  varchar(100)  NOT NULL,
    unit          varchar(20)   NULL,
    bad_side      varchar(10)   NOT NULL     -- High: too much is bad. Low: too little is bad
);

CREATE TABLE inbox.equipment_measure (
    equipment_code  varchar(50)   NOT NULL,
    measure_code    varchar(50)   NOT NULL,
    normal_value    decimal(9,3)  NULL,
    limit_value     decimal(9,3)  NULL
);

CREATE TABLE inbox.reading_day (
    equipment_code  varchar(50)   NOT NULL,
    measure_code    varchar(50)   NOT NULL,
    date            date          NOT NULL,
    avg_value       decimal(9,3)  NULL,
    worst_value     decimal(9,3)  NULL,
    run_minutes     smallint      NULL,
    quality         varchar(10)   NULL
);

/* ---------- stg ---------- */

CREATE TABLE stg.reading_day (
    equipment_code  varchar(50)   NOT NULL,
    measure_code    varchar(50)   NOT NULL,
    date            date          NOT NULL,
    avg_value       decimal(9,3)  NULL,
    worst_value     decimal(9,3)  NULL,
    run_minutes     smallint      NULL,
    quality         varchar(10)   NULL,
    loaded_at_utc   datetime2(0)  NOT NULL
);

/* A piece gets its number once and keeps it. */
CREATE TABLE stg.equipment_key (
    equipment_code  varchar(50)  NOT NULL,
    equipment_key   int          NOT NULL
);

CREATE TABLE stg.plant_order_cause (
    work_order_id  bigint        NOT NULL,
    failure_mode   varchar(200)  NOT NULL,
    root_cause     varchar(400)  NOT NULL,
    is_failure     int           NOT NULL
);

/* ---------- plant: dimensions. Dates, sites and work types are shared with dw ---------- */

/* One row per piece of equipment. equipment_code never changes, and equipment_key stays with it. */
CREATE TABLE plant.dim_equipment (
    equipment_key      int            NOT NULL,
    equipment_code     varchar(50)    NOT NULL,
    equipment_name     varchar(200)   NULL,
    equipment_class    varchar(50)    NOT NULL,
    equipment_group    varchar(50)    NOT NULL,   -- Moving water, Treating water, or Controls and power
    equipment_type     varchar(50)    NULL,
    site_key           bigint         NULL,
    area               varchar(50)    NULL,
    parent_code        varchar(50)    NULL,
    standby_role       varchar(20)    NULL,
    criticality        smallint       NULL,
    manufacturer       varchar(200)   NULL,
    model              varchar(200)   NULL,
    in_service_date    date           NULL,
    design_life_years  smallint       NULL,
    purchase_cost      decimal(12,2)  NULL,
    replacement_cost   decimal(12,2)  NULL,
    is_archived        bit            NOT NULL
);

CREATE TABLE plant.dim_measure (
    measure_key   int           NOT NULL,
    measure_code  varchar(50)   NOT NULL,
    measure_name  varchar(100)  NOT NULL,
    unit          varchar(20)   NULL,
    bad_side      varchar(10)   NOT NULL
);

CREATE TABLE plant.dim_failure_mode (
    failure_mode_key  int           NOT NULL,
    failure_mode      varchar(200)  NOT NULL,
    root_cause        varchar(400)  NOT NULL,
    is_failure        bit           NOT NULL
);

/* What each piece is measured by, and today's limit. */
CREATE TABLE plant.equipment_measure (
    equipment_key  int           NOT NULL,
    measure_key    int           NOT NULL,
    normal_value   decimal(9,3)  NULL,
    limit_value    decimal(9,3)  NULL
);

/* ---------- plant: facts ---------- */

/*
  One row per piece, measure and day. pct_of_limit puts every kind of equipment on one scale:
  100 is the limit, and more than 100 is past it, whether the bad side is high or low.
*/
CREATE TABLE plant.fact_reading_day (
    equipment_key  int           NOT NULL,
    measure_key    int           NOT NULL,
    date           date          NOT NULL,
    avg_value      decimal(9,3)  NOT NULL,
    worst_value    decimal(9,3)  NULL,
    limit_value    decimal(9,3)  NULL,         -- pumps keep each day's own limit, the rest use today's
    pct_of_limit   decimal(9,1)  NULL,
    is_past_limit  bit           NOT NULL,
    run_hours      decimal(9,2)  NULL
);

CREATE TABLE plant.fact_work_order (
    work_order_id     bigint         NOT NULL,
    title             varchar(400)   NULL,
    status_name       varchar(30)    NOT NULL,
    equipment_key     int            NULL,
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
    days_late         int            NULL,
    labor_hours       decimal(12,2)  NULL,
    labor_cost        decimal(12,2)  NULL,
    parts_cost        decimal(12,2)  NULL,
    other_cost        decimal(12,2)  NULL,
    total_cost        decimal(12,2)  NULL
);

CREATE TABLE plant.fact_downtime (
    downtime_id       bigint         NOT NULL,
    equipment_key     int            NULL,
    site_key          bigint         NULL,
    failure_mode_key  int            NULL,
    work_order_id     bigint         NULL,
    start_date        date           NOT NULL,
    started_at        datetime2(0)   NOT NULL,
    ended_at          datetime2(0)   NULL,
    downtime_hours    decimal(12,2)  NULL,
    is_planned        bit            NULL
);

/* One row per run of days when a piece's daily average was past its limit on one measure. */
CREATE TABLE plant.fact_alert (
    alert_key             int           NOT NULL,
    equipment_key         int           NOT NULL,
    site_key              bigint        NULL,
    measure_key           int           NOT NULL,
    start_date            date          NOT NULL,
    last_date             date          NOT NULL,
    is_open               bit           NOT NULL,
    days_in_alert         int           NOT NULL,
    limit_value           decimal(9,3)  NULL,
    worst_value           decimal(9,3)  NULL,
    worst_pct_of_limit    decimal(9,1)  NULL,
    work_order_id         bigint        NULL,
    days_to_work_order    int           NULL,
    equipment_stopped_at  datetime2(0)  NULL,
    days_of_warning       int           NULL,
    outcome               varchar(50)   NOT NULL
);

CREATE TABLE plant.load_log (
    loaded_at_utc   datetime2(0)  NOT NULL,
    data_up_to      date          NOT NULL,
    equipment       int           NOT NULL,
    reading_days    bigint        NOT NULL,
    alerts          int           NOT NULL,
    work_orders     int           NOT NULL,
    downtimes       int           NOT NULL
);
GO

ALTER TABLE plant.dim_equipment    ADD CONSTRAINT pk_plant_equipment    PRIMARY KEY NONCLUSTERED (equipment_key)    NOT ENFORCED;
ALTER TABLE plant.dim_measure      ADD CONSTRAINT pk_plant_measure      PRIMARY KEY NONCLUSTERED (measure_key)      NOT ENFORCED;
ALTER TABLE plant.dim_failure_mode ADD CONSTRAINT pk_plant_failure_mode PRIMARY KEY NONCLUSTERED (failure_mode_key) NOT ENFORCED;
ALTER TABLE plant.fact_work_order  ADD CONSTRAINT pk_plant_work_order   PRIMARY KEY NONCLUSTERED (work_order_id)    NOT ENFORCED;
ALTER TABLE plant.fact_downtime    ADD CONSTRAINT pk_plant_downtime     PRIMARY KEY NONCLUSTERED (downtime_id)      NOT ENFORCED;
ALTER TABLE plant.fact_alert       ADD CONSTRAINT pk_plant_alert        PRIMARY KEY NONCLUSTERED (alert_key)        NOT ENFORCED;
GO

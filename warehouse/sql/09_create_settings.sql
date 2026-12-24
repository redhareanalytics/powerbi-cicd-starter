/*
  09  Create the settings a plant manager can change from the report. Run once, after the whole plant is loaded (05 to 08).

  cfg.setting            what can be changed, its starting value and its allowed range
  cfg.setting_change     every change ever saved: who, when, what. Rows are only added, never edited
  cfg.v_...              the values in force now. The report reads these
  cfg.apply_saved_settings   puts saved criticality and vibration limits into the daily load

  Which value wins: one saved for that piece of equipment, then one saved for the whole plant,
  then the equipment list (criticality and alert limits), then the starting value in cfg.setting.

  Adding rows instead of editing them keeps the history and means two people saving at once can't
  block each other in a Fabric warehouse.
*/

CREATE SCHEMA cfg;
GO

CREATE TABLE cfg.setting (
    setting         varchar(40)    NOT NULL,
    label           varchar(100)   NOT NULL,
    per_equipment   bit            NOT NULL,  -- 0: one value for the whole plant
    starting_value  decimal(12,3)  NULL,      -- blank: comes from the equipment list
    lowest          decimal(12,3)  NOT NULL,
    highest         decimal(12,3)  NOT NULL,
    whole_number    bit            NOT NULL,
    sort_order      int            NOT NULL
);

CREATE TABLE cfg.setting_change (
    change_id       varchar(36)    NOT NULL,
    equipment_code  varchar(50)    NOT NULL,  -- ALL for the whole plant
    setting         varchar(40)    NOT NULL,
    reading         varchar(40)    NOT NULL,  -- what an alert limit measures, such as vibration. Empty for other settings
    value           decimal(12,3)  NULL,      -- blank: put back to normal
    changed_by      varchar(200)   NOT NULL,
    changed_at_utc  datetime2(6)   NOT NULL
);
GO

/* The starting values are made up for the demo. The last five are only changed here, not from the report. */
INSERT INTO cfg.setting (setting, label, per_equipment, starting_value, lowest, highest, whole_number, sort_order)
SELECT 'risk_limit',      'Risk limit',                               1, 20,   1,     25,      1, 1 UNION ALL
SELECT 'criticality',     'Criticality',                              1, NULL, 1,     5,       1, 2 UNION ALL
SELECT 'alert_limit',     'Alert limit',                              1, NULL, 0.001, 100000,  0, 3 UNION ALL
SELECT 'downtime_cost',   'Cost of an hour down',                     1, 400,  0,     1000000, 0, 4 UNION ALL
SELECT 'watch_level',     'Risk score that turns amber',              0, 12,   1,     25,      1, 5 UNION ALL
SELECT 'mid_life',        'Share of design life that scores 2',       0, 0.5,  0,     1,       0, 6 UNION ALL
SELECT 'late_life',       'Share of design life that scores 3',       0, 0.75, 0,     1,       0, 7 UNION ALL
SELECT 'end_of_life',     'Share of design life that scores 4',       0, 0.9,  0,     1,       0, 8 UNION ALL
SELECT 'repeat_failures', 'Failures that count as repeat failures',   0, 2,    1,     100,     1, 9;
GO

/* ---------- what equipment there is, from the plant's own lists ---------- */

CREATE VIEW cfg.v_equipment AS
SELECT equipment_code, criticality
FROM inbox.equipment;
GO

/* reading is the plant's measure_code: vibration, turbidity, motor_load and so on. */
CREATE VIEW cfg.v_equipment_limit AS
SELECT l.equipment_code, l.measure_code AS reading, m.unit,
       CASE WHEN m.bad_side = 'Low' THEN 'below' ELSE 'above' END AS alert_when,
       l.limit_value
FROM inbox.equipment_measure AS l
INNER JOIN inbox.measure AS m ON m.measure_code = l.measure_code
WHERE l.limit_value IS NOT NULL;
GO

/* ---------- the values in force now ---------- */

CREATE VIEW cfg.v_setting_now AS
SELECT r.equipment_code, r.setting, r.reading, r.value, r.changed_by, r.changed_at_utc
FROM (
    SELECT c.equipment_code, c.setting, c.reading, c.value, c.changed_by, c.changed_at_utc,
           ROW_NUMBER() OVER (PARTITION BY c.equipment_code, c.setting, c.reading
                              ORDER BY c.changed_at_utc DESC, c.change_id DESC) AS newest
    FROM cfg.setting_change AS c
) AS r
WHERE r.newest = 1 AND r.value IS NOT NULL;
GO

/* One row per setting with a value for the whole plant. */
CREATE VIEW cfg.v_plant_setting AS
SELECT s.setting, s.label, COALESCE(n.value, s.starting_value) AS value
FROM cfg.setting AS s
LEFT JOIN cfg.v_setting_now AS n ON n.setting = s.setting AND n.equipment_code = 'ALL'
WHERE s.starting_value IS NOT NULL;
GO

/* One row per piece of equipment. */
CREATE VIEW cfg.v_equipment_setting AS
SELECT e.equipment_code,
       CAST(COALESCE(o.risk_limit, p.risk_limit) AS int) AS risk_limit,
       CAST(COALESCE(o.criticality, e.criticality) AS int) AS criticality,
       COALESCE(o.downtime_cost, p.downtime_cost) AS downtime_cost_per_hour,
       COALESCE(o.saved, 0) AS saved_settings
FROM cfg.v_equipment AS e
CROSS JOIN (
    SELECT MAX(CASE WHEN setting = 'risk_limit' THEN value END) AS risk_limit,
           MAX(CASE WHEN setting = 'downtime_cost' THEN value END) AS downtime_cost
    FROM cfg.v_plant_setting
) AS p
LEFT JOIN (
    SELECT equipment_code,
           MAX(CASE WHEN setting = 'risk_limit' THEN value END) AS risk_limit,
           MAX(CASE WHEN setting = 'criticality' THEN value END) AS criticality,
           MAX(CASE WHEN setting = 'downtime_cost' THEN value END) AS downtime_cost,
           COUNT(*) AS saved
    FROM cfg.v_setting_now
    GROUP BY equipment_code
) AS o ON o.equipment_code = e.equipment_code;
GO

/* One row per piece of equipment and kind of reading. */
CREATE VIEW cfg.v_alert_limit AS
SELECT l.equipment_code, l.reading, l.unit, l.alert_when,
       COALESCE(n.value, l.limit_value) AS limit_value,
       CASE WHEN n.value IS NULL THEN 0 ELSE 1 END AS is_saved
FROM cfg.v_equipment_limit AS l
LEFT JOIN cfg.v_setting_now AS n
       ON n.setting = 'alert_limit' AND n.equipment_code = l.equipment_code AND n.reading = l.reading;
GO

/* The change log. A blank from_value or to_value means the normal value, with nothing saved. */
CREATE VIEW cfg.v_setting_history AS
SELECT c.change_id, c.changed_at_utc, c.changed_by,
       CASE WHEN c.equipment_code = 'ALL' THEN 'Whole plant' ELSE c.equipment_code END AS changed_for,
       CASE WHEN c.reading = '' THEN s.label ELSE CONCAT(s.label, ' (', c.reading, ')') END AS setting_label,
       LAG(c.value) OVER (PARTITION BY c.equipment_code, c.setting, c.reading
                          ORDER BY c.changed_at_utc, c.change_id) AS from_value,
       c.value AS to_value
FROM cfg.setting_change AS c
INNER JOIN cfg.setting AS s ON s.setting = c.setting;
GO

/* ---------- the daily load ---------- */

/*
  Run it right after the files are copied and stg.load_batch has run, and before dw.load_warehouse.
  It writes saved criticality and vibration limits over the pump list that was just loaded, so a change starts
  a new version of the pump and old alerts keep the limit they were judged by. A change counts from the
  day it was saved, or from the last day of data when it was saved later than that.
*/
CREATE OR ALTER PROCEDURE cfg.apply_saved_settings
AS
BEGIN
    DECLARE @last_day datetime2(0);
    DECLARE @moved int;

    SELECT @moved = COALESCE(SUM(days), 0) FROM stg.date_move;

    SELECT @last_day = CAST(CAST(MAX(hour_utc) AS date) AS datetime2(0)) FROM stg.sensor_hour;

    UPDATE inbox.pump_detail
    SET criticality = CAST(COALESCE(s.criticality, inbox.pump_detail.criticality) AS smallint),
        vibration_limit = CAST(COALESCE(s.vibration_limit, inbox.pump_detail.vibration_limit) AS decimal(9,3)),
        valid_from = DATEADD(day, -@moved, s.starts_on)   -- the inbox holds dates as they are in the files
    FROM inbox.pump_detail
    INNER JOIN (
        SELECT c.equipment_code,
               MAX(CASE WHEN c.setting = 'criticality' THEN n.value END) AS criticality,
               MAX(CASE WHEN c.setting = 'alert_limit' THEN n.value END) AS vibration_limit,
               CASE WHEN MAX(c.changed_at_utc) > @last_day THEN @last_day
                    ELSE CAST(CAST(MAX(c.changed_at_utc) AS date) AS datetime2(0)) END AS starts_on
        FROM cfg.setting_change AS c
        LEFT JOIN cfg.v_setting_now AS n
               ON n.equipment_code = c.equipment_code AND n.setting = c.setting AND n.reading = c.reading
        WHERE c.setting = 'criticality' OR (c.setting = 'alert_limit' AND c.reading = 'vibration')
        GROUP BY c.equipment_code
    ) AS s ON s.equipment_code = inbox.pump_detail.pump_code;
END;
GO

/*
  06  Create the load procedure for the whole plant. Run once, and again whenever you change it.

  plant.load_plant builds the plant schema from stg, the lists in the inbox, and the pump hours in dw.
  Run stg.load_batch and dw.load_warehouse first; script 07 does all three in order.
  Safe to run again. It runs in a transaction, so a failed load leaves the old data in place.
*/

CREATE OR ALTER PROCEDURE plant.load_plant
AS
BEGIN
    DECLARE @now datetime2(0) = SYSUTCDATETIME();
    DECLARE @data_up_to date;
    DECLARE @moved int;

    SELECT @moved = COALESCE(SUM(days), 0) FROM stg.date_move;

    IF NOT EXISTS (SELECT 1 FROM inbox.equipment)
       OR NOT EXISTS (SELECT 1 FROM inbox.measure)
       OR NOT EXISTS (SELECT 1 FROM inbox.equipment_measure)
        THROW 50011, 'An equipment list in the inbox is empty. Run 07_load_whole_plant.sql again and look for a failed COPY.', 1;

    IF EXISTS (SELECT 1 FROM inbox.equipment GROUP BY equipment_code HAVING COUNT(*) > 1)
       OR EXISTS (SELECT 1 FROM inbox.equipment_measure GROUP BY equipment_code, measure_code HAVING COUNT(*) > 1)
        THROW 50012, 'Two rows share a code in equipment or equipment_measure. Fix the list and load it again.', 1;

    SELECT @data_up_to = CAST(MAX(hour_utc) AS date) FROM stg.sensor_hour;

    BEGIN TRY
        BEGIN TRANSACTION;

        /* ---------- Daily readings: one row per piece, measure and day ---------- */
        DELETE FROM stg.reading_day
        WHERE EXISTS (SELECT 1 FROM inbox.reading_day AS i
                      WHERE i.equipment_code = stg.reading_day.equipment_code
                        AND i.measure_code = stg.reading_day.measure_code
                        AND DATEADD(day, @moved, i.date) = stg.reading_day.date);

        INSERT INTO stg.reading_day (equipment_code, measure_code, date, avg_value, worst_value, run_minutes, quality, loaded_at_utc)
        SELECT r.equipment_code, r.measure_code, DATEADD(day, @moved, r.date), r.avg_value, r.worst_value, r.run_minutes, r.quality, @now
        FROM (
            SELECT i.*, ROW_NUMBER() OVER (PARTITION BY i.equipment_code, i.measure_code, i.date ORDER BY i.quality DESC, i.avg_value DESC) AS copy_no
            FROM inbox.reading_day AS i
        ) AS r
        WHERE r.copy_no = 1;

        /* ---------- Equipment ---------- */
        INSERT INTO stg.equipment_key (equipment_code, equipment_key)
        SELECT e.equipment_code, k.last_key + ROW_NUMBER() OVER (ORDER BY a.id, e.equipment_code)
        FROM inbox.equipment AS e
        LEFT JOIN inbox.asset AS a ON a.bar_code = e.equipment_code
        CROSS JOIN (SELECT COALESCE(MAX(equipment_key), 0) AS last_key FROM stg.equipment_key) AS k
        WHERE NOT EXISTS (SELECT 1 FROM stg.equipment_key AS x WHERE x.equipment_code = e.equipment_code);

        DELETE FROM plant.dim_equipment;

        INSERT INTO plant.dim_equipment (equipment_key, equipment_code, equipment_name, equipment_class, equipment_group,
                                         equipment_type, site_key, area, parent_code, standby_role, criticality,
                                         manufacturer, model, in_service_date, design_life_years, purchase_cost,
                                         replacement_cost, is_archived)
        SELECT k.equipment_key, e.equipment_code, COALESCE(a.name, e.equipment_code), e.equipment_class,
               CASE WHEN e.equipment_class IN ('Pump', 'Motor') THEN 'Moving water'
                    WHEN e.equipment_class IN ('Filter', 'Blower', 'Mixer', 'Sludge collector', 'Chemical feed pump') THEN 'Treating water'
                    ELSE 'Controls and power' END,
               e.equipment_type, a.location_id, e.area, e.parent_code, e.standby_role, e.criticality,
               a.manufacturer, a.model, CAST(a.in_service_date AS date), e.design_life_years, a.acquisition_cost,
               e.replacement_cost, COALESCE(a.archived, 0)
        FROM inbox.equipment AS e
        INNER JOIN stg.equipment_key AS k ON k.equipment_code = e.equipment_code
        LEFT JOIN inbox.asset AS a ON a.bar_code = e.equipment_code;

        /* ---------- Measures and limits ---------- */
        INSERT INTO plant.dim_measure (measure_key, measure_code, measure_name, unit, bad_side)
        SELECT k.last_key + ROW_NUMBER() OVER (ORDER BY m.measure_code), m.measure_code, m.measure_name, m.unit, m.bad_side
        FROM inbox.measure AS m
        CROSS JOIN (SELECT COALESCE(MAX(measure_key), 0) AS last_key FROM plant.dim_measure) AS k
        WHERE NOT EXISTS (SELECT 1 FROM plant.dim_measure AS x WHERE x.measure_code = m.measure_code);

        DELETE FROM plant.equipment_measure;

        INSERT INTO plant.equipment_measure (equipment_key, measure_key, normal_value, limit_value)
        SELECT k.equipment_key, m.measure_key, l.normal_value, l.limit_value
        FROM inbox.equipment_measure AS l
        INNER JOIN stg.equipment_key AS k ON k.equipment_code = l.equipment_code
        INNER JOIN plant.dim_measure AS m ON m.measure_code = l.measure_code;

        /* ---------- Readings for everything: pumps from their hours, the rest from their daily rows ---------- */
        DELETE FROM plant.fact_reading_day;

        WITH pump_day AS (
            SELECT p.pump_code, p.vibration_limit,
                   CAST(p.normal_pressure_psi * (1 - p.pressure_drop_limit_pct / 100) AS decimal(9,3)) AS pressure_floor,
                   f.date, AVG(f.vibration_avg) AS vibration, MAX(f.vibration_max) AS vibration_worst,
                   AVG(f.pressure_avg_psi) AS pressure, MIN(f.pressure_avg_psi) AS pressure_worst,
                   SUM(f.run_minutes) AS run_minutes
            FROM dw.fact_pump_hour AS f
            INNER JOIN dw.dim_pump AS p ON p.pump_key = f.pump_key
            WHERE f.vibration_avg IS NOT NULL
            GROUP BY p.pump_code, p.vibration_limit, p.normal_pressure_psi, p.pressure_drop_limit_pct, f.date
        ),
        all_days AS (
            SELECT pump_code AS equipment_code, 'vibration' AS measure_code, date, CAST(vibration AS decimal(18,6)) AS avg_value,
                   vibration_worst AS worst_value, vibration_limit AS limit_value, run_minutes
            FROM pump_day
            UNION ALL
            SELECT pump_code, 'pressure', date, CAST(pressure AS decimal(18,6)), pressure_worst, pressure_floor, run_minutes
            FROM pump_day
            UNION ALL
            SELECT s.equipment_code, s.measure_code, s.date, CAST(s.avg_value AS decimal(18,6)), s.worst_value, l.limit_value, s.run_minutes
            FROM stg.reading_day AS s
            LEFT JOIN inbox.equipment_measure AS l ON l.equipment_code = s.equipment_code AND l.measure_code = s.measure_code
            WHERE s.quality = 'Good' AND s.avg_value IS NOT NULL
        )
        INSERT INTO plant.fact_reading_day (equipment_key, measure_key, date, avg_value, worst_value, limit_value,
                                            pct_of_limit, is_past_limit, run_hours)
        SELECT k.equipment_key, m.measure_key, d.date, CAST(d.avg_value AS decimal(9,3)), d.worst_value, d.limit_value,
               CAST(CASE WHEN m.bad_side = 'High' THEN 100.0 * d.avg_value / NULLIF(d.limit_value, 0)
                         ELSE 100.0 * d.limit_value / NULLIF(d.avg_value, 0) END AS decimal(9,1)),
               CASE WHEN m.bad_side = 'High' AND d.avg_value > d.limit_value THEN 1
                    WHEN m.bad_side = 'Low' AND d.avg_value < d.limit_value THEN 1
                    ELSE 0 END,
               CAST(d.run_minutes / 60.0 AS decimal(9,2))
        FROM all_days AS d
        INNER JOIN stg.equipment_key AS k ON k.equipment_code = d.equipment_code
        INNER JOIN plant.dim_measure AS m ON m.measure_code = d.measure_code;

        /* ---------- Failure mode ---------- */
        DELETE FROM stg.plant_order_cause;

        INSERT INTO stg.plant_order_cause (work_order_id, failure_mode, root_cause, is_failure)
        SELECT w.id,
               COALESCE(c.name, 'No category'),
               COALESCE(f.root_cause, 'Not recorded'),
               CASE WHEN c.name IS NULL OR o.category_name IS NOT NULL THEN 0 ELSE 1 END
        FROM stg.work_order AS w
        LEFT JOIN inbox.work_order_category AS c ON c.id = w.category_id
        LEFT JOIN ref.other_category AS o ON o.category_name = c.name
        LEFT JOIN (SELECT work_order_id, MAX(value) AS root_cause FROM stg.custom_field_value
                   WHERE label = 'Root cause' GROUP BY work_order_id) AS f ON f.work_order_id = w.id
        WHERE w.is_deleted = 0
          AND COALESCE(w.archived, 0) = 0
          AND NOT (w.title LIKE 'Live demo%' AND CAST(w.created_at AS date) < @data_up_to);

        INSERT INTO plant.dim_failure_mode (failure_mode_key, failure_mode, root_cause, is_failure)
        SELECT k.last_key + ROW_NUMBER() OVER (ORDER BY n.failure_mode, n.root_cause),
               n.failure_mode, n.root_cause, n.is_failure
        FROM (SELECT failure_mode, root_cause, MAX(is_failure) AS is_failure
              FROM stg.plant_order_cause GROUP BY failure_mode, root_cause) AS n
        CROSS JOIN (SELECT COALESCE(MAX(failure_mode_key), 0) AS last_key FROM plant.dim_failure_mode) AS k
        WHERE NOT EXISTS (SELECT 1 FROM plant.dim_failure_mode AS f
                          WHERE f.failure_mode = n.failure_mode AND f.root_cause = n.root_cause);

        /* ---------- Work orders ---------- */
        DELETE FROM plant.fact_work_order;

        INSERT INTO plant.fact_work_order (work_order_id, title, status_name, equipment_key, site_key, work_type_key,
                                           failure_mode_key, created_date, scheduled_date, started_date, due_date,
                                           completed_date, created_at, started_at, completed_at, is_planned, is_complete,
                                           days_late, labor_hours, labor_cost, parts_cost, other_cost, total_cost)
        SELECT w.id, w.title,
               COALESCE(st.status_name, CONCAT('Unknown code ', w.status)),
               e.equipment_key, COALESCE(e.site_key, w.location_id),
               CASE WHEN w.parent_preventive_maintenance_id IS NOT NULL THEN 10
                    WHEN pr.priority_name = 'High' AND w.estimated_start_date IS NULL THEN 30
                    ELSE 20 END + COALESCE(pr.priority, 0),
               fm.failure_mode_key,
               CAST(w.created_at AS date), CAST(w.estimated_start_date AS date), CAST(b.started_at AS date),
               CAST(w.due_date AS date), CAST(w.completed_on AS date),
               w.created_at, b.started_at, w.completed_on,
               CASE WHEN w.estimated_start_date IS NOT NULL THEN 1 ELSE 0 END,
               CASE WHEN w.completed_on IS NOT NULL THEN 1 ELSE 0 END,
               CASE WHEN w.completed_on IS NULL OR w.due_date IS NULL THEN NULL
                    WHEN CAST(w.completed_on AS date) <= CAST(w.due_date AS date) THEN 0
                    ELSE DATEDIFF(day, w.due_date, w.completed_on) END,
               COALESCE(l.labor_hours, 0), COALESCE(l.labor_cost, 0), COALESCE(pt.parts_cost, 0),
               COALESCE(ac.other_cost, 0),
               COALESCE(l.labor_cost, 0) + COALESCE(pt.parts_cost, 0) + COALESCE(ac.other_cost, 0)
        FROM stg.work_order AS w
        INNER JOIN stg.plant_order_cause AS oc ON oc.work_order_id = w.id
        INNER JOIN plant.dim_failure_mode AS fm ON fm.failure_mode = oc.failure_mode AND fm.root_cause = oc.root_cause
        LEFT JOIN ref.work_order_status AS st ON st.status = w.status
        LEFT JOIN ref.work_order_priority AS pr ON pr.priority = w.priority
        LEFT JOIN inbox.asset AS a ON a.id = w.asset_id
        LEFT JOIN plant.dim_equipment AS e ON e.equipment_code = a.bar_code
        LEFT JOIN (SELECT h.work_order_id, MIN(h.changed_at) AS started_at
                   FROM stg.work_order_status AS h
                   INNER JOIN ref.work_order_status AS s ON s.status = h.status
                   WHERE s.status_name = 'In progress'
                   GROUP BY h.work_order_id) AS b ON b.work_order_id = w.id
        LEFT JOIN (SELECT x.work_order_id,
                          SUM(x.duration * u.seconds_per_unit / 3600.0) AS labor_hours,
                          SUM(x.duration * u.seconds_per_unit / 3600.0 * x.hourly_rate) AS labor_cost
                   FROM stg.labor AS x
                   INNER JOIN ref.duration_unit AS u ON u.source_table = 'labor'
                   GROUP BY x.work_order_id) AS l ON l.work_order_id = w.id
        LEFT JOIN (SELECT work_order_id, SUM(quantity * unit_cost) AS parts_cost
                   FROM stg.part_used GROUP BY work_order_id) AS pt ON pt.work_order_id = w.id
        LEFT JOIN (SELECT work_order_id, SUM(cost) AS other_cost
                   FROM stg.additional_cost GROUP BY work_order_id) AS ac ON ac.work_order_id = w.id;

        /* ---------- Downtime: matched to the nearest work start on the same piece, within a day ---------- */
        DELETE FROM plant.fact_downtime;

        INSERT INTO plant.fact_downtime (downtime_id, equipment_key, site_key, failure_mode_key, work_order_id, start_date,
                                         started_at, ended_at, downtime_hours, is_planned)
        SELECT r.id, r.equipment_key, r.site_key, r.failure_mode_key, r.work_order_id, CAST(r.starts_on AS date),
               r.starts_on, DATEADD(second, r.seconds, r.starts_on), r.seconds / 3600.0, r.is_planned
        FROM (
            SELECT d.id, d.starts_on, CAST(d.duration * u.seconds_per_unit AS int) AS seconds,
                   e.equipment_key, e.site_key, w.failure_mode_key, w.work_order_id, w.is_planned,
                   ROW_NUMBER() OVER (PARTITION BY d.id
                                      ORDER BY ABS(DATEDIFF(minute, d.starts_on, w.started_at)), w.work_order_id) AS match_no
            FROM stg.asset_downtime AS d
            INNER JOIN ref.duration_unit AS u ON u.source_table = 'asset_downtime'
            LEFT JOIN inbox.asset AS a ON a.id = d.asset_id
            LEFT JOIN plant.dim_equipment AS e ON e.equipment_code = a.bar_code
            LEFT JOIN plant.fact_work_order AS w
                   ON w.equipment_key = e.equipment_key
                  AND w.started_at BETWEEN DATEADD(hour, -24, d.starts_on) AND DATEADD(hour, 24, d.starts_on)
        ) AS r
        WHERE r.match_no = 1;

        /* ---------- Alerts: the same day rule as dw.fact_alert, for every measure ---------- */
        DELETE FROM plant.fact_alert;

        WITH marked AS (
            SELECT f.equipment_key, f.measure_key, m.bad_side, f.date, f.limit_value, f.avg_value, f.pct_of_limit,
                   LAG(f.date) OVER (PARTITION BY f.equipment_key, f.measure_key ORDER BY f.date) AS previous_date
            FROM plant.fact_reading_day AS f
            INNER JOIN plant.dim_measure AS m ON m.measure_key = f.measure_key
            WHERE f.is_past_limit = 1
        ),
        numbered AS (
            SELECT equipment_key, measure_key, bad_side, date, limit_value, avg_value, pct_of_limit,
                   SUM(CASE WHEN previous_date IS NULL OR DATEDIFF(day, previous_date, date) > 3 THEN 1 ELSE 0 END)
                       OVER (PARTITION BY equipment_key, measure_key ORDER BY date ROWS UNBOUNDED PRECEDING) AS run_no
            FROM marked
        ),
        alert AS (
            SELECT equipment_key, measure_key, run_no,
                   MIN(date) AS start_date, MAX(date) AS last_date, COUNT(*) AS days_in_alert,
                   CASE WHEN MAX(bad_side) = 'High' THEN MIN(limit_value) ELSE MAX(limit_value) END AS limit_value,
                   CASE WHEN MAX(bad_side) = 'High' THEN MAX(avg_value) ELSE MIN(avg_value) END AS worst_value,
                   MAX(pct_of_limit) AS worst_pct_of_limit
            FROM numbered
            GROUP BY equipment_key, measure_key, run_no
        ),
        /* The work order that answered it: the first repair written before the alert cleared and not finished before it
           began. One repair can answer two alerts on the same piece, such as torque and travel time on a valve. */
        answered AS (
            SELECT a.equipment_key, a.measure_key, a.start_date, a.last_date, a.days_in_alert, a.limit_value, a.worst_value,
                   a.worst_pct_of_limit, w.work_order_id, w.created_at, w.is_planned,
                   ROW_NUMBER() OVER (PARTITION BY a.equipment_key, a.measure_key, a.run_no
                                      ORDER BY w.created_at, w.work_order_id) AS match_no
            FROM alert AS a
            LEFT JOIN (SELECT o.work_order_id, o.created_at, o.completed_date, o.is_planned, o.equipment_key
                       FROM plant.fact_work_order AS o
                       INNER JOIN plant.dim_failure_mode AS m ON m.failure_mode_key = o.failure_mode_key
                       WHERE m.is_failure = 1) AS w
                   ON w.equipment_key = a.equipment_key
                  AND (w.completed_date IS NULL OR w.completed_date >= a.start_date)
                  AND CAST(w.created_at AS date) <= DATEADD(day, 2, a.last_date)
        )
        INSERT INTO plant.fact_alert (alert_key, equipment_key, site_key, measure_key, start_date, last_date, is_open,
                                      days_in_alert, limit_value, worst_value, worst_pct_of_limit, work_order_id,
                                      days_to_work_order, equipment_stopped_at, days_of_warning, outcome)
        SELECT ROW_NUMBER() OVER (ORDER BY n.start_date, n.equipment_key, n.measure_key),
               n.equipment_key, e.site_key, n.measure_key, n.start_date, n.last_date,
               CASE WHEN t.stopped_at IS NULL AND n.last_date >= DATEADD(day, -1, @data_up_to) THEN 1 ELSE 0 END,
               n.days_in_alert, n.limit_value, n.worst_value, n.worst_pct_of_limit, n.work_order_id,
               CASE WHEN CAST(n.created_at AS date) < n.start_date THEN 0 ELSE DATEDIFF(day, n.start_date, n.created_at) END,
               t.stopped_at, DATEDIFF(day, n.start_date, t.stopped_at),
               CASE WHEN n.work_order_id IS NULL AND n.last_date < DATEADD(day, -1, @data_up_to) THEN 'Cleared on its own'
                    WHEN n.work_order_id IS NULL THEN 'No work order yet'
                    WHEN n.is_planned = 1 AND t.stopped_at IS NULL THEN 'Repair planned'
                    WHEN n.is_planned = 1 THEN 'Repaired before failure'
                    ELSE 'Ran to failure' END
        FROM answered AS n
        INNER JOIN plant.dim_equipment AS e ON e.equipment_key = n.equipment_key
        LEFT JOIN (SELECT work_order_id, MIN(started_at) AS stopped_at
                   FROM plant.fact_downtime WHERE work_order_id IS NOT NULL
                   GROUP BY work_order_id) AS t ON t.work_order_id = n.work_order_id
        WHERE n.match_no = 1;

        INSERT INTO plant.load_log (loaded_at_utc, data_up_to, equipment, reading_days, alerts, work_orders, downtimes)
        SELECT SYSUTCDATETIME(), @data_up_to,
               (SELECT COUNT(*) FROM plant.dim_equipment),
               (SELECT COUNT(*) FROM plant.fact_reading_day),
               (SELECT COUNT(*) FROM plant.fact_alert),
               (SELECT COUNT(*) FROM plant.fact_work_order),
               (SELECT COUNT(*) FROM plant.fact_downtime);

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

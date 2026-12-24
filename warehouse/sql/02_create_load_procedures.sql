/*
  02  Create the two load procedures. Run once, and again whenever you change them.

  stg.load_batch      moves the inbox into stg. A row that arrives twice replaces the first copy.
  dw.load_warehouse   builds the star schema from stg.

  Both are safe to run again. Each one runs in a transaction, so a failed load leaves the old data in place.
  The inbox keeps the dates exactly as they are in the files. Everything after it uses the moved dates.
*/

/* How far the made-up dates have been moved from the ones in the files. Script 10 adds a row each time it moves them,
   and every load adds the total, so files with the old dates land in the right place. */
IF NOT EXISTS (SELECT 1 FROM sys.tables AS t INNER JOIN sys.schemas AS s ON s.schema_id = t.schema_id
               WHERE s.name = 'stg' AND t.name = 'date_move')
    EXEC('CREATE TABLE stg.date_move (days int NOT NULL, newest_day date NOT NULL, moved_at_utc datetime2(0) NOT NULL)');
GO

CREATE OR ALTER PROCEDURE stg.load_batch
AS
BEGIN
    DECLARE @now datetime2(0) = SYSUTCDATETIME();
    DECLARE @moved int;

    SELECT @moved = COALESCE(SUM(days), 0) FROM stg.date_move;

    /* These six files are always full lists. An empty one means its copy failed, so stop before anything is lost. */
    IF NOT EXISTS (SELECT 1 FROM inbox.work_order_id_list)
       OR NOT EXISTS (SELECT 1 FROM inbox.asset)
       OR NOT EXISTS (SELECT 1 FROM inbox.location)
       OR NOT EXISTS (SELECT 1 FROM inbox.work_order_category)
       OR NOT EXISTS (SELECT 1 FROM inbox.pump_detail)
       OR NOT EXISTS (SELECT 1 FROM inbox.tag_map)
        THROW 50001, 'A list in the inbox is empty. Run 03_load_files.sql again and look for a failed COPY.', 1;

    BEGIN TRY
        BEGIN TRANSACTION;

        /* Sensor hours: one row per tag and hour, even when the file holds the hour twice. */
        DELETE FROM stg.sensor_hour
        WHERE EXISTS (
            SELECT 1 FROM inbox.sensor_hour AS i
            WHERE i.asset_id = stg.sensor_hour.asset_id AND DATEADD(day, @moved, i.hour_utc) = stg.sensor_hour.hour_utc
        );

        INSERT INTO stg.sensor_hour (asset_id, site, hour_utc, vibration_avg, vibration_max, temperature_avg_c,
                                     pressure_avg_psi, run_minutes, reading_count, quality, loaded_at_utc)
        SELECT r.asset_id, r.site, DATEADD(day, @moved, r.hour_utc), r.vibration_avg, r.vibration_max, r.temperature_avg_c,
               r.pressure_avg_psi, r.run_minutes, r.reading_count, r.quality, @now
        FROM (
            SELECT i.*, ROW_NUMBER() OVER (PARTITION BY i.asset_id, i.hour_utc ORDER BY i.reading_count DESC) AS copy_no
            FROM inbox.sensor_hour AS i
        ) AS r
        WHERE r.copy_no = 1;

        /* Labor, parts, other costs and custom fields: replace them all for each work order that changed. */
        DELETE FROM stg.labor
        WHERE EXISTS (SELECT 1 FROM inbox.work_order AS i WHERE i.id = stg.labor.work_order_id);

        INSERT INTO stg.labor (id, work_order_id, hourly_rate, duration, started_at, loaded_at_utc)
        SELECT id, work_order_id, hourly_rate, duration, DATEADD(day, @moved, started_at), @now FROM inbox.labor;

        DELETE FROM stg.additional_cost
        WHERE EXISTS (SELECT 1 FROM inbox.work_order AS i WHERE i.id = stg.additional_cost.work_order_id);

        INSERT INTO stg.additional_cost (id, work_order_id, cost, description, loaded_at_utc)
        SELECT id, work_order_id, cost, description, @now FROM inbox.additional_cost;

        DELETE FROM stg.part_used
        WHERE EXISTS (SELECT 1 FROM inbox.work_order AS i WHERE i.id = stg.part_used.work_order_id);

        INSERT INTO stg.part_used (id, work_order_id, part_name, quantity, unit_cost, loaded_at_utc)
        SELECT id, work_order_id, part_name, quantity, unit_cost, @now FROM inbox.part_used;

        DELETE FROM stg.custom_field_value
        WHERE EXISTS (SELECT 1 FROM inbox.work_order AS i WHERE i.id = stg.custom_field_value.work_order_id);

        INSERT INTO stg.custom_field_value (id, work_order_id, label, value, loaded_at_utc)
        SELECT id, work_order_id, label, value, @now FROM inbox.custom_field_value;

        /* Work orders, their status changes, and downtime. */
        DELETE FROM stg.work_order
        WHERE EXISTS (SELECT 1 FROM inbox.work_order AS i WHERE i.id = stg.work_order.id);

        INSERT INTO stg.work_order (id, created_at, updated_at, title, status, priority, asset_id, location_id,
                                    category_id, parent_preventive_maintenance_id, estimated_start_date, due_date,
                                    completed_on, archived, is_deleted, loaded_at_utc)
        SELECT id, DATEADD(day, @moved, created_at), DATEADD(day, @moved, updated_at), title, status, priority, asset_id,
               location_id, category_id, parent_preventive_maintenance_id, DATEADD(day, @moved, estimated_start_date),
               DATEADD(day, @moved, due_date), DATEADD(day, @moved, completed_on), archived, 0, @now
        FROM inbox.work_order;

        /* The id list holds every work order that still exists, so anything missing was deleted in Atlas. */
        UPDATE stg.work_order
        SET is_deleted = 1
        WHERE NOT EXISTS (SELECT 1 FROM inbox.work_order_id_list AS l WHERE l.id = stg.work_order.id);

        DELETE FROM stg.work_order_status
        WHERE EXISTS (SELECT 1 FROM inbox.work_order_status AS i
                      WHERE i.rev = stg.work_order_status.rev AND i.work_order_id = stg.work_order_status.work_order_id);

        INSERT INTO stg.work_order_status (rev, work_order_id, status, changed_at, loaded_at_utc)
        SELECT rev, work_order_id, status, DATEADD(day, @moved, changed_at), @now FROM inbox.work_order_status;

        DELETE FROM stg.asset_downtime
        WHERE EXISTS (SELECT 1 FROM inbox.asset_downtime AS i WHERE i.id = stg.asset_downtime.id);

        INSERT INTO stg.asset_downtime (id, asset_id, starts_on, duration, updated_at, loaded_at_utc)
        SELECT id, asset_id, DATEADD(day, @moved, starts_on), duration, DATEADD(day, @moved, updated_at), @now FROM inbox.asset_downtime;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

/*
  @data_up_to is normally left out, and the newest sensor hour is used.
  It decides which "Live demo" work orders are old enough to leave out.
*/
CREATE OR ALTER PROCEDURE dw.load_warehouse
    @data_up_to datetime2(0) = NULL
AS
BEGIN
    DECLARE @end_of_time datetime2(0) = '9999-12-31';
    DECLARE @moved int;

    SELECT @moved = COALESCE(SUM(days), 0) FROM stg.date_move;

    IF @data_up_to IS NULL
        SELECT @data_up_to = MAX(hour_utc) FROM stg.sensor_hour;

    IF @data_up_to IS NULL
        THROW 50002, 'stg.sensor_hour is empty. Run stg.load_batch first.', 1;

    IF EXISTS (SELECT 1 FROM inbox.pump_detail GROUP BY pump_code HAVING COUNT(*) > 1)
       OR EXISTS (SELECT 1 FROM inbox.asset WHERE bar_code IS NOT NULL GROUP BY bar_code HAVING COUNT(*) > 1)
        THROW 50003, 'Two pumps share a code in pump_detail or asset. Fix the list and load it again.', 1;

    BEGIN TRY
        BEGIN TRANSACTION;

        /* ---------- Site ---------- */
        DELETE FROM dw.dim_site;

        INSERT INTO dw.dim_site (site_key, site_name)
        SELECT id, COALESCE(name, 'Unnamed site') FROM inbox.location;

        /* ---------- Pump, Type 2 ---------- */
        DELETE FROM stg.pump_now;

        INSERT INTO stg.pump_now (pump_code, pump_name, site_key, pump_type, standby_role, criticality, manufacturer,
                                 model, in_service_date, design_life_years, purchase_cost, replacement_cost,
                                 vibration_limit, normal_pressure_psi, pressure_drop_limit_pct, is_archived,
                                 changed_from, version_text)
        SELECT a.bar_code, a.name, a.location_id, d.pump_type, d.standby_role, d.criticality, a.manufacturer,
               a.model, CAST(a.in_service_date AS date), d.design_life_years, a.acquisition_cost, d.replacement_cost,
               d.vibration_limit, d.normal_pressure_psi, d.pressure_drop_limit_pct, COALESCE(a.archived, 0),
               DATEADD(day, @moved, d.valid_from),
               CONCAT(a.name, '|', a.location_id, '|', d.pump_type, '|', d.standby_role, '|', d.criticality, '|',
                      a.manufacturer, '|', a.model, '|', a.in_service_date, '|', d.design_life_years, '|',
                      a.acquisition_cost, '|', d.replacement_cost, '|', d.vibration_limit, '|',
                      d.normal_pressure_psi, '|', d.pressure_drop_limit_pct, '|', COALESCE(a.archived, 0))
        FROM inbox.asset AS a
        INNER JOIN inbox.pump_detail AS d ON d.pump_code = a.bar_code;

        /* Close the current version of each pump that changed. If the list gives no later date, use the load date. */
        UPDATE dw.dim_pump
        SET is_current = 0,
            valid_to = CASE WHEN n.changed_from > dw.dim_pump.valid_from THEN n.changed_from
                            ELSE CAST(CAST(@data_up_to AS date) AS datetime2(0)) END
        FROM dw.dim_pump
        INNER JOIN stg.pump_now AS n ON n.pump_code = dw.dim_pump.pump_code
        WHERE dw.dim_pump.is_current = 1
          AND n.version_text <> dw.dim_pump.version_text;

        /* Add a row for every pump that now has no current version: new pumps and changed ones. */
        INSERT INTO dw.dim_pump (pump_key, pump_code, pump_name, site_key, pump_type, standby_role, criticality,
                                 manufacturer, model, in_service_date, design_life_years, purchase_cost,
                                 replacement_cost, vibration_limit, normal_pressure_psi, pressure_drop_limit_pct,
                                 is_archived, version_text, valid_from, valid_to, is_current)
        SELECT k.last_key + ROW_NUMBER() OVER (ORDER BY n.pump_code),
               n.pump_code, n.pump_name, n.site_key, n.pump_type, n.standby_role, n.criticality,
               n.manufacturer, n.model, n.in_service_date, n.design_life_years, n.purchase_cost,
               n.replacement_cost, n.vibration_limit, n.normal_pressure_psi, n.pressure_drop_limit_pct,
               n.is_archived, n.version_text,
               COALESCE(v.last_valid_to, CAST('2000-01-01' AS datetime2(0))), @end_of_time, 1
        FROM stg.pump_now AS n
        CROSS JOIN (SELECT COALESCE(MAX(pump_key), 0) AS last_key FROM dw.dim_pump) AS k
        LEFT JOIN (SELECT pump_code, MAX(valid_to) AS last_valid_to, MAX(CAST(is_current AS int)) AS has_current
                   FROM dw.dim_pump GROUP BY pump_code) AS v ON v.pump_code = n.pump_code
        WHERE COALESCE(v.has_current, 0) = 0;

        /* ---------- Failure mode: each category and root cause seen together ---------- */
        DELETE FROM stg.order_cause;

        INSERT INTO stg.order_cause (work_order_id, failure_mode, root_cause, is_failure)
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
          /* A work order made on a sales call shows that day, then drops out at the next day's load. */
          AND NOT (w.title LIKE 'Live demo%' AND CAST(w.created_at AS date) < CAST(@data_up_to AS date))
          /* dw is the pump star. Equipment that isn't a pump goes to the plant schema instead. */
          AND NOT EXISTS (SELECT 1 FROM inbox.asset AS x
                          WHERE x.id = w.asset_id
                            AND NOT EXISTS (SELECT 1 FROM inbox.pump_detail AS d WHERE d.pump_code = x.bar_code));

        INSERT INTO dw.dim_failure_mode (failure_mode_key, failure_mode, root_cause, is_failure)
        SELECT k.last_key + ROW_NUMBER() OVER (ORDER BY n.failure_mode, n.root_cause),
               n.failure_mode, n.root_cause, n.is_failure
        FROM (SELECT failure_mode, root_cause, MAX(CAST(is_failure AS int)) AS is_failure
              FROM stg.order_cause GROUP BY failure_mode, root_cause) AS n
        CROSS JOIN (SELECT COALESCE(MAX(failure_mode_key), 0) AS last_key FROM dw.dim_failure_mode) AS k
        WHERE NOT EXISTS (SELECT 1 FROM dw.dim_failure_mode AS f
                          WHERE f.failure_mode = n.failure_mode AND f.root_cause = n.root_cause);

        /* ---------- Pump hours: only the hours that are new or changed ---------- */
        DELETE FROM dw.fact_pump_hour
        WHERE EXISTS (
            SELECT 1
            FROM inbox.sensor_hour AS i
            INNER JOIN inbox.tag_map AS m ON m.tag = i.asset_id AND i.hour_utc >= m.valid_from AND i.hour_utc < m.valid_to
            INNER JOIN dw.dim_pump AS p ON p.pump_code = m.pump_code
            WHERE p.pump_key = dw.fact_pump_hour.pump_key AND DATEADD(day, @moved, i.hour_utc) = dw.fact_pump_hour.hour_utc
        );

        /* A pump change dated in the past moves its hours to the new version. */
        DELETE FROM dw.fact_pump_hour
        WHERE EXISTS (SELECT 1 FROM dw.dim_pump AS p
                      WHERE p.pump_key = dw.fact_pump_hour.pump_key AND dw.fact_pump_hour.hour_utc >= p.valid_to);

        INSERT INTO dw.fact_pump_hour (pump_key, site_key, date, hour_utc, vibration_avg, vibration_max,
                                       temperature_avg_c, pressure_avg_psi, run_minutes, reading_count, is_good_quality)
        SELECT p.pump_key, p.site_key, CAST(s.hour_utc AS date), s.hour_utc,
               CASE WHEN s.quality = 'Good' AND s.run_minutes > 0 THEN s.vibration_avg END,
               CASE WHEN s.quality = 'Good' AND s.run_minutes > 0 THEN s.vibration_max END,
               CASE WHEN s.quality = 'Good' AND s.run_minutes > 0 THEN s.temperature_avg_c END,
               CASE WHEN s.quality = 'Good' AND s.run_minutes > 0 THEN s.pressure_avg_psi END,
               s.run_minutes, s.reading_count,
               CASE WHEN s.quality = 'Good' THEN 1 ELSE 0 END
        FROM stg.sensor_hour AS s
        INNER JOIN inbox.tag_map AS m ON m.tag = s.asset_id
               AND DATEADD(day, -@moved, s.hour_utc) >= m.valid_from AND DATEADD(day, -@moved, s.hour_utc) < m.valid_to
        INNER JOIN dw.dim_pump AS p ON p.pump_code = m.pump_code AND s.hour_utc >= p.valid_from AND s.hour_utc < p.valid_to
        WHERE NOT EXISTS (SELECT 1 FROM dw.fact_pump_hour AS f
                          WHERE f.pump_key = p.pump_key AND f.hour_utc = s.hour_utc);

        DELETE FROM dw.unmatched_tag;

        INSERT INTO dw.unmatched_tag (tag, first_hour, last_hour, hours)
        SELECT s.asset_id, MIN(s.hour_utc), MAX(s.hour_utc), COUNT(*)
        FROM stg.sensor_hour AS s
        WHERE NOT EXISTS (
            SELECT 1 FROM inbox.tag_map AS m
            INNER JOIN dw.dim_pump AS p ON p.pump_code = m.pump_code
            WHERE m.tag = s.asset_id
               AND DATEADD(day, -@moved, s.hour_utc) >= m.valid_from AND DATEADD(day, -@moved, s.hour_utc) < m.valid_to)
        GROUP BY s.asset_id;

        /* ---------- Work orders: rebuilt in full, since there are only hundreds ---------- */
        DELETE FROM dw.fact_work_order;

        INSERT INTO dw.fact_work_order (work_order_id, title, status_name, pump_key, site_key, work_type_key,
                                        failure_mode_key, created_date, scheduled_date, started_date, due_date,
                                        completed_date, created_at, started_at, completed_at, is_planned, is_complete,
                                        days_late, labor_hours, labor_cost, parts_cost, other_cost, total_cost)
        SELECT w.id, w.title,
               COALESCE(st.status_name, CONCAT('Unknown code ', w.status)),
               p.pump_key, COALESCE(p.site_key, w.location_id),
               /* PM: made by a schedule. Emergency: high priority with no planned start. Corrective: the rest. */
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
        INNER JOIN stg.order_cause AS oc ON oc.work_order_id = w.id
        INNER JOIN dw.dim_failure_mode AS fm ON fm.failure_mode = oc.failure_mode AND fm.root_cause = oc.root_cause
        LEFT JOIN ref.work_order_status AS st ON st.status = w.status
        LEFT JOIN ref.work_order_priority AS pr ON pr.priority = w.priority
        LEFT JOIN inbox.asset AS a ON a.id = w.asset_id
        LEFT JOIN dw.dim_pump AS p ON p.pump_code = a.bar_code AND w.created_at >= p.valid_from AND w.created_at < p.valid_to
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

        /* ---------- Downtime: matched to the nearest work start on the same pump, within a day ---------- */
        DELETE FROM dw.fact_downtime;

        INSERT INTO dw.fact_downtime (downtime_id, pump_key, site_key, failure_mode_key, work_order_id, start_date,
                                      started_at, ended_at, downtime_hours, is_planned)
        SELECT r.id, r.pump_key, r.site_key, r.failure_mode_key, r.work_order_id, CAST(r.starts_on AS date),
               r.starts_on, DATEADD(second, r.seconds, r.starts_on), r.seconds / 3600.0, r.is_planned
        FROM (
            SELECT d.id, d.starts_on, CAST(d.duration * u.seconds_per_unit AS int) AS seconds,
                   p.pump_key, p.site_key, w.failure_mode_key, w.work_order_id, w.is_planned,
                   ROW_NUMBER() OVER (PARTITION BY d.id
                                      ORDER BY ABS(DATEDIFF(minute, d.starts_on, w.started_at)), w.work_order_id) AS match_no
            FROM stg.asset_downtime AS d
            INNER JOIN ref.duration_unit AS u ON u.source_table = 'asset_downtime'
            LEFT JOIN inbox.asset AS a ON a.id = d.asset_id
            LEFT JOIN dw.dim_pump AS p ON p.pump_code = a.bar_code AND d.starts_on >= p.valid_from AND d.starts_on < p.valid_to
            LEFT JOIN (SELECT o.work_order_id, o.failure_mode_key, o.is_planned, o.started_at, q.pump_code
                       FROM dw.fact_work_order AS o
                       INNER JOIN dw.dim_pump AS q ON q.pump_key = o.pump_key) AS w
                   ON w.pump_code = a.bar_code
                  AND w.started_at BETWEEN DATEADD(hour, -24, d.starts_on) AND DATEADD(hour, 24, d.starts_on)
            WHERE NOT EXISTS (SELECT 1 FROM inbox.asset AS x
                              WHERE x.id = d.asset_id
                                AND NOT EXISTS (SELECT 1 FROM inbox.pump_detail AS e WHERE e.pump_code = x.bar_code))
        ) AS r
        WHERE r.match_no = 1;

        /* ---------- Alerts ---------- */
        DELETE FROM dw.fact_alert;

        /* A day is in alert when the average over its running hours is past the pump's limit.
           Alert days up to 3 days apart are one alert, so a short outage doesn't split it. */
        WITH pump_day AS (
            SELECT p.pump_code, p.vibration_limit,
                   CAST(p.normal_pressure_psi * (1 - p.pressure_drop_limit_pct / 100) AS decimal(9,3)) AS pressure_floor,
                   f.date, AVG(f.vibration_avg) AS vibration, AVG(f.pressure_avg_psi) AS pressure
            FROM dw.fact_pump_hour AS f
            INNER JOIN dw.dim_pump AS p ON p.pump_key = f.pump_key
            WHERE f.vibration_avg IS NOT NULL
            GROUP BY p.pump_code, p.vibration_limit, p.normal_pressure_psi, p.pressure_drop_limit_pct, f.date
        ),
        alert_day AS (
            SELECT pump_code, 1 AS alert_type_key, date, vibration_limit AS limit_value, vibration AS day_value
            FROM pump_day WHERE vibration > vibration_limit
            UNION ALL
            SELECT pump_code, 2, date, pressure_floor, pressure
            FROM pump_day WHERE pressure < pressure_floor
        ),
        marked AS (
            SELECT pump_code, alert_type_key, date, limit_value, day_value,
                   LAG(date) OVER (PARTITION BY pump_code, alert_type_key ORDER BY date) AS previous_date
            FROM alert_day
        ),
        numbered AS (
            SELECT pump_code, alert_type_key, date, limit_value, day_value,
                   SUM(CASE WHEN previous_date IS NULL OR DATEDIFF(day, previous_date, date) > 3 THEN 1 ELSE 0 END)
                       OVER (PARTITION BY pump_code, alert_type_key ORDER BY date ROWS UNBOUNDED PRECEDING) AS run_no
            FROM marked
        ),
        alert AS (
            SELECT pump_code, alert_type_key, run_no,
                   MIN(date) AS start_date, MAX(date) AS last_date, COUNT(*) AS days_in_alert,
                   CASE WHEN alert_type_key = 1 THEN MIN(limit_value) ELSE MAX(limit_value) END AS limit_value,
                   CASE WHEN alert_type_key = 1 THEN MAX(day_value) ELSE MIN(day_value) END AS worst_value
            FROM numbered
            GROUP BY pump_code, alert_type_key, run_no
        ),
        /* The work order that answered it: the first repair on that pump after the alert began and before it cleared. */
        answered AS (
            SELECT a.pump_code, a.alert_type_key, a.start_date, a.last_date, a.days_in_alert, a.limit_value, a.worst_value,
                   w.work_order_id, w.created_at, w.is_planned,
                   ROW_NUMBER() OVER (PARTITION BY a.pump_code, a.alert_type_key, a.run_no
                                      ORDER BY w.created_at, w.work_order_id) AS match_no
            FROM alert AS a
            LEFT JOIN (SELECT o.work_order_id, o.created_at, o.is_planned, q.pump_code
                       FROM dw.fact_work_order AS o
                       INNER JOIN dw.dim_pump AS q ON q.pump_key = o.pump_key
                       INNER JOIN dw.dim_failure_mode AS m ON m.failure_mode_key = o.failure_mode_key
                       WHERE m.is_failure = 1) AS w
                   ON w.pump_code = a.pump_code
                  AND CAST(w.created_at AS date) >= a.start_date
                  AND CAST(w.created_at AS date) <= DATEADD(day, 2, a.last_date)
        )
        INSERT INTO dw.fact_alert (alert_key, pump_key, site_key, alert_type_key, start_date, last_date, is_open,
                                   days_in_alert, limit_value, worst_value, work_order_id, days_to_work_order,
                                   pump_stopped_at, days_of_warning, outcome)
        SELECT ROW_NUMBER() OVER (ORDER BY n.start_date, n.pump_code, n.alert_type_key),
               p.pump_key, p.site_key, n.alert_type_key, n.start_date, n.last_date,
               CASE WHEN t.stopped_at IS NULL AND n.last_date >= DATEADD(day, -1, CAST(@data_up_to AS date)) THEN 1 ELSE 0 END,
               n.days_in_alert, n.limit_value, n.worst_value, n.work_order_id,
               DATEDIFF(day, n.start_date, n.created_at),
               t.stopped_at, DATEDIFF(day, n.start_date, t.stopped_at),
               CASE WHEN n.work_order_id IS NULL THEN 'No work order yet'
                    WHEN n.is_planned = 1 AND t.stopped_at IS NULL THEN 'Repair planned'
                    WHEN n.is_planned = 1 THEN 'Repaired before failure'
                    ELSE 'Ran to failure' END
        FROM answered AS n
        INNER JOIN dw.dim_pump AS p
                ON p.pump_code = n.pump_code
               AND CAST(n.start_date AS datetime2(0)) >= p.valid_from AND CAST(n.start_date AS datetime2(0)) < p.valid_to
        LEFT JOIN (SELECT work_order_id, MIN(started_at) AS stopped_at
                   FROM dw.fact_downtime WHERE work_order_id IS NOT NULL
                   GROUP BY work_order_id) AS t ON t.work_order_id = n.work_order_id
        WHERE n.match_no = 1;

        INSERT INTO dw.load_log (loaded_at_utc, data_up_to_utc, pump_hours, alerts, work_orders, downtimes, unmatched_tags)
        SELECT SYSUTCDATETIME(), @data_up_to,
               (SELECT COUNT(*) FROM dw.fact_pump_hour),
               (SELECT COUNT(*) FROM dw.fact_alert),
               (SELECT COUNT(*) FROM dw.fact_work_order),
               (SELECT COUNT(*) FROM dw.fact_downtime),
               (SELECT COUNT(*) FROM dw.unmatched_tag);

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

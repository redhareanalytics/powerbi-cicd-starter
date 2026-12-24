/*
  10  Move the made-up dates so the newest day is always yesterday. Needs scripts 01 to 09 first.

  The data is made up, and its dates are fixed in the files. This moves every date by the same number of days, back or
  forward, so nothing is in the future and the story reads as if it just happened. Run it again any time, such as before
  a sales call. A second run on the same day changes nothing.

  plant.update_dates does the work. Nothing is loaded from files, and it needs no address.
  It leaves alone the dates equipment went into service, which match Atlas, and everything in cfg, where settings
  people saved keep the time they really saved them. Planned work and due dates can still be ahead of today, as they should.

  For made-up data only. Don't run it once real work orders or readings are in the warehouse.
*/

CREATE OR ALTER PROCEDURE plant.update_dates
AS
BEGIN
    /* Yesterday in UTC: its last reading is in the past everywhere in the United States. */
    DECLARE @target date = DATEADD(day, -1, CAST(SYSUTCDATETIME() AS date));
    DECLARE @moved int;
    DECLARE @newest date;
    DECLARE @days int;
    DECLARE @first date;

    SELECT @moved = COALESCE(SUM(days), 0) FROM stg.date_move;

    /* An old copy of add_whole_plant.sql puts back load steps that don't know about the move, so its rows arrive with
       the dates from the files. Load the same files again, this time with the move. */
    IF @moved <> 0 AND (NOT EXISTS (SELECT 1 FROM dw.fact_pump_hour)
                        OR EXISTS (SELECT 1 FROM stg.work_order AS w
                                   INNER JOIN inbox.work_order AS i ON i.id = w.id AND i.created_at = w.created_at))
    BEGIN
        DELETE FROM stg.sensor_hour
        WHERE EXISTS (SELECT 1 FROM inbox.sensor_hour AS i
                      WHERE i.asset_id = stg.sensor_hour.asset_id AND i.hour_utc = stg.sensor_hour.hour_utc);
        DELETE FROM stg.reading_day
        WHERE EXISTS (SELECT 1 FROM inbox.reading_day AS i
                      WHERE i.equipment_code = stg.reading_day.equipment_code
                        AND i.measure_code = stg.reading_day.measure_code
                        AND i.date = stg.reading_day.date);
        DELETE FROM dw.fact_pump_hour;
        EXEC stg.load_batch;
        IF EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'cfg') EXEC cfg.apply_saved_settings;
        EXEC dw.load_warehouse;
        EXEC plant.load_plant;
    END;

    SELECT @newest = MAX(d.newest)
    FROM (
        SELECT CAST(MAX(hour_utc) AS date) AS newest FROM stg.sensor_hour UNION ALL
        SELECT MAX(date) FROM stg.reading_day UNION ALL
        SELECT CAST(MAX(created_at) AS date) FROM stg.work_order
    ) AS d;

    IF @newest IS NULL
        THROW 50031, 'There is no data to move yet. Load the files first.', 1;

    SET @days = DATEDIFF(day, @newest, @target);

    IF @days <> 0
    BEGIN
        BEGIN TRY
            BEGIN TRANSACTION;

            /* ---------- stg: the rows the loads work from ---------- */
            UPDATE stg.sensor_hour
            SET hour_utc = DATEADD(day, @days, hour_utc);

            UPDATE stg.reading_day
            SET date = DATEADD(day, @days, date);

            UPDATE stg.work_order
            SET created_at = DATEADD(day, @days, created_at),
                updated_at = DATEADD(day, @days, updated_at),
                estimated_start_date = DATEADD(day, @days, estimated_start_date),
                due_date = DATEADD(day, @days, due_date),
                completed_on = DATEADD(day, @days, completed_on);

            UPDATE stg.work_order_status
            SET changed_at = DATEADD(day, @days, changed_at);

            UPDATE stg.asset_downtime
            SET starts_on = DATEADD(day, @days, starts_on),
                updated_at = DATEADD(day, @days, updated_at);

            UPDATE stg.labor
            SET started_at = DATEADD(day, @days, started_at);

            /* ---------- dw: the pump report ---------- */
            UPDATE dw.fact_pump_hour
            SET date = DATEADD(day, @days, date),
                hour_utc = DATEADD(day, @days, hour_utc);

            UPDATE dw.fact_work_order
            SET created_date = DATEADD(day, @days, created_date),
                scheduled_date = DATEADD(day, @days, scheduled_date),
                started_date = DATEADD(day, @days, started_date),
                due_date = DATEADD(day, @days, due_date),
                completed_date = DATEADD(day, @days, completed_date),
                created_at = DATEADD(day, @days, created_at),
                started_at = DATEADD(day, @days, started_at),
                completed_at = DATEADD(day, @days, completed_at);

            UPDATE dw.fact_downtime
            SET start_date = DATEADD(day, @days, start_date),
                started_at = DATEADD(day, @days, started_at),
                ended_at = DATEADD(day, @days, ended_at);

            UPDATE dw.fact_alert
            SET start_date = DATEADD(day, @days, start_date),
                last_date = DATEADD(day, @days, last_date),
                pump_stopped_at = DATEADD(day, @days, pump_stopped_at);

            UPDATE dw.unmatched_tag
            SET first_hour = DATEADD(day, @days, first_hour),
                last_hour = DATEADD(day, @days, last_hour);

            UPDATE dw.load_log
            SET data_up_to_utc = DATEADD(day, @days, data_up_to_utc);

            /* ---------- plant: the whole-plant report ---------- */
            UPDATE plant.fact_reading_day
            SET date = DATEADD(day, @days, date);

            UPDATE plant.fact_work_order
            SET created_date = DATEADD(day, @days, created_date),
                scheduled_date = DATEADD(day, @days, scheduled_date),
                started_date = DATEADD(day, @days, started_date),
                due_date = DATEADD(day, @days, due_date),
                completed_date = DATEADD(day, @days, completed_date),
                created_at = DATEADD(day, @days, created_at),
                started_at = DATEADD(day, @days, started_at),
                completed_at = DATEADD(day, @days, completed_at);

            UPDATE plant.fact_downtime
            SET start_date = DATEADD(day, @days, start_date),
                started_at = DATEADD(day, @days, started_at),
                ended_at = DATEADD(day, @days, ended_at);

            UPDATE plant.fact_alert
            SET start_date = DATEADD(day, @days, start_date),
                last_date = DATEADD(day, @days, last_date),
                equipment_stopped_at = DATEADD(day, @days, equipment_stopped_at);

            UPDATE plant.load_log
            SET data_up_to = DATEADD(day, @days, data_up_to);

            /* A pump change happened on a day in the story, so it moves too. The first and last versions are open ended. */
            UPDATE dw.dim_pump
            SET valid_from = CASE WHEN valid_from > '2000-01-01' THEN DATEADD(day, @days, valid_from) ELSE valid_from END,
                valid_to = CASE WHEN valid_to < '9999-12-31' THEN DATEADD(day, @days, valid_to) ELSE valid_to END;

            INSERT INTO stg.date_move (days, newest_day, moved_at_utc)
            SELECT @days, @target, SYSUTCDATETIME();

            /* The calendar doesn't move. It gets the days it is missing, from the first month with data. */
            SELECT @first = MIN(d.first_day)
            FROM (
                SELECT MIN(date) AS first_day FROM dw.fact_pump_hour UNION ALL
                SELECT MIN(date) FROM plant.fact_reading_day UNION ALL
                SELECT MIN(created_date) FROM plant.fact_work_order
            ) AS d;
            SET @first = DATEADD(day, 1 - DAY(@first), @first);

            INSERT INTO dw.dim_date (date, year, quarter, month, month_name, week_start, day_name)
            SELECT d.date,
                   YEAR(d.date),
                   DATEPART(quarter, d.date),
                   MONTH(d.date),
                   DATENAME(month, d.date),
                   DATEADD(day, -(DATEDIFF(day, CAST('2018-01-01' AS date), d.date) % 7), d.date),  -- 2018-01-01 was a Monday
                   DATENAME(weekday, d.date)
            FROM (
                SELECT DATEADD(day, s.value, CAST('2018-01-01' AS date)) AS date
                FROM GENERATE_SERIES(0, 5112, 1) AS s        -- through December 31, 2031
            ) AS d
            WHERE d.date >= @first
              AND NOT EXISTS (SELECT 1 FROM dw.dim_date AS x WHERE x.date = d.date);

            COMMIT TRANSACTION;
        END TRY
        BEGIN CATCH
            IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
            THROW;
        END CATCH;
    END;

    SELECT @newest AS newest_day_before, @target AS newest_day_now, @days AS days_moved;
END;
GO

EXEC plant.update_dates;
GO

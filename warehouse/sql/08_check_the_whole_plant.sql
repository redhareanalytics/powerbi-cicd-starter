/*
  08  Check the whole plant. Changes nothing, so run it any time.
  Every row should say OK. LOOK means something needs your attention.
  If the first row says LOOK, the load didn't finish, and the rows below it mean nothing yet.
*/

SELECT c.check_name, c.found, CASE WHEN c.found = 0 THEN 'OK' ELSE 'LOOK' END AS result
FROM (
    SELECT 0 AS n, 'Plant tables that are still empty' AS check_name, COUNT(*) AS found
    FROM (
        SELECT 'dim_equipment' AS table_name WHERE NOT EXISTS (SELECT 1 FROM plant.dim_equipment) UNION ALL
        SELECT 'dim_measure' AS table_name WHERE NOT EXISTS (SELECT 1 FROM plant.dim_measure) UNION ALL
        SELECT 'dim_failure_mode' AS table_name WHERE NOT EXISTS (SELECT 1 FROM plant.dim_failure_mode) UNION ALL
        SELECT 'equipment_measure' AS table_name WHERE NOT EXISTS (SELECT 1 FROM plant.equipment_measure) UNION ALL
        SELECT 'fact_reading_day' AS table_name WHERE NOT EXISTS (SELECT 1 FROM plant.fact_reading_day) UNION ALL
        SELECT 'fact_work_order' AS table_name WHERE NOT EXISTS (SELECT 1 FROM plant.fact_work_order) UNION ALL
        SELECT 'fact_downtime' AS table_name WHERE NOT EXISTS (SELECT 1 FROM plant.fact_downtime) UNION ALL
        SELECT 'fact_alert' AS table_name WHERE NOT EXISTS (SELECT 1 FROM plant.fact_alert) UNION ALL
        SELECT 'load_log' AS table_name WHERE NOT EXISTS (SELECT 1 FROM plant.load_log)
    ) AS d
    UNION ALL
    SELECT 1, 'Equipment codes stored twice', COUNT(*)
    FROM (SELECT equipment_code FROM plant.dim_equipment GROUP BY equipment_code HAVING COUNT(*) > 1) AS d
    UNION ALL
    SELECT 2, 'Equipment with no Atlas asset', COUNT(*) FROM plant.dim_equipment WHERE site_key IS NULL
    UNION ALL
    SELECT 3, 'Atlas assets missing from the equipment list', COUNT(*)
    FROM inbox.asset AS a
    WHERE NOT EXISTS (SELECT 1 FROM plant.dim_equipment AS e WHERE e.equipment_code = a.bar_code)
    UNION ALL
    SELECT 4, 'Equipment with no readings', COUNT(*)
    FROM plant.dim_equipment AS e
    WHERE NOT EXISTS (SELECT 1 FROM plant.fact_reading_day AS f WHERE f.equipment_key = e.equipment_key)
    UNION ALL
    SELECT 5, 'Readings stored twice', COUNT(*)
    FROM (SELECT equipment_key, measure_key, date FROM plant.fact_reading_day
          GROUP BY equipment_key, measure_key, date HAVING COUNT(*) > 1) AS d
    UNION ALL
    SELECT 6, 'Readings with no limit', COUNT(*) FROM plant.fact_reading_day WHERE limit_value IS NULL
    UNION ALL
    SELECT 7, 'Good readings missing from the warehouse', COUNT(*)
    FROM stg.reading_day AS s
    LEFT JOIN plant.dim_equipment AS e ON e.equipment_code = s.equipment_code
    LEFT JOIN plant.dim_measure AS m ON m.measure_code = s.measure_code
    LEFT JOIN plant.fact_reading_day AS f ON f.equipment_key = e.equipment_key AND f.measure_key = m.measure_key AND f.date = s.date
    WHERE s.quality = 'Good' AND f.date IS NULL
    UNION ALL
    SELECT 8, 'Work orders stored twice', COUNT(*)
    FROM (SELECT work_order_id FROM plant.fact_work_order GROUP BY work_order_id HAVING COUNT(*) > 1) AS d
    UNION ALL
    SELECT 9, 'Work orders with no equipment', COUNT(*) FROM plant.fact_work_order WHERE equipment_key IS NULL
    UNION ALL
    SELECT 10, 'Work orders with an unknown status', COUNT(*) FROM plant.fact_work_order WHERE status_name LIKE 'Unknown code%'
    UNION ALL
    SELECT 11, 'Downtimes with no work order', COUNT(*) FROM plant.fact_downtime WHERE work_order_id IS NULL
    UNION ALL
    SELECT 12, 'Pump alerts that differ from the pump tables', COUNT(*)
    FROM (SELECT p.pump_code, m.measure_name, a.start_date, a.last_date, a.outcome
          FROM dw.fact_alert AS a
          INNER JOIN dw.dim_pump AS p ON p.pump_key = a.pump_key
          INNER JOIN dw.dim_alert_type AS m2 ON m2.alert_type_key = a.alert_type_key
          INNER JOIN plant.dim_measure AS m ON m.measure_name = m2.alert_type) AS d
    LEFT JOIN (SELECT e.equipment_code, m.measure_name, a.start_date, a.last_date, a.outcome
               FROM plant.fact_alert AS a
               INNER JOIN plant.dim_equipment AS e ON e.equipment_key = a.equipment_key
               INNER JOIN plant.dim_measure AS m ON m.measure_key = a.measure_key) AS w
           ON w.equipment_code = d.pump_code AND w.measure_name = d.measure_name AND w.start_date = d.start_date
          AND w.last_date = d.last_date AND w.outcome = d.outcome
    WHERE w.equipment_code IS NULL
    UNION ALL
    SELECT 13, 'Pump work orders that differ from the pump tables', ABS(
        (SELECT COUNT(*) FROM dw.fact_work_order)
      - (SELECT COUNT(*) FROM plant.fact_work_order AS o
         INNER JOIN plant.dim_equipment AS e ON e.equipment_key = o.equipment_key WHERE e.equipment_class = 'Pump'))
    UNION ALL
    SELECT 14, 'Dates in the future', COUNT(*)
    FROM (
        SELECT date AS happened FROM plant.fact_reading_day UNION ALL
        SELECT date FROM dw.fact_pump_hour UNION ALL
        SELECT last_date FROM plant.fact_alert UNION ALL
        SELECT start_date FROM plant.fact_downtime UNION ALL
        SELECT created_date FROM plant.fact_work_order UNION ALL
        SELECT started_date FROM plant.fact_work_order UNION ALL
        SELECT completed_date FROM plant.fact_work_order
    ) AS d
    WHERE d.happened > CAST(SYSUTCDATETIME() AS date)
) AS c
ORDER BY c.n;

/* The newest line shows what the whole plant holds now. */
SELECT * FROM plant.load_log ORDER BY loaded_at_utc DESC;

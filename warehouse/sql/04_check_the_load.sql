/*
  04  Check the load. Changes nothing, so run it any time.
  Every row should say OK. LOOK means something needs your attention.
*/

SELECT c.check_name, c.found, CASE WHEN c.found = 0 THEN 'OK' ELSE 'LOOK' END AS result
FROM (
    SELECT 1 AS n, 'Pump hours stored twice' AS check_name, COUNT(*) AS found
    FROM (SELECT pump_key, hour_utc FROM dw.fact_pump_hour GROUP BY pump_key, hour_utc HAVING COUNT(*) > 1) AS d
    UNION ALL
    SELECT 2, 'Work orders stored twice', COUNT(*)
    FROM (SELECT work_order_id FROM dw.fact_work_order GROUP BY work_order_id HAVING COUNT(*) > 1) AS d
    UNION ALL
    SELECT 3, 'Downtimes stored twice', COUNT(*)
    FROM (SELECT downtime_id FROM dw.fact_downtime GROUP BY downtime_id HAVING COUNT(*) > 1) AS d
    UNION ALL
    SELECT 4, 'Pump keys used twice', COUNT(*)
    FROM (SELECT pump_key FROM dw.dim_pump GROUP BY pump_key HAVING COUNT(*) > 1) AS d
    UNION ALL
    SELECT 5, 'Pumps without exactly one current version', COUNT(*)
    FROM (SELECT pump_code FROM dw.dim_pump GROUP BY pump_code HAVING SUM(CAST(is_current AS int)) <> 1) AS d
    UNION ALL
    SELECT 6, 'Pump versions that overlap', COUNT(*)
    FROM dw.dim_pump AS a
    INNER JOIN dw.dim_pump AS b ON b.pump_code = a.pump_code AND b.pump_key <> a.pump_key
                               AND a.valid_from < b.valid_to AND b.valid_from < a.valid_to
    UNION ALL
    SELECT 7, 'Sensor hours missing from the warehouse', COUNT(*)
    FROM stg.sensor_hour AS s
    CROSS JOIN (SELECT COALESCE(SUM(days), 0) AS days FROM stg.date_move) AS v
    INNER JOIN inbox.tag_map AS m ON m.tag = s.asset_id
                                 AND DATEADD(day, -v.days, s.hour_utc) >= m.valid_from
                                 AND DATEADD(day, -v.days, s.hour_utc) < m.valid_to
    INNER JOIN dw.dim_pump AS p ON p.pump_code = m.pump_code AND s.hour_utc >= p.valid_from AND s.hour_utc < p.valid_to
    LEFT JOIN dw.fact_pump_hour AS f ON f.pump_key = p.pump_key AND f.hour_utc = s.hour_utc
    WHERE f.pump_key IS NULL
    UNION ALL
    SELECT 8, 'Work orders with no pump', COUNT(*) FROM dw.fact_work_order WHERE pump_key IS NULL
    UNION ALL
    SELECT 9, 'Work orders with an unknown status', COUNT(*) FROM dw.fact_work_order WHERE status_name LIKE 'Unknown code%'
    UNION ALL
    SELECT 10, 'Downtimes with no work order', COUNT(*) FROM dw.fact_downtime WHERE work_order_id IS NULL
    UNION ALL
    SELECT 11, 'Pumps in pump_detail with no Atlas asset', COUNT(*)
    FROM inbox.pump_detail AS d
    WHERE NOT EXISTS (SELECT 1 FROM inbox.asset AS a WHERE a.bar_code = d.pump_code)
) AS c
ORDER BY c.n;

/* Sensor tags that match no pump. The fake data has one on purpose: HS-05. */
SELECT * FROM dw.unmatched_tag;

/* The story the data should tell: how each alert ended. */
SELECT t.alert_type, a.outcome, COUNT(*) AS alerts,
       MIN(a.days_of_warning) AS fewest_days_of_warning, MAX(a.days_of_warning) AS most_days_of_warning
FROM dw.fact_alert AS a
INNER JOIN dw.dim_alert_type AS t ON t.alert_type_key = a.alert_type_key
GROUP BY t.alert_type, a.outcome
ORDER BY t.alert_type, a.outcome;

/* Repairs by failure mode, with what they cost and how long the pump was down. */
SELECT m.failure_mode, w.work_type,
       COUNT(*) AS work_orders, SUM(o.total_cost) AS total_cost, SUM(d.downtime_hours) AS downtime_hours
FROM dw.fact_work_order AS o
INNER JOIN dw.dim_failure_mode AS m ON m.failure_mode_key = o.failure_mode_key
INNER JOIN dw.dim_work_type AS w ON w.work_type_key = o.work_type_key
LEFT JOIN (SELECT work_order_id, SUM(downtime_hours) AS downtime_hours
           FROM dw.fact_downtime GROUP BY work_order_id) AS d ON d.work_order_id = o.work_order_id
GROUP BY m.failure_mode, w.work_type
ORDER BY m.failure_mode, w.work_type;

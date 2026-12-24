/*
  03  Load one folder of files. Run this for the history, then again for each daily batch.

  Before you run it: press Ctrl+H and replace  FOLDER_URL  with the web address of the folder to load. It looks like
  https://onelake.dfs.fabric.microsoft.com/<workspace id>/<lakehouse id>/Files/plant-data/history

  Both ids must be the long codes with dashes. Names don't work here.
  If a COPY fails, fix the cause and run the whole script again. Nothing is loaded twice.
*/

TRUNCATE TABLE inbox.sensor_hour;
TRUNCATE TABLE inbox.work_order;
TRUNCATE TABLE inbox.work_order_status;
TRUNCATE TABLE inbox.work_order_id_list;
TRUNCATE TABLE inbox.asset_downtime;
TRUNCATE TABLE inbox.labor;
TRUNCATE TABLE inbox.additional_cost;
TRUNCATE TABLE inbox.part_used;
TRUNCATE TABLE inbox.custom_field_value;
TRUNCATE TABLE inbox.asset;
TRUNCATE TABLE inbox.location;
TRUNCATE TABLE inbox.work_order_category;
TRUNCATE TABLE inbox.pump_detail;
TRUNCATE TABLE inbox.tag_map;
GO

COPY INTO inbox.sensor_hour
FROM 'FOLDER_URL/sensor_hour.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

COPY INTO inbox.work_order
FROM 'FOLDER_URL/work_order.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

COPY INTO inbox.work_order_status
FROM 'FOLDER_URL/work_order_status.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

COPY INTO inbox.work_order_id_list
FROM 'FOLDER_URL/work_order_id_list.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

COPY INTO inbox.asset_downtime
FROM 'FOLDER_URL/asset_downtime.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

COPY INTO inbox.labor
FROM 'FOLDER_URL/labor.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

COPY INTO inbox.additional_cost
FROM 'FOLDER_URL/additional_cost.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

COPY INTO inbox.part_used
FROM 'FOLDER_URL/part_used.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

COPY INTO inbox.custom_field_value
FROM 'FOLDER_URL/custom_field_value.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

COPY INTO inbox.asset
FROM 'FOLDER_URL/asset.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

COPY INTO inbox.location
FROM 'FOLDER_URL/location.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

COPY INTO inbox.work_order_category
FROM 'FOLDER_URL/work_order_category.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

COPY INTO inbox.pump_detail
FROM 'FOLDER_URL/pump_detail.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

COPY INTO inbox.tag_map
FROM 'FOLDER_URL/tag_map.csv'
WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

GO

EXEC stg.load_batch;
-- Uses settings saved from the report, once 09_create_settings.sql has been run.
IF EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'cfg') EXEC cfg.apply_saved_settings;
EXEC dw.load_warehouse;
-- Keeps the newest day at yesterday, once 10_move_the_dates.sql has been run.
IF OBJECT_ID('plant.update_dates', 'P') IS NOT NULL EXEC plant.update_dates;

/* The newest line shows what the warehouse holds now. */
SELECT * FROM dw.load_log ORDER BY loaded_at_utc DESC;

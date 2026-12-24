/*
  07  Load the whole_plant folder. Run it after 01 to 06, with the history and next_day folders already loaded.

  Before you run it: press Ctrl+H and replace  FOLDER_URL  with the web address of the whole_plant folder, built the
  same way as for script 03.

  It adds the 45 pieces that aren't pumps. The pump hours stay in stg, so sensor_hour is emptied here and not sent again.
  It stops at the first problem and shows the error. Fix the cause and run it again. Nothing is loaded twice.
*/

/* A wrong address is the usual reason a load fails, so it is checked before anything is emptied. */
IF 'FOLDER_URL' NOT LIKE 'https://%onelake.dfs.fabric.microsoft.com/________-____-____-____-____________/________-____-____-____-____________/Files/%'
    THROW 50021, 'The folder address is missing or has the wrong shape. It needs the two long ids, then /Files/ and the folder name.', 1;

IF 'FOLDER_URL' NOT LIKE '%/whole[_]plant'
    THROW 50022, 'The folder address must end in /whole_plant, with no slash or space after it.', 1;

BEGIN TRY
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
    TRUNCATE TABLE inbox.equipment;
    TRUNCATE TABLE inbox.measure;
    TRUNCATE TABLE inbox.equipment_measure;
    TRUNCATE TABLE inbox.reading_day;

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

    COPY INTO inbox.equipment
    FROM 'FOLDER_URL/equipment.csv'
    WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

    COPY INTO inbox.measure
    FROM 'FOLDER_URL/measure.csv'
    WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

    COPY INTO inbox.equipment_measure
    FROM 'FOLDER_URL/equipment_measure.csv'
    WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

    COPY INTO inbox.reading_day
    FROM 'FOLDER_URL/reading_day.csv'
    WITH (FILE_TYPE = 'CSV', FIRSTROW = 2);

    IF NOT EXISTS (SELECT 1 FROM inbox.work_order) OR NOT EXISTS (SELECT 1 FROM inbox.reading_day)
        THROW 50023, 'The files were found but came through empty. Upload the whole_plant folder again.', 1;

    EXEC stg.load_batch;
    -- Uses settings saved from the report, once 09_create_settings.sql has been run.
    IF EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'cfg') EXEC cfg.apply_saved_settings;
    EXEC dw.load_warehouse;
    EXEC plant.load_plant;
    -- Keeps the newest day at yesterday, once 10_move_the_dates.sql has been run.
    IF OBJECT_ID('plant.update_dates', 'P') IS NOT NULL EXEC plant.update_dates;
END TRY
BEGIN CATCH
    THROW;
END CATCH;
GO

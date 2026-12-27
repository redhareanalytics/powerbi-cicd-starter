"""Plant settings: the three functions behind the Settings page of the Pump Reliability report.

Paste this into a Fabric "User data functions" item, connect it to the plant warehouse and publish.
The connection's alias must be PlantWarehouse, or change it in the three @udf.connection lines.

Every parameter arrives as text, because that is what a report's input boxes send. An empty box
means "leave this setting as it is". Nothing is overwritten: each save adds rows to
cfg.setting_change with who saved them and when. Allowed ranges are read from cfg.setting.
"""

import datetime
import logging
import uuid
from decimal import Decimal, InvalidOperation

import fabric.functions as fn

udf = fn.UserDataFunctions()

WHOLE_PLANT = "ALL"


def _number(text, rule):
    """Turn what someone typed into a number, or explain what's wrong with it."""
    label = rule["label"]
    try:
        value = Decimal(text.replace("$", "").replace(",", "").strip())
    except InvalidOperation:
        raise fn.UserThrownError(f"{label}: '{text}' isn't a number.")
    if not value.is_finite():
        raise fn.UserThrownError(f"{label}: '{text}' isn't a number.")
    if rule["whole_number"] and value != value.to_integral_value():
        raise fn.UserThrownError(f"{label} must be a whole number.")
    value = value.quantize(Decimal("0.001"))
    if not rule["lowest"] <= value <= rule["highest"]:
        raise fn.UserThrownError(f"{label} must be between {_show(rule['lowest'])} and {_show(rule['highest'])}.")
    return value


def _show(value):
    text = f"{Decimal(value):,.3f}"
    return text.rstrip("0").rstrip(".")


def _rows(cursor, sql, *params):
    cursor.execute(sql, params)
    return cursor.fetchall()


def _check_target(cursor, code):
    if code == WHOLE_PLANT:
        return
    if not code or not _rows(cursor, "SELECT equipment_code FROM cfg.v_equipment WHERE equipment_code = ?", code):
        raise fn.UserThrownError("Pick one piece of equipment, or clear the selection to change the whole plant.")


def _add_changes(connection, cursor, code, changes, user):
    """Add one row per change in a single statement, so either all of them are saved or none."""
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")
    line = ("SELECT ?, ?, ?, ?, CAST(? AS decimal(12,3)), ?, CAST(? AS datetime2(6))")
    params = []
    for setting, reading, value in changes:
        params += [str(uuid.uuid4()), code, setting, reading, None if value is None else str(value), user, now]
    cursor.execute(
        "INSERT INTO cfg.setting_change (change_id, equipment_code, setting, reading, value, changed_by, changed_at_utc) "
        + " UNION ALL ".join([line] * len(changes)),
        params,
    )
    connection.commit()


def _user(context):
    who = context.executing_user or {}
    return (who.get("PreferredUsername") or who.get("Oid") or "Unknown")[:200]


def _run(warehouse, work):
    """Open the warehouse, do the work and always close it. Unexpected errors become a plain message."""
    connection = None
    try:
        connection = warehouse.connect()
        return work(connection, connection.cursor())
    except fn.UserThrownError:
        raise
    except Exception:
        logging.exception("Settings could not be saved")
        raise fn.UserThrownError("Nothing was saved, because the warehouse didn't answer. Wait a minute and try again.")
    finally:
        if connection is not None:
            connection.close()


def _place(code):
    return "the whole plant" if code == WHOLE_PLANT else code


@udf.connection(argName="plantWarehouse", alias="PlantWarehouse")
@udf.context(argName="callInfo")
@udf.function()
def save_settings(
    plantWarehouse: fn.FabricSqlConnection,
    callInfo: fn.UserDataFunctionContext,
    equipmentCode: str,
    reading: str = "",
    riskLimit: str = "",
    criticality: str = "",
    alertLimit: str = "",
    downtimeCost: str = "",
) -> str:
    """Save new settings for one piece of equipment, or for the whole plant when equipmentCode is ALL."""
    code = (equipmentCode or "").strip()
    typed = {
        "risk_limit": riskLimit,
        "criticality": criticality,
        "alert_limit": alertLimit,
        "downtime_cost": downtimeCost,
    }
    typed = {setting: text.strip() for setting, text in typed.items() if text and text.strip()}

    def work(connection, cursor):
        _check_target(cursor, code)
        if not typed:
            raise fn.UserThrownError("Type a new value in at least one box first.")
        if code == WHOLE_PLANT and ("criticality" in typed or "alert_limit" in typed):
            raise fn.UserThrownError("Criticality and alert limits belong to one piece of equipment. Pick one first.")

        rules = {
            row[0]: {"label": row[1], "lowest": Decimal(row[2]), "highest": Decimal(row[3]), "whole_number": bool(row[4])}
            for row in _rows(cursor, "SELECT setting, label, lowest, highest, whole_number FROM cfg.setting")
        }
        measured = ""
        if "alert_limit" in typed:
            limits = [row[0] for row in _rows(cursor, "SELECT reading FROM cfg.v_alert_limit WHERE equipment_code = ?", code)]
            measured = (reading or "").strip() or (limits[0] if len(limits) == 1 else "")
            if not limits:
                raise fn.UserThrownError(f"{code} has no alert limit to change.")
            if measured not in limits:
                raise fn.UserThrownError(f"Pick which alert limit to change for {code}: {', '.join(sorted(limits))}.")

        changes = [
            (setting, measured if setting == "alert_limit" else "", _number(text, rules[setting]))
            for setting, text in typed.items()
        ]
        _add_changes(connection, cursor, code, changes, _user(callInfo))
        saved = ", ".join(f"{rules[s]['label'].lower()} {_show(v)}" for s, _, v in changes)
        return f"Saved for {_place(code)}: {saved}."

    return _run(plantWarehouse, work)


@udf.connection(argName="plantWarehouse", alias="PlantWarehouse")
@udf.context(argName="callInfo")
@udf.function()
def save_repeat_rule(
    plantWarehouse: fn.FabricSqlConnection,
    callInfo: fn.UserDataFunctionContext,
    repeatFailures: str = "",
) -> str:
    """Save how many failures it takes before a piece of equipment is flagged. One rule for the whole plant."""
    text = (repeatFailures or "").strip()

    def work(connection, cursor):
        if not text:
            raise fn.UserThrownError("Type a new number of failures first.")
        rows = _rows(cursor, "SELECT label, lowest, highest, whole_number FROM cfg.setting WHERE setting = 'repeat_failures'")
        if not rows:
            raise fn.UserThrownError("The repeat rule isn't set up in the warehouse yet.")
        rule = {"label": "Failures before a piece is flagged", "lowest": Decimal(rows[0][1]), "highest": Decimal(rows[0][2]), "whole_number": bool(rows[0][3])}
        value = _number(text, rule)
        _add_changes(connection, cursor, WHOLE_PLANT, [("repeat_failures", "", value)], _user(callInfo))
        return f"Saved: a piece is flagged after {_show(value)} failure{'' if value == 1 else 's'}."

    return _run(plantWarehouse, work)


@udf.connection(argName="plantWarehouse", alias="PlantWarehouse")
@udf.context(argName="callInfo")
@udf.function()
def reset_settings(
    plantWarehouse: fn.FabricSqlConnection,
    callInfo: fn.UserDataFunctionContext,
    equipmentCode: str,
) -> str:
    """Put one piece of equipment, or the whole plant, back to its normal values."""
    code = (equipmentCode or "").strip()

    def work(connection, cursor):
        _check_target(cursor, code)
        saved = _rows(cursor, "SELECT setting, reading FROM cfg.v_setting_now WHERE equipment_code = ?", code)
        if not saved:
            return f"Nothing to put back: {_place(code)} already uses its normal values."
        _add_changes(connection, cursor, code, [(row[0], row[1], None) for row in saved], _user(callInfo))
        return f"Put {_place(code)} back to normal values."

    return _run(plantWarehouse, work)

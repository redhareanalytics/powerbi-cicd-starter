#!/usr/bin/env python3
"""Keep each model's cloud connection across a publish.

"before" writes down which connection each model uses, "after" puts back one that the publish cleared, which works only when the deploy app owns the model. It never picks a
new connection, and it never fails the deploy. Its output says what kind of connection a model has, not which: the log is public.

Usage: python3 scripts/model_connections.py before|after "<report name>" <file to remember in>
Environment: TARGET_WORKSPACE_ID
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path


KEY = "errorCode"


def call(credential, method: str, url: str, body: dict | None = None):
    """(status, answer) from Fabric or Power BI. Never raises: these calls only support a deploy, they don't decide it."""
    scope = "https://analysis.windows.net/powerbi/api/.default" if "api.powerbi.com" in url else "https://api.fabric.microsoft.com/.default"
    try:
        request = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body else None, headers={
            "Authorization": f"Bearer {credential.get_token(scope).token}", "Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=60) as response:
            text = response.read()
            return response.status, json.loads(text) if text else {}
    except urllib.error.HTTPError as error:
        try:
            code = str(json.loads(error.read()).get("errorCode", ""))
        except Exception:  # noqa: BLE001
            code = ""
        return error.code, {"errorCode": code if code.isalnum() else ""}
    except Exception:  # noqa: BLE001  the public log gets no details
        return 0, {}


def model_connections(target: str, names: list[str], credential, when: str) -> dict[str, dict]:
    """The cloud connection behind each model. Prints what kind it is, never an id or an address: this log is public."""
    status, listed = call(credential, "GET", f"https://api.fabric.microsoft.com/v1/workspaces/{target}/semanticModels")
    ids = {m["displayName"]: m["id"] for m in listed.get("value", [])}
    status_owner, sets = call(credential, "GET", f"https://api.powerbi.com/v1.0/myorg/groups/{target}/datasets")
    owners = {d["name"]: "a person" if "@" in (d.get("configuredBy") or "") else "the deploy app or nobody" for d in sets.get("value", [])}
    found = {}
    if status != 200:
        print(f"Connections {when}: the models couldn't be listed (HTTP {status}).")
    for name in names:
        if name not in ids:
            continue
        status, answer = call(credential, "GET", f"https://api.fabric.microsoft.com/v1/workspaces/{target}/items/{ids[name]}/connections")
        rows = answer.get("value", [])
        found[name] = {"model": ids[name], "read": status == 200, "rows": rows}
        kinds = ", ".join(f"{r.get('connectivityType', 'unknown')}{' with a saved connection' if r.get('id') else ' with none saved'}" for r in rows) or "none"
        print(f"Connections {when}: {name}: {kinds if status == 200 else f'not readable (HTTP {status})'}; owner: {owners.get(name, f'not readable (HTTP {status_owner})')}.")
        status, history = call(credential, "GET", f"https://api.powerbi.com/v1.0/myorg/groups/{target}/datasets/{ids[name]}/refreshes?$top=3")
        runs = ", ".join(f"{r.get('status')} {str(r.get('startTime'))[:16]}" for r in history.get("value", [])) or "none"
        print(f"  Last refreshes: {runs if status == 200 else f'not readable (HTTP {status})'}.")
    return found


def restore_connections(target: str, before: dict[str, dict], after: dict[str, dict], credential) -> None:
    """Put back a connection that a model had before this publish and lost in it. Never picks a new one."""
    for name, old in before.items():
        now = after.get(name)
        if not now or not now["read"] or any(r.get("id") for r in now["rows"]):
            continue
        for row in (r for r in old["rows"] if r.get("id")):
            body = {"connectionBinding": {"id": row["id"], "connectivityType": row.get("connectivityType"), "connectionDetails": row.get("connectionDetails", {})}}
            status, answer = call(credential, "POST", f"https://api.fabric.microsoft.com/v1/workspaces/{target}/semanticModels/{now['model']}/bindConnection", body)
            print(f"Connections: {name} lost its connection in this publish; putting it back {'worked' if status == 200 else f'failed (HTTP {status} {answer.get(KEY, KEY)})'}.")


def main() -> None:
    when, report, memory = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    target = os.environ.get("TARGET_WORKSPACE_ID", "").strip()
    if not target:
        return
    from azure.identity import AzureCliCredential

    credential = AzureCliCredential()
    found = model_connections(target, [report, f"{report} Live"], credential, when)
    if when == "before":
        memory.write_text(json.dumps(found), encoding="utf-8")
    elif memory.exists():
        restore_connections(target, json.loads(memory.read_text(encoding="utf-8")), found, credential)
        memory.unlink()


if __name__ == "__main__":
    main()

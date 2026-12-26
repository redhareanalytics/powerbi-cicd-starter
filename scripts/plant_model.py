#!/usr/bin/env python3
"""Refresh and check the published plant models. Used by the plant workflows, after an Azure login.

The log is public, so nothing here prints an id, an address or an account. The
workspace is found by name: the one that holds the report "Plant Reliability".
The staging workspace, which feeds the older public embed, is refused.

  plant_model.py status   "<report>" ...           last refreshes and what each model reads from
  plant_model.py refresh  "<report>" ...           load the data again
  plant_model.py query    "<report>" queries.json  run DAX queries: {"title": "EVALUATE ..."}
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

NEIGHBOR = "Plant Reliability"
STAGING_REPORT = "Pump Health Dashboard"
API = "https://api.powerbi.com/v1.0/myorg/"


def fail(message: str) -> None:
    print(f"Stopped: {message}", file=sys.stderr)
    raise SystemExit(1)


def clean(text: str) -> str:
    """Take ids, addresses and accounts out of a message before it reaches the public log."""
    text = re.sub(r"[0-9a-fA-F]{8}-[0-9a-fA-F-]{27}", "<id>", text)
    text = re.sub(r"[\w.+-]+@[\w-]+(?:\.\w+)+", "<account>", text)
    return re.sub(r"[\w-]+(?:\.[\w-]+)*\.(?:fabric\.microsoft|database\.windows|pbidedicated\.windows)\.\w+", "<address>", text)


def token() -> str:
    az = shutil.which("az") or fail("az isn't installed")
    out = subprocess.run([az, "account", "get-access-token", "--resource", "https://analysis.windows.net/powerbi/api", "--query", "accessToken", "-o", "tsv"], capture_output=True, text=True)
    if out.returncode:
        fail("no Power BI token from the Azure login")
    return out.stdout.strip()


TOKEN = ""


def call(method: str, path: str, body: dict | None = None) -> dict:
    request = urllib.request.Request(API + path, method=method, data=None if body is None else json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            text = response.read().decode()
            return json.loads(text) if text else {}
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"{method} answered HTTP {error.code} ({clean(error.read().decode(errors='replace'))[:900]})") from None


def workspace() -> str:
    found = []
    for group in call("GET", "groups")["value"]:
        names = {r["name"] for r in call("GET", f"groups/{group['id']}/reports")["value"]}
        if NEIGHBOR in names:
            if STAGING_REPORT in names:
                fail("that workspace also holds the staging report")
            found.append(group["id"])
    if len(found) != 1:
        fail(f"expected one workspace that holds {NEIGHBOR}, found {len(found)}")
    print(f"::add-mask::{found[0]}")
    return found[0]


def model_id(group: str, name: str) -> str:
    found = [x["id"] for x in call("GET", f"groups/{group}/datasets")["value"] if x["name"] == name]
    if len(found) != 1:
        fail(f"expected one model named {name}, found {len(found)}")
    print(f"::add-mask::{found[0]}")
    return found[0]


def status(group: str, name: str) -> None:
    model = model_id(group, name)
    print(f"{name}")
    for r in call("GET", f"groups/{group}/datasets/{model}/refreshes?$top=5")["value"]:
        print("  ", r.get("refreshType"), r["status"], r.get("startTime"), r.get("endTime"), clean(str(r.get("serviceExceptionJson", "")))[:300])
    print("   reads:", ", ".join(s["datasourceType"] for s in call("GET", f"groups/{group}/datasets/{model}/datasources")["value"]))


def refresh(group: str, name: str) -> None:
    model = model_id(group, name)
    started = time.time()
    call("POST", f"groups/{group}/datasets/{model}/refreshes", {"notifyOption": "NoNotification"})
    while time.time() - started < 1200:
        time.sleep(10)
        last = call("GET", f"groups/{group}/datasets/{model}/refreshes?$top=1")["value"][0]
        if last["status"] == "Completed":
            print(f"{name}: loaded in {time.time() - started:.0f} seconds.")
            return
        if last["status"] in ("Failed", "Disabled", "Cancelled"):
            fail(f"{name}: refresh {last['status']}: " + clean(str(last.get("serviceExceptionJson", "")))[:1500])
    fail(f"{name}: the refresh didn't finish in 20 minutes")


def query(group: str, model: str, dax: str) -> list[dict]:
    out = call("POST", f"groups/{group}/datasets/{model}/executeQueries", {"queries": [{"query": dax}], "serializerSettings": {"includeNulls": True}})
    return out["results"][0]["tables"][0]["rows"]


def show(group: str, name: str, path: str) -> None:
    model = model_id(group, name)
    bad = 0
    for title, dax in json.load(open(path, encoding="utf-8")).items():
        print(f"\n== {name}: {title}")
        began = time.time()
        try:
            rows = query(group, model, dax)
        except RuntimeError as error:
            bad += 1
            print("  ERROR", error)
            continue
        print(f"   ({len(rows)} rows, {time.time() - began:.1f} s)")
        for i, r in enumerate(rows[:80]):
            if i == 0:
                print("  ", " | ".join(k.split("[")[-1].rstrip("]") for k in r))
            print("  ", " | ".join(str(round(v, 3) if isinstance(v, float) else v) for v in r.values()))
    if bad:
        fail(f"{bad} quer{'y' if bad == 1 else 'ies'} failed")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("status", "refresh", "query"):
        raise SystemExit(__doc__)
    TOKEN = token()
    try:
        home = workspace()
        if sys.argv[1] == "query":
            show(home, sys.argv[2], sys.argv[3])
        else:
            for report in sys.argv[2:]:
                {"status": status, "refresh": refresh}[sys.argv[1]](home, report)
    except RuntimeError as error:
        fail(str(error))

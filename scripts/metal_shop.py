#!/usr/bin/env python3
"""Publish report/Metal Shop Margin to the private demo workspace, load its data and check its numbers.

Used by .github/workflows/deploy-metal-shop.yml, after an Azure login. The log is
public, so nothing here prints an id or an address. The workspace isn't named in a
setting either: it is the one that already holds the report "Plant Reliability".
The staging workspace, which feeds the older public embed, is refused.

  metal_shop.py publish   publish the model and the report
  metal_shop.py refresh   let the model read the two public sample files, then load them
  metal_shop.py check     compare the model's figures with the approved mockup
  metal_shop.py embed F   write what look_at_report.mjs needs to F (a short-lived view token: never upload it)
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "Metal Shop Margin"
NEIGHBOR = "Plant Reliability"
STAGING_REPORT = "Pump Health Dashboard"
API = "https://api.powerbi.com/v1.0/myorg/"

# Figures on the approved mockup.
EXPECTED = {
    "Sales": 1685800, "Quoted Margin": 279430, "Margin Kept": 100758, "Jobs Shipped": 190, "Jobs That Lost Money": 45, "Money Lost on Losers": -28768,
    "Quoted Hours": 8490, "Hours Used": 9872, "Late Jobs": 24, "Stops": 1187, "Scrap Cost": 47382, "Breakdown Cost": 45385, "Waiting Cost": 27702, "Setup Cost": 15773, "No Reason Cost": 7331,
    "Setup Hours That Were Waiting": 170, "Machine Spellings": 78, "Machines": 16, "Stops With No Reason": 98, "Stops With No Job": 47, "Headline Cost": 3052, "Headline Scrap": 5, "Open Jobs": 10,
}
STORY = ["Headline", "Headline Detail", "Waterfall Note", "Repeat Parts Note", "Setup Title", "Lost Time Headline", "Lost Time Detail", "Week Headline", "Week Detail", "Picked Job Headline", "Picked Job Detail"]


def fail(message: str) -> None:
    print(f"Stopped: {message}", file=sys.stderr)
    raise SystemExit(1)


def token() -> str:
    az = shutil.which("az") or fail("az isn't installed")
    out = subprocess.run([az, "account", "get-access-token", "--resource", "https://analysis.windows.net/powerbi/api", "--query", "accessToken", "-o", "tsv"], capture_output=True, text=True)
    if out.returncode:
        fail("no Power BI token from the Azure login")
    return out.stdout.strip()


def call(method: str, path: str, body: dict | None = None) -> dict:
    request = urllib.request.Request(API + path, method=method, data=None if body is None else json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            text = response.read().decode()
            return json.loads(text) if text else {}
    except urllib.error.HTTPError as error:
        try:
            detail = json.loads(error.read().decode())["error"]
            code = f"{detail.get('code')}: {detail.get('message', '')}"
        except (ValueError, KeyError, TypeError, AttributeError):
            code = "no details"
        code = re.sub(r"[0-9a-fA-F]{8}-[0-9a-fA-F-]{27}", "<id>", code)[:600]
        raise RuntimeError(f"{method} answered HTTP {error.code} ({code})") from None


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


def item(group: str, kind: str) -> dict:
    found = [x for x in call("GET", f"groups/{group}/{kind}")["value"] if x["name"] == NAME]
    if len(found) != 1:
        fail(f"expected one of {NAME} in {kind}, found {len(found)}")
    print(f"::add-mask::{found[0]['id']}")
    return found[0]


def publish(group: str) -> None:
    from azure.identity import AzureCliCredential
    from fabric_cicd import FabricWorkspace, publish_all_items

    temp = Path(tempfile.mkdtemp(prefix="metal-shop-"))
    try:
        shutil.copytree(ROOT / "report" / NAME, temp / NAME, ignore=shutil.ignore_patterns(".pbi", "README.md", "*.pbip"))
        publish_all_items(FabricWorkspace(workspace_id=group, repository_directory=str(temp / NAME), item_type_in_scope=["SemanticModel", "Report"],
                                          token_credential=AzureCliCredential(), environment="metal-shop"))
    finally:
        shutil.rmtree(temp, ignore_errors=True)


def refresh(group: str) -> None:
    model = item(group, "datasets")["id"]
    sources = call("GET", f"groups/{group}/datasets/{model}/datasources")["value"]
    print("Data sources:", ", ".join(s["datasourceType"] for s in sources) or "none")
    for source in sources:
        if source["datasourceType"] != "Web":
            fail("the model reads something other than the sample files")
        call("PATCH", f"gateways/{source['gatewayId']}/datasources/{source['datasourceId']}",
             {"credentialDetails": {"credentialType": "Anonymous", "credentials": "{\"credentialData\":\"\"}", "encryptedConnection": "NotEncrypted", "encryptionAlgorithm": "None", "privacyLevel": "Public"}})
    if sources:
        print("The sample files are public, so the model reads them with no sign-in.")
    started = time.time()
    call("POST", f"groups/{group}/datasets/{model}/refreshes", {"notifyOption": "NoNotification"})
    while time.time() - started < 900:
        time.sleep(8)
        last = call("GET", f"groups/{group}/datasets/{model}/refreshes?$top=1")["value"][0]
        if last["status"] == "Completed":
            print(f"Loaded in {time.time() - started:.0f} seconds.")
            return
        if last["status"] in ("Failed", "Disabled", "Cancelled"):
            fail("refresh " + last["status"] + ": " + str(last.get("serviceExceptionJson", ""))[:1500])
    fail("the refresh didn't finish in 15 minutes")


def query(group: str, model: str, dax: str) -> list[dict]:
    return call("POST", f"groups/{group}/datasets/{model}/executeQueries", {"queries": [{"query": dax}], "serializerSettings": {"includeNulls": True}})["results"][0]["tables"][0]["rows"]


def check(group: str) -> None:
    model = item(group, "datasets")["id"]
    wrong = 0
    row = query(group, model, "EVALUATE ROW(" + ", ".join(f'"{m}", [{m}]' for m in EXPECTED) + ")")[0]
    for name, want in EXPECTED.items():
        got = row[f"[{name}]"]
        good = got is not None and abs(got - want) < 0.51
        wrong += not good
        print(f"{'ok   ' if good else 'WRONG'} {name}: {got} (mockup {want})")
    row = query(group, model, "EVALUATE ROW(" + ", ".join(f'"{m}", [{m}]' for m in STORY) + ")")[0]
    for name in STORY:
        print(f"{name}: {row[f'[{name}]']}")
    for title, dax in (
        ("Next steps", "EVALUATE ADDCOLUMNS(VALUES(NextStep[action_no]), \"What\", [Next Step], \"How\", [Next Step How], \"Worth\", [Next Step Worth], \"Rank\", [Next Step Rank])"),
        ("Repeat parts", "EVALUATE TOPN(8, SUMMARIZECOLUMNS(FactJob[part_name], KEEPFILTERS(TREATAS({TRUE()}, FactJob[is_repeat])), \"Jobs\", [Jobs Shipped], \"Quoted\", [Quoted Margin %], \"KeptPct\", [Margin Kept %], \"Kept\", [Margin Kept], \"Most\", [What Ate the Most], \"Change\", [Price Change Needed %]), [KeptPct], ASC)"),
        ("Open jobs", "EVALUATE CALCULATETABLE(ADDCOLUMNS(SUMMARIZE(FactJob, FactJob[job_id], FactJob[part_name]), \"Quoted\", [Open Quoted Hours], \"Used\", [Open Hours Used], \"Likely\", [Likely Hours], \"Watch\", [Job Watch], \"Days\", [Days Left]), FactJob[is_shipped] = FALSE())"),
        ("Job 2483 steps", "EVALUATE ADDCOLUMNS(VALUES(MarginStep[step]), \"Amount\", [Picked Step Amount])"),
    ):
        print(title)
        for r in query(group, model, dax):
            print("  ", " | ".join(str(round(v, 3) if isinstance(v, float) else v) for v in r.values()))
    if wrong:
        fail(f"{wrong} figure(s) differ from the mockup")


def embed(group: str, path: str) -> None:
    report = item(group, "reports")
    made = call("POST", "GenerateToken", {"reports": [{"id": report["id"], "allowEdit": False}], "datasets": [{"id": report["datasetId"]}], "lifetimeInMinutes": 30})
    print(f"::add-mask::{made['token']}")
    pages = json.loads((ROOT / f"report/{NAME}/{NAME}.Report/definition/pages/pages.json").read_text(encoding="utf-8"))["pageOrder"]
    names = [json.loads((ROOT / f"report/{NAME}/{NAME}.Report/definition/pages/{p}/page.json").read_text(encoding="utf-8"))["displayName"] for p in pages]
    Path(path).write_text(json.dumps({"id": report["id"], "embedUrl": report["embedUrl"], "token": made["token"], "pages": list(zip(pages, names))}), encoding="utf-8")
    print(f"View token ready for {len(pages)} pages.")


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step not in ("publish", "refresh", "check", "embed"):
        raise SystemExit(__doc__)
    TOKEN = token()
    try:
        {"publish": publish, "refresh": refresh, "check": check}[step](workspace()) if step != "embed" else embed(workspace(), sys.argv[2])
    except RuntimeError as error:
        fail(str(error))

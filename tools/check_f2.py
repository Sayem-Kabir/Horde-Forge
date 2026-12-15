"""Compare the F2 practice display with the private local check ledger."""
import json
import os
from pathlib import Path
import sqlite3
import sys
from urllib.request import urlopen
from playwright.sync_api import sync_playwright, expect
from hordeforge.stage import Budget

url = "http://127.0.0.1:" + str(int(sys.argv[1]))
run = json.load(urlopen(url+"/run.json"))["run"]
assert run.startswith("check-")
folder = Path(os.environ["LOCALAPPDATA"]) / "HordeForge/phase2" / run
with sqlite3.connect((folder/"budget.sqlite").as_uri()+"?mode=ro",uri=True) as db:
    totals = Budget.totals(db)
rows = json.load(urlopen(url+"/api/v1/runs/"+run+"/events"))["events"]
assert rows[-1]["budget"] == totals
assert [(r["budget"]["spent"],r["budget"]["reserved"]) for r in rows] == [(0,0),(0,2),(1,1),(2,0)]
assert rows[0]["baseline_failures"] is None and rows[2]["repaired_failures"] is None
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome",headless=True)
    page = browser.new_page(viewport={"width":1440,"height":900})
    page.goto(url)
    lab = page.locator("#lab")
    expect(lab).to_contain_text("1,440 failures")
    expect(lab).to_contain_text("Repair / 0 failures")
    expect(lab).to_contain_text("2 spent / 0 reserved / 1 held for release / 0 available / 3 total")
    expect(lab).to_contain_text("Provider tokens / Unknown")
    for i, index in enumerate((1,3)):
        lab.locator("a").nth(i).click()
        expect(page.locator("#candidate")).to_have_text(rows[-1]["events"][index]["candidate"])
    for verdict in ("UNCERTAIN","INVALID_TEST","INFRASTRUCTURE","FAILED"):
        sample = dict(rows[-1],status="Blocked",repair_verdict=verdict,
                      repaired_failures=1 if verdict=="FAILED" else None,report=None)
        test = browser.new_page()
        test.route("**/snapshot",lambda route: route.fulfill(json=sample))
        test.route("**/stream?*",lambda route: route.abort())
        test.goto(url)
        expect(test.locator("#verification h2")).to_have_text("Blocked")
        expect(test.locator("#lab a").last).to_contain_text(verdict)
        expect(test.locator("#verification p")).to_contain_text("No passing report")
        expect(test.locator("#lab a").last).not_to_contain_text("0 failures")
        test.close()
    print("PASS injected browser cases for blocked, uncertain, invalid and failed checks")
    browser.close()
print("PASS F2 practice lineage, U05 unknown tokens and local ledger")

"""Run adversarial observer checks against a completed practice check, without executing a job."""
import sys
import json
from urllib.request import urlopen
from playwright.sync_api import sync_playwright, expect

url = "http://127.0.0.1:" + str(int(sys.argv[1]))
run = json.load(urlopen(url+"/run.json"))["run"]
base = url+"/api/v1/runs/"+run
rows = json.load(urlopen(base+"/events"))["events"]
assert len(rows)==4 and rows[-1]["status"]=="Evidence returned"

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    for case in ("duplicate", "gap", "wrong-run", "version"):
        page = browser.new_page()
        snapshots = []
        def snapshot(route):
            snapshots.append(1)
            route.fulfill(json=rows[0] if len(snapshots)==1 else rows[-1])

        def simulate(route):
            if route.request.url.endswith("after=4"):
                return route.continue_()
            frames = [rows[1], rows[1], rows[2], rows[3]]
            if case=="gap":
                frames = [rows[2]]
            elif case=="wrong-run":
                frames = [dict(rows[1],run="check-"+"0"*16)]
            elif case=="version":
                frames = [dict(rows[1],v=2)]
            content = "".join(f"id: {f['as_of_seq']}\ndata: {json.dumps(f)}\n\n" for f in frames)
            route.fulfill(content_type="text/event-stream",body=content)
        page.route("**/snapshot",snapshot)
        page.route("**/stream?after=*",simulate)
        page.goto(url)
        expect(page.locator("#verification h2")).to_have_text("Independent check passed")
        assert len(snapshots)==(1 if case=="duplicate" else 2)
        print("PASS",case)
        page.close()
    browser.close()

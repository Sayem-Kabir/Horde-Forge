"""Exercise a new local verification with a connected browser. Never contact BAND."""
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.request import urlopen, Request

from playwright.sync_api import sync_playwright, expect
from hordeforge.kernel import sha

run = sys.argv[1]
url = "http://127.0.0.1:" + str(int(sys.argv[2]))
base = url + "/api/v1/runs/" + run
folder = Path(os.environ["LOCALAPPDATA"]) / "HordeForge/phase2" / run
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width":1440, "height":900})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(url)
    expect(page.locator("#run")).to_have_text(run)
    status = page.locator("#verification h2")
    expect(status).to_have_text("Ready")
    page.evaluate("""() => {
      const node=document.querySelector('#verification h2')
      window.states=[]
      new MutationObserver(()=>states.push(node.textContent)).observe(node,{childList:true})
    }""")
    with subprocess.Popen(["hf","verify-check",run],stdout=subprocess.PIPE,text=True) as proc:
        digest = proc.communicate(timeout=90)[0].strip()
        assert proc.returncode == 0
    expect(status).to_have_text("Independent check passed")
    states = page.evaluate("states")
    print(states)
    assert states == ["Checking baseline","Checking patch","Independent check passed"]
    report = (folder/(digest+".json")).read_bytes()
    receipt = json.loads((folder/"boss-receipt.json").read_bytes())
    assert sha(report)==digest==receipt["evidence"]
    expect(page.locator("#verification p")).to_contain_text(digest)
    page.screenshot(path=folder/"check.png",full_page=True)
    for width in (390,1024,1440):
        page.set_viewport_size({"width":width,"height":900})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    events=json.load(urlopen(base+"/events?after=1&limit=2"))
    assert [s["as_of_seq"] for s in events["events"]]==[2,3] and events["next_cursor"]==3
    with urlopen(Request(base+"/stream?after=0",headers={"Last-Event-ID":"3"}),timeout=4) as stream:
        assert stream.readline().strip()==b"id: 4"
    page.context.set_offline(True)
    expect(page.locator("#verification span")).to_contain_text("Stale",timeout=4000)
    page.context.set_offline(False)
    expect(page.locator("#verification span")).to_contain_text("Connected",timeout=13000)
    expect(status).to_have_text("Independent check passed")
    assert not errors, errors
    print("PASS live updates, receipt, paging, Last-Event-ID, offline recovery",digest)
    browser.close()

"""Read-only rehearsal of the private P04 history, without publishing any material."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from urllib.request import urlopen
from playwright.sync_api import sync_playwright,expect

root=Path(os.environ["LOCALAPPDATA"])/"HordeForge"
out=root/"phase5"
data=json.loads((root/"phase0/HordeForge-H3-Private-Practice-04.json").read_bytes())
messages=[m for m in data["messages"] if m["messageType"]=="text"][1:]
run="replay-2110056ca7083a6f"
url="http://127.0.0.1:8785"
server=subprocess.Popen([sys.executable,"-c","from hordeforge.cli import main; main()",
                         "observe","--run-id",run,"--port","8785"],
                         stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    for _ in range(60):
        if server.poll() is not None:
            raise RuntimeError("Cannot start observer")
        try:
            assert json.load(urlopen(url+"/run.json",timeout=.4))["run"]==run
            break
        except OSError:
            time.sleep(.2)
    else:
        raise TimeoutError("Observer did not start")
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="chrome",headless=True)
        for width in (1440,390):
            page=browser.new_page(viewport={"width":width,"height":900},reduced_motion="reduce")
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.on("console",lambda m:errors.append(m.text) if m.type=="error" else None)
            page.goto(url)
            expect(page.locator("#mode")).to_have_text("PRACTICE REPLAY")
            rows=page.locator(".event")
            expect(rows).to_have_count(6)
            for i,m in enumerate(messages):
                expect(rows.nth(i)).to_contain_text(m["id"])
            page.get_by_role("button",name="Replay handoffs").click()
            expect(rows).to_have_count(1)
            expect(rows).to_have_count(6,timeout=9000)
            for i,label in [(2,"Repair requested"),(4,"Passed")]:
                rows.nth(i).click()
                expect(page.locator("#detail")).to_have_text(label)
                expect(page.locator("#candidate")).to_have_text(messages[i]["content"].split("SHA256 ")[1][:64])
                page.screenshot(path=out/f"private-replay-{width}-{i}.png", full_page=True)
                page.keyboard.press("Escape")
            body=page.locator("body").inner_text()
            assert not any(t in body for t in ["C:\\","@kabir","sk-","@gmail",messages[0]["content"]])
            assert page.locator("input,textarea,form").count()==0
            assert not errors,errors
            print("PASS archived P04 walkthrough",width)
            page.close()
        browser.close()
finally:
    server.terminate()
    server.wait(timeout=10)

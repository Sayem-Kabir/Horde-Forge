"""Read-only rehearsal of the verified private history, without publishing any material."""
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
if sys.argv[1:] == ["--p07"]:
    from hordeforge.evidence import audit, trace_handoffs
    from hordeforge.replay import checked_patch, project_replay, replay_events, sha
    from tools.verify_p06 import packet

    out=out/"p07"
    trusted=json.loads((out/"audit-input.json").read_bytes())
    if trusted["run"]!="P07" or audit(out,trusted):
        raise ValueError("P07 package not verified")
    raw=(out/"room.json").read_bytes()
    data=json.loads(raw)
    first,_,before=packet(out,1,"07")
    second,_,after=packet(out,2,"07")
    verdict=json.loads((out/"report.json").read_bytes())["room_verdict"]
    ids=trace_handoffs(data,trusted["room"],trusted["roster"],
                 (out/"kickoff.txt").read_text(encoding="utf-8"),[first,second],verdict=verdict)
    if ids!=trusted["messages"] or second!=trusted["hashes"]["service.zip"]:
        raise ValueError("Replay lineage mismatch")
    patch=checked_patch(before,after,names=("app.py",))
    events=replay_events([m for m in data["messages"] if m["messageType"]=="text"][1:],first,second)
    run=project_replay(root,"replay-"+sha(raw+(out/"report.json").read_bytes())[:16],trusted["room"],sha(patch),events,
                       practice=trusted["run"],offline_passed=True)
elif not sys.argv[1:]:
    data=json.loads((root/"phase0/HordeForge-H3-Private-Practice-04.json").read_bytes())
    verdict="PASS"
    run="replay-2110056ca7083a6f"
else:
    raise SystemExit("Expected --p07 or no options")
messages=[m for m in data["messages"] if m["messageType"]=="text"][1:]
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
    if sys.argv[1:]:
        import psutil
        from statistics import quantiles
        proc=psutil.Process(server.pid)
        processes=[proc]+proc.children(recursive=True)
        for process in processes:
            process.cpu_percent()
        time.sleep(5)
        idle=sum(process.cpu_percent() for process in processes)
        latency=[]
        for _ in range(40):
            start=time.perf_counter()
            with urlopen(url+"/api/v1/runs/"+run+"/snapshot",timeout=5) as response:
                payload=response.read()
            latency.append((time.perf_counter()-start)*1000)
            assert json.loads(payload)["run"]==run
        print("Archived P07 replay",len(payload),"bytes",round(quantiles(latency,n=100,method="inclusive")[94],2),
              "ms P95 (40 snapshots)",idle,"percent idle CPU",round(sum(x.memory_info().rss for x in processes)/2**20,2),"MiB RSS")
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="chrome",headless=True)
        for width in (1440,390):
            page=browser.new_page(viewport={"width":width,"height":900},reduced_motion="reduce")
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.on("console",lambda m:errors.append(m.text) if m.type=="error" else None)
            page.goto(url)
            expect(page.locator("#mode")).to_have_text("PRACTICE REPLAY")
            expect(page.locator("h1")).to_contain_text("P07" if sys.argv[1:] else "P04")
            if sys.argv[1:]:
                expect(page.locator(".gate").nth(1)).to_contain_text("Offline build and restart passed")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            rows=page.locator(".event")
            expect(rows).to_have_count(6)
            for i,m in enumerate(messages):
                expect(rows.nth(i)).to_contain_text(m["id"])
            page.get_by_role("button",name="Replay handoffs").click()
            expect(rows).to_have_count(1)
            expect(rows).to_have_count(6,timeout=9000)
            for i,label in [(2,"Repair requested"),(4,"Unresolved" if verdict=="UNRESOLVED" else "Passed")]:
                rows.nth(i).click()
                expect(page.locator("#detail")).to_have_text(label)
                expect(page.locator("#candidate")).to_have_text(messages[i]["content"].split("SHA256 ")[1][:64])
                page.screenshot(path=out/f"private-replay-{width}-{i}.png", full_page=True)
                page.keyboard.press("Escape")
            body=page.locator("body").inner_text()
            assert not any(t in body for t in ["C:\\","@kabir","sk-","@gmail",messages[0]["content"]])
            assert page.locator("input,textarea,form").count()==0
            assert not errors,errors
            print("PASS archived walkthrough",run,width)
            page.close()
        browser.close()
finally:
    server.terminate()
    server.wait(timeout=10)

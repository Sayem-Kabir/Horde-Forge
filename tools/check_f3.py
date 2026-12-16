"""Exercise the actual release while terminating only our own observer child."""
import json
from pathlib import Path
import os
import subprocess
import sys
import time
from urllib.request import urlopen
from playwright.sync_api import sync_playwright,expect
from hordeforge.kernel import sha
from hordeforge.integration import Journal
from hordeforge.release import check_package

run = sys.argv[1]
port = int(sys.argv[2])
folder = Path(os.environ["LOCALAPPDATA"])/"HordeForge/phase4"/run
url = f"http://127.0.0.1:{port}"


def observer():
    child = subprocess.Popen([sys.executable,"-c","from hordeforge.cli import main; main()",
        "observe","--run-id",run,"--port",str(port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for _ in range(60):
        if child.poll() is not None:
            raise RuntimeError("Observer stopped")
        try:
            if json.load(urlopen(url+"/run.json",timeout=.4))["run"]==run:
                return child
        except OSError:
            pass
        time.sleep(.2)
    child.kill()
    raise TimeoutError("Observer unavailable")


def stop(child):
    if child.poll() is None:
        child.kill()
        child.wait(timeout=10)


child=observer()
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="chrome",headless=True)
        page=browser.new_page(viewport={"width":1440,"height":900})
        page.goto(url)
        status=page.locator("#release-state")
        expect(status).to_have_text("Prepared")
        with subprocess.Popen(["hf","test-release",run],stdout=subprocess.PIPE,text=True) as job:
            expect(status).to_have_text("Testing integration",timeout=12000)
            stop(child)
            expect(status).to_contain_text("Stale",timeout=10000)
            assert job.poll() is None
            child=observer()
            expect(page.locator("#freshness")).to_contain_text("Connected",timeout=10000)
            print("PASS observer crash and reconnect",flush=True)
            result=job.communicate(timeout=300)[0].strip()
            assert job.returncode==0
        expect(status).to_have_text("Ready",timeout=8000)
        raw=(folder/"release.json").read_bytes()
        report=json.loads(raw)
        assert sha(raw)==result
        expect(page.locator("#report")).to_have_text(result)
        for key in ("revision","tree","evidence","package"):
            expect(page.locator("#"+key)).to_have_text(report[key])
        journal=Journal(folder/"integration",service=True)
        assert report["revision"]==journal.actual()
        tree,files=journal.snapshot(journal.actual())
        assert tree==report["tree"]
        assert check_package(folder/"toy-stage1.zip",files)==report["package"]
        assert report["budget"]["spent"]==2 and report["budget"]["reserved"]==0
        for w,h in [(1440,900),(1024,768),(390,844)]:
            page.set_viewport_size({"width":w,"height":h})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.screenshot(path=folder/f"release-{w}.png",full_page=True)
        browser.close()
        print("PASS F3 / T14",result,report["revision"],report["tree"])
finally:
    stop(child)

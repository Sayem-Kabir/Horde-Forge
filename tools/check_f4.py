"""Read-only browser audit of the existing local Toy Stage 1 fixture."""
import gzip
import json
import os
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright,expect
from hordeforge.kernel import sha

root=Path(os.environ["LOCALAPPDATA"])/"HordeForge"
url="http://127.0.0.1:8772"
run=json.load(urlopen(url+"/run.json"))["run"]
assert run=="release-4aa8e3aff5956a3a"
raw=(root/"phase4"/run/"release.json").read_bytes()
report=json.loads(raw)
out=root/"phase5"
out.mkdir(exist_ok=True)
assets=sum(len(gzip.compress(urlopen(url+name).read())) for name in ("/","/app.js","/styles.css","/forge.svg"))
print("Compressed assets",assets)
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome",headless=True)
    for width,height in [(1440,900),(1024,768),(390,844)]:
        page=browser.new_page(viewport={"width":width,"height":height},reduced_motion="reduce")
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.on("console",lambda msg:errors.append((msg.text,msg.location)) if msg.type=="error" else None)
        page.goto(url)
        expect(page.locator("#entry-evidence")).to_contain_text("No live room")
        expect(page.locator("#submission")).to_contain_text("Not submitted")
        expect(page.locator("#report")).to_have_text(sha(raw))
        for key in ("tree","revision","package"):
            expect(page.locator("#"+key)).to_have_text(report[key])
        assert page.locator("button,input,textarea,form").count()==0
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not any(token in page.locator("body").inner_text() for token in ("C:\\","@kabir","sk-"))
        page.screenshot(path=out/f"fixture-{width}.png",full_page=True)
        page.keyboard.press("Tab")
        expect(page.locator("nav a").first).to_be_focused()
        assert not errors,errors
        print("PASS",width,height)
        page.close()
    browser.close()

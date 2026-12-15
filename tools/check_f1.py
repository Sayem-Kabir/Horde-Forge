import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

root = Path(os.environ["LOCALAPPDATA"]) / "HordeForge"
source = json.loads((root / "phase0/HordeForge-H3-Private-Practice-04.json").read_bytes())
messages = [m for m in source["messages"] if m["messageType"] == "text"][1:]
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width":1440, "height":900})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto("http://127.0.0.1:8766/")
    expect(page.locator("#mode")).to_have_text("PRACTICE REPLAY")
    expect(page.locator("#room")).to_have_text(source["room"]["id"])
    rows = page.locator(".event")
    expect(rows).to_have_count(6)
    for i, m in enumerate(messages):
        expect(rows.nth(i)).to_contain_text(m["id"])
        if i in (1,2,3,4):
            expect(rows.nth(i)).to_contain_text(m["content"].split("SHA256 ")[1][:64])
    page.screenshot(path=root/"phase2/p04.png", full_page=True)
    rows.nth(2).click()
    expect(page.locator("#detail")).to_have_text("Repair requested")
    expect(page.locator("#candidate")).to_have_text(messages[2]["content"].split("SHA256 ")[1][:64])
    page.keyboard.press("Escape")
    for width in (390, 1024, 1440):
        page.set_viewport_size({"width":width, "height":900})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    play = page.get_by_role("button", name="Replay handoffs")
    for case in ("normal", "duplicate-reconnect", "gap"):
        seen = []
        def intercept(route):
            seen.append(route.request.url.split("after=")[1])
            response = route.fetch()
            parts = response.text().split("\n\n")
            if case == "duplicate-reconnect" and len(seen)==1:
                parts = [parts[0],parts[0],parts[1],""]
            if case == "gap":
                parts.pop(1)
            route.fulfill(status=200, content_type="text/event-stream", body="\n\n".join(parts))
        page.route("**/events?after=*",intercept)
        play.click()
        if case == "gap":
            expect(page.locator("#notice")).to_contain_text("interrupted")
        else:
            expect(rows).to_have_count(1)
            expect(rows).to_have_count(6,timeout=8000)
            expect(page.locator("#notice")).to_be_hidden()
        assert seen == (["0","2"] if case=="duplicate-reconnect" else ["0"]), seen
        expect(play).to_be_visible()
        page.unroute("**/events?after=*")
        print("PASS",case,seen)
    assert not errors, errors
    browser.close()

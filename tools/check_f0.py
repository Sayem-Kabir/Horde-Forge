"""Development-only Chrome checks against the local MOCK observer."""
from playwright.sync_api import sync_playwright, expect
from pathlib import Path
import os, json, math, tempfile

out = Path(os.environ["LOCALAPPDATA"]) / "HordeForge/phase1"
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    for w,h in [(1440,900),(1280,720),(1024,768),(390,844),(720,450)]:
        page = browser.new_page(viewport={"width":w,"height":h}, reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto("http://127.0.0.1:8765/")
        expect(page.locator("#mode")).to_have_text("MOCK")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=out / f"mock-{w}.png", full_page=True)
        page.keyboard.press("Tab")
        expect(page.locator("nav a").first).to_be_focused()
        page.locator(".seat").last.focus()
        page.keyboard.press("Enter")
        expect(page.locator("#selection")).to_have_text("Discriminator A")
        expect(page.locator("#selection")).to_be_visible()
        page.keyboard.press("Escape")
        expect(page.locator("nav a").first).to_be_focused()
        assert not errors, errors
        page.route("**/snapshot", lambda route: route.fulfill(status=503))
        page.reload()
        expect(page.locator("#mode")).to_have_text("UNAVAILABLE")
        page.close()
        print("PASS",w,h)
    page = browser.new_page()
    page.route("**/run.json", lambda route: route.fulfill(json={"run": None}))
    page.goto("http://127.0.0.1:8765/")
    expect(page.locator("#mode")).to_have_text("EMPTY")
    expect(page.locator(".layout")).to_be_hidden()
    page.unroute("**/run.json")
    page.route("**/snapshot", lambda route: route.fulfill(json={
        **route.fetch().json(), "mode": "live"}))
    page.reload()
    expect(page.locator("#mode")).to_have_text("UNAVAILABLE")
    expect(page.locator(".layout")).to_be_hidden()
    print("PASS empty and invalid mode")
    browser.close()

    with tempfile.TemporaryDirectory() as profile:
        prefs = Path(profile) / "Default" / "Preferences"
        prefs.parent.mkdir()
        prefs.write_text(json.dumps({"partition": {"default_zoom_level": {"x": math.log(2, 1.2)}}}))
        ctx = pw.chromium.launch_persistent_context(
            profile, channel="chrome", headless=True, no_viewport=True,
            args=["--window-size=1440,900", "--force-device-scale-factor=1"])
        page = ctx.pages[0]
        page.goto("http://127.0.0.1:8765/")
        expect(page.locator("#mode")).to_have_text("MOCK")
        assert page.evaluate("devicePixelRatio === 2 && innerWidth <= 720")
        for _ in range(6):
            page.keyboard.press("Tab")
        expect(page.locator(".seat").last).to_be_focused()
        page.keyboard.press("Enter")
        expect(page.locator("#selection")).to_have_text("Discriminator A")
        expect(page.locator("#selection")).to_be_in_viewport()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=out / "mock-zoom200.png", full_page=True)
        ctx.close()
        print("PASS Chrome 200% zoom and keyboard-only seat selection")


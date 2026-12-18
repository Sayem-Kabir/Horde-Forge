import os

import pytest
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright

from hordeforge.observer.app import create_app


def test_workshop_home(tmp_path):
    with TestClient(create_app(tmp_path, None), base_url="http://localhost") as client:
        assert "Agent workshop" in client.get("/").text
        assert "Foundry Control" in client.get("/control").text
        for path in ["/story.js", "/story.css", "/landscape.js"]:
            assert client.get(path).status_code == 200
            assert client.post(path).status_code == 405
        assert client.get("/room.json").status_code == 404
    with TestClient(create_app(tmp_path, "mock-" + "0"*16), base_url="http://localhost") as client:
        assert "Foundry Control" in client.get("/").text


@pytest.mark.skipif(not os.getenv("HF_BROWSER"), reason="Set HF_BROWSER to a Playwright Chrome channel")
def test_workshop_browser(tmp_path):
    with TestClient(create_app(tmp_path, None), base_url="http://localhost") as client, sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.environ["HF_BROWSER"])
        page = browser.new_page(reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda message: errors.append(message.text) if message.type == "error" else None)

        def local(route):
            request = route.request
            assert request.url.startswith("http://localhost/") and request.method == "GET"
            response = client.get(request.url)
            route.fulfill(status=response.status_code, headers=dict(response.headers), body=response.content)

        page.route("**/*", local)
        page.clock.install()
        page.goto("http://localhost/")
        assert page.locator("#motion").get_attribute("aria-pressed") == "false"
        page.click("#play")
        page.clock.run_for(6300)
        assert page.inner_text("#heading") == "Building the first version"
        page.click("#play")
        page.clock.run_for(6500)
        assert page.inner_text("#heading") == "Building the first version"
        page.click("#motion")
        page.click("#next")
        assert page.locator("#parcel").count() == 1
        page.click("#prev")
        page.click("#play")
        page.clock.run_for(25000)
        assert page.inner_text("#heading") == "Stage 1 complete"
        page.click("#play")
        assert page.is_disabled("#prev")
        page.click("#steps button:nth-child(4)")
        assert page.inner_text("#heading") == "Fixing both problems"
        for width in [320, 390, 768, 1440]:
            page.set_viewport_size({"width":width, "height":820})
            for view in ["agents", "results", "story"]:
                page.click(f'nav a[href="#{view}"]')
                page.wait_for_selector("#" + view)
                assert page.evaluate("document.documentElement.scrollWidth") == width
        for index in range(3):
            page.locator(".agent").nth(index).press("Enter")
            assert page.is_visible("dialog")
            page.keyboard.press("Escape")
        page.click('nav a[href="#agents"]')
        page.click("#team button")
        page.click("#bio button")
        page.wait_for_selector("#story")
        page.click('nav a[href="#results"]')
        for title in ["Upgrade recommended", "No open risks", "One risk found"]:
            page.click("#demo")
            assert page.inner_text("#example strong") == title
        assert not errors
        browser.close()

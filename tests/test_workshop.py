import hashlib
import json
import os

import pytest
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright

from hordeforge.observer.app import create_app
from hordeforge.observer.workshop import EVENTS, REVISION


@pytest.fixture
def workshop(tmp_path):
    evidence = tmp_path / "package/evidence"
    evidence.mkdir(parents=True)
    reports = tmp_path / "clone-check/stage-1"
    reports.mkdir(parents=True)
    raw = json.dumps(dict(revision=REVISION, track="exposure", mode="isolated",
                          state="completed", stages={"1":"pass"}, checks={"1": {"passed": 8, "collected": 8}},
                          probe={"status": "fail"})).encode()
    (reports / "report.json").write_bytes(raw)
    manifest = dict(revision=REVISION, track="exposure", public_passed=8,
                    clone_check={"report_sha256": hashlib.sha256(raw).hexdigest()},
                    events=[dict(utc=f"2026-01-01T10:0{i}:00Z", event=e) for i,e in enumerate(EVENTS)])
    (evidence / "manifest.json").write_text(json.dumps(manifest))

    def sample():
        return ({"exposures": [{"deployment_id":"billing","version":"2.0.0"}]},
                {"plan":{"upgrades":[{"deployment_id":"billing","version":"2.1.0"}]}},
                {"open_exposures":0})

    return create_app(tmp_path, None, archive_root=tmp_path, sample=sample)


def test_archive_integrity(tmp_path, workshop):
    with TestClient(workshop, base_url="http://localhost") as client:
        url = "/api/v1/workshop"
        assert client.get(url).json()["passed"] == 8
        assert client.get(url + "/billing").json()["upgrade"] == "2.1.0"
        assert client.post(url + "/billing").status_code == 405
        (tmp_path / "clone-check/stage-1/report.json").write_bytes(b"{}")
        assert client.get(url).status_code == 503


def test_partial_results_never_show_a_pass(tmp_path, workshop):
    report = tmp_path / "clone-check/stage-1/report.json"
    data = json.loads(report.read_bytes())
    data["checks"]["1"]["collected"] = 10
    report.write_text(json.dumps(data))
    path = tmp_path / "package/evidence/manifest.json"
    manifest = json.loads(path.read_bytes())
    manifest["clone_check"]["report_sha256"] = hashlib.sha256(report.read_bytes()).hexdigest()
    path.write_text(json.dumps(manifest))
    with TestClient(workshop, base_url="http://localhost") as client:
        assert client.get("/api/v1/workshop").status_code == 503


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
def test_workshop_browser(workshop):
    with TestClient(workshop, base_url="http://localhost") as client, sync_playwright() as pw:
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
        page.wait_for_selector("#play")
        assert "10:01:00" in page.inner_text("#count")
        assert page.locator("#motion").get_attribute("aria-pressed") == "false"
        page.click("#play")
        page.clock.fast_forward(6300)
        assert page.inner_text("#heading") == "Building the first version"
        page.click("#play")
        page.clock.fast_forward(6500)
        assert page.inner_text("#heading") == "Building the first version"
        page.click("#motion")
        page.click("#next")
        assert page.locator("#parcel").count() == 1
        page.click("#prev")
        page.click("#play")
        for _ in range(4):
            page.clock.fast_forward(6300)
            page.wait_for_timeout(120)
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
            page.get_by_text(title, exact=True).wait_for()
            if title == "Upgrade recommended":
                assert "2.1.0" in page.inner_text("#example")
        assert not errors
        browser.close()


@pytest.mark.skipif(not os.getenv("HF_BROWSER"), reason="Set HF_BROWSER to a Playwright Chrome channel")
def test_workshop_tracks_selected_release(tmp_path):
    run = "release-" + "0"*16
    view = tmp_path / (run + ".json")
    data = dict(run=run, seq=1, utc="2026-01-01T10:00:00Z", state="Prepared")
    view.write_text(json.dumps(data))
    with TestClient(create_app(tmp_path, run), base_url="http://localhost") as client, sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.environ["HF_BROWSER"])
        page = browser.new_page()

        def local(route):
            res = client.get(route.request.url)
            route.fulfill(status=res.status_code, headers=dict(res.headers), body=res.content)

        page.route("**/*", local)
        page.goto("http://localhost/workshop")
        page.get_by_text("Prepared", exact=True).wait_for(timeout=5000)
        assert page.locator(".agent.active").count() == 0
        view.write_text(json.dumps(dict(data, seq=2, state="Blocked")))
        page.get_by_text("Blocked", exact=True).wait_for(timeout=6000)
        page.click('nav a[href="#results"]')
        assert "Blocked" in page.inner_text("#results")
        assert not page.is_visible("#demo")
        browser.close()

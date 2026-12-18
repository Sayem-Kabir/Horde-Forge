import asyncio
import io
import os
import zipfile

import pytest
from fastapi.testclient import TestClient

from hordeforge import studio


def config(kind="money"):
    return dict(type=kind, id="test", color="#09745a", unit="EUR", entry="expense",
                title="Test", categories=["Home", "Work", "Travel"])


def test_review_and_escape():
    design = config()
    design.update(title="</script><script>alert(1)</script>", categories=["Home"]*3)
    fixes = studio.review(design, "purple expense tracker in dollars")
    assert set(fixes) == {"categories","color","unit"}
    design.update(fixes)
    assert not studio.review(design, "purple expense tracker in dollars")
    assert design["title"] not in studio.project(design)


def test_currency_and_theme_match_complete_words():
    assert review_changes("blue, for a European trip in USD") == {"color", "unit"}
    assert not review_changes("green European trip")


def review_changes(task):
    return set(studio.review(config(), task))


def test_private_jobs(monkeypatch):
    async def fixture_build(job, task):
        if task == "wait":
            await asyncio.sleep(10)
        job.update(state="ready", html=studio.project(config()))

    monkeypatch.setattr(studio, "build", fixture_build)
    headers = {"origin":"http://localhost", "x-workshop":"local"}
    with TestClient(studio.create_studio(), base_url="http://localhost") as client:
        assert client.post("/jobs", json={"task":"test"}).status_code == 403
        assert client.post("/jobs", json={"task":"   "}, headers=headers).status_code == 422
        def start(task):
            return client.post("/jobs", json={"task":task}, headers=headers)
        path = "/jobs/" + start("wait").json()["id"]
        assert start("second").status_code == 409
        assert client.get(path + "/download").status_code == 409
        assert client.delete(path, headers=headers).status_code == 204
        assert client.get(path).json()["state"] == "cancelled"
        path = "/jobs/" + start("test").json()["id"]
        data = client.get(path + "/download")
        with zipfile.ZipFile(io.BytesIO(data.content)) as archive:
            assert archive.read("index.html").decode() == studio.project(config())


@pytest.mark.skipif(not os.getenv("HF_BROWSER"), reason="Requires Chrome")
@pytest.mark.parametrize("kind", ["money", "checklist", "notes", "log"])
def test_project_in_browser(kind):
    asyncio.run(studio.check(studio.project(config(kind)), kind))

import json
import pytest
from fastapi.testclient import TestClient
from hordeforge import kernel
from hordeforge.observer.app import create_app


@pytest.fixture
def setup(tmp_path, monkeypatch):
    repo = tmp_path / "source"
    name = "challenges/toy/spec/stage-1.md"
    job = repo / name
    job.parent.mkdir(parents=True)
    job.write_bytes(b"private test text\r\n")
    raw = json.dumps({name:kernel.sha(job.read_bytes())}).encode()
    (repo / "kickoff-manifest.json").write_bytes(raw)
    monkeypatch.setattr(kernel, "PIN", kernel.sha(raw))
    root = tmp_path / "private"
    def prepare():
        return kernel.prepare(root, repo, kernel.Path("mandates"), "mock")
    return root, job, prepare


def test_updated_manifest_keeps_practice_verifier_pinned(setup, monkeypatch):
    root, job, prepare = setup
    old = prepare()
    monkeypatch.setattr(kernel, "PHASE6_PIN", kernel.PIN)
    monkeypatch.setattr(kernel, "PIN", "unknown")
    new = prepare()
    assert new != old
    manifest = json.loads((root / new / "manifest.json").read_bytes())
    assert manifest["revision"] == kernel.PHASE6_REV
    assert manifest["kickoff"] == kernel.PHASE6_PIN
    with pytest.raises(ValueError, match="Unrecognized"):
        kernel.verify(root.parent / "source")


def test_freeze(setup):
    root, job, prepare = setup
    run = prepare()
    assert prepare() == run
    frozen = root / run / "job.md"
    assert frozen.read_bytes() == job.read_bytes()
    frozen.write_bytes(b"tamper")
    with pytest.raises(ValueError, match="conflict"):
        prepare()
    job.write_bytes(b"tamper")
    with pytest.raises(ValueError, match="mismatch"):
        prepare()


def test_read_only(setup):
    root, job, prepare = setup
    run = prepare()
    url = f"/api/v1/runs/{run}/snapshot"
    db = root / "projection" / (run+".sqlite")
    before = db.read_bytes()
    client = TestClient(create_app(db.parent, run), base_url="http://localhost")
    result = client.get(url)
    assert result.json()["digest"] == kernel.sha(job.read_bytes())
    assert result.json()["mode"] == "mock" and "private test" not in result.text
    assert client.post(url).status_code == 405
    assert client.get(url, headers={"Host":"external.example"}).status_code == 400
    assert client.get(url.replace(run,"mock-"+"0"*16)).status_code == 404
    assert client.get(url.replace(run,"bad")).status_code == 422
    assert client.get("/kernel.sqlite").status_code == 404
    assert db.read_bytes() == before
    db.unlink()
    assert client.get(url).status_code == 503
    assert not db.exists()


def test_no_execution(tmp_path):
    with pytest.raises(ValueError):
        kernel.prepare(tmp_path, tmp_path, tmp_path, "evaluated")
    with pytest.raises(ValueError):
        create_app(tmp_path,"../kernel")



def test_empty_workspace(tmp_path):
    client = TestClient(create_app(tmp_path, None), base_url="http://localhost")
    assert client.get("/run.json").json() == {"run": None}
    assert client.get("/api/v1/runs/mock-0000000000000000/snapshot").status_code == 404
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("method", ["POST", "PUT", "DELETE", "PATCH"])
def test_observer_rejects_writes(tmp_path, method):
    client = TestClient(create_app(tmp_path, None), base_url="http://localhost")
    for path in ("/", "/run.json", "/api/v1/runs/mock-0000000000000000/snapshot"):
        assert client.request(method, path).status_code == 405
    assert not list(tmp_path.iterdir())

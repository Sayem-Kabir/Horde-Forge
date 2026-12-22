"""Phase 1 operator boundary. Capture only. No dispatch or seat access."""
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .observer.schemas import Snapshot

PIN = "f29e040673771a8e00a3f0c244050103b34fa7ae651629626b1e50373df7dde6"
REV = "4c874963df9ac43f06327dd9367e254a2c697dd1"
PHASE6_PIN = "22eda527600513388f495ea145f8fab6bd9198952d61f26d37520526fe539c70"
PHASE6_REV = "eaa253c6a54a2c5bb65bc094519f5508f76f1979"
ROLES = ("boss", "generator_a", "discriminator_a")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify(repo):
    return _verified_inputs(repo, {PIN: REV})[0]


def _verified_inputs(repo, revisions):
    raw = (repo / "kickoff-manifest.json").read_bytes()
    pin = sha(raw)
    if pin not in revisions:
        raise ValueError("Unrecognized kickoff manifest")
    files = json.loads(raw)
    for name, digest in files.items():
        path = repo / name
        if not path.resolve().is_relative_to(repo.resolve()) or sha(path.read_bytes()) != digest:
            raise ValueError(f"Kickoff mismatch: {name}")
    return files, pin, revisions[pin]


def prepare(root, repo, mandates, mode):
    if mode not in ("mock", "preflight"):
        raise ValueError("Evaluated execution is disabled")
    files, pin, revision = _verified_inputs(repo, {PIN: REV, PHASE6_PIN: PHASE6_REV})
    track = "toy" if mode == "mock" else "exposure"
    name = f"challenges/{track}/spec/stage-1.md"
    job = (repo / name).read_bytes()
    if sha(job) != files[name]:
        raise ValueError("Stage changed")
    headers = b"Harness: Codex\nModel: gpt-6.3-astra\nEffort: low\n\n"
    if (mandates / "practice").is_dir():
        mandates = mandates / "practice"
    seats = {}
    for role in ROLES:
        body = (mandates / f"{role}.md").read_bytes()
        if not body.strip():
            raise ValueError("Empty mandate")
        seats["hf-" + role.replace("_", "-")] = headers + body
    manifest = dict(version=1, mode=mode, profile="H3", track=track, stage=1,
                    source="https://github.com/band-ai/starfield-buildathon-2026",
                    revision=revision, kickoff=pin, files=files, job=name, digest=sha(job),
                    mandates={k: sha(v) for k,v in seats.items()})
    payload = json.dumps(manifest, sort_keys=True).encode()
    run = mode + "-" + sha(payload)[:16]
    folder = root / run
    folder.mkdir(parents=True, exist_ok=True)
    for filename, data in {"manifest.json":payload, "job.md":job,
                           **{f"mandates/{k}.md":v for k,v in seats.items()}}.items():
        target = folder / filename
        target.parent.mkdir(exist_ok=True)
        if target.exists():
            if target.read_bytes() != data:
                raise ValueError("Frozen input conflict")
        else:
            with target.open("xb") as out:
                out.write(data)
    db = sqlite3.connect(folder / "kernel.sqlite")
    try:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA foreign_keys=ON")
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, utc TEXT, kind TEXT, manifest TEXT)")
            db.execute("INSERT OR IGNORE INTO events VALUES(1,?,'inputs.captured',?)",
                       (datetime.now(timezone.utc).isoformat(), sha(payload)))
            utc, stored = db.execute("SELECT utc,manifest FROM events WHERE seq=1").fetchone()
            if stored != sha(payload):
                raise ValueError("Ledger conflict")
    finally:
        db.close()
    snapshot = Snapshot(run=run, mode=mode, track=track, digest=sha(job), utc=utc)
    public = root / "projection"
    public.mkdir(exist_ok=True)
    db = sqlite3.connect(public / f"{run}.sqlite")
    try:
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS snapshots(seq INTEGER PRIMARY KEY, data TEXT)")
            db.execute("INSERT OR IGNORE INTO snapshots VALUES(1,?)", (snapshot.model_dump_json(),))
    finally:
        db.close()
    return run


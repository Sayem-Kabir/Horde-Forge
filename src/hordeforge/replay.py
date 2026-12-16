"""Import the pinned private P04 export only. Never invoke seats or candidate code."""
import base64
import difflib
import io
import json
import sqlite3
import subprocess
import tempfile
import zipfile
from pathlib import Path

from .kernel import sha
from .observer.schemas import Handoff, Replay

EXPORT = "2110056ca7083a6f56611ac31a8c952ee14137927211874713d3e6d7afa88d74"
FILES = ("elapsed.py", "test_elapsed.py")


def unpack(packet):
    digest, encoded = packet.splitlines()
    raw = base64.b64decode(encoded, validate=True)
    if len(encoded) > 3200 or sha(raw).encode() != digest:
        raise ValueError("Invalid packet")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if tuple(z.namelist()) != FILES or any(i.file_size > 8192 for i in z.infolist()):
            raise ValueError("Unexpected packet files")
        return sha(raw), {name: z.read(name) for name in FILES}


def checked_patch(before, after, *, names=FILES):
    patch = b"".join(line for name in names for line in difflib.diff_bytes(
        difflib.unified_diff, before[name].splitlines(True), after[name].splitlines(True),
        b"a/" + name.encode(), b"b/" + name.encode()))
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)
        for name in names:
            (base / name).write_bytes(before[name])
        subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--whitespace=nowarn", "-"], cwd=base,
                       input=patch, check=True)
        if any((base / name).read_bytes() != after[name] for name in names):
            raise ValueError("Applied patch differs from reviewed files")
    return patch


def import_replay(root):
    source = root / "phase0"
    raw = (source / "HordeForge-H3-Private-Practice-04.json").read_bytes()
    if sha(raw) != EXPORT:
        raise ValueError("Unexpected P04 export")
    data = json.loads(raw)
    messages = [m for m in data["messages"] if m["messageType"] == "text"][1:]
    packets = [(source / "practice-04" / f"p04-candidate-{i}.txt").read_bytes() for i in (1, 2)]
    (first, before), (second, after) = map(unpack, packets)
    events = replay_events(messages, first, second)
    patch = checked_patch(before, after)
    run = "replay-" + EXPORT[:16]
    private = root / "phase2" / run
    private.mkdir(parents=True, exist_ok=True)
    artifacts = {"repair.patch": patch, "base.txt": packets[0], "result.txt": packets[1]}
    evidence = dict(export=EXPORT, base=first, candidate=second, patch=sha(patch),
                    room=data["room"]["id"], messages=[e.message for e in events])
    artifacts["evidence.json"] = json.dumps(evidence, sort_keys=True).encode()
    for name, blob in artifacts.items():
        path = private / name
        if not path.exists():
            with path.open("xb") as f:
                f.write(blob)
        if path.read_bytes() != blob:
            raise ValueError("Frozen evidence conflict")
    return project_replay(root, run, evidence["room"], sha(patch), events)


def replay_events(messages, first, second):
    verdict = messages[4]["content"].split()[1].upper()
    if verdict not in ("UNRESOLVED","PASS"):
        raise ValueError("Unexpected checker verdict")
    unresolved = verdict == "UNRESOLVED"
    steps = [
        ("Boss", "Assigned", None), ("Generator A", "Submitted", first),
        ("Discriminator A", "Repair requested", first), ("Generator A", "Resubmitted", second),
        ("Discriminator A", "Unresolved" if unresolved else "Passed", second),
        ("Boss", "Reported unresolved" if unresolved else "Reported", None)]
    events = []
    for i, (m, (actor, action, ref)) in enumerate(zip(messages, steps, strict=True), 1):
        if m["senderName"] != "HF " + actor or (ref and "SHA256 " + ref not in m["content"]):
            raise ValueError("Handoff mismatch")
        events.append(Handoff(seq=i, message=m["id"], actor=actor, action=action,
                              utc=m["insertedAt"], candidate=ref))
    return events


def project_replay(root, run, room, patch_digest, events, **metadata):
    Replay(run=run, room=room, digest=patch_digest, as_of_seq=len(events), events=events, **metadata)
    public = root / "phase1/projection"
    public.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(public / f"{run}.sqlite")
    try:
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS snapshots(seq INTEGER PRIMARY KEY, data TEXT)")
            for seq in range(1, len(events)+1):
                row = Replay(run=run, room=room, digest=patch_digest,
                             as_of_seq=seq, events=events[:seq], **metadata).model_dump_json(exclude=set() if metadata else {"practice", "offline_passed"})
                db.execute("INSERT OR IGNORE INTO snapshots VALUES(?,?)", (seq, row))
                if db.execute("SELECT data FROM snapshots WHERE seq=?", (seq,)).fetchone()[0] != row:
                    raise ValueError("Projection conflict")
    finally:
        db.close()
    return run


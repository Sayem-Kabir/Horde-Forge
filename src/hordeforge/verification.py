"""Single-stage practice verification. No agent dispatch or competition access."""
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import secrets
import sqlite3
import subprocess
import tempfile

from .kernel import sha
from .observer.schemas import Check, Replay, CheckBudget
from .stage import Budget, Task, plan, fingerprint
from .replay import EXPORT, FILES, checked_patch, import_replay, unpack

IMAGE = "sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c"
PROBE = """
import sys
sys.path.insert(0, '/work')
from elapsed import minutes
times = [f'{t//60:02}:{t%60:02}' for t in range(1440)]
errors = 0
for i, a in enumerate(times):
    for j, b in enumerate(times):
        got = minutes(a,b)
        assert type(got) is int
        if got != (j-i)%1440:
            assert i == j and got == 1440
            errors += 1
invalid = ['24:00','23:60','1:00','12:00\\n',None,123,' 0:00',chr(0xff10)+'0:00']
for x in invalid:
    for args in [(x,'12:00'), ('12:00',x)]:
        try: minutes(*args)
        except ValueError: continue
        raise AssertionError()
print(errors)
"""


def encode(obj):
    return json.dumps(obj, sort_keys=True).encode()


def inspect_chain(messages, rows):
    if len(messages) != 7 or len({m["id"] for m in messages}) != 7:
        raise ValueError("Incomplete room history")
    owner, boss, maker, checker = [m["senderId"] for m in messages[:4]]
    if len({owner, boss, maker, checker}) != 4:
        raise ValueError("Roles must be independent")
    route = [owner, boss, maker, checker, maker, checker, boss, owner]
    for i, m in enumerate(messages):
        if m["senderId"] != route[i] or not m["content"].startswith(f"@[[{route[i+1]}]] "):
            raise ValueError("Wrong sender or recipient")
        if i and rows[i-1].message != m["id"]:
            raise ValueError("Unlinked handoff")
    return sha(messages[0]["content"].encode())


def scope_for(job, patch):
    return fingerprint(1, job, sha(PROBE.encode()), {"image":IMAGE, "patch":patch})


def create(root):
    archive = import_replay(root)
    source = root / "phase0/HordeForge-H3-Private-Practice-04.json"
    raw = source.read_bytes()
    if sha(raw) != EXPORT:
        raise ValueError("Room changed")
    messages = [m for m in json.loads(raw)["messages"] if m["messageType"] == "text"]
    projection = root / "phase1/projection"
    with closing(sqlite3.connect((projection / (archive+".sqlite")).as_uri()+"?mode=ro", uri=True)) as db:
        history = Replay.model_validate_json(db.execute("SELECT data FROM snapshots WHERE seq=6").fetchone()[0])
    job = inspect_chain(messages, history.events)
    run = "check-" + secrets.token_hex(8)
    folder = root / "phase2" / run
    folder.mkdir()
    budget = Budget(folder/"budget.sqlite", cap=3, hold=1)
    item = Check(run=run, scope=scope_for(job, history.digest),
                 budget=CheckBudget(**budget.snapshot()), status="Ready", as_of_seq=1, utc=datetime.now(timezone.utc),
                 job=job, kickoff=messages[0]["id"], events=history.events,
                 room=history.room, digest=history.digest)
    with (folder/"stage-1.json").open("xb") as manifest:
        manifest.write(item.model_dump_json().encode())
    with closing(sqlite3.connect(projection / (run+".sqlite"))) as db, db:
        db.execute("CREATE TABLE snapshots(seq INTEGER PRIMARY KEY, data TEXT NOT NULL)")
        db.execute("INSERT INTO snapshots VALUES(1,?)", (item.model_dump_json(),))
    return run


def probe(files):
    with tempfile.TemporaryDirectory() as tmp:
        for name in FILES:
            (Path(tmp)/name).write_bytes(files[name])
        output = subprocess.check_output([
            "docker", "run", "--rm", "--pull=never", "--network=none", "--read-only",
            "--cap-drop=ALL", "--security-opt=no-new-privileges", "--user=65534:65534",
            "--cpus=1", "--memory=128m", "--pids-limit=32",
            "--mount", f"type=bind,src={tmp},dst=/work,readonly", IMAGE,
            "python", "-I", "-B", "-c", PROBE], timeout=35)
        return int(output.strip())


def verify_stage(folder, item, check):
    first, before = unpack((folder/"base.txt").read_bytes())
    final, after = unpack((folder/"result.txt").read_bytes())
    patch = (folder/"repair.patch").read_bytes()
    if (item.stage != 1 or len(item.events) != 6 or
            [e.candidate for e in item.events] != [None, first, first, final, final, None] or
            sha(patch) != item.digest or checked_patch(before, after) != patch):
        raise ValueError("Frozen review mismatch")
    if check(before) != 1440:
        raise ValueError("Reported baseline defect not reproduced")
    return after


def execute(root, run):
    import re
    if not re.fullmatch(r"check-[a-f0-9]{16}", run):
        raise ValueError("Invalid run")
    folder = root / "phase2" / run
    path = root / "phase1/projection" / (run+".sqlite")
    with closing(sqlite3.connect(path.as_uri()+"?mode=rw", uri=True)) as db:
        item = Check.model_validate_json((folder/"stage-1.json").read_bytes())
        if Check.model_validate_json(db.execute("SELECT data FROM snapshots WHERE seq=1").fetchone()[0]) != item:
            raise ValueError("Projection differs from private stage")
        if item.run != run or item.status != "Ready":
            raise ValueError("Unexpected job")
        if item.scope and item.scope != scope_for(item.job, item.digest):
            raise ValueError("Check scope changed")
        budget = Budget(folder/"budget.sqlite", cap=3, hold=1)
        with (folder/"claim").open("xb") as claim:
            claim.write(encode(dict(run=run, job=item.job, stage=item.stage, patch=item.digest)))

        def publish(status, report=None):
            item.as_of_seq += 1
            item.utc = datetime.now(timezone.utc)
            item.status, item.report = status, report
            item.budget = CheckBudget(**budget.snapshot())
            with db:
                db.execute("INSERT INTO snapshots VALUES(?,?)", (item.as_of_seq, item.model_dump_json()))

        try:
            archive = import_replay(root)
            private = root / "phase2" / archive
            raw = (root / "phase0/HordeForge-H3-Private-Practice-04.json").read_bytes()
            data = json.loads(raw)
            messages = [m for m in data["messages"] if m["messageType"] == "text"]
            if (sha(raw) != EXPORT or data["room"]["id"] != item.room or
                    messages[0]["id"] != item.kickoff or inspect_chain(messages,item.events) != item.job):
                raise ValueError("Invalid job binding")
            chain = plan([Task("baseline", ("reproduce",)),
                          Task("repair", ("regression",), ("baseline",))],
                         ("reproduce", "regression"))
            for name in chain:
                if not budget.reserve(name, item.scope or item.digest, 1):
                    raise ValueError("Duplicate reservation")
            if not budget.start("baseline"):
                raise ValueError("Baseline already claimed")
            publish("Checking baseline")
            candidate = verify_stage(private, item, probe)
            item.baseline_failures = 1440
            budget.settle("baseline", 1)
            if not budget.start("repair"):
                raise ValueError("Repair already claimed")
            publish("Checking patch")
            item.repaired_failures = probe(candidate)
            budget.settle("repair", 1)
            if item.repaired_failures != 0:
                raise ValueError("Check failed")
            evidence = encode(dict(run=run, job=item.job, stage=1, export=EXPORT, room=item.room,
                scope=item.scope, budget=budget.snapshot(),
                messages=[item.kickoff]+[e.message for e in item.events], patch=item.digest,
                base=item.events[1].candidate, candidate=item.events[3].candidate,
                probe=sha(PROBE.encode()), image=IMAGE, pairs=2073600, invalid=16,
                baseline_failures=1440, candidate_failures=0, result="PASS"))
            digest = sha(evidence)
            with (folder/(digest+".json")).open("xb") as report:
                report.write(evidence)
            with (folder/"boss-receipt.json").open("xb") as receipt:
                receipt.write(encode(dict(evidence=digest, review=item.events[3].message,
                    checker_return=item.events[4].message, boss_result=item.events[5].message)))
            publish("Evidence returned", digest)
            return digest
        except Exception:
            publish("Blocked")
            raise

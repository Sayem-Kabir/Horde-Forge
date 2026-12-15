"""Single-stage practice verification. No agent dispatch or competition access."""
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import secrets
import sqlite3

from .kernel import sha
from .observer.schemas import Check, Replay, CheckBudget
from .stage import Budget, Task, fingerprint
from .replay import EXPORT, checked_patch, import_replay, unpack

from .runner import IMAGE, PROBE, probe, classify
from .controller import Controller, Review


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


def verify_stage(folder, item):
    first, before = unpack((folder/"base.txt").read_bytes())
    final, after = unpack((folder/"result.txt").read_bytes())
    patch = (folder/"repair.patch").read_bytes()
    if (item.stage != 1 or len(item.events) != 6 or
            [e.candidate for e in item.events] != [None, first, first, final, final, None] or
            sha(patch) != item.digest or checked_patch(before, after) != patch):
        raise ValueError("Frozen review mismatch")
    return before, after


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
        if item.scope != scope_for(item.job, item.digest):
            raise ValueError("Check scope changed")
        budget = Controller(folder/"budget.sqlite", cap=3, hold=1)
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
            before, after = verify_stage(private, item)
            chain = budget.activate(item.scope, [Task("baseline", ("reproduce",)),
                          Task("repair", ("regression",), ("baseline",))],
                         ("reproduce", "regression"))
            base, repair = item.events[1], item.events[3]
            budget.prepare_chain(Review(base.message,chain[0],item.scope,base.candidate),
                Review(repair.message,chain[1],item.scope,repair.candidate,base.candidate))

            def review(event, receipt, files):
                if not budget.mark_sent(event.message):
                    raise ValueError("Duplicate review")
                budget.receive(event.message,receipt.message,"discriminator_a")
                epoch = budget.claim(event.message)
                result, count = classify(lambda: probe(files))
                if not budget.finish(epoch,result):
                    raise ValueError("Stale review")
                return result, count

            publish("Checking baseline")
            item.baseline_verdict, item.baseline_failures = review(base,item.events[2],before)
            if item.baseline_verdict != "FAILED" or item.baseline_failures != 1440:
                raise ValueError("Reported baseline defect not reproduced")
            publish("Checking patch")
            item.repair_verdict, item.repaired_failures = review(repair,item.events[4],after)
            if item.repair_verdict != "VERIFIED":
                raise ValueError("Check failed")
            evidence = encode(dict(run=run, job=item.job, stage=1, export=EXPORT, room=item.room,
                scope=item.scope, budget=budget.snapshot(),
                messages=[item.kickoff]+[e.message for e in item.events], patch=item.digest,
                base=item.events[1].candidate, candidate=item.events[3].candidate,
                probe=sha(PROBE.encode()), image=IMAGE, pairs=2073600, invalid=16,
                baseline_failures=item.baseline_failures, candidate_failures=item.repaired_failures,
                baseline_verdict=item.baseline_verdict, repair_verdict=item.repair_verdict, result="PASS"))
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

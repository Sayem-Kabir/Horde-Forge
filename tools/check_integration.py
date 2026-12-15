"""Exercise the private P04 archive in a fresh bare practice repository only."""
from pathlib import Path
import json
import os
import secrets

from hordeforge.integration import Journal
from hordeforge.kernel import sha
from hordeforge.observer.schemas import Check
from hordeforge.replay import import_replay
from hordeforge.runner import classify, probe
from hordeforge.verification import verify_stage, scope_for

root = Path(os.environ["LOCALAPPDATA"])/"HordeForge"
source = root/"phase2/check-28e8542e143b6d45"
digest = "117ddb8d4ce558b8c11ef27882f89ec28c64a1e3f163921330c3130883808ca6"
raw = (source/(digest+".json")).read_bytes()
item = Check.model_validate_json((source/"stage-1.json").read_bytes())
if sha(raw)!=digest or json.loads(raw)["scope"]!=scope_for(item.job,item.digest):
    raise ValueError("Phase 3 evidence mismatch")
before, after = verify_stage(root/"phase2"/import_replay(root),item)
scope = digest
folder = root/"phase4"/("integration-"+secrets.token_hex(8))
journal = Journal(folder)
base = journal.initialize(before)


def check(staged):
    return classify(lambda:probe(staged))[0]


accepted = journal.integrate(base,after,scope,1,check)
report = journal.outcome(scope,1,0,"elapsed minutes")
if report["status"]!="INTEGRATED" or accepted==base or journal.snapshot(accepted)[1]!=after:
    raise ValueError("Practice integration failed")
journal.integrate(accepted,before,scope,2,check)
regression = journal.outcome(scope,2,0,"equal times")
if regression["status"]!="INCOMPLETE" or journal.actual()!=accepted:
    raise ValueError("Regression handling failed")
with journal.locked() as db:
    assert db.execute("SELECT reason FROM ops WHERE epoch=2").fetchone()[0]=="FAILED"
record = json.dumps(dict(mode="practice",phase3=digest,accepted=report,regression=regression),
                    sort_keys=True).encode()
(folder/"integration.json").write_bytes(record)
print(folder.name,sha(record),accepted,regression["status"])

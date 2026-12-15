from dataclasses import replace
import json
from pathlib import Path
import pytest

from hordeforge import kernel
from hordeforge.controller import Controller, Review
from hordeforge.runner import classify, probe, RunnerError, validate
from hordeforge.stage import Task, fingerprint

TASKS = (Task("baseline",("a",)),Task("repair",("b",),("baseline",)))
BASE = Review("one","baseline","v1","a")
PATCH = Review("two","repair","v1","b","a")


def opened(path, clock=lambda: 1):
    c = Controller(path,6,1,clock)
    c.activate("v1",TASKS,("a","b"))
    c.prepare_chain(BASE,PATCH)
    return c


def start(c, ref):
    assert c.mark_sent(ref)
    assert c.receive(ref,"receipt-"+ref,"discriminator_a")
    return c.claim(ref)


def test_t01_job_preparation(tmp_path,monkeypatch):
    digests = []
    for job in ("intervals","labels"):
        repo = tmp_path/job
        name = "challenges/toy/spec/stage-1.md"
        target = repo/name
        target.parent.mkdir(parents=True)
        target.write_bytes(Path(f"examples/{job}.md").read_bytes())
        raw = json.dumps({name:kernel.sha(target.read_bytes())}).encode()
        (repo/"kickoff-manifest.json").write_bytes(raw)
        monkeypatch.setattr(kernel,"PIN",kernel.sha(raw))
        run = kernel.prepare(tmp_path,repo,Path("mandates"),"mock")
        digests.append(json.loads((tmp_path/run/"manifest.json").read_bytes()))
    assert digests[0]["digest"] != digests[1]["digest"]
    assert digests[0]["mandates"] == digests[1]["mandates"]


def test_t03_t04_serial_repair_and_duplicate(tmp_path):
    c = opened(tmp_path/"db")
    c.prepare_chain(BASE,PATCH)
    assert c.snapshot()["reserved"] == 2
    with pytest.raises(ValueError,match="collision"):
        c.prepare_chain(BASE,replace(PATCH,candidate="other"))
    e = start(c,"one")
    with pytest.raises(ValueError,match="Confirmed"):
        c.mark_sent("two")
    assert not c.receive("one","receipt-one","discriminator_a")
    assert c.finish(e,"FAILED")
    assert c.finish(start(c,"two"),"VERIFIED")
    assert not c.mark_sent("two")
    with pytest.raises(ValueError,match="limit"):
        c.prepare_chain(BASE,replace(PATCH,ref="third"))
    assert c.snapshot()["spent"] == 2


def test_t05_expiry(tmp_path):
    now = [0]
    c = opened(tmp_path/"db",lambda:now[0])
    old = start(c,"one")
    now[0] = 111
    c.reassign("one","new")
    new = start(c,"new")
    assert not c.finish(old,"VERIFIED")
    assert c.verdict("one") is None
    with c.write() as db:
        assert db.execute("SELECT epoch FROM quarantine").fetchone()==(old,)
        assert db.execute("SELECT epoch FROM reviews WHERE state='active'").fetchone()==(new,)
    assert c.finish(new,"FAILED")
    assert c.snapshot()["reserved"]==2


@pytest.mark.parametrize("sent,received",[(False,False),(True,False),(True,True)])
def test_t07_reconcile(tmp_path,sent,received):
    path = tmp_path/"db"
    c = opened(path)
    if sent:
        assert c.mark_sent("one")
    if received:
        assert c.receive("one","native","discriminator_a")
    restored = opened(path)
    assert restored.mark_sent("one") is not sent
    assert restored.receive("one","native","discriminator_a") is not received
    assert restored.claim("one")
    with pytest.raises(ValueError):
        restored.claim("one")
    assert restored.snapshot()["reserved"]==2


def test_t08_deny(tmp_path):
    c = opened(tmp_path/"db")
    c.mark_sent("one")
    with pytest.raises(PermissionError):
        c.receive("one","x","generator_a")
    for path in ("../escape","ELAPSED.py","extra"):
        with pytest.raises(PermissionError):
            validate({"elapsed.py":b"", "test_elapsed.py":b"",path:b""},"discriminator_a")


def test_t09_classifications():
    assert classify(lambda: 2)==("FAILED",2)
    assert classify(lambda: 1,expected=1)==("INVALID_TEST",None)
    assert classify(iter([1,0]).__next__)==("UNCERTAIN",None)
    def unavailable():
        raise RunnerError("broken")
    assert classify(unavailable)==("INFRASTRUCTURE",None)
    assert classify(lambda:0)==("VERIFIED",0)


@pytest.mark.parametrize("verdict",["UNCERTAIN","INVALID_TEST","INFRASTRUCTURE","VERIFIED"])
def test_unconfirmed_cannot_repair(tmp_path,verdict):
    c = opened(tmp_path/"db")
    c.finish(start(c,"one"),verdict)
    with pytest.raises(ValueError):
        c.mark_sent("two")
    if verdict=="INFRASTRUCTURE":
        assert c.snapshot()["reserved"] == 2


@pytest.mark.parametrize("stage,suite,dep",[(2,"a","b"),(1,"changed","b"),(1,"a","changed")])
def test_t10_rebuild(tmp_path,stage,suite,dep):
    c = Controller(tmp_path/"db",6,1)
    old = fingerprint(1,"job","a","b")
    new = fingerprint(stage,"job",suite,dep)
    c.activate(old,TASKS,("a","b"))
    c.prepare_chain(replace(BASE,scope=old),replace(PATCH,scope=old))
    c.finish(start(c,"one"),"VERIFIED")
    assert c.verdict("one")=="VERIFIED"
    assert c.activate(new,TASKS,("a","b"))==("baseline","repair")
    assert c.verdict("one") is None
    c.prepare_chain(replace(BASE,scope=new,ref="three"),replace(PATCH,scope=new,ref="four"))
    assert c.verdict("three") is None


def test_t08_docker_limits():
    files = {"elapsed.py":b"print('x'*16000)","test_elapsed.py":b""}
    with pytest.raises(RunnerError,match="Output limit"):
        probe(files)
    files["elapsed.py"] = b"print(0);raise SystemExit(0)"
    with pytest.raises(RunnerError,match="Invalid result"):
        probe(files)
    files["elapsed.py"] = b"""import os
assert os.getuid()==65534
assert not os.path.exists('/var/run/docker.sock')
for path in ('/work/elapsed.py','/work/outside','/tmp/outside'):
    try: open(path,'wb')
    except OSError: pass
    else: raise AssertionError()
def minutes(a,b): raise ValueError()
"""
    assert probe(files)==2073600


def test_chain_reservation_is_atomic(tmp_path):
    c = Controller(tmp_path/"db",2,1)
    c.activate("v1",TASKS,("a","b"))
    with pytest.raises(ValueError,match="exhausted"):
        c.prepare_chain(BASE,PATCH)
    assert c.snapshot()["reserved"]==0


def test_t05_expired_without_reassignment(tmp_path):
    now = [0]
    c = opened(tmp_path/"db",lambda:now[0])
    epoch = start(c,"one")
    now[0] = 110
    assert not c.finish(epoch,"FAILED")
    with pytest.raises(ValueError,match="Confirmed"):
        c.mark_sent("two")
    assert c.snapshot()["reserved"] == 2


def test_t10_changed_during_check(tmp_path):
    c = opened(tmp_path/"db")
    epoch = start(c,"one")
    c.activate("v2",TASKS,("a","b"))
    assert not c.finish(epoch,"VERIFIED")
    assert not c.mark_sent("two")
    assert c.verdict("one") is None

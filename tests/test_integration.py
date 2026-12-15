"""Local Git integration exercises. No BAND, credential access, or network."""
from pathlib import Path
import os
import subprocess
import sys
import pytest
from hordeforge.integration import Journal, REF

BASE = {"elapsed.py":b"base\r\n","test_elapsed.py":b"test\n"}
NEXT = dict(BASE, **{"elapsed.py":b"patched\n"})


def verify(files):
    return "VERIFIED" if files==NEXT else "FAILED"


@pytest.fixture
def practice(tmp_path):
    j = Journal(tmp_path/"practice")
    return j, j.initialize(BASE)


def test_t11_sibling(practice):
    j, base = practice
    accepted = j.integrate(base,NEXT,"scope",1,verify)
    assert accepted != base
    assert j.integrate(base,BASE,"scope",1,lambda _:pytest.fail())==accepted
    with j.locked() as db:
        row=db.execute("SELECT * FROM ops WHERE state='REJECTED'").fetchone()
        assert row["reason"]=="STALE" and j.snapshot(row["target"])[1]==BASE
    assert j.actual()==accepted


def crash(j, base, when):
    proc = subprocess.run([sys.executable,str(Path(__file__).resolve()),str(j.folder),base,when],timeout=30)
    assert proc.returncode==23


@pytest.mark.parametrize("when",["before","after"])
def test_t12_process_exit(practice,when):
    j,base = practice
    crash(j,base,when)
    assert (j.actual()==base)==(when=="before")
    target = j.recover("scope",1)
    assert target!=base and j.snapshot(target)[1]==NEXT
    assert j.recover("scope",1)==target
    with j.locked() as db:
        assert [r[0] for r in db.execute("SELECT state FROM ops")]==["APPLIED"]


def test_t12_old_lease(practice):
    j,base=practice
    crash(j,base,"before")
    assert j.recover("scope",2)==base
    assert j.actual()==base


def test_t12_tampered_evidence(practice):
    j,base=practice
    crash(j,base,"before")
    next(j.folder.glob("*.json")).write_bytes(b"{}")
    with pytest.raises(ValueError,match="Unverifiable"):
        j.recover("scope",1)
    assert j.actual()==base
    with pytest.raises(ValueError,match="frozen"):
        j.recover("scope",1)


def test_t12_unexpected_ref(practice):
    j,base=practice
    crash(j,base,"before")
    other=j.commit(BASE,base)
    j.git("update-ref",REF,other,base)
    with pytest.raises(ValueError):
        j.recover("scope",1)
    assert j.actual()==other


def test_regression_preserves_previous(practice):
    j,base=practice
    good=j.integrate(base,NEXT,"scope",1,verify)
    assert j.integrate(good,BASE,"scope",2,verify)==good
    assert j.actual()==good and j.snapshot(good)[1]==NEXT


if __name__=="__main__":
    def interrupt(point):
        if point==sys.argv[3]:
            os._exit(23)
    Journal(Path(sys.argv[1])).integrate(sys.argv[2],NEXT,"scope",1,verify,interrupt)

def test_t13_exhausted_repair(practice):
    j,base=practice
    good=j.integrate(base,NEXT,"scope",1,verify)
    assert j.integrate(good,BASE,"scope",2,verify)==good
    assert j.outcome("scope",2,1,"equal times")["status"]=="REPAIR_REQUIRED"
    report=j.outcome("scope",2,0,"equal times")
    assert report["status"]=="INCOMPLETE"
    assert report["next_requirement"]=="equal times"
    assert report["accepted"]==good==j.actual()

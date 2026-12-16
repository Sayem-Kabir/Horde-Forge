import zipfile
import pytest
from fastapi.testclient import TestClient

from hordeforge.controller import Controller, Review
from hordeforge.integration import Journal, tree_digest
from hordeforge.stage import Task
from hordeforge.release import check_package, prepare
from hordeforge.observer.app import create_app

FILES = {"app.py":b"mock","Dockerfile":b"recipe","RUN.md":b"mock docs"}


def setup(tmp_path,clock):
    c=Controller(tmp_path/"controller.sqlite",3,1,clock)
    c.activate("current",[Task("baseline",("api",)),Task("repair",("test",),("baseline",))],("api","test"))
    digest=tree_digest(FILES)
    c.prepare_chain(Review("candidate","baseline","current",digest),
                    Review("reserve","repair","current","other",digest))
    c.mark_sent("candidate")
    c.receive("candidate","local","discriminator_a")
    epoch=c.claim("candidate")
    j=Journal(tmp_path/"git",c,service=True)
    return c,epoch,j,j.initialize({k:b"" for k in FILES})


def test_expired_evidence_cannot_advance(tmp_path):
    now=[0]
    c,epoch,j,base=setup(tmp_path,lambda:now[0])
    def checked(files):
        assert c.finish(epoch,"VERIFIED")
        now[0]=121
        return "VERIFIED"
    assert j.integrate(base,FILES,"current",epoch,checked)==base
    assert j.actual()==base


def test_wrong_candidate_never_executes(tmp_path):
    _,epoch,j,base=setup(tmp_path,lambda:0)
    changed={**FILES,"app.py":b"changed"}
    assert j.integrate(base,changed,"current",epoch,lambda _:pytest.fail())==base


def test_controller_owns_repair_allowance(tmp_path):
    c,epoch,j,base=setup(tmp_path,lambda:0)
    assert c.finish(epoch,"FAILED")
    assert not c.authorized("current",epoch,tree_digest(FILES))
    assert c.remaining_repairs("current")==1
    assert c.mark_sent("reserve")
    assert c.remaining_repairs("current")==0


def test_hold_survives_reopen(tmp_path):
    c,epoch,j,base=setup(tmp_path,lambda:0)
    assert c.finish(epoch,"VERIFIED")
    c.release_hold("current",epoch)
    restored=Controller(c.path,3,1)
    assert restored.snapshot()==dict(cap=3,hold=0,spent=1,reserved=1,available=1)
    with pytest.raises(ValueError):
        restored.release_hold("current",epoch)
    restored.settle("release",1)
    assert restored.snapshot()["spent"]==2


def test_reject_package_drift(tmp_path):
    path=tmp_path/"package.zip"
    with zipfile.ZipFile(path,"w") as archive:
        for name,blob in FILES.items():
            archive.writestr(name,blob)
    assert check_package(path,FILES)
    with pytest.raises(ValueError):
        check_package(path,{**FILES,"app.py":b"different"})


def test_release_projection(tmp_path):
    run=prepare(tmp_path)
    public=tmp_path/"phase1/projection"
    client=TestClient(create_app(public,run),base_url="http://localhost")
    url=f"/api/v1/runs/{run}/snapshot"
    assert client.get(url).json()["state"]=="Prepared"
    assert client.post(url).status_code==405
    (public/(run+".json")).write_bytes(b"{}")
    assert client.get(url).status_code==503


def test_unconfirmed_review_cannot_apply(tmp_path):
    c,epoch,j,base=setup(tmp_path,lambda:0)
    assert j.integrate(base,FILES,"current",epoch,lambda _: "VERIFIED")==base
    assert j.actual()==base


def test_t13_controller_cap_overrides_caller(tmp_path):
    c,epoch,j,base=setup(tmp_path,lambda:0)
    def failed(files):
        assert c.finish(epoch,"FAILED")
        return "FAILED"
    assert j.integrate(base,FILES,"current",epoch,failed)==base
    assert j.outcome("current",epoch,0,"increment")["status"]=="REPAIR_REQUIRED"
    assert c.mark_sent("reserve")
    outcome=j.outcome("current",epoch,9,"increment")
    assert outcome["status"]=="INCOMPLETE" and outcome["next_requirement"]=="increment"
    assert j.actual()==base

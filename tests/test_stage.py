from concurrent.futures import ThreadPoolExecutor
from itertools import permutations
from pathlib import Path
import threading

import pytest

from hordeforge.stage import Budget, Task, plan, fingerprint


def test_t01_shared_mandates():
    mandates = sorted(Path("mandates").glob("*.md"))
    assert len(mandates) == 3
    for job in ("intervals", "labels"):
        assert Path(f"examples/{job}.md").is_file()
        for m in mandates:
            assert not any(word in m.read_text().lower() for word in ("hh:mm","elapsed.py","shelf.py"))


@pytest.mark.parametrize("tasks,reason", [
    ([Task("a",(),("b",)),Task("b",(),("a",))],"cycle"),
    ([Task("a",(),("missing",))],"Unknown"),
    ([Task("a",())],"Uncovered.*r1"),
    ([Task("a",()),Task("a",())],"duplicate")])
def test_t02_invalid_plan(tasks,reason):
    with pytest.raises(ValueError,match=reason):
        plan(tasks,["r1"])


def test_t03_priority_invariant():
    tasks = [Task("extra",(),risk=100),Task("setup",()),Task("work",("r1",),("setup",))]
    for order in permutations(tasks):
        assert plan(order,["r1"]) == ("setup","work","extra")


def test_t04_duplicate(tmp_path):
    b = Budget(tmp_path/"ledger",10,2)
    assert b.reserve("review","a",5)
    assert not b.reserve("review","a",5)
    with pytest.raises(ValueError,match="collision"):
        b.reserve("review","b",5)
    assert b.snapshot()["reserved"] == 5


def test_t06_race(tmp_path):
    b = Budget(tmp_path/"ledger",10,2)
    gate = threading.Barrier(2)
    def admit(ref):
        gate.wait()
        try:
            return b.reserve(ref,"a",5)
        except ValueError as exc:
            assert str(exc)=="Budget exhausted"
            return False
    with ThreadPoolExecutor(2) as pool:
        assert sum(pool.map(admit,["one","two"]))==1
    assert b.snapshot()==dict(cap=10,hold=2,spent=0,reserved=5,available=3)


@pytest.mark.parametrize("started",[True,False])
def test_t07_restart(tmp_path,started):
    path = tmp_path/"ledger"
    b = Budget(path,10,2)
    assert b.reserve("one","a",2)
    if started:
        assert b.start("one")
    restored = Budget(path,10,2)
    assert not restored.reserve("one","a",2)
    assert restored.start("one") is not started
    assert restored.snapshot()["reserved"] == 2
    restored.settle("one",3)
    with pytest.raises(ValueError,match="exhausted"):
        restored.reserve("two","b",1)


def test_t10_scope():
    args = [1,"job","suite",{"image":"a"}]
    original = fingerprint(*args)
    for i,change in enumerate([2,"new","updated",{"image":"b"}]):
        changed = args.copy()
        changed[i] = change
        assert fingerprint(*changed) != original

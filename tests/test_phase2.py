import pytest
from hordeforge.replay import checked_patch, unpack


def test_repair_exact_bytes():
    before = {"elapsed.py": b"old\r\n", "test_elapsed.py": b"test\n"}
    after = {**before, "elapsed.py": b"new\n"}
    patch = checked_patch(before, after)
    assert b"-old\r\n+new\n" in patch
    assert b"test_elapsed" not in patch


def test_reject_modified_packet():
    with pytest.raises(ValueError, match="Invalid packet"):
        unpack(b"0" * 64 + b"\nYWJj\n")

from types import SimpleNamespace
from hordeforge.verification import inspect_chain, execute


def chain():
    route = ["user", "boss", "generator", "checker", "generator", "checker", "boss", "user"]
    messages = [dict(id=str(i), senderId=a, content=f"@[[{b}]] work")
                for i,(a,b) in enumerate(zip(route, route[1:]))]
    rows = [SimpleNamespace(message=m["id"]) for m in messages[1:]]
    return messages, rows


def test_practice_chain():
    messages, rows = chain()
    assert len(inspect_chain(messages, rows)) == 64


@pytest.mark.parametrize("key,value", [
    ("senderId","generator"), ("content","@[[generator]] fake"), ("id","0")])
def test_bad_checker_receipt(key, value):
    messages, rows = chain()
    messages[5][key] = value
    with pytest.raises(ValueError):
        inspect_chain(messages, rows)


def test_wrong_stage_reference(tmp_path):
    with pytest.raises(ValueError, match="Invalid run"):
        execute(tmp_path, "../phase0")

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

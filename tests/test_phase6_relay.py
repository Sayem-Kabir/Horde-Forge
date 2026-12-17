import pytest

from tools.phase6_relay import forward


def test_relay_preserves_first_copy(tmp_path):
    source = tmp_path / "seats/generator-a/stage1-1.bundle"
    target = tmp_path / "seats/discriminator-a" / source.name
    archive = tmp_path / "bundles" / source.name
    for path in (source, target, archive):
        path.parent.mkdir(parents=True)
    assert not forward(tmp_path, 1)
    source.write_bytes(b"invalid")
    with pytest.raises(ValueError, match="Invalid bundle"):
        forward(tmp_path, 1)
    original = b"# v2 git bundle\nfixture"
    source.write_bytes(original)
    assert forward(tmp_path, 1)
    source.write_bytes(original + b"changed")
    with pytest.raises(FileExistsError):
        forward(tmp_path, 1)
    assert archive.read_bytes() == target.read_bytes() == original
    with pytest.raises(ValueError, match="Unexpected attempt"):
        forward(tmp_path, 3)

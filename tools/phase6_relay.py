"""Copy bounded Git bundles between isolated seats without opening their contents."""
import hashlib
import os
from pathlib import Path
import time


def forward(root, attempt):
    if attempt not in (1, 2):
        raise ValueError("Unexpected attempt")
    seats = root / "seats"
    sender, receiver = seats / "generator-a", seats / "discriminator-a"
    archive = root / "bundles"
    for folder in (root, seats, sender, receiver, archive):
        if folder.is_symlink() or folder.is_junction() or not folder.is_dir():
            raise ValueError("Unexpected workspace")
    name = f"stage1-{attempt}.bundle"
    source = sender / name
    if not source.exists():
        return False
    if source.is_symlink() or not source.is_file() or source.stat().st_nlink != 1:
        raise ValueError("Unsafe bundle")
    limit = 16 * 1024 * 1024
    with source.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit or not data.startswith((b"# v2 git bundle\n", b"# v3 git bundle\n")):
        raise ValueError("Invalid bundle")
    with (archive / name).open("xb") as stream:
        stream.write(data)
    with (receiver / name).open("xb") as stream:
        stream.write(data)
    print(name, hashlib.sha256(data).hexdigest(), flush=True)
    return True


if __name__ == "__main__":
    root = Path(os.environ["LOCALAPPDATA"]) / "HordeForge/phase6"
    (root / "bundles").mkdir()
    deadline = time.monotonic() + 5400
    for attempt in (1, 2):
        while time.monotonic() < deadline and not (root / "relay.stop").exists():
            if forward(root, attempt):
                break
            time.sleep(1)
        else:
            break

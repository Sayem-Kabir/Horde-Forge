"""Practice only. Archive up to three small packets. Never start a seat or run its code."""
import argparse
import base64
import hashlib
import os
from pathlib import Path
import time


RUNS = ("01", "02", "03", "04", "05", "06", "07")
TOY = ("05", "06", "07")


def forward(root, attempt, run="01"):
    if run not in RUNS or attempt not in (1, 2, 3):
        raise ValueError("Invalid practice reference")
    if run in TOY and attempt > 2:
        raise ValueError("Toy repair limit")
    sender = root / "seats" / "generator_a"
    receiver = root / "seats" / "discriminator_a"
    prefix = "" if run == "01" else f"p{run}-"
    name = f"{prefix}candidate-{attempt}.txt"
    source = sender / name
    for folder in (sender, receiver):
        if folder.is_symlink() or folder.is_junction() or not folder.is_dir():
            raise RuntimeError("Unexpected workspace")
    if not source.exists():
        return False
    if not source.is_file() or source.is_symlink() or source.stat().st_nlink != 1:
        raise ValueError("Invalid packet file")
    maximum = 24000 if run in TOY else 3200
    with source.open("rb") as stream:
        packet = stream.read(maximum + 201)
    if len(packet) > maximum + 200:
        raise ValueError("Oversized practice packet")
    parts = packet.splitlines()
    if len(parts) != 2 or len(parts[1]) > maximum:
        return False
    digest = hashlib.sha256(base64.b64decode(parts[1], validate=True)).hexdigest()
    if digest.encode() != parts[0]:
        raise ValueError("Digest mismatch")
    archive = root / f"practice-{run}"
    archive.mkdir(exist_ok=True)
    for directory in (archive, receiver):
        with (directory / name).open("xb") as out:
            out.write(packet)
    print(attempt, digest, flush=True)
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", choices=RUNS, default="01")
    run = parser.parse_args().run
    stop_file = "transfer.stop" if run == "01" else f"transfer-{run}.stop"
    root = Path(os.environ["LOCALAPPDATA"]) / "HordeForge" / ("phase5" if run in TOY else "phase0")
    if run in ("06", "07"):
        root /= "p"+run
    deadline = time.monotonic() + 1800
    for attempt in range(1, 3 if run in TOY else 4):
        while time.monotonic() < deadline:
            if (root / stop_file).exists():
                raise SystemExit(0)
            if forward(root, attempt, run):
                break
            time.sleep(0.5)

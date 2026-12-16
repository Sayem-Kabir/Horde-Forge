"""Verify the two frozen P06 packets and test the exact successor offline."""
import base64
import io
import json
import os
from pathlib import Path
from zipfile import ZipFile

from hordeforge.evidence import audit, digest, handoffs
from hordeforge.kernel import sha
from hordeforge.release import gate, suite_dir

FILES = ("app.py", "passwords.py", "Dockerfile", "RUN.md")


def packet(folder, attempt):
    name = f"p06-candidate-{attempt}.txt"
    data = (folder/"practice-06"/name).read_bytes()
    for role in ("generator_a", "discriminator_a"):
        if (folder/"seats"/role/name).read_bytes() != data:
            raise ValueError("Seat packet drift")
    ref, encoded = data.splitlines()
    if len(encoded) > 24000:
        raise ValueError("Oversize packet")
    blob = base64.b64decode(encoded, validate=True)
    if sha(blob).encode() != ref:
        raise ValueError("Packet digest mismatch")
    with ZipFile(io.BytesIO(blob)) as archive:
        if tuple(archive.namelist()) != FILES or any(
                entry.file_size > 8192 for entry in archive.infolist()):
            raise ValueError("Unexpected packet contents")
        return sha(blob), blob, {name: archive.read(name) for name in FILES}


def reconcile(folder, scaffold, room, roster):
    first, _, before = packet(folder, 1)
    second, blob, after = packet(folder, 2)
    for name in ("app.py", "passwords.py", "Dockerfile"):
        if before[name] != (scaffold/name).read_bytes():
            raise ValueError("Baseline drift")
    if before["app.py"] == after["app.py"] or any(
            before[n] != after[n] for n in FILES[1:]):
        raise ValueError("Unexpected repair scope")
    ids = handoffs(json.loads((folder/"room.json").read_bytes()), room, roster,
                   (folder/"kickoff.txt").read_text(encoding="utf-8"), [first, second])
    return blob, after, ids


def verify_release(root):
    folder = root/"phase5/p06"
    expected = json.loads((folder/"capture.json").read_bytes())
    room = expected["room"]
    for name in ("room.json", "recording.mkv"):
        if digest(folder/name) != expected["hashes"][name]:
            raise ValueError("Capture drift")
    blob, files, ids = reconcile(folder, root/"phase1/official/scaffold", room, expected["roster"])
    suite = folder/"suite"
    job = suite_dir(root, suite)
    report = gate(root, folder, files, suite, True)
    report.update(run="P06", room=room, job=job, result="PASS", messages=ids, package=sha(blob))
    raw = json.dumps(report, sort_keys=True, indent=2).encode()
    for name, data in (("service.zip", blob), ("report.json", raw)):
        with (folder/name).open("xb") as out:
            out.write(data)
        expected["hashes"][name] = sha(data)
    expected.update(run="P06", messages=ids, source=report["source"])
    with (folder/"audit-input.json").open("x") as out:
        json.dump(expected, out)
    errors = audit(folder, expected)
    if errors:
        raise ValueError(errors)
    print("Private P06 package verified", sha(blob), report["source"])


if __name__ == "__main__":
    verify_release(Path(os.environ["LOCALAPPDATA"])/"HordeForge")

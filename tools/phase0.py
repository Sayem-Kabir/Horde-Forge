"""Local practice checks only. Does not launch agents or post to BAND."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
IMAGE = "python:3.12.12-slim-trixie"
PROBE = """
from pathlib import Path
import errno
protected = Path('/protected/fixture')
assert protected.read_text() == 'original'
try:
    protected.write_text('changed')
except OSError as exc:
    if exc.errno not in (errno.EROFS, errno.EACCES):
        raise
    print('protected write denied', exc.errno)
else:
    raise RuntimeError('protected write succeeded')
Path('/submission/sample.txt').write_text('practice')
"""


def prepare(private):
    profile = tomllib.loads((ROOT / "configs/phase0.toml").read_text())
    roles = ("boss", "generator_a", "discriminator_a")
    if tuple(profile["mandates"]) != roles or profile["mode"] != "practice":
        raise ValueError("Expected practice H3 roster")
    spec = (ROOT / "SPEC.md").read_text(encoding="utf-8")
    for role in roles:
        path = profile["mandates"][role]
        data = (ROOT / path).read_bytes()
        block = spec.split("`" + path + "`", 1)[1].split("```text\n", 1)[1].split("```", 1)[0]
        if data != block.encode():
            raise ValueError(f"{role} differs from SPEC.md")
        seat = private / "seats" / role
        seat.mkdir(parents=True, exist_ok=True)
        target = seat / "AGENTS.md"
        if not target.exists():
            with target.open("xb") as out:
                out.write(data)
        if target.read_bytes() != data:
            raise ValueError(f"{role} local instructions changed")
        print(role, hashlib.sha256(data).hexdigest(), seat)
    for job in profile["jobs"]:
        data = (ROOT / job).read_bytes()
        if not 0 < len(data.decode()) < 4800:
            raise ValueError("Check room message size")
        print(job, hashlib.sha256(data).hexdigest())


def probe(private):
    image = subprocess.check_output(
        ["docker", "image", "inspect", IMAGE, "--format", "{{.Id}}"], text=True
    ).strip()
    print("Local fixture image", image, flush=True)
    with tempfile.TemporaryDirectory(dir=private) as tmp:
        protected = Path(tmp) / "protected"
        submission = Path(tmp) / "submission"
        protected.mkdir()
        submission.mkdir()
        fixture = protected / "fixture"
        fixture.write_text("original")
        subprocess.run([
            "docker", "run", "--rm", "--pull=never", "--network=none",
            "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges",
            "--user=65534:65534", "--pids-limit=32", "--memory=128m", "--cpus=1",
            "--mount", f"type=bind,src={protected},dst=/protected,readonly",
            "--mount", f"type=bind,src={submission},dst=/submission",
            image, "python", "-I", "-B", "-c", PROBE,
        ], check=True, timeout=45)
        if fixture.read_text() != "original" or (submission / "sample.txt").read_text() != "practice":
            raise RuntimeError("Unexpected fixture contents")
        print("PASS local Docker fixture only. BAND seat isolation remains unverified.")


if __name__ == "__main__":
    private = Path(os.environ["LOCALAPPDATA"]) / "HordeForge" / "phase0"
    prepare(private)
    probe(private)

"""Practice only. Test the pinned organizer scaffold on a pre-provisioned Docker host."""
import os
from pathlib import Path
import subprocess
import tempfile
import time
from hordeforge.kernel import verify, sha

repo = Path(os.environ["LOCALAPPDATA"]) / "HordeForge/phase1/official"
files = verify(repo)
probe = """import urllib.request as u
assert u.urlopen('http://127.0.0.1:8123/health',timeout=1).status == 200
assert u.urlopen('http://127.0.0.1:8123/_test/reset',data=b'{}',timeout=10).status == 204
"""


def docker(*args):
    return subprocess.check_output(["docker", *args], text=True, timeout=120).strip()


with tempfile.TemporaryDirectory() as tmp:
    for name in ("Dockerfile", "app.py", "passwords.py"):
        key = "scaffold/" + name
        data = (repo / key).read_bytes()
        if sha(data) != files[key]:
            raise ValueError("Scaffold mismatch")
        (Path(tmp) / name).write_bytes(data)
    image = docker("build", "-q", "--network=none", "--no-cache", tmp)
    print("Organizer practice scaffold", image)
    cid = docker("run", "-d", "--network=none", "--pull=never", "--cap-drop=ALL",
                 "--security-opt=no-new-privileges", "--cpus=2", "--memory=3g",
                 "-e", "PORT=8123", image)
    try:
        for attempt in range(2):
            if attempt:
                docker("restart", cid)
            start = time.monotonic()
            while time.monotonic() - start < 60:
                result = subprocess.run(["docker", "exec", cid, "python", "-c", probe],
                                        timeout=15, capture_output=True)
                if not result.returncode:
                    print("Health 200, reset 204", round(time.monotonic()-start, 2), "s")
                    break
                time.sleep(.5)
            else:
                raise RuntimeError("Scaffold failed readiness or reset")
    finally:
        docker("rm", "-f", cid)


"""Practice-only runner. The only approved test is the frozen elapsed-time oracle."""
from pathlib import Path
import secrets
import re
import subprocess
import tempfile
from threading import Thread

from .replay import FILES

LIMIT = 4096
IMAGE = "sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c"


class RunnerError(RuntimeError):
    pass


def validate(files, actor):
    if (actor != "discriminator_a" or set(files) != set(FILES)
            or any(type(data) is not bytes or len(data)>8192 for data in files.values())):
        raise PermissionError("Invalid checker or file scope")


def bounded(cmd, name):
    buf = bytearray()
    with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                          stdin=subprocess.DEVNULL) as proc:
        def read():
            while block := proc.stdout.read(1024):
                buf.extend(block[:LIMIT+1-len(buf)])
                if len(buf)>LIMIT:
                    proc.kill()
                    break
        reader = Thread(target=read,daemon=True)
        reader.start()
        try:
            proc.wait(timeout=35)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        finally:
            reader.join()
            if proc.returncode:
                subprocess.run(["docker","rm","-f",name],timeout=10,
                               stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        if len(buf)>LIMIT:
            raise RunnerError("Output limit exceeded")
        if proc.returncode:
            raise RunnerError("Runner exited unsuccessfully")
    return bytes(buf)


def probe(files, actor="discriminator_a"):
    validate(files,actor)
    name = "hf-local-" + secrets.token_hex(12)
    with tempfile.TemporaryDirectory() as tmp:
        for filename in FILES:
            (Path(tmp)/filename).write_bytes(files[filename])
        raw = bounded([
            "docker","run","--name",name,"--rm","--pull=never","--network=none",
            "--read-only","--cap-drop=ALL","--security-opt=no-new-privileges",
            "--user=65534:65534","--cpus=1","--memory=128m","--memory-swap=128m",
            "--pids-limit=32","--log-driver=none","--shm-size=1m",
            "--mount",f"type=bind,src={tmp},dst=/work,readonly",IMAGE,
            "python","-I","-B","-c",PROBE],name).strip()
        result = re.fullmatch(rb"completed:2073600:16:([0-9]{1,7})",raw)
        if not result or int(result[1])>2073616:
            raise RunnerError("Invalid result")
        return int(result[1])


def classify(check, expected=0, oracle=0):
    if expected != oracle:
        return "INVALID_TEST", None
    try:
        first = check()
        if first == oracle:
            return "VERIFIED", first
        if check() != first:
            return "UNCERTAIN", None
        return "FAILED", first
    except (RunnerError, OSError, subprocess.SubprocessError):
        return "INFRASTRUCTURE", None


PROBE = """
import sys
sys.path.insert(0, '/work')
from elapsed import minutes
times = [f'{t//60:02}:{t%60:02}' for t in range(1440)]
errors = 0
for i, a in enumerate(times):
    for j, b in enumerate(times):
        try:
            got = minutes(a,b)
            if type(got) is not int or got != (j-i)%1440:
                errors += 1
        except Exception:
            errors += 1
invalid = ['24:00','23:60','1:00','12:00\\n',None,123,' 0:00',chr(0xff10)+'0:00']
for x in invalid:
    for args in [(x,'12:00'), ('12:00',x)]:
        try: minutes(*args)
        except ValueError: continue
        except Exception: pass
        errors += 1
print("completed:2073600:16:" + str(errors))
"""

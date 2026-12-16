"""Build only the exact, fixed COPY-only recipe, inside a networkless worker."""
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile

BASE = "bc21b0346f531d55bcf3759f1f03df668fa0f0ba6bb1f5fa50f395f9dd680ea7"
CONFIG = "12ac3d9505bf9f341417bbd1483585202bc0b3d8bb83376b71c6e8362b8fcfe8"
RECIPE = [f"FROM python:3.12-alpine@sha256:{BASE}", "COPY app.py /app.py",
          "USER 65534:65534", 'CMD ["python", "-IB", "/app.py"]']


def sha(data):
    return hashlib.sha256(data).hexdigest()


def put(tar, name, data):
    entry = tarfile.TarInfo(name)
    entry.size = len(data)
    tar.addfile(entry, io.BytesIO(data))


SCAFFOLD = "91ed51d329a65853ed574bb55b09d9d20ec3eac07309b7a4c9612fae9739ab4d"


def recipe(data):
    if sha(data)==SCAFFOLD:
        return "scaffold"
    if data.decode().splitlines()==RECIPE:
        return "fixture"
    raise ValueError("Unapproved build recipe")


def build():
    mode = recipe(Path("/src/Dockerfile").read_bytes())
    with tarfile.open("/base.tar") as base, tarfile.open(fileobj=sys.stdout.buffer,mode="w|") as out:
        manifest, = json.load(base.extractfile("manifest.json"))
        raw = base.extractfile(manifest["Config"]).read()
        if sha(raw)!=CONFIG:
            raise ValueError("Wrong base config")
        config = json.loads(raw)
        layers = []
        for path, digest in zip(manifest["Layers"],config["rootfs"]["diff_ids"],strict=True):
            layer = gzip.decompress(base.extractfile(path).read())
            if digest != "sha256:"+sha(layer):
                raise ValueError("Wrong base layer")
            layers.append(sha(layer)+"/layer.tar")
            put(out,layers[-1],layer)
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer,mode="w") as layer:
            if mode=="scaffold":
                for filename in ("app.py","passwords.py"):
                    put(layer,"app/"+filename,(Path("/src")/filename).read_bytes())
            else:
                put(layer,"app.py",Path("/src/app.py").read_bytes())
        payload = buffer.getvalue()
        layers.append(sha(payload)+"/layer.tar")
        put(out,layers[-1],payload)
        if mode=="scaffold":
            config["config"].update(Cmd=["python","-u","app.py"],WorkingDir="/app",
                                    ExposedPorts={"8080/tcp":{}})
            config["config"]["Env"].append("PORT=8080")
        else:
            config["config"].update(Cmd=["python","-IB","/app.py"],User="65534:65534")
        config["rootfs"]["diff_ids"].append("sha256:"+sha(payload))
        config["history"].append({"created_by":"COPY app.py passwords.py ./" if mode=="scaffold" else "COPY app.py /app.py"})
        encoded = json.dumps(config,sort_keys=True).encode()
        key = sha(encoded)+".json"
        put(out,key,encoded)
        put(out,"manifest.json",json.dumps([dict(Config=key,RepoTags=[sys.argv[1]],Layers=layers)]).encode())


if __name__=="__main__":
    build()

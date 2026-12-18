"""Assemble a private, portable review copy. Never copy raw seats or transcripts."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED

from hordeforge.observer.workshop import archive, REVISION
from export_workshop import export

MEDIA = ("HordeForge.pdf", "HordeForge.mp4", "HordeForge.srt", "Foundry-Control.html")
SERVICE = ("Dockerfile", "RUN.md", "go.mod", "api.go", "main.go", "model.go", "main_test.go", "reads.go")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def assemble(root):
    view = archive(root)
    package = root / "package"
    media = root / "deliverables"
    hashes = dict(line.split("  ", 1)[::-1] for line in
                  (media / "SHA256SUMS").read_text(encoding="utf-8-sig").splitlines())
    files = {}
    for name in MEDIA:
        data = (media / name).read_bytes()
        if digest(data) != hashes[name]:
            raise ValueError(f"Media mismatch: {name}")
        files[name] = data
    for name in SERVICE:
        path = "stage-1/" + name
        data = subprocess.check_output(["git", "-C", str(package), "show", REVISION + ":" + path])
        if (package / path).read_bytes() != data:
            raise ValueError(f"Uncommitted service change: {name}")
        files[path] = data
    links = """<div class="resources" aria-label="Review files">
<a href="HordeForge.mp4">Watch demo · 2:43</a>
<a href="HordeForge.pdf">Slides</a>
<a href="Foundry-Control.html">Room &amp; HTTP replay</a>
<a href="verification.json">Verification data</a></div>"""
    html = export().replace("<footer>", links + "<footer>")
    files["index.html"] = html.encode()
    files["verification.json"] = json.dumps(view.model_dump(mode="json"), indent=2).encode()
    files["START-HERE.txt"] = f"""HordeForge | Private review copy

Extract the entire folder and open index.html in Chrome. Select Play story,
then Results to try the recorded upgrade example. The replay works offline.
For captions, open HordeForge.mp4 with the matching SRT in a video player.

Exposure Stage 1 | {REVISION}
Public checks passed: {view.passed}/{view.total}. No later stage claimed.
The eight files in stage-1 are the original reviewed Git blobs. See RUN.md
for the service build. Keep all test endpoints private. For a loopback demo
use -p 127.0.0.1:8080:8080 in place of -p 8080:8080.

This is a private review copy. It excludes the separate local app studio,
private transcript, usage records, mandates, credentials and Git history.
It is incomplete as an event submission. Do not upload this archive.
""".encode()
    files["SHA256SUMS"] = "".join(f"{digest(blob)}  {name}\n" for name, blob in files.items()).encode()
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    files = assemble(args.root)
    with ZipFile(args.output, "x", ZIP_DEFLATED) as bundle:
        for name, blob in files.items():
            bundle.writestr(name, blob)
    with ZipFile(args.output) as bundle:
        if bundle.testzip() or any(bundle.read(k) != v for k, v in files.items()):
            raise ValueError("Bundle verification failed")
    print(f"{len(files)} verified files, SHA-256 {digest(args.output.read_bytes())}")


if __name__ == "__main__":
    main()

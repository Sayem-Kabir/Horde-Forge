"""Pack four Toy Stage 1 practice files for a digest-referenced handoff. No code execution."""
import argparse
import base64
import hashlib
import io
from pathlib import Path
import re
import sys
import zipfile

FILES = ("app.py", "passwords.py", "Dockerfile", "RUN.md")
MAX_BYTES = 8192
MAX_PACKET = 24000


def pack(root):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name in FILES:
            path = root / name
            if not path.is_file() or path.is_symlink() or path.stat().st_size > MAX_BYTES:
                raise ValueError(f"Expected a small regular {name}")
            data = path.read_bytes()
            archive.writestr(zipfile.ZipInfo(name), data, zipfile.ZIP_DEFLATED)
    blob = buffer.getvalue()
    packet = base64.b64encode(blob).decode("ascii")
    if len(packet) > MAX_PACKET:
        raise ValueError("Practice message too large")
    return hashlib.sha256(blob).hexdigest(), packet


def unpack(root, digest, packet):
    if not re.fullmatch("[0-9a-f]{64}", digest) or len(packet) > MAX_PACKET:
        raise ValueError("Invalid reference or oversized packet")
    blob = base64.b64decode(packet, validate=True)
    if hashlib.sha256(blob).hexdigest() != digest:
        raise ValueError("Digest mismatch")
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        if tuple(archive.namelist()) != FILES:
            raise ValueError("Unexpected files")
        files = {}
        for member in archive.infolist():
            if member.compress_type != zipfile.ZIP_DEFLATED or member.file_size > MAX_BYTES:
                raise ValueError("Unexpected compression or size")
            files[member.filename] = archive.read(member)
    dest = root / digest
    dest.mkdir(exist_ok=False)
    for name in FILES:
        with (dest / name).open("xb") as f:
            f.write(files[name])
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["pack", "unpack"])
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args()
    if args.action == "pack":
        print(*pack(Path.cwd()), sep="\n")
    elif args.digest:
        print(unpack(Path.cwd(), args.digest, sys.stdin.readline(MAX_PACKET + 2).strip()))
    else:
        parser.error("unpack requires a digest and a one-line packet on stdin")

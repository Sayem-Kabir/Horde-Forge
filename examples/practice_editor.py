"""Run the Linux sandbox's bundled patch editor without installing anything."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def patch(text, folder):
    codex = shutil.which("codex")
    if not codex:
        raise SystemExit("Codex missing")
    subprocess.run(["apply_patch"], executable=codex, input=text,
                   text=True, cwd=folder, timeout=10, check=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--apply"]:
        patch(sys.stdin.read(), Path.cwd())
    elif not sys.argv[1:]:
        with tempfile.TemporaryDirectory(dir=".") as temp:
            patch("*** Begin Patch\n*** Add File: probe.txt\n+ok\n*** End Patch\n", temp)
            if (Path(temp) / "probe.txt").read_text().strip() != "ok":
                raise SystemExit("Patch failed")
        print("Editor ready. Pipe a patch into python3 practice_editor.py --apply")
    else:
        raise SystemExit("Expected --apply or no arguments")

"""Read BAND templates without waking any agents or sending messages."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tomllib

ROOT = Path(__file__).resolve().parents[1]
LOCAL = Path(os.environ["LOCALAPPDATA"])
BAND = LOCAL / "Band/band.exe"
OFF = {"TaskCreate", "TaskUpdate", "SharedTaskCreate", "SharedTaskUpdate", "ProgressReport"}


def verify(role, template, phase="phase0"):
    seat = LOCAL / "HordeForge" / phase / "seats" / role
    if not Path(template["spawn_cwd"]).samefile(seat):
        raise ValueError(f"{role}: wrong workspace")
    if template["transport"] != "codex-app-server" or not template["sandbox"]["enabled"]:
        raise ValueError(f"{role}: expected sandboxed Codex")
    if template["thread"]["approval_policy"] != "never":
        raise ValueError(f"{role}: review unattended approvals")
    args = template["spawn_args"]
    if len(args) != 2 or args[0] != "-c":
        raise ValueError(f"{role}: unexpected Codex arguments")
    gateway = tomllib.loads(args[1])["mcp_servers"]["mcp-gateway"]
    if set(gateway["disabled_tools"]) != OFF or len(gateway) != 1:
        raise ValueError(f"{role}: unexpected task tool configuration")
    files = {"AGENTS.md": ROOT / "mandates" / f"{role}.md",
             "practice_editor.py": ROOT / "examples/practice_editor.py"}
    if phase in ("phase5","phase5/p06","phase5/p07"):
        files["job.md"] = LOCAL / "HordeForge/phase1/official/challenges/toy/spec/stage-1.md"
        if role != "boss":
            files["packet.py"] = ROOT / "examples/toy_packet.py"
        if template["thread"]["model"] != "gpt-6.3-astra" or template["thread"]["reasoning_effort"] != "low":
            raise ValueError("Practice settings drift")
    elif role != "boss":
        files["practice_snapshot.py"] = ROOT / "examples/practice_snapshot.py"
    for name, original in files.items():
        if (seat / name).read_bytes() != original.read_bytes():
            raise ValueError(f"{role}: changed {name}")
    print(role, "template and files match", hashlib.sha256(files["AGENTS.md"].read_bytes()).hexdigest())


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase",choices=["phase0","phase5","phase5/p06","phase5/p07"],default="phase0")
    args = parser.parse_args()
    for role in ("boss", "generator_a", "discriminator_a"):
        output = subprocess.check_output(
            [BAND, "runtime", "template", "show", "--session", f"hf-practice-{role}",
             "--json", "--reveal"], timeout=15)
        verify(role, json.loads(output)["template"], args.phase)
    print("Saved templates only. Live room tool availability remains unverified.")

"""Read-only preflight for P05 through P07. No agent, message, workspace or recording changes."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from hordeforge.kernel import verify

LOCAL=Path(os.environ["LOCALAPPDATA"])
ROOT=LOCAL/"HordeForge"
BAND=LOCAL/"Band/band.exe"
ROLES=("boss","generator_a","discriminator_a")
PREFIX="HordeForge H3 - Private Practice "
NAME=PREFIX+"05"


def band(*args):
    return subprocess.check_output([BAND,*args],text=True,encoding="utf-8",timeout=30)


def room_id(listing, run="05"):
    matches=[]
    for line in listing.splitlines():
        match=re.fullmatch(r"([0-9a-f-]{36})\s+(.+)",line.strip())
        if match and match[2].strip()==PREFIX+run:
            matches.append(match[1])
    if len(matches)!=1:
        raise ValueError(f"Expected one P{run} owner room, found {len(matches)}")
    return matches[0]


def check_seats(run="05"):
    phase = f"phase5/p{run}" if run in ("06","07") else "phase5"
    verify(ROOT/"phase1/official")
    subprocess.run([sys.executable,"tools/check_h3.py","--phase",phase],check=True)
    for role in ROLES:
        session="hf-practice-"+role
        access=band("agent","access","show","--session",session)
        for key in ("create_chats","manage_chat_agents","manage_chat_people","send_as_owner",
                    "integrations","manage_agent_runtimes","credentials","sharing"):
            if not re.search("^"+key+r": off\b",access,re.M):
                raise ValueError("Unexpected grant on "+role)
        seat=ROOT/phase/"seats"/role
        expected={"job.md","AGENTS.md","practice_editor.py"}
        if role!="boss":
            expected.add("packet.py")
        if role=="generator_a":
            expected.update({"app.py","Dockerfile","passwords.py","RUN.md"})
            for name in ("app.py","Dockerfile","passwords.py"):
                if (seat/name).read_bytes()!=(ROOT/"phase1/official/scaffold"/name).read_bytes():
                    raise ValueError("Scaffold drift")
        if {f.name for f in seat.iterdir()}!=expected:
            raise ValueError("Not a clean workspace: "+role)
        if seat.is_symlink() or seat.is_junction() or any(
                f.is_symlink() or not f.is_file() or f.stat().st_nlink!=1 for f in seat.iterdir()):
            raise ValueError("Unapproved workspace link")
    print("PASS seat scope, access and organizer scaffold")


def check_room(run="05"):
    room=room_id(band("room","list"),run)
    rows=band("room","participants",room).splitlines()
    agents={line.split()[0].split("/")[-1] for line in rows if "(Agent;" in line}
    if (len(rows)!=4 or agents!={"hf-boss","hf-generator-a","hf-discriminator-a"} or
        sum("[owner]" in line and "(User;" in line for line in rows)!=1):
        raise ValueError("Unexpected practice roster")
    history=json.loads(band("room","messages",room,"--json"))
    if history["has_more"] or any(m["message_type"]!="participant" or m["chat_id"]!=room for m in history["messages"]):
        raise ValueError("Room is not fresh")
    print("PASS room and roles. Verify identities, empty transcript and footage before posting.")


def check_sandbox():
    status=subprocess.run([BAND,"runtime","sandbox-support"],text=True,encoding="utf-8",
                          capture_output=True,timeout=30)
    if status.returncode or not json.loads(status.stdout)["usable"]:
        raise ValueError("BAND sandbox-support failed")
    print("PASS BAND sandbox support")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--run", choices=("05","06","07"), default="05")
    run=parser.parse_args().run
    failed=False
    for check in (check_seats,check_room,check_sandbox):
        try:
            if check is check_sandbox:
                check()
            else:
                check(run)
        except (ValueError,OSError,subprocess.SubprocessError) as error:
            failed=True
            print("BLOCKED",check.__name__,str(error)[:150])
    raise SystemExit(int(failed))

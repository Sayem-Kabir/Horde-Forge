"""Private rehearsal evidence check. Never promotes a practice run to a submission."""
from hashlib import file_digest
import json
from zipfile import ZipFile, BadZipFile

from .integration import tree_digest


def digest(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size==0:
        raise ValueError("Missing or linked artifact")
    with path.open("rb") as stream:
        return file_digest(stream,"sha256").hexdigest()


def audit(folder, trusted):
    """Compare local copies with controller-retained expectations outside the package."""
    errors = []
    for key in ("room.json","recording.mkv","service.zip","report.json"):
        try:
            if digest(folder/key)!=trusted["hashes"][key]:
                errors.append(key)
        except (ValueError,OSError,KeyError):
            errors.append(key)
    if errors:
        return errors
    try:
        room = json.loads((folder/"room.json").read_bytes())
        report = json.loads((folder/"report.json").read_bytes())
        if (room["scope"]!="full" or room["filters"]["participants"] or
                set(room["filters"]["types"])!={"text","error","system"}):
            errors.append("filtered export")
        if room["room"]["id"]!=trusted["room"] or report["room"]!=trusted["room"]:
            errors.append("wrong room")
        ids=[m["id"] for m in room["messages"] if m["messageType"]=="text"]
        if not ids or ids!=trusted["messages"] or len(ids)!=len(set(ids)):
            errors.append("message lineage")
        if report["run"]!=trusted["run"] or report["result"]!="PASS":
            errors.append("release report")
        with ZipFile(folder/"service.zip") as archive:
            members=archive.infolist()
            if (not members or len(members)>32 or len(members)!=len(set(archive.namelist()))
                    or sum(m.file_size for m in members)>2**20):
                errors.append("invalid archive")
            else:
                files={m.filename:archive.read(m) for m in members}
                if tree_digest(files)!=trusted["source"] or report["source"]!=trusted["source"]:
                    errors.append("changed service tree")
    except (ValueError,TypeError,KeyError,OSError,BadZipFile,RuntimeError):
        errors.append("unreadable evidence")
    return errors


def handoffs(export, room, roster, kickoff, candidates):
    """Require a passing checker verdict for the original acceptance path."""
    return trace_handoffs(export, room, roster, kickoff, candidates, verdict="PASS")


def trace_handoffs(export, room, roster, kickoff, candidates, *, verdict):
    """Validate routing only. An unresolved trace never establishes service acceptance."""
    if verdict not in ("PASS", "UNRESOLVED"):
        raise ValueError("Unexpected verdict")
    if (export["scope"]!="full" or export["room"]["id"]!=room
            or export["filters"]["participants"]
            or set(export["filters"]["types"])!={"text","error","system"}):
        raise ValueError("Wrong room or filtered transcript")
    rows=[m for m in export["messages"] if m["messageType"]=="text"]
    if len(rows)!=7 or len({m["id"] for m in rows})!=7:
        raise ValueError("Expected one kickoff and six unique H3 handoffs")
    owner,boss,maker,checker=(roster[k] for k in ("owner","boss","generator_a","discriminator_a"))
    if len({owner,boss,maker,checker})!=4:
        raise ValueError("Non-independent roster")
    chain=[owner,boss,maker,checker,maker,checker,boss,owner]
    first,second=candidates
    if first==second or any(len(d)!=64 or any(c not in "0123456789abcdef" for c in d)
                            for d in candidates):
        raise ValueError("Unchanged or malformed candidate")
    actions=("", "ASSIGN", "REVIEW", "REPAIR", "REVIEW", verdict, "RESULT")
    for i,(r,action,ref) in enumerate(zip(rows,actions,(None,None,first,first,second,second,second),strict=True)):
        prefix=f"@[[{chain[i+1]}]] "
        body=r["content"].strip()
        if r["senderId"]!=chain[i] or not body.startswith(prefix):
            raise ValueError("Unexpected sender or recipient")
        body=body[len(prefix):]
        if i==0 and body.split()!=kickoff.split():
            raise ValueError("Kickoff drift")
        if i==6 and verdict=="UNRESOLVED" and "UNRESOLVED" not in body.upper().split():
            raise ValueError("Boss omitted unresolved outcome")
        if action and body.upper().split()[:1]!=[action]:
            raise ValueError("Unexpected handoff type")
        if ref and ref not in body:
            raise ValueError("Candidate mismatch")
    return [r["id"] for r in rows]

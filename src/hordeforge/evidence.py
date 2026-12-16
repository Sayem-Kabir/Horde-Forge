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

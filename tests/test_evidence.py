"""Synthetic T16 package. No genuine recording or competition artifact."""
import json
from zipfile import ZipFile
import pytest
from hordeforge.evidence import audit,digest
from hordeforge.integration import tree_digest


@pytest.fixture
def package(tmp_path):
    files={"app.py":b"mock"}
    source=tree_digest(files)
    room=dict(scope="full",room=dict(id="mock"),filters=dict(participants=[],types=["error","system","text"]),
              messages=[dict(id="m1",messageType="text")])
    report=dict(run="mock-1",room="mock",source=source,result="PASS")
    (tmp_path/"room.json").write_text(json.dumps(room))
    (tmp_path/"report.json").write_text(json.dumps(report))
    (tmp_path/"recording.mkv").write_bytes(b"mock recording")
    with ZipFile(tmp_path/"service.zip","w") as archive:
        archive.writestr("app.py",files["app.py"])
    trusted=dict(room="mock",run="mock-1",source=source,messages=["m1"],
                 hashes={p.name:digest(p) for p in tmp_path.iterdir()})
    assert audit(tmp_path,trusted)==[]
    return tmp_path,trusted


def test_t16_no_footage(package):
    folder, trusted=package
    (folder/"recording.mkv").unlink()
    assert audit(folder,trusted)==["recording.mkv"]


def test_t16_tree(package):
    folder,trusted=package
    with ZipFile(folder/"service.zip","w") as archive:
        archive.writestr("app.py",b"mutation")
    trusted["hashes"]["service.zip"]=digest(folder/"service.zip")
    assert audit(folder,trusted)==["changed service tree"]


@pytest.mark.parametrize("change",["filter","room","messages"])
def test_t16_room(package,change):
    folder,trusted=package
    path=folder/"room.json"
    room=json.loads(path.read_bytes())
    if change=="filter":
        room["filters"]["participants"]=["one"]
    if change=="room":
        room["room"]["id"]="other"
    if change=="messages":
        room["messages"]=[]
    path.write_text(json.dumps(room))
    trusted["hashes"]["room.json"]=digest(path)
    assert audit(folder,trusted)

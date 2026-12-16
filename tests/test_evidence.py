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


def test_mock_handoffs():
    from hordeforge.evidence import handoffs
    roster=dict(owner="o",boss="b",generator_a="g",discriminator_a="d")
    a,b="a"*64,"b"*64
    route="obgdgdbo"
    actions=["kickoff","ASSIGN","REVIEW "+a,"REPAIR "+a,"REVIEW "+b,"PASS "+b,"RESULT "+b]
    messages=[dict(messageType="text",id=str(i),senderId=route[i],
                   content=f"@[[{route[i+1]}]] {text}") for i,text in enumerate(actions)]
    data=dict(room=dict(id="mock"),scope="full",messages=messages,
              filters=dict(participants=[],types=["error","text","system"]))
    assert len(handoffs(data,"mock",roster,"kickoff",[a,b]))==7
    messages[5]["content"]="@[[b]] PASS "+a
    with pytest.raises(ValueError,match="Candidate"):
        handoffs(data,"mock",roster,"kickoff",[a,b])
    messages[5]["senderId"]="g"
    with pytest.raises(ValueError,match="sender"):
        handoffs(data,"mock",roster,"kickoff",[a,b])


def test_build_recipe_restriction():
    from tools.offline_builder import recipe
    from pathlib import Path
    fixture=Path("examples/toy-stage1/Dockerfile").read_bytes()
    assert recipe(fixture)=="fixture"
    with pytest.raises(ValueError):
        recipe(fixture+b"\nRUN unexpected")


def test_owner_room_requires_unique_match():
    from tools.preflight_p05 import room_id,NAME
    key="11111111-2222-3333-4444-555555555555"
    match=key+"  "+NAME
    assert room_id(match)==key
    for invalid in ("",match+" copy",match+"\n"+match,match.replace("05","04")):
        with pytest.raises(ValueError):
            room_id(invalid)


def test_t16_replaced_video(package):
    folder,trusted=package
    (folder/"recording.mkv").write_bytes(b"other run")
    assert audit(folder,trusted)==["recording.mkv"]


def test_t16_wrong_run(package):
    folder,trusted=package
    path=folder/"report.json"
    report=json.loads(path.read_bytes())
    report["run"]="other"
    path.write_text(json.dumps(report))
    trusted["hashes"]["report.json"]=digest(path)
    assert audit(folder,trusted)==["release report"]

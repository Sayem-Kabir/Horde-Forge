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


def test_p06_preflight_rejects_prior_activity(monkeypatch):
    from tools import preflight_p05 as pre
    key="11111111-2222-3333-4444-555555555555"
    roster="me [owner] (User; id=1)\n"+"\n".join(
        f"me/hf-{name} (Agent; id={i})" for i,name in enumerate(("boss","generator-a","discriminator-a"),2))
    history=dict(has_more=False,messages=[dict(chat_id=key,message_type="participant")])
    def band(_,command,*args):
        return {"list":key+"  "+pre.PREFIX+"06","participants":roster,"messages":json.dumps(history)}[command]
    monkeypatch.setattr(pre,"band",band)
    pre.check_room("06")
    with pytest.raises(ValueError):
        pre.check_room("05")
    history["has_more"]=True
    with pytest.raises(ValueError):
        pre.check_room("06")
    history["has_more"]=False
    history["messages"][0]["message_type"]="text"
    with pytest.raises(ValueError):
        pre.check_room("06")


@pytest.mark.parametrize("run", ["06","07"])
def test_toy_relay(tmp_path,run):
    import base64, hashlib
    from tools.practice_transfer import forward
    sender=tmp_path/"seats/generator_a"
    receiver=tmp_path/"seats/discriminator_a"
    for seat in (sender,receiver):
        seat.mkdir(parents=True)
    data=b"mock"*1000
    packet=hashlib.sha256(data).hexdigest().encode()+b"\n"+base64.b64encode(data)
    for i in (1,2):
        name=f"p{run}-candidate-{i}.txt"
        (sender/name).write_bytes(packet)
        assert forward(tmp_path,i,run)
        assert (receiver/name).read_bytes()==(tmp_path/f"practice-{run}"/name).read_bytes()==packet
        with pytest.raises(FileExistsError):
            forward(tmp_path,i,run)
    with pytest.raises(ValueError):
        forward(tmp_path,3,run)


@pytest.mark.parametrize("run", ["06","07"])
def test_toy_packet_binding(tmp_path,run):
    from examples.toy_packet import pack, FILES
    from tools.verify_p06 import reconcile
    source = tmp_path/"seats/generator_a"
    receiver = tmp_path/"seats/discriminator_a"
    archive = tmp_path/f"practice-{run}"
    baseline = tmp_path/"scaffold"
    for folder in (source, receiver, archive, baseline):
        folder.mkdir(parents=True)
    for name in FILES:
        for folder in (source, baseline):
            (folder/name).write_bytes(b"mock")
    refs = []
    for i in (1, 2):
        if i == 2:
            (source/"app.py").write_bytes(b"mock repair")
        ref, data = pack(source)
        refs.append(ref)
        for folder in (source, receiver, archive):
            (folder/f"p{run}-candidate-{i}.txt").write_text(ref+"\n"+data)
    a, b = refs
    route = "obgdgdbo"
    actions = ["kickoff", "ASSIGN", "REVIEW "+a, "REPAIR "+a, "REVIEW "+b, "PASS "+b, "RESULT "+b]
    messages = [dict(messageType="text", id=str(i), senderId=route[i],
                     content=f"@[[{route[i+1]}]] {text}") for i, text in enumerate(actions)]
    data = dict(room=dict(id="mock"), scope="full", messages=messages,
                filters=dict(participants=[], types=["error","text","system"]))
    (tmp_path/"room.json").write_text(json.dumps(data))
    (tmp_path/"kickoff.txt").write_text("kickoff")
    roster = dict(owner="o", boss="b", generator_a="g", discriminator_a="d")
    _, files, ids = reconcile(tmp_path, baseline, "mock", roster, run)
    assert files["app.py"] == b"mock repair" and len(ids) == 7
    (receiver/f"p{run}-candidate-2.txt").write_text("changed")
    with pytest.raises(ValueError, match="Seat packet drift"):
        reconcile(tmp_path, baseline, "mock", roster, run)


def test_unresolved_routing_is_not_checker_acceptance():
    from hordeforge.evidence import handoffs, trace_handoffs
    from hordeforge.replay import replay_events
    from uuid import uuid4
    a, b = "a"*64, "b"*64
    actors = dict(o="Owner", b="HF Boss", g="HF Generator A", d="HF Discriminator A")
    route = "obgdgdbo"
    actions = ["kickoff", "ASSIGN", "REVIEW SHA256 "+a, "REPAIR SHA256 "+a,
               "REVIEW SHA256 "+b, "UNRESOLVED SHA256 "+b, "RESULT UNRESOLVED SHA256 "+b]
    rows = [dict(messageType="text", id=str(uuid4()), senderId=route[i],
                 senderName=actors[route[i]], insertedAt="2026-12-16T12:00:00Z",
                 content=f"@[[{route[i+1]}]] {text}") for i,text in enumerate(actions)]
    data = dict(room=dict(id="mock"), scope="full", messages=rows,
                filters=dict(participants=[], types=["error","text","system"]))
    args = (data,"mock",dict(owner="o",boss="b",generator_a="g",discriminator_a="d"),"kickoff",[a,b])
    with pytest.raises(ValueError):
        handoffs(*args)
    assert trace_handoffs(*args,verdict="UNRESOLVED")==[r["id"] for r in rows]
    events = replay_events(rows[1:],a,b)
    assert [e.action for e in events[-2:]] == ["Unresolved","Reported unresolved"]
    rows[-1]["content"] = "@[[o]] RESULT PASS SHA256 "+b
    with pytest.raises(ValueError):
        trace_handoffs(*args,verdict="UNRESOLVED")

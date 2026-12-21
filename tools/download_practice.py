"""Read-only, unfiltered BAND CLI download. Preserve raw pages privately."""
from pathlib import Path
import argparse
import json
import os
import subprocess
from uuid import UUID

from hordeforge.kernel import sha


def fetch(band,room):
    pages=[]
    cursor=None
    seen=set()
    messages={}
    while True:
        args=[band,"room","messages",room,"--json"]
        if cursor:
            args.extend(["--cursor",cursor])
        raw=subprocess.check_output(args,timeout=30)
        page=json.loads(raw)
        pages.append(raw)
        for msg in page["messages"]:
            if msg["chat_id"]!=room or messages.get(msg["id"],msg)!=msg:
                raise ValueError("Mixed or conflicting messages")
            messages[msg["id"]]=msg
        if not page["has_more"]:
            break
        cursor=page["next_cursor"]
        if not cursor or cursor in seen:
            raise ValueError("Unresolved cursor")
        seen.add(cursor)
    return pages,sorted(messages.values(),key=lambda m:m["inserted_at"])


def download(root,band,room):
    pages,rows=fetch(band,room)
    if not rows:
        raise ValueError("Missing transcript")
    again,_rows=fetch(band,room)
    if _rows!=rows:
        raise ValueError("Room is still changing")
    folder=root/"cli-export"
    folder.mkdir()
    hashes={}
    for i,raw in enumerate(pages,1):
        name=f"page-{i}.json"
        (folder/name).write_bytes(raw)
        hashes[name]=sha(raw)
    keys={"message_type":"messageType","sender_id":"senderId","sender_name":"senderName",
          "sender_type":"senderType","inserted_at":"insertedAt","updated_at":"updatedAt"}
    normalized=[{keys.get(k,k):v for k,v in m.items()} for m in rows]
    data=dict(room=dict(id=room),scope="full",source="BAND CLI room messages (unfiltered)",
              filters=dict(participants=[],types=sorted(set(m["message_type"] for m in rows))),
              messages=normalized,pages=hashes)
    (folder/"room.json").write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")
    print("BAND CLI",len(pages),"pages",len(rows),"entries",sum(m["message_type"]=="text" for m in rows),"text")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("room",type=UUID)
    args=parser.parse_args()
    local=Path(os.environ["LOCALAPPDATA"])
    download(local/"HordeForge/phase5",local/"Band/band.exe",str(args.room))

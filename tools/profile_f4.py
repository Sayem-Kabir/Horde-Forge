"""U09 synthetic load. Test-only schema extension in an isolated loopback process."""
from contextlib import closing
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import sqlite3
import statistics
import sys
import tempfile
import threading
import time
from urllib.request import urlopen

from playwright.sync_api import sync_playwright
import psutil
from pydantic import Field
import uvicorn
from hordeforge.observer import app
from hordeforge.observer.schemas import Check

RUN="check-0000000000000000"
URL="http://127.0.0.1:8783"
COUNT=100 if "--smoke" in sys.argv else 6000
OUT=Path(os.environ["LOCALAPPDATA"])/"HordeForge/phase5/u09.json"


class Fixture(Check):
    as_of_seq: int=Field(ge=1,le=6001)
    fixture: bool=True


def row(n):
    now=datetime.now(timezone.utc)
    return Fixture(run=RUN,room="0"*36,kickoff="1"*36,job="0"*64,digest="1"*64,
        as_of_seq=n,status="Checking baseline" if n%2 else "Checking patch",utc=now,
        events=[dict(seq=i,message=str(i)*36,utc=now,actor="Boss",action="Assigned")
                for i in range(1,7)],budget=dict(cap=3,hold=1,reserved=2,spent=0,available=0)).model_dump_json()


def run(root,db):
    app.Check=Fixture
    server=uvicorn.Server(uvicorn.Config(app.create_app(root,RUN),host="127.0.0.1",port=8783,log_level="error"))
    thread=threading.Thread(target=server.run,daemon=True)
    thread.start()
    for _ in range(100):
        if server.started:break
        time.sleep(.05)
    assert server.started
    proc=psutil.Process()
    url=URL+"/api/v1/runs/"+RUN+"/snapshot"
    latency=[]
    for _ in range(30):
        start=time.perf_counter()
        raw=urlopen(url,timeout=5).read()
        latency.append((time.perf_counter()-start)*1000)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="chrome",headless=True)
        page=browser.new_page()
        page.goto(URL)
        page.wait_for_selector('#verification[data-sequence="1"]')
        assert page.locator("#mode").inner_text()=="MOCK"
        page.evaluate("""() => {
          window.observed=[]
          const v=document.querySelector('#verification')
          new MutationObserver(()=>{const n=Number(v.dataset.sequence)
            requestAnimationFrame(()=>observed.push([n,Date.now()]))})
            .observe(v,{attributes:true,attributeFilter:['data-sequence']})
        }""")
        proc.cpu_percent()
        time.sleep(5)
        idle=proc.cpu_percent()
        start=time.monotonic()
        sent={}
        rss=[]
        for i in range(2,COUNT+2):
            time.sleep(max(0,start+(i-1)/10-time.monotonic()))
            sent[i]=time.time_ns()/1e6
            with db:
                db.execute("INSERT INTO snapshots VALUES(?,?)",(i,row(i)))
                db.execute("DELETE FROM snapshots WHERE seq<=?",(i-200,))
            if (i-1)%100==0:
                rss.append(round(proc.memory_info().rss/2**20,2))
            if (i-1)%600==0:
                print(i-1,"events",rss[-1],"MiB",flush=True)
        for _ in range(100):
            if page.evaluate("observed.length")>=COUNT:break
            page.wait_for_timeout(100)
        observed=page.evaluate("observed")
        print("Observed",len(observed),"of",COUNT,"last",observed[-1:] or None,flush=True)
        assert [x[0] for x in observed]==list(sent)
        lag=[t-sent[n] for n,t in observed]
        results=dict(mode="MOCK",events=len(lag),duration=time.monotonic()-start,
            p95_next_frame_ms=statistics.quantiles(lag,n=100)[94],
            p95_snapshot_ms=statistics.quantiles(latency,n=100)[94],
            snapshot_bytes=len(raw),idle_cpu=idle,writer_and_server_cpu=proc.cpu_percent(),
            rss_mib=rss,retained=db.execute("SELECT COUNT(*) FROM snapshots").fetchone()[0])
        if COUNT==6000:OUT.write_text(json.dumps(results))
        print(results)
        browser.close()
    server.should_exit=True
    thread.join(timeout=5)


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        with closing(sqlite3.connect(root/(RUN+".sqlite"))) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("CREATE TABLE snapshots(seq INTEGER PRIMARY KEY,data TEXT)")
            with db:db.execute("INSERT INTO snapshots VALUES(1,?)",(row(1),))
            run(root,db)

"""Local practice observer overhead on deterministic SQLite writes using archived P04 data."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import statistics
import tempfile
import threading
import time
from urllib.request import urlopen

import uvicorn
from hordeforge.observer.app import create_app

ROOT=Path(os.environ["LOCALAPPDATA"])/"HordeForge"
RUN="check-28e8542e143b6d45"
URL="http://127.0.0.1:8784/api/v1/runs/"+RUN


def trial(original,observe):
    with tempfile.TemporaryDirectory() as work:
        source=Path(work)/(RUN+".sqlite")
        with closing(sqlite3.connect(source)) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("CREATE TABLE snapshots(seq INTEGER PRIMARY KEY,data TEXT)")
            with db:
                db.executemany("INSERT INTO snapshots VALUES(?,?)",original)
            samples=[]
            if observe:
                server=uvicorn.Server(uvicorn.Config(create_app(Path(work),RUN),host="127.0.0.1",
                                                    port=8784,log_level="error"))
                thread=threading.Thread(target=server.run,daemon=True)
                thread.start()
                for _ in range(100):
                    if server.started:break
                    time.sleep(.05)
                assert server.started
                def read():
                    while not server.should_exit:
                        start=time.perf_counter()
                        with urlopen(URL+"/snapshot",timeout=3) as reply:
                            assert json.load(reply)["run"]==RUN
                        samples.append(1000*(time.perf_counter()-start))
                        time.sleep(.1)
                reader=threading.Thread(target=read,daemon=True)
                reader.start()
            start=time.perf_counter()
            for n in range(1200):
                with db:
                    db.execute("UPDATE snapshots SET data=? WHERE seq=4",(original[-1][1],))
                    db.execute("INSERT OR REPLACE INTO snapshots VALUES(?,?)",original[n%4])
                time.sleep(.003)
            elapsed=time.perf_counter()-start
            if observe:
                server.should_exit=True
                reader.join(4)
                thread.join(4)
                assert len(samples)>10
            return elapsed,samples


if __name__=="__main__":
    path=ROOT/"phase1/projection"/(RUN+".sqlite")
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT seq,data FROM snapshots ORDER BY seq").fetchall()
    assert len(rows)==4
    timings={True:[],False:[]}
    reads=[]
    for mode in [False,True,True,False]:
        duration,requests=trial(rows,mode)
        timings[mode].append(duration)
        reads+=requests
    result=dict(source="P04 archive / local writes",seconds=timings,
        overhead_pct=100*(sum(timings[True])/sum(timings[False])-1),
        snapshot_p95_ms=statistics.quantiles(reads,n=100)[94],samples=len(reads))
    (ROOT/"phase5/overhead.json").write_text(json.dumps(result))
    print(result)

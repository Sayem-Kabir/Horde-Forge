import asyncio
import re
import sqlite3
from contextlib import closing
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response, StreamingResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .schemas import RUN, Snapshot, Replay, Check, Release

STATIC = Path(__file__).parent / "static"


def create_app(public, run, *, archive_root=None, sample=None, studio=False):
    pattern = r"^replay-[0-9a-f]{16}$" if run and run.startswith("replay-") else RUN
    checking = bool(run and run.startswith("check-"))
    releasing = bool(run and run.startswith("release-"))
    if releasing:
        pattern = r"^release-[0-9a-f]{16}$"
    if checking:
        pattern = r"^check-[a-f0-9]{16}$"
    if run is not None and not re.fullmatch(pattern, run):
        raise ValueError("Invalid run")
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])

    @app.middleware("http")
    async def protect(request: Request, call_next):
        if request.method not in ("GET", "HEAD"):
            return JSONResponse({"detail":"Read only"}, status_code=405)
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'; object-src 'none'"
        response.headers["Cache-Control"] = "no-store"
        return response

    def read(key, after=None):
        if not re.fullmatch(pattern, key):
            raise HTTPException(422, "Invalid run")
        if key != run:
            raise HTTPException(404, "Unknown run")
        replay = key.startswith("replay-")
        if after is not None and not (replay or checking):
            raise HTTPException(404, "No replay")
        try:
            uri = (public / f"{run}.sqlite").absolute().as_uri()
            with closing(sqlite3.connect(uri + "?mode=ro", uri=True, timeout=.2)) as db:
                if after is None:
                    rows = db.execute("SELECT seq,data FROM snapshots ORDER BY seq DESC LIMIT 1").fetchall()
                else:
                    rows = db.execute("SELECT seq,data FROM snapshots WHERE seq>? ORDER BY seq LIMIT 100",
                                      (after,)).fetchall()
            items = []
            for seq, payload in rows:
                item = (Check if checking else Replay if replay else Snapshot).model_validate_json(payload)
                if item.run != key or item.as_of_seq != seq:
                    raise ValueError()
                if replay and [e.seq for e in item.events] != list(range(1, seq+1)):
                    raise ValueError()
                if after is not None and seq != after + len(items) + 1:
                    raise ValueError()
                items.append(item)
            if items or after == 6 or (checking and after is not None):
                return items
        except (sqlite3.Error, ValueError):
            pass
        raise HTTPException(503, "Projection unavailable")

    @app.get("/api/v1/runs/{key}/snapshot")
    def snapshot(key: str):
        if releasing:
            if key != run:
                raise HTTPException(404, "Unknown release")
            try:
                view = Release.model_validate_json((public/(run+".json")).read_bytes())
                if view.run==run:
                    return view
            except (ValueError,OSError):
                pass
            raise HTTPException(503,"Unavailable")
        return read(key)[0]

    slots = asyncio.Semaphore(3)

    @app.get("/api/v1/runs/{key}/stream")
    async def stream(key: str, request: Request, after: int = 0):
        if not checking or key != run:
            raise HTTPException(404, "Unknown check")
        try:
            cursor = int(request.headers.get("last-event-id", after))
        except ValueError:
            raise HTTPException(422, "Invalid cursor")
        latest = (await asyncio.to_thread(read, key))[0]
        if not 0 <= cursor <= latest.as_of_seq:
            raise HTTPException(409, "Refresh snapshot")
        if slots.locked():
            raise HTTPException(429, "Observer busy")
        await slots.acquire()

        async def watch(position):
            try:
                tick = 0
                while True:
                    try:
                        rows = await asyncio.to_thread(read, key, position)
                    except HTTPException:
                        yield "event: reset\ndata: {}\n\n"
                        return
                    for row in rows:
                        position = row.as_of_seq
                        yield f"id: {position}\ndata: {row.model_dump_json()}\n\n"
                    if tick % 20 == 0:
                        yield ": heartbeat\nevent: heartbeat\ndata: {}\n\n"
                    tick += 1
                    await asyncio.sleep(.75)
            finally:
                slots.release()
        return StreamingResponse(watch(cursor), media_type="text/event-stream")

    @app.get("/api/v1/runs/{key}/events")
    def events(key: str, after: int = 0, limit: int = 50):
        if checking:
            if not 1 <= limit <= 200 or after < 0:
                raise HTTPException(422, "Invalid page")
            latest = read(key)[0]
            if after > latest.as_of_seq:
                raise HTTPException(409, "Refresh snapshot")
            rows = read(key, after)[:limit]
            return dict(events=rows, earliest=1, next_cursor=rows[-1].as_of_seq if rows else after)
        # A finite export has no future events or heartbeats.
        if not 0 <= after <= 6:
            raise HTTPException(409, "Refresh snapshot")
        items = read(key, after)
        body = "".join(f"id: {item.as_of_seq}\ndata: {item.model_dump_json()}\n\n" for item in items)
        return Response(body, media_type="text/event-stream")

    @app.get("/run.json")
    def identity():
        return {"run":run, "studio":True} if studio and run is None else {"run":run}

    @app.get("/")
    def home():
        return FileResponse(STATIC / ("index.html" if run else "story.html"))

    @app.get("/workshop")
    def story():
        return FileResponse(STATIC / "story.html")

    if run is None and archive_root is not None:
        from .workshop import register
        register(app, archive_root, sample)

    @app.get("/control")
    def control():
        return FileResponse(STATIC / "index.html")

    @app.get("/{asset}")
    def assets(asset: str):
        if asset not in ("app.js", "styles.css", "forge.svg", "story.css", "story.js", "landscape.js"):
            raise HTTPException(404)
        return FileResponse(STATIC / asset)
    return app


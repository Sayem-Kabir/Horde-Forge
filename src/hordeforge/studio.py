"""Private, local project builder. Separate from the read-only run observer."""
import asyncio
import io
import json
import os
import re
from pathlib import Path
import secrets
import sys
import zipfile

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, Response
from playwright.async_api import async_playwright
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

HERE = Path(__file__).parent
ART = HERE / "observer/static"
MODEL = Path(os.getenv("LOCALAPPDATA", Path.home())) / "HordeForge/phase7/model-env/Scripts/python.exe"
COLORS = dict(purple="#6143c5", green="#09745a", blue="#2155ba", orange="#b34812",
              pink="#b3226a", black="#212134")


class Task(BaseModel):
    task: str = Field(min_length=3, max_length=400)


def project(config):
    # No model-authored scripts or HTML. Escape script terminators even inside JSON.
    data = json.dumps(config).replace("<", "\\u003c")
    return (HERE / "project.html").read_text(encoding="utf-8").replace("__CONFIG__", data)


def review(config, task):
    fixes = {}
    groups = list({x.strip().casefold():x.strip() for x in config["categories"] if x.strip()}.values())
    if len(groups) != 3 or groups != config["categories"]:
        fixes["categories"] = list(dict.fromkeys(groups + ["Other", "Personal", "Work"]))[:3]
    for key in ("entry", "title"):
        if not config[key].strip():
            fixes[key] = "entry" if key == "entry" else "My project"
    for name, color in COLORS.items():
        if re.search(rf"\b{name}\b", task.lower()) and config["color"] != color:
            fixes["color"] = color
    if config["type"] == "money":
        for unit, names in {"EUR":["euro","€"], "USD":["usd","dollar","$"],
                            "HUF":["huf","forint"], "GBP":["gbp","£"]}.items():
            if any(re.search(r"(?<!\w)" + re.escape(name) + r"s?(?!\w)", task.lower())
                   for name in names+[unit.lower()]):
                if config["unit"] != unit:
                    fixes["unit"] = unit
                break
    return fixes


async def check(html, kind):
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel="chrome")
        try:
            page = await browser.new_page(offline=True)
            page.set_default_timeout(4000)
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            await page.set_content(html)
            await page.fill("#text", "Sample entry")
            if kind in ("money", "log"):
                await page.fill("#amount", "14.50")
            await page.click("#add")
            await page.wait_for_selector("article")
            if kind in ("money", "log") and "14.5" not in await page.inner_text("#total"):
                raise ValueError("Total")
            if kind == "checklist":
                await page.check("article input")
                if "1 / 1" not in await page.inner_text("#total"):
                    raise ValueError("Completion")
            await page.fill("#search", "absent")
            if await page.locator("article").count():
                raise ValueError("Search")
            await page.fill("#search", "")
            await page.click("article .remove")
            if errors or await page.locator("article").count():
                raise ValueError("Delete")
        finally:
            await browser.close()


async def build(job, task):
    def event(role, text):
        job["events"].append({"role": role, "text": text})

    proc = None
    try:
        event("Planner", "Reading your task with the local AI model…")
        async with asyncio.timeout(180):
            proc = await asyncio.create_subprocess_exec(
                str(MODEL), str(HERE / "designer.py"), stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL,
                creationflags=0x08000000 if sys.platform=="win32" else 0)
            proc.stdin.write((json.dumps(task)+"\n").encode())
            await proc.stdin.drain()
            proc.stdin.close()
            plan = json.loads(await proc.stdout.readline())
            if plan["type"] == "unsupported":
                event("Planner", "Try a single-user expense tracker, checklist, number log or notebook.")
                job["state"] = "unsupported"
                return
            event("Planner", f'Project selected · {plan["title"]}')
            event("Builder", "Choosing categories, units and colors…")
            design = json.loads(await proc.stdout.readline())
            if await proc.wait():
                raise ValueError()
            config = dict(plan, **design, id=job["id"], color=COLORS[design["theme"]])
            html = project(config)
            event("Builder", "Built the entry form, filters and saved list.")
            event("Checker", "Checking the design and trying the app in Chrome…")
            fixes = review(config, task)
            if fixes:
                fields = ", ".join(fixes)
                event("Checker", "Changes needed · "+fields)
                config.update(fixes)
                html = project(config)
                event("Builder", "Corrected "+fields+".")
                event("Checker", "Testing the repaired app…")
                if review(config, task):
                    raise ValueError()
            await check(html, config["type"])
            event("Checker", "Added, searched for and deleted a test entry successfully.")
            job.update(state="ready", html=html, title=plan["title"])
    except asyncio.CancelledError:
        job["state"] = "cancelled"
        raise
    except Exception:
        role = job["events"][-1]["role"]
        event(role, "Browser check failed. Check Chrome and retry." if role=="Checker"
              else "Local build failed. Check the model setup and try a shorter task.")
        job["state"] = "failed"
    finally:
        if proc and proc.returncode is None:
            proc.kill()
            await proc.wait()


def create_studio():
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost","127.0.0.1"])
    jobs = {}

    @app.middleware("http")
    async def local(request: Request, call_next):
        if request.method != "GET":
            if (request.headers.get("origin") != "http://" + request.headers.get("host","")
                    or request.headers.get("x-workshop") != "local"):
                return Response(status_code=403)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; frame-src 'self'; frame-ancestors 'none'; "
            "style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; object-src 'none'")
        return response

    @app.get("/")
    def home():
        return FileResponse(HERE / "studio.html")

    @app.get("/assets/{name}")
    def assets(name: str):
        if name not in ("landscape.js","story.css","forge.svg"):
            raise HTTPException(404)
        return FileResponse(ART / name)

    def lookup(key):
        if key not in jobs:
            raise HTTPException(404)
        return jobs[key]

    @app.post("/jobs", status_code=202)
    async def start(data: Task):
        if len(data.task.strip()) < 3:
            raise HTTPException(422)
        if any(not j["worker"].done() for j in jobs.values()):
            raise HTTPException(409)
        if len(jobs) >= 20:
            del jobs[next(iter(jobs))]
        key = secrets.token_hex(16)
        job = dict(id=key, state="building", events=[])
        jobs[key] = job
        job["worker"] = asyncio.create_task(build(job, data.task.strip()))
        return {"id": key}

    @app.get("/jobs/{key}")
    async def status(key: str):
        job = lookup(key)
        return {k:job[k] for k in ("id","events","state","title","html") if k in job}

    @app.delete("/jobs/{key}")
    async def cancel(key: str):
        job = lookup(key)
        if job["state"]=="building":
            job["state"]="cancelled"
            job["worker"].cancel()
        return Response(status_code=204)

    @app.get("/jobs/{key}/download")
    async def download(key: str):
        job = lookup(key)
        if job["state"]!="ready":
            raise HTTPException(409)
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("index.html", job["html"])
            z.writestr("README.txt", "Extract the ZIP and open index.html in your browser. "
                       "Records stay in that browser. Clearing site data may erase them.")
        return Response(stream.getvalue(), media_type="application/zip",
                        headers={"Content-Disposition":"attachment; filename=My-project.zip"})

    return app


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_studio(), host="127.0.0.1", port=8795, access_log=False)

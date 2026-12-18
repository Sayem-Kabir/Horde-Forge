"""Run the workshop against two disposable before/after billing examples."""
import argparse
import http.client
import json
import os
import subprocess
import time
from contextlib import ExitStack
from pathlib import Path

import uvicorn

from hordeforge.observer.app import create_app
from hordeforge.observer.workshop import REVISION, archive, billing


def docker(*args):
    return subprocess.check_output(["docker", *args], text=True, timeout=30).strip()


def instance(stack):
    container = docker("run", "--pull=never", "--rm", "-d", "--memory=512m",
                       "--cpus=1", "-e", "PORT=8080", "-p", "127.0.0.1::8080",
                       "hf-stage1:" + REVISION)
    stack.callback(docker, "stop", "-t", "1", container)
    port = int(docker("port", container, "8080/tcp").split(":")[-1])
    number = 0

    def request(path, data=None, token="ops"):
        nonlocal number
        number += 1
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=1)
        try:
            headers = {"Authorization": "Bearer demo-" + token, "Content-Type": "application/json",
                       "Idempotency-Key": f"example-{number}"}
            conn.request("GET" if data is None else "POST", path,
                         None if data is None else json.dumps(data), headers)
            response = conn.getresponse()
            if response.status not in (200, 201, 204):
                raise ValueError(f"{path} returned {response.status}")
            return json.loads(response.read() or b"null")
        finally:
            conn.close()

    for attempt in range(40):
        try:
            request("/health")
            break
        except (OSError, http.client.HTTPException):
            if attempt == 39:
                raise
            time.sleep(.2)

    request("/_test/reset", {
        "teams": [{"team_id": "ops", "token": "demo-team"}],
        "deployments": [{"deployment_id": "billing", "team_id": "ops",
                         "criticality": 3, "windows": [0, 1]}],
        "feed_token": "demo-feed", "ops_token": "demo-ops", "scanner_token": "demo-scan"})
    for version in ("1.0.0", "1.10.0"):
        request("/releases", {"package": "lib", "version": version, "day": 0}, "feed")
    scan(request, 0, "1.0.0")
    request("/advisories", {"advisory_id": "ADV-7", "day": 1, "package": "lib",
                            "severity": 90, "likelihood": 0,
                            "ranges": [{"introduced": None, "fixed": "1.10.0"}]}, "feed")
    return request


def scan(request, day, version):
    request("/deployments/billing/scans", {"day": day, "packages": [
        {"package": "lib", "version": version}]}, "scan")


def showcase(root, sample=None):
    # Keep the optional local builder outside the observer's read-only API.
    from starlette.applications import Starlette
    from starlette.routing import Mount
    from hordeforge.studio import create_studio

    observer = create_app(root / "phase1/projection", None, archive_root=root / "phase7",
                          sample=sample, studio=True)
    return Starlette(routes=[Mount("/studio", app=create_studio()), Mount("/", app=observer)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8794)
    parser.add_argument("--studio", action="store_true", help="Include the separate local app builder")
    parser.add_argument("--recorded", action="store_true", help="Use the captured billing sample without Docker")
    args = parser.parse_args()
    root = Path(os.getenv("LOCALAPPDATA", Path.home())) / "HordeForge"
    archive(root / "phase7")
    with ExitStack() as stack:
        sample = None
        if not args.recorded:
            before = instance(stack)
            after = instance(stack)
            plan = before("/plans", {"day": 8, "slots": 1})
            scan(after, 8, plan["plan"]["upgrades"][0]["version"])

            def sample():
                return before("/exposures"), plan, after("/summary")

            billing(*sample(), connected=True)
        app = showcase(root, sample) if args.studio else create_app(
            root / "phase1/projection", None, archive_root=root / "phase7", sample=sample)
        uvicorn.run(app, host="127.0.0.1", port=args.port, access_log=False)


if __name__ == "__main__":
    main()

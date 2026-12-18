"""Narrow, read-only view of the archived Exposure run and billing example."""
import hashlib
import json
from datetime import datetime
from http.client import HTTPException as TransportError

from fastapi import HTTPException
from pydantic import AwareDatetime, BaseModel, Field

REVISION = "62422be84475115fa9791a8419c5055b815ded12"
EVENTS = ("dispatch", "assignment", "first review request", "repair request",
          "second review request", "checker pass", "boss pass")


class Archive(BaseModel):
    times: list[AwareDatetime]
    revision: str
    passed: int = Field(ge=0)
    total: int = Field(gt=0)
    probe_failed: bool


class Billing(BaseModel):
    current: str = Field(pattern=r"^\d+\.\d+\.\d+$", max_length=32)
    upgrade: str = Field(pattern=r"^\d+\.\d+\.\d+$", max_length=32)
    remaining: int = Field(ge=0)
    connected: bool


def archive(root):
    manifest = json.loads((root / "package/evidence/manifest.json").read_bytes())
    raw = (root / "clone-check/stage-1/report.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != manifest["clone_check"]["report_sha256"]:
        raise ValueError()
    report = json.loads(raw)
    events = manifest["events"]
    if not (report["revision"] == manifest["revision"] == REVISION
            and report["track"] == manifest["track"] == "exposure"
            and report["mode"] == "isolated" and report["state"] == "completed"
            and tuple(e["event"] for e in events) == EVENTS):
        raise ValueError()
    times = [datetime.fromisoformat(e["utc"]) for e in events]
    checks = report["checks"]["1"]
    if (times != sorted(times) or len(set(times)) != len(times)
            or not (checks["passed"] == checks["collected"] == manifest["public_passed"] == 8)
            or report["stages"].get("1") != "pass"):
        raise ValueError()
    return Archive(times=times, revision=REVISION, passed=checks["passed"],
                   total=checks["collected"], probe_failed=report["probe"]["status"] == "fail")


def billing(before, plan, after, connected):
    risk = before["exposures"][0]
    choice = plan["plan"]["upgrades"][0]
    if risk["deployment_id"] != "billing" or choice["deployment_id"] != "billing":
        raise ValueError()
    return Billing(current=risk["version"], upgrade=choice["version"],
                   remaining=after["open_exposures"], connected=connected)


def register(app, root, sample):
    @app.get("/api/v1/workshop")
    def workshop() -> Archive:
        try:
            return archive(root)
        except (OSError, ValueError, TypeError, IndexError, KeyError, AttributeError):
            raise HTTPException(503, "Verified run unavailable") from None

    @app.get("/api/v1/workshop/billing")
    def example() -> Billing:
        try:
            if sample:
                return billing(*sample(), connected=True)
            data = json.loads((root / "work/422.json").read_bytes())
            return billing(*(data[i]["response"] for i in (5, 6, 9)), connected=False)
        except (OSError, TransportError, ValueError, TypeError, IndexError, KeyError):
            raise HTTPException(503, "Billing sample unavailable") from None

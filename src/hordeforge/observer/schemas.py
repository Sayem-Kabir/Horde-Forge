from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, AwareDatetime

RUN = r"^(mock|preflight)-[0-9a-f]{16}$"


class Snapshot(BaseModel):
    model_config = ConfigDict(extra="forbid")
    v: Literal[1] = 1
    run: str = Field(pattern=RUN)
    mode: Literal["mock", "preflight"]
    track: Literal["toy", "exposure"]
    profile: Literal["H3"] = "H3"
    phase: Literal["PREFLIGHT"] = "PREFLIGHT"
    stage: Literal[1] = 1
    as_of_seq: Literal[1] = 1
    event: Literal["inputs.captured"] = "inputs.captured"
    digest: str = Field(pattern="^[0-9a-f]{64}$")
    utc: AwareDatetime


class Handoff(BaseModel):
    model_config = ConfigDict(extra="forbid")
    seq: int = Field(ge=1, le=6)
    message: str = Field(pattern=r"^[a-f0-9-]{36}$")
    utc: AwareDatetime
    action: Literal["Assigned", "Submitted", "Repair requested", "Resubmitted", "Passed", "Unresolved", "Reported", "Reported unresolved"]
    actor: Literal["Boss", "Generator A", "Discriminator A"]
    candidate: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")


class Replay(BaseModel):
    model_config = ConfigDict(extra="forbid")
    v: Literal[1] = 1
    run: str = Field(pattern=r"^replay-[0-9a-f]{16}$")
    mode: Literal["replay"] = "replay"
    practice: str | None = Field(default=None, pattern=r"^P[0-9]{2}$")
    offline_passed: Literal[True] | None = None
    room: str = Field(pattern=r"^[a-f0-9-]{36}$")
    digest: str = Field(pattern=r"^[0-9a-f]{64}$")
    as_of_seq: int = Field(ge=1, le=6)
    events: list[Handoff] = Field(min_length=1, max_length=6)

class CheckBudget(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cap: int = Field(ge=0)
    hold: int = Field(ge=0)
    spent: int = Field(ge=0)
    reserved: int = Field(ge=0)
    available: int


Verdict = Literal["VERIFIED","FAILED","INVALID_TEST","UNCERTAIN","INFRASTRUCTURE","UNTESTED"]


class Check(Replay):
    baseline_verdict: Verdict = "UNTESTED"
    repair_verdict: Verdict = "UNTESTED"
    budget: CheckBudget | None = None
    scope: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    baseline_failures: int | None = Field(default=None, ge=0)
    repaired_failures: int | None = Field(default=None, ge=0)
    run: str = Field(pattern=r"^check-[0-9a-f]{16}$")
    mode: Literal["check"] = "check"
    stage: Literal[1] = 1
    profile: Literal["H3"] = "H3"
    as_of_seq: int = Field(ge=1, le=5)
    utc: AwareDatetime
    status: Literal["Ready", "Checking baseline", "Checking patch", "Evidence returned", "Blocked"]
    report: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    job: str = Field(pattern=r"^[a-f0-9]{64}$")
    kickoff: str = Field(pattern=r"^[a-f0-9-]{36}$")

class Release(BaseModel):
    model_config = ConfigDict(extra="forbid")
    run: str = Field(pattern=r"^release-[0-9a-f]{16}$")
    mode: Literal["release"] = "release"
    v: Literal[1] = 1
    seq: int = Field(ge=1,le=10)
    utc: AwareDatetime
    state: Literal["Prepared","Testing integration","Rebuilding","Checking package","Ready","Blocked"]
    revision: str | None = Field(default=None,pattern=r"^[a-f0-9]{40}$")
    tree: str | None = Field(default=None,pattern=r"^[a-f0-9]{40}$")
    report: str | None = Field(default=None,pattern=r"^[a-f0-9]{64}$")
    package: str | None = Field(default=None,pattern=r"^[a-f0-9]{64}$")
    evidence: str | None = Field(default=None,pattern=r"^[a-f0-9]{64}$")
    checks: list[int] = Field(default_factory=list,max_length=2)
    recovery: Literal["Pending","Reconciled","Blocked"] = "Pending"

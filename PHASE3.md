# Phase 3 | First local verification milestone

The local checker validates the two-step P04 practice graph, scopes it to the
job, probe, image and patch, and admits at most the baseline and one archived
repair. This does not yet request a repair from a seat. The practice budget
of three local check admissions with one protected for release is a fixture.
No financial ceiling or token reservation is inferred.

Use the PHASE2.md local reproduction steps with a new check and a free port.
After the live exercise, run uv run python tools/check_f2.py PORT against it.
The previous result can be served with the following command.

    uv run hf observe --run-id check-030c8e592609cb61 --port 8769

## Evidence

Python 3.12 local pytest suite passed 29 tests. The Docker probe reproduced
1440 failures and verified zero after repair. Live and F2 browser checks passed.
Private report SHA-256 for the run above is
0320f445efe4017c2badd0989eef0ef31ce963f7e646daab7d4ef1d9d95bd941.

## Remaining scope

- T01 and T03 have smoke coverage. Verify mandate invariance across real job
  preparation and serialize overlapping write scopes. T02 graph rejection tested.
- T04 and T07 cover local debit identity and restart only. Test outbox receipts.
- T05 needs lease expiry, epoch fencing and quarantine. T06 race passed.
- T08 needs runner limits and denial cases. T09 needs independent classification.
- T10 detects scope changes. Rebuild invalidated tasks and reject stale evidence.
- F2 needs unresolved and failed checker cases beyond the archived P04 path.

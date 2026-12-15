# Phase 3 | H3 practice acceptance

The controller admits a baseline and at most one repair. The practice adapter
reconciles an existing BAND export with frozen packets. It never dispatches seats.
Its single authorized task is P04. The checker must reproduce a defect twice in
fresh containers before the archived repair becomes eligible. One check admission
includes the clean retry. The three-unit practice cap protects one release unit.
Neither a provider token limit nor an organizer score is inferred.

## Reproduce

Use the PHASE2.md requirements and a fresh local check. The pinned Docker image
must already exist. In a separate terminal replace RUN with the printed ID.

    uv run hf open-check
    uv run hf observe --run-id RUN --port 8770

    uv run python tools/check_live.py RUN 8770
    uv run python tools/check_f2.py 8770
    uv run python tools/check_stream.py 8770
    uv run python -m pytest -q

Only check_live starts the verification. Each check has one claim. Inspect an
interrupted run before taking any action. Pending messages require reconciliation.
An expired review stays charged. A replacement must have a fresh ID and budget.
Changing stage, suite or dependencies requires a rebuilt graph and fresh evidence.
The local clock sets lease expiry. No release ref is written by this controller.

## Observed evidence

Python 3.12.8, pytest 9.2.0, Docker Engine 29.1.3, Playwright 1.63.0.
The suite passed 48 tests with one FastAPI test-client deprecation warning.
Run check-28e8542e143b6d45 passed check_live, check_f2 and check_stream.
The private JSON report is named by its verified SHA-256 under the run folder
in the existing local phase2 evidence store.

    117ddb8d4ce558b8c11ef27882f89ec28c64a1e3f163921330c3130883808ca6

| Check | Exercise and result |
|---|---|
| T01 | Prepared two unrelated mock jobs and compared all three frozen mandate hashes. Identical. |
| T02 | Rejected cycles, missing dependencies, duplicate IDs and omitted requirements. |
| T03 | All input permutations prioritized the mandatory chain. A single worker and prerequisite gate serialize writes within the run. |
| T04 | Identical review kept one debit. Changed payload under the same ID was rejected. |
| T05 | Expired result quarantined before and after replacement. Current epoch unchanged. |
| T06 | Two five-unit requests raced against cap ten and hold two. Only one succeeded. Insufficient chain budget rolled back both debits. |
| T07 | Local restart simulations before send, at uncertain delivery and after receipt preserved reservations and prevented duplicate sends and claims. |
| T08 | Rejected wrong recipient and invalid file scopes. Docker fixture verified non-root, denied writes, bounded output and rejected premature numeric exit. |
| T09 | Reproduced 1440 failures twice, then verified zero after repair across 2073600 pairs and 16 invalid calls. Unit fixtures distinguished wrong expectations, flaky observations and infrastructure faults. |
| T10 | Stage, protected probe and dependency changes retired prior results and rebuilt the chain. Late returns were quarantined. |

F2 links both candidate hashes to real archived handoffs. The browser matched
the private ledger across four snapshots. Final spend was two local checks,
zero reserved and one held. Unknown tokens stayed unknown. Injected browser cases
showed unresolved, invalid, infrastructure and failed outcomes without claiming a pass.

The runner uses an existing pinned image, a read-only disposable mount, disabled
network, dropped capabilities, no privilege escalation, one CPU, 128 MiB memory,
32 PIDs, 35 seconds per probe and a 4096-byte combined output limit. The result
format is checked for this pinned exercise only. It cannot authenticate arbitrary
candidate output. Do not extend this adapter to unreviewed submissions.
No new live BAND send, organizer harness, image build or evaluated run was tested.

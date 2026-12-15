# Phase 2 / F1 in progress | 15 Dec 2026
- P04 archived practice only. No new BAND turns, evaluated job or accepted revision.
- uv run hf replay-p04 verified pinned export and candidate links twice. Derived patch
  reproduced both reviewed files byte-for-byte in a temporary directory.
- uv run hf observe --run-id replay-2110056ca7083a6f --port 8766 serves finite replay.
- 13 pytest passed (one test-client warning). tools/check_f0.py passed.
- tools/check_f1.py passed archived U02 refs, U03 duplicate, resume after 2 and
  gap fallback. Reviewed local phase2/p04.png. No live latency measurement.
- Next implement generic stage-scoped toy intake, independent evidence return and
  live SSE freshness/recovery. Replay cannot certify these. No new run authorized.
# HordeForge | 15 Dec 2026 | Phase 1 / F0 complete
No evaluated job sent. No accepted service revision. No BAND turns in Phase 1.
Operator instructions and pinned upstream guide in PHASE1.md.
- Verified kickoff commit 4c874963df9ac43f06327dd9367e254a2c697dd1 and 54 file hashes.
- uv run hf prepare captured mock-daee2b72f484b687 and preflight-bae939dcafaf9087.
  Stage 1 only. Draft mandate headers generated privately. Seat links unchanged.
- uv run python -m pytest -q passed 11 tests. One test-client deprecation warning.
- uv run python tools/check_launch.py passed organizer scaffold, Python Alpine,
  2 CPUs, 3 GiB, no runtime network. Health 200/reset 204 at 6.22 s, restart 5.84 s.
  This does not certify builder isolation, data persistence or a graded service.
- uv run python tools/check_f0.py passed mock, keyboard, error, horizontal fit checks
  at 1440x900, 1280x720, 1024x768, 390x844 and 720x450. Desktop screenshot reviewed.
  Chrome 200% zoom, empty workspace and invalid mode passed. Separate OS identity and full live U checks remain for later phases.
- Local read-only mock observer on port 8765. No live dispatch or usage estimates.
- Confirm registration. Only docker-desktop WSL2 present. Official harness and toy
  rehearsal pending. Next Phase 2/F1 after review: stage-scoped real snapshot handoff
  and live observer with disposable toy result checkout. No evaluated run authorized.
## P04 live private practice | T15 passed
- One kickoff, three dedicated Codex seats, no steering. Deliberately flawed starter.
- Boss assigned, generator submitted, checker reproduced equal-time bug and requested repair.
- One repair, checker PASS and Boss result. Both REVIEW digests match private archives.
- Checker Python 3.14.4 reported 2073600 valid pairs and 17150 invalid calls passed.
- Offline verify04.py on Python 3.12.12: 1440 to 0 failures across all pairs, 16 invalid passed.
- Full export 79 entries, 7 text IDs, actors and contents matched. Recording 323.867s.
- Private hashes in phase0/practice-04-hashes.json. Quota unknown. No official run.
- Registration still needs confirmation before an official run.

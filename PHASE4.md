# Phase 4 | Integration and recovery checkpoint

Local practice only. The kernel creates a new bare Git repository under the
private HordeForge/phase4 folder. The project checkout and competition service
are never integration targets. A separate SQLite lock serializes the writer.
The journal commits an intent before Git compare-and-swap. Recovery compares
the real ref and evidence before accepting the target, abandoning a superseded
intent or freezing on conflict. Rejected trees retain checkpoint refs.

## Checks on 15 December 2026

- uv run python -m pytest -q passed 56 tests on Python 3.12.8 with one test-client warning.
- T11 rejected a sibling of the accepted patch and retained its tree.
- T12 terminated a child process before and after the guarded update. Two
  recoveries produced one applied row. Changed epoch abandoned the pending
  update. Evidence tampering and an unexpected ref froze integration.
- T13 preserved the prior accepted tree and identified equal times as the
  failed requirement when the caller supplied zero remaining repairs.
- uv run python tools/check_integration.py used the pinned private P04 report,
  checked the staged files via Docker and deliberately reintroduced the defect.
  INCOMPLETE is the expected regression outcome. The accepted practice commit
  stayed at 1a1d7a00980ae7c8ba0f15ace67b9b6420a96684.
  Local run integration-8b19e0e3a7e2833f produced integration.json with SHA-256
  20429250bde7f888789763d320b9cd626e97259c0517f096e0f77045dcb60743.

## Remaining work

Connect the journal to the controller's current lease and repair allowance.
Run T14 on a fresh isolated worker against a startup-capable service. P04 is
a Python module and cannot supply that evidence. Implement F3 release readiness,
package state, stale and recovery display, and verify observer crash isolation.
No service release or official evaluation has taken place.

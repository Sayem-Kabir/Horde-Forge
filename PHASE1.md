# Phase 1 | Factory preflight

The [participant guide](https://github.com/band-ai/starfield-buildathon-2026/blob/4c874963df9ac43f06327dd9367e254a2c697dd1/docs/participant-guide.md)
takes precedence for the event. The factory repository stays separate from a fresh graded
result repository. Keep the kickoff checkout, evidence and operator notes outside seat access.
Use the four complete stage folders required by the guide. Never expose a later stage to
a seat before the preceding folder is final. No result code is generated in Phase 1.

## Reproduce from the factory root in PowerShell

```powershell
$root = "$env:LOCALAPPDATA\HordeForge\phase1"
# Only for initial setup on another machine
git -c core.autocrlf=false clone https://github.com/band-ai/starfield-buildathon-2026.git "$root\official"
git -C "$root\official" checkout --detach 4c874963df9ac43f06327dd9367e254a2c697dd1
uv sync --frozen
uv run hf prepare --mode preflight
$id = uv run hf prepare --mode mock
uv run hf observe --run-id $id
```

Open http://127.0.0.1:8765/ locally. In another terminal run
`uv run python -m pytest -q` and `uv run python tools/check_f0.py` with Chrome installed.
The browser test expects the mock observer. It writes local screenshots to the private root.
Run `uv run python tools/check_launch.py` on a Docker host with python:3.12-alpine cached.
The test uses the organizer scaffold and a disposable container. Build RUN networking and
runtime networking are disabled. The builder itself is not certified egress-denied.

## Boundary

Prepare validates the pinned organizer manifest and its 54 files. It snapshots only the first
job, generates seat-named mandate drafts with the configured model headers, and records
a single SQLite event. Repeating the same capture reuses the event. The API reads a separate
projection in read-only mode. This development process shares the Windows user identity.
A separately restricted observer identity and live publication remain pending. Only pass
individual approved inputs to seats. The private manifest includes later-stage file names.

Before a competition attempt, verify roster and registration, check for organizer revisions,
link the exact reviewed mandates, confirm account usage reporting, and provision a WSL2
development distribution for the event harness. Rehearse the organizer toy track with
fresh evidence. P04 remains an unrelated regression exercise. The official run requires
fresh room, result repository and empty saved memory. Package README.md, FACTORY.md,
mandates, room.json or per-stage exports, usage.json and each complete stage-N directory
including RUN.md and Dockerfile. Follow the guide for checks, presentation and video.


## Phase 1 acceptance

Phase 1 and F0 passed the scope in SPEC.md sections covering the phase schedule and F0 acceptance.
Run `uv run hf observe --port 8766` without a run ID to inspect the empty workspace.
The browser check uses a temporary Chrome profile for native 200% zoom and verifies
keyboard access, inspector visibility and horizontal fit. Run it against the mock on port 8765.
The offline smoke test covers the organizer scaffold only. Live handoffs start in F1.

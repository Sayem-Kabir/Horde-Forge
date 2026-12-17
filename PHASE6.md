# Phase 6 | H3 freeze review | 17 December 2026

## Frozen local baseline

Use the mandates and read-only observer from factory revision
7b000914b0b0d60e9859d06d8d49ae4da553c885. Keep Boss, Generator A and
Discriminator A on sandboxed Codex app server, gpt-6.3-astra, low effort.
No H6 comparison. Bind the observer to 127.0.0.1 port 8765 and the selected
run ID. Preserve recording and the room even if the observer fails.
Live evaluated projection is unverified. Never substitute a replay.

The read-only P07 template check matched all three practice workspaces.
These contain toy material. Do not reuse the workspaces or practice memory.
The preflight manifest records separate seat mandate hashes with model headers.
Verify those exact files against fresh seats before any official kickoff.

## Organizer update

The separate phase6/official worktree pins eaa253c6a54a2c5bb65bc094519f5508f76f1979.
Compared with 4c87496, only the two harness readiness checks and their manifest
changed. HTTP 200 on /health now signals readiness. Track tests still apply.
Repeat the local capture from PowerShell with

    uv run --offline hf prepare --mode preflight --repo "$env:LOCALAPPDATA\HordeForge\phase6\official"

Expected ID is preflight-924b09faa5adae01 for the configured Exposure Stage 1
draft. All 54 file hashes matched. The default Phase 1 path still returns
preflight-bae939dcafaf9087. Practice release verification retains its old pin.
Neither capture sends a job or verifies the new harness at runtime.

## Before launch

1. Confirm private registration, roster, intended track, attempt rules and usage reporting.
2. Validate the updated harness on toy material in a supported environment.
   WSL currently lists only docker-desktop. Keep network probes in the isolated
   verifier. P07's checker could not open sockets and remains UNRESOLVED.
3. Verify fresh isolated seats, empty memory, separate result repository,
   room membership, recording and full export. Keep the factory and later
   stages outside seat access. Recheck organizer HEAD before launch.

No evaluated execution, accepted service revision or submission.

# Phase 2 | H3 practice verification

The Phase 2 proof uses the real private P04 single-stage BAND exchange. The signed-off
scope is one generator patch, one independent checker return to the Boss and one
result in that exchange. The patch was derived from the two archived packets.
Its byte-exact application is checked in a temporary directory. The pinned transcript
and targeted recipient IDs establish the historical handoff. No new BAND message
is sent. The new receipt is local only.

## View the result

Run the following command if the local observer has stopped.

    uv run hf observe --run-id check-3cb761afe507d920 --port 8768

Open http://127.0.0.1:8768/ on this computer. The top section follows the local
checker. The seat list and event inspector show archived P04 messages. Select
a message to see its candidate hash. Connected means the observer can reach the
local projection. It says nothing about a current provider connection.

## Reproduce locally

Requires the original private P04 archive, Git, Docker with the pinned Python
image already cached, and Chrome. Use a free loopback port. In PowerShell run

    $run = uv run hf open-check
    uv run hf observe --run-id $run --port 8770

In a second terminal set $run to the same ID. Run either the browser exercise
below or just uv run hf verify-check $run once. Each check has one claim.

    uv run python tools/check_live.py $run 8770
    uv run python tools/check_stream.py 8770
    uv run python -m pytest -q

The browser exercise follows a fresh check and validates the private report
digest, archived checker receipt reference, pagination, cursor recovery and offline
state. The stream exercise injects malformed traffic in its own browser only.
The check uses separate network-disabled, read-only containers for the original
and repaired files. It does not run the submitted test suite. Evidence is under
%LOCALAPPDATA%/HordeForge/phase2/<run> and stays out of Git. The public projection
contains references, status and timestamps only. Observer and controller still
use the same Windows account. On a blocked or interrupted check, retain its
directory and inspect the cause. Never replay a billable action.

This adapter is intentionally restricted to P04. The official toy track, live
dispatch of a new practice job, evaluated service and release remain untested.
Do not use this practice adapter to execute arbitrary submissions.

# HordeForge

## Connected Agent workshop

On the development machine, start Docker Desktop and run
`uv run python tools/run_workshop.py`. Open http://127.0.0.1:8794/ and select
Results to explore the billing example. Ctrl+C stops the server and removes
its two disposable containers. This uses the locally built
`hf-stage1:62422be84475115fa9791a8419c5055b815ded12` image and the private
Phase 7 archive under `%LOCALAPPDATA%/HordeForge`. No images are pulled.

The observer checks the manifest against the isolated report and exposes only
selected fields. The timeline replays recorded handoffs. The launcher seeds
two loopback-only service instances with synthetic billing data, computes
the plan once and applies the recommended version to the second instance.
Each example step reads the current exposures and post-upgrade summary.
No browser operation dispatches agents or changes the service.

For observer-only mode, `uv run hf observe` uses the saved HTTP capture instead
of Docker. With `--run-id`, open `/workshop` for the selected run. The view
checks the configured snapshot every three seconds and marks disconnected
data as stale. Without the private archive, use the standalone export below.

## Run the unscored Toy Stage 1 fixture

The local demonstration is a shared counter. It needs Docker with Linux amd64
containers and the Python Alpine base pinned in examples/toy-stage1/Dockerfile.
Provision that exact image before disconnecting. No factory credentials are needed.
From the repository root run these commands in separate terminals as appropriate.

    docker build --network=none --no-cache -t hf-toy-local examples/toy-stage1
    docker run --rm --name hf-toy-local -p 127.0.0.1:8080:8080 hf-toy-local

Check the running service from PowerShell.

    Invoke-RestMethod http://127.0.0.1:8080/health
    Invoke-RestMethod -Method Post http://127.0.0.1:8080/counter/increment
    Invoke-RestMethod http://127.0.0.1:8080/counter

A clean start returns zero. The first increment returns one. State is in memory.
The standard build above is a convenience check. The isolated build and complete
organizer tests require the local inputs documented in [Phase 4](PHASE4.md).

## Inspect the factory

The controller and read-only observer use Python 3.12 and uv. Some integration
tests require the pinned local Docker images and Git. Browser exercises require
Chrome. Run the tests from the project root.

    uv sync --frozen
    uv run python -m pytest -q
    uv run hf observe --port 8772

Open http://127.0.0.1:8772/ to play the six-step Agent workshop. It summarizes
the recorded Exposure Stage 1 run. Select a robot to see its work or open
Results to explore a billing upgrade example. Playback is local and read-only.
The technical workspace is available at /control. Selecting a run ID keeps
the original observer as the home page.

For a standalone copy, run `uv run python tools/export_workshop.py workshop.html`
and open the file in a browser. Set `HF_BROWSER=chrome` to include the walkthrough
browser test in pytest.

To see the local practice release on the original development machine, use
the following command instead and open http://127.0.0.1:8772/.

    uv run hf observe --run-id release-4aa8e3aff5956a3a --port 8772

The private projections, room exports and recordings are intentionally excluded
from Git. The factory configuration and practice limits are in [FACTORY.md](FACTORY.md).
The [Phase 5 record](PHASE5.md) tracks rehearsal readiness. No competition entry
has been submitted.

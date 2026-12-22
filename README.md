# HordeForge

**Team Panda** · Md Sayem Kabir and Saif Mostasir Rohan

HordeForge is a three-agent software team. In the recorded BAND run, the
planner assigned the job, the builder wrote Exposure, and the checker caught
two issues that passed the public tests. Exposure helps teams prioritize
software upgrades. It passed the eight public Stage 1 checks after one repair.

## Explore the public project

For the evaluated service, follow the [build and startup instructions](stage-1/RUN.md).
The [factory report](FACTORY.md) explains how the checker caught two problems
after the first implementation passed the public suite.

Download or clone this repository and open [demo/index.html](demo/index.html)
in a browser. The offline walkthrough needs no server, accounts or model.
You can also [watch the demo](demo/HordeForge.mp4), [read the slides](demo/HordeForge.pdf)
or [inspect the Stage 1 source](stage-1/). The original service tree is
preserved from commit `62422be`. See [the Stage 1 notices](stage-1-licenses/NOTICES.md)
and [the three agent mandates](docs/exposure/mandates/).

The public project excludes private room exports, usage records and local
development environments. The live development setup below depends on local
resources. The separate App Studio runs independently of the BAND service.
Only Stage 1 passed the public suite. This repository is a project showcase.

## Start the private showcase

On the prepared development machine with Docker Desktop running, use

    uv run python tools/run_workshop.py --studio --port 8796

Open http://127.0.0.1:8796/. **Project** replays the handoffs, **Team**
explains each role, and **Results** walks through a billing upgrade.
**App studio** is an independent local experiment and does not participate
in the evaluated run. Add `--recorded` to use the saved billing responses
without running Docker. Omit `--studio` for the read-only observer.
See the local prerequisites below.

For private review without Python, Docker or the model, extract
`HordeForge-review.zip` and open `index.html`. This offline copy includes
the replay, slides, video, captions and original Stage 1 code. It omits the
studio and raw room history. Build a fresh archive from the verified local
evidence with a new output name in PowerShell.

    $review = "$env:LOCALAPPDATA/HordeForge/phase7"
    uv run python tools/review_bundle.py $review "$review/HordeForge-review.zip"

The archive is for review only. See [Phase 7](PHASE7.md) for release holds.

## Create your own app

Run `uv run python -m hordeforge.studio` and open http://127.0.0.1:8795/.
Pick an example or type a short request, then select **Start Agents**.
The studio builds single-user checklists, notes, expense trackers and numeric
logs from a fixed app template. It supports themes, units and three categories.
Preview entries are temporary. Download the ZIP, extract it and open
`index.html` to use browser storage. Clearing that storage removes entries.

The Planner and Builder use two structured calls to one local DeepSeek model.
The model chooses configuration values. It cannot run commands or supply
scripts. A rule check can correct missing labels, categories, colors or units.
Chrome checks basic interactions before download. This does not verify every
requested feature. The studio never dispatches BAND jobs. Builds run one at
a time, with the most recent 20 held in memory until server shutdown.

The development machine has Chrome, the project dev dependencies and
`DeepSeek-R1-0528-Qwen3-8B-Q4_K_M.gguf` under `~/.lmstudio/models`.
The isolated model environment was prepared in PowerShell with

    $envPath = "$env:LOCALAPPDATA/HordeForge/phase7/model-env"
    uv venv --python 3.12 $envPath
    uv pip install --python "$envPath/Scripts/python.exe" --only-binary=:all: --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu llama-cpp-python==0.3.19

Use the project Python environment for the studio itself. The model environment
is used only by the local worker. The past-run link requires the separate observer.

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

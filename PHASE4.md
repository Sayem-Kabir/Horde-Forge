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

## Final practice sign-off | 16 December 2026

The journal checks controller scope, lease, candidate digest and verification
before accepting an update. The controller supplies the remaining repair count.
The release consumes one protected admission and cancels unused repair work.
A reopened ledger preserves that debit. Tests cover expired authority, missing
verification, exhausted repair allowance, mutated packages and malformed views.

The unscored Toy Stage 1 fixture in examples/toy-stage1 is local factory test
material. It did not come from BAND. Keep it outside participant seat contexts.
P04 remains a separate integration exercise. No evaluated service was released.

- uv run python -m pytest -q passed 64 tests with one TestClient warning.
- uv run python tools/check_f3.py release-4aa8e3aff5956a3a 8771 passed.
- A fresh non-root, network-disabled Docker worker assembled the exact pinned
  COPY-only recipe without build cache. It verified the saved base configuration
  and layer hashes. It is intentionally limited to this fixture. A separate
  standard Docker build from the first ZIP also passed the eight API tests.
- A separate helper in the service network namespace ran the official Toy Stage 1
  pytest plugin and full API suite. Eight tests passed during integration and
  again on each final boot. Startup took 6.922 s on PORT 8123 and 6.422 s on
  default 8080. Both boots started at zero and incremented 1000000 to 1000001.
- Killing the observer during integration produced a stale indicator. After
  reconnect the same controller finished. Chrome matched the final commit,
  tree, evidence, package and report and checked widths 1440, 1024 and 390.
- The accepted practice revision is 1caa2043dd688a1ac72ee19eaa19e127a364c90d.
  The accepted tree is ab6f9f6aa49a8db81429deace727bb07ba80dcae.

The private evidence folder is %LOCALAPPDATA%/HordeForge/phase4/release-4aa8e3aff5956a3a.
Its SHA-256 digests were independently rechecked.

    release.json    1cec55414657125fe9dd4995369646fea31c918c7380c759334d47a47c80e29c
    toy-stage1.zip  f58e1312b4089c35b47d10c72f435fd411b6f27f72d1d39e1750770fecefbac5
    requests.log    ed5fa0e012c7cdae49185dfef3b1027ccfc005f1884b6c18086ac3dee01b7ca2

## Reproduction on the development host

View the completed result with the following command.

    uv run hf observe --run-id release-4aa8e3aff5956a3a --port 8771

For a fresh local exercise use an unused port. The test owns its observer.
The host needs the pinned Phase 1 official checkout, Docker Linux amd64 and
the local Python image specified in runner.py. Provision the following once
before offline testing on a new host with the pinned Python Alpine image.

    $d = "$env:LOCALAPPDATA/HordeForge/phase4"
    New-Item -ItemType Directory -Force $d
    docker image save --output "$d/base.tar" python:3.12-alpine
    uv pip install --target "$d/suite-deps" --python-platform x86_64-unknown-linux-gnu --python-version 3.12 --only-binary :all: httpx==0.28.1 pytest==9.1.1
    $run = uv run hf open-release
    uv run python tools/check_f3.py $run 8772

The recorded dependency digest identifies this run. Reprovisioning can change
transitive versions. The final package contains only the three service files.
Official competition packaging, live-room footage and submission remain outside
the Phase 4 practice gate.

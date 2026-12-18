# Phase 7 | Private release preparation | 18 December 2026

The local package is under `%LOCALAPPDATA%/HordeForge/phase7/package`.
It is a private clone with no remote. The accepted source remains clean.
The three mandates, full room export, usage report and evidence manifest
are uncommitted. Keep them private. No publication or submission is authorized.

## Verified facts for participant-authored documentation

The [participant guide](https://github.com/band-ai/starfield-buildathon-2026/blob/eaa253c6a54a2c5bb65bc094519f5508f76f1979/docs/participant-guide.md)
asks the participant to write README.md and FACTORY.md. Private drafts exist. Participant authorship is still required.

- Exposure Stage 1 is a Go HTTP service. Follow stage-1/RUN.md and use
  Docker with a Linux container engine. The image builds with Go 1.26,
  then runs the binary in a scratch image. Bind locally for a private demo.
  Keep the test endpoints private. A replacement container loses the journal.
- Service commit `62422be84475115fa9791a8419c5055b815ded12` has stage subtree
  `68700c45ed23bc5a771778724720cfd1141b8677`. All eight service files matched
  the Git objects, original ZIP and tested directory. Nine evidence hashes
  matched. The independent clone passed git fsck.
- The organizer's isolated --repo --all run exited 0. Stage 1 passed 8/8
  with one warning. The automatic Stage 2 probe failed. The harness claimed
  Stage 1 only. Hidden results are unknown. The Windows adapter converts
  test paths for Linux containers and uses the existing runner image tag.
- Boss assigned Generator A. Discriminator A independently found two defects
  after public tests passed. The first build accepted a malformed pagination
  query and impossible header keys in imported history. Both returned 422
  after the repair. Rejected imports left exports unchanged. See PHASE6.md
  for the failed runs and the separate container and in-process results.
- Attempt D ran for 24 minutes 52 seconds from kickoff to final report.
  Three isolated Codex sessions used gpt-6.3-astra at low effort. The usage
  report lists 148,144 input tokens, 5,125,919 cache reads and 46,011 output
  tokens. No dollar cost is verified. H6 and tournament selection were off.

## Recording cues

Approximate offsets from capture creation and room timestamps. Confirm
frames before editing. The full recording is private and 26 minutes 34 seconds long.

| Offset | Event |
|---|---|
| 00:34 | Owner dispatch |
| 03:16 | Boss assignment |
| 16:04 | First candidate |
| 20:06 | Repair request |
| 23:29 | Repaired candidate |
| 25:15 | Independent verdict |
| 25:26 | Boss report |

## Private review

Open deliverables/Foundry-Control.html directly in a browser. Select Room
for seven archived events or HTTP for six recorded sample responses.
The timeline uses approximate times in the original recording. The 2m43s
MP4 combines three cropped BAND cuts at original speed with replay panels,
synthetic narration and a post-run Docker example. The SRT provides captions.
The six-page PDF summarizes the same run. SHA256SUMS covers these four files.

The organizer checker returned 0 with the drafts for gates 1, 2 and the
mandate portion of 4. The isolated run separately verified Stage 1.
The draft paperwork does not establish eligibility or publication clearance.

## Release holds

Keep the original export private. It contains 122 tool events and eight
messages containing the host username. The usage file includes an absolute
workspace path. Resolve redaction, participant authorship, MIT rights and
notices before packaging for publication. Public clone and link checks,
team entries, submission and receipt remain outside private build scope.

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

### Frontend and package recheck, 18 December

W06 covered the integrated showcase on port 8796. Chrome exercised Project,
Team, Results and App studio at widths 320, 390, 768, 801, 1024 and 1440.
Reviewed desktop and mobile layouts. No horizontal overflow or browser
errors were observed in that pass. One navigation measured 42.5 ms locally.
The expense build survived refresh. Adding, editing, removing and undoing
an entry worked in preview. The downloaded ZIP opened and stored an entry
across reload. No BAND job was started.

W07 covered the private portable package. The 16-file archive passed ZIP
integrity checks. Its 15 payload hashes matched after extraction. In offline
Chrome, the replay, role links and billing steps worked without external
requests. All four review links resolved. This copy contains the eight
original Stage 1 blobs but excludes the separate experiment and raw records.

The native Windows harness invocation failed to collect tests because it
sent a backslash path to Linux. The retry converted the relative test path
to POSIX form only. The organizer's tests, image selection and service were
unchanged. The private Stage 1 check passed 8/8. A new local clone of
62422be with the uncommitted drafts, mandates and private evidence copied
in passed the offline checker and isolated --all with the same conversion.
Stage 2 failed its automatic probe. The public clone check remains open.
The original error and retries are preserved under the private Phase 7
directory in recheck-20261218095044, recheck-posix-20261218095128 and
review-clone-20261218095338-check. All three mandate hashes matched.

### Private candidate | 21 December 2026

The original package directory above remains the preserved staging copy.
The separate local repository at `%LOCALAPPDATA%/HordeForge/phase7/private-candidate`
has no remote and disables default push. The team authorized MIT for original
work and private Git storage of the intact evidence. The first private commit
158f48d added the drafts, MIT text, scope notice, Go license, mandates, manifest,
room and usage. Its successor 640971629551cdbff71ff03fc570a370b0b8754f
changed only the draft Go test timeout instructions. No BAND code changed.

A fresh local clone in final-local-check verified the committed files without
overlays. Git fsck, the eight service hashes, three mandate hashes, original
room and usage checksums, 288 distinct message IDs and seven event anchors
passed. The three roles exchanged mentions in both directions. The original
stage tree matches 62422be. The local pattern scan found no known credential
match across Git blobs. It cannot certify every private value is safe.

The offline checker and isolated --all completed successfully on the final
clone using the Windows path conversion above. See final-local-isolated
for the Stage 1 result of 8/8 and failed automatic Stage 2 probe. An
uncached Docker build from the same service tree returned health 200, reset
204, summary 200 and malformed query 422. Media checksums matched. The
private RELEASE-REVIEW.md beside the candidate lists the release holds.

The optional Go volume test timed out in fsync under a five-minute process
limit on Docker Desktop. With a 15-minute limit the same disk-backed suite
passed 4/4 in 285.421 s, including import in 5.288 s and restart in 4.766 s
with 180,000 exposures. The in-memory temporary filesystem run passed 4/4
separately. No test assertions or service code changed.

### Remaining requirements

Keep the original export private. It contains 122 tool events and eight
messages containing the host username. The usage file includes an absolute
workspace path. The permission for private storage does not authorize public
disclosure. Address the entire Git history before sharing any redacted copy.
The participant must write README.md and FACTORY.md. Public clone and link
checks, team entries, submission and receipt remain outside private build scope.

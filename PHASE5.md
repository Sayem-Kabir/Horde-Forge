# Phase 5 | H3 rehearsal

## P07 private practice checkpoint | 16 December 2026

T15 routing and repair completed. The checker and Boss reported UNRESOLVED.
The independent offline service check passed. The original checker acceptance
path still requires PASS. No accepted Git revision, official run or submission.
Use the private archive under %LOCALAPPDATA%/HordeForge/phase5/p07.
All three practice kickoffs have been spent. Do not replay a kickoff.

### Evidence and verification

- After refreshing Docker-managed OAuth, a separate read-only Codex probe
  returned READY on the configured model. BAND's five-second diagnostic still
  timed out. Actual isolated starts succeeded for all three dedicated seats.
- A single owner message at 13:21:06 CET began the unscored Toy Stage 1 task.
  Boss assigned it, Generator froze the scaffold, Checker requested a repair,
  Generator sent a successor, Checker reported unresolved and Boss returned
  the result at 13:25:36. No steering or repeated dispatch. Both archived
  packets matched the generator and checker copies. Only app.py changed.
- The checker identified missing routes, then verified the successor in memory
  including 128 concurrent increments. Its sandbox denied socket creation
  (errno 1). Do not relax seat isolation or describe this as a checker PASS.
- On the first independent baseline probe a two-second startup wait was too
  short. After a longer wait the isolated baseline returned 200 for health
  and 501 for GET /counter and POST /counter/increment. See baseline.json.
- The pinned offline builder tested the exact four files from the successor.
  On PORT 8123 the official suite passed 8/8 after 6.687 s readiness.
  A clean restart at default 8080 passed 8/8 after 6.875 s. The separate
  probe checked initial zero and increment from 1000000 to 1000001 on both.
  This resolves service behavior outside the room without changing its verdict.
- The downloaded native full export matched all 74 CLI IDs and all seven text
  bodies. The private 1510x814 H.264 recording decoded for 313.934 seconds.
  Reviewed the empty room, 12 sampled frames and the final result. Raw footage
  shows identities and the export contains tool events. Neither is cleared for
  public sharing. Keep operator hashes separate from any distributable files.
- T16 rejected temporary copies missing the video, filtering participants, or
  changing app.py in the ZIP. Even with refreshed copy hashes the semantic
  checks caught filtering and tree drift. The untouched package passed again.
- 80 tests passed with one Starlette TestClient deprecation warning. The
  unresolved trace has its own test. It cannot satisfy strict PASS acceptance.

### Private SHA-256 references

    baseline ZIP   2e13561a6d6d0f28c5b08eb16948471dd141acdbeec312c364922c5a165e5c2b
    service.zip    ab7262534f636ecb79b8bd93e09592e42328775155f50db49d85621750e1b3bc
    source digest  6456baf400fffe080caeb02cdc5bac9eca9ab87e9cc81e35338832ea01b16cef
    report.json    e6b117d3839693e8c1bdd231dca88b425cb01586b193bb06f48c2c3cb2618c0b
    room.json      c34bd620ecedbb4ec590c7fba1e6f43423ec13671bd73b7227f09ed208979dc9
    recording.mkv  73c5af030dabb5701e30be9bb58d934048c7bad5b97ed7f23390797f989bab98

### F4 rehearsal

The P07 projection binds the full export and the independent report. Reviewed
repair and unresolved inspector screenshots at 1440x900 and 390x900. Corrected
an inherited P04 heading and reran both sizes. All six event references and
both packet digests matched, with no steering controls or console errors.
The replay keeps the unresolved seat result separate from the offline pass.
The earlier P04 import and both P04 walkthrough sizes still passed.

P07 archived replay measured 26.96 ms P95 across 40 snapshots, 1432 bytes,
0.3 percent idle CPU over five seconds and 54.49 MiB sampled RSS including
the server child. No real-time agent lag or live overhead claim. U09 synthetic
and P04 deterministic measurements below are separate. U01-U10 gaps remain
documented. No H6 comparison. Next review the H3 freeze in Phase 6.

    uv run --offline --with psutil python -m tools.check_walkthrough --p07
    uv run hf observe --run-id replay-3b51d1d2391b903e --port 8785

## P06 outcome

P06 stopped on the Boss subscription limit before assignment. Its private
105-second recording decoded, and all ten native IDs matched the CLI. No
candidate or accepted service. P06 and P05 are separate from P07.

## P05 outcome | 16 December 2026

P05 is closed. Do not retry its kickoff. The owner sent one task. Boss assigned
it and Generator sent a review request and an extra status message. The checker
reported a usage limit at 10:58 CET with a suggested retry at 14:57. No independent
result, repair, second packet or accepted service exists. T15 remains incomplete.

The native full export and the separate CLI download matched on all 37 IDs
including four text messages. The private phase5 recording decoded with FFmpeg
at 1510x814 for 923.8 seconds. This does not certify continuous visible coverage.
The first packet matched both seats, the review digest and original scaffold.
Keep the CLI download private because it also contains tool events.

    room.json       c236cd500eaa22560bc1b294cd07ba654150f74b2aba5de50963046a3b7ddf68
    recording.mkv   1398e568bfae0f754163e8682324e67822b5d30d7bffabb3ae9b084c4474c23e
    candidate ZIP   d743cda5df8ce4a576c7aa2d5e5b5d68695252b895c46ed2d42b20c9eedfc048

## Historical P05 preparation before kickoff

One private P05 rehearsal was authorized. The three dedicated practice templates
point at fresh directories under %LOCALAPPDATA%/HordeForge/phase5/seats. P04
is preserved. The private kickoff file has not been posted. Never resend on an
uncertain receipt. Do not mix P04 footage with P05, or the Phase 4 Toy ZIP with
a product created by the seats.

## Historical P05 procedure

1. Run uv run python tools/preflight_p05.py. Confirm the room ID from the human room list and inspect participants and
   message history. Require the owner and the three intended agents only.
   Check the empty room visually in the BAND desktop window before recording.
2. Run uv run python tools/check_h3.py --phase phase5. It verifies the local
   Codex templates, low effort, sandbox flags, mandate bodies, jobs and tools.
   Run BAND runtime sandbox-support and check session isolation again.
3. Start uv run python tools/practice_transfer.py --run 05 and the BAND-only
   window recording. Verify readable capture and that the correct room stays
   selected. The relay accepts two bounded packets and never executes them.
4. Send the private kickoff exactly once as owner to the Boss. Check the original
   scaffold, independent defect evidence, one repair and final verdict against
   both archived packets. Do not steer or use a second trigger.
5. Retain the full native unfiltered export and recording privately. Bind IDs
   and checksums to that run and validate the actual service independently
   before preparing its package. Never run a seat Dockerfile on the host.

## Local checks

- The P05 scaffold packet round trip transferred all four files, 4556 base64
  bytes. This check used temporary directories only.
- uv run python -m pytest -q passed 74 tests with one TestClient warning.
  T16 mock cases rejected missing video, service drift, filtered or mismatched
  room evidence and missing IDs. The audit requires independently retained
  hashes. It does not authenticate recording content or authorize submission.
- uv run python tools/check_f4.py checked the Phase 4 fixture on port 8772 at
  1440x900, 1024x768 and 390x844. Keyboard focus, horizontal fit, read-only
  controls, zero console errors, report references and U10 separation passed.
  Desktop screenshot reviewed. Compressed static assets measured 7543 bytes.


These early local checks preceded P07. There is no evaluated run or submission.

## Earlier checks before P05

The local room list still ends at Practice 04. No new room, recording or agent
turn was created. Docker Sandboxes v0.56.0 returned HTTP 200 on diagnostics in
approximately 5.2 seconds, exceeding the five-second check. The idle daemon was
restarted, but BAND still reported unusable. Verify both prerequisites again
before sending. Do not substitute any captured P04 evidence for P05.

- uv run python tools/check_walkthrough.py replayed the archived six handoffs
  on desktop and mobile, matched both candidate references, and checked for
  console errors and steering controls. Both screenshots were reviewed privately.
  All five P04 file hashes matched. The H.264 recording is 323.867 seconds long.
- The offline builder recognizes the exact organizer scaffold Dockerfile digest
  as a second supported recipe. It rejects modified instructions. A temporary
  local fixture using the original recipe and helper passed all eight organizer
  Toy Stage 1 API tests. It was never provided to a seat.
- uv run python tools/profile_archive.py compared two pairs of 1200 local writes
  with and without a polling reader using private copies of P04 snapshots.
  Elapsed overhead was 1.03 percent. The 95th percentile of 115 snapshot reads
  was 34.25 ms. This measures a local workload, not live provider performance.
- uv run --with psutil python tools/profile_f4.py runs a separate MOCK observer
  on port 8783. Only this process extends the check schema for the synthetic
  event count. UI lag uses the next animation frame after the DOM update.

## Observer acceptance register

| Scenario | Evidence and scope |
|---|---|
| U01 | Empty, mock, unavailable, practice replay and unscored release labels checked. No evaluated fixture or new live BAND room. |
| U02 | P04 archive seat roles, native message IDs and digests matched. P07 verified separately above. |
| U03 | Local check replay recovered duplicate, gap, wrong-run and version events. Expired live history still unverified. |
| U04 | Wrong-run updates rejected. Stale and reconnect tested. The observer is bound to one run at startup. |
| U05 | Unknown usage, ledger arithmetic and injected invalid, failed, unresolved and infrastructure cases checked. No H6 comparison. |
| U06 | Write methods, invalid IDs, external Host and private file requests denied. No protected raw logs are served. No public security certification. |
| U07 | Phase 4 observer process terminated during integration. Controller completed once and the restarted observer reconciled. |
| U08 | Keyboard, Escape, reduced motion, actual Chrome 200 percent zoom and responsive sizes exercised across the recorded checks. |
| U09 | Synthetic load and P04 archive benchmarking only. No timing claims for fresh agent work. |
| U10 | Release, package, linked room evidence and submission state displayed separately. No submission. |

## Private demo order

1. Show the P07 practice job and authorized workspace inventory privately.
2. Follow the actual Boss assignment, the original scaffold digest, its checker
   observation and the repaired successor in the same room.
3. Demonstrate a clean start, shared increment and reset boundary on that exact
   successor. Compare its digest with the report and the packaged tree.
4. Explain unknown provider usage, independent checks, failed attempts and scope.
   Never represent a local synthetic benchmark as live agent performance.
5. Review the original recording for unrelated windows, personal information
   and credentials before requesting any external sharing. No public links or
   submission receipt exist for this private rehearsal.

## U09 measured results

The corrected 600.594 s run delivered all 6000 ordered events to Chrome at ten
per second. The first run could not collect its browser readout under the content
security policy. The rerun kept the policy intact and polled the page directly.

| Measurement | Result |
|---|---|
| 95th percentile publication to next animation frame | 734.55 ms |
| 95th percentile synthetic snapshot response | 51.13 ms |
| Initial snapshot | 1509 bytes |
| Idle CPU during five-second sample | 0.3 percent of one logical core |
| Combined writer and observer CPU | 1.6 percent of one logical core |
| Sampled process RSS, first to last | 63.29 to 64.41 MiB |
| Snapshots retained | 200 |

Local raw metrics are in the private phase5 directory in u09.json and overhead.json.
The browser ran separately. These measurements do not include a live agent run.

# H3 practice runbook

Use only a private practice room. The operator owns setup, recording and export.
Keep this guide outside all three agent workspaces.

## Local checks

From the project directory run `python tools/phase0.py` with Docker Desktop running.
The check uses the existing local Python image, verifies the three mandate bodies
against SPEC.md, prints hashes and prepares separate directories under
`%LOCALAPPDATA%\HordeForge\phase0\seats`. It refuses to overwrite a changed mandate.
Only a disposable sample is mounted into the test container. Passing this probe
does not establish BAND isolation, authenticated seat identity or an offline release.

| Seat | Directory | Permitted work |
|---|---|---|
| Boss | boss | Plan and route. Read reports. |
| Generator A | generator_a | Write candidate and development tests. |
| Discriminator A | discriminator_a | Read frozen source. Write independent checks separately. |

Use each seat's own AGENTS.md as its mandate. Review other auto-loaded instructions.
Keep account details, private room references and footage outside Git.
Record actual handles, model settings and mandate hashes before kickoff.
Use the same fixed configuration throughout practice.

## Practice gate

Run `python -B tools/check_h3.py` and `python -B -m unittest tools.test_practice`.
The three H3 templates for new rooms pass a Codex MCP disabled_tools override.
Private task, shared task and progress writes required approval under the
unattended policy. Use targeted BAND messages for assignment, review, repair
and evidence. A task board entry is optional for this practice flow. Existing
room sessions keep their earlier launch settings. A saved template check
cannot establish that a live room honored the override.

1. Check account and team eligibility privately. Verify the daemon with
   `& "$env:LOCALAPPDATA\Band\band.exe" doctor`. Confirm each runtime in Desktop.
2. Verify each identity has access only to its own room and authorized materials.
   Disable unnecessary account, chat management, owner impersonation and integration grants.
   Check for isolated workspaces, successful allowed writes, denied protected reads and
   writes, immutable candidate retrieval and readable test logs. Keep the host socket,
   controller state, other seats and credentials out of reach. Stop on failure.
3. Check permission waits, restart and broadcast settings. Verify explicit mentions
   reach just one seat. The local process must never dispatch a second agent.
4. Record only the BAND window. Check decoded footage for readable changing content
   before kickoff. Post examples/intervals.md once to the Boss via actual mention.
   Do not send examples/labels.md in that room. It is the second mandate review case.
5. Match the plan, assignment, candidate digest, independent check and report to the
   room history. For a confirmed failure, trace the reproduction, repair handoff,
   successor digest and regression results. A passing first attempt leaves the
   repair exercise pending. Never add a staged failure to a genuine run.
6. Download the full transcript from room actions. Reopen it and reconcile actors,
   job, timestamps, handoffs and candidate references against the original footage.
   Hash both files privately. Record missing evidence explicitly.

## Mandate review

For elapsed minutes the Boss derives the time contract, the generator implements
it and the checker derives boundary cases from the job. For shelf labels the same
roles cover normalization, ordering and input preservation. Neither job requires
changes to the standing mandates. This is a document review only.

## Practice 01 implementation

The three HF agents use dedicated Codex sandbox hosts, direct mounts of their
individual seat directories and the same fixed model and effort. The sandbox
network permits development traffic. Never treat this as the offline judge.

For elapsed minutes only, place examples/practice_snapshot.py in the generator
and checker workspaces. Keep it out of standing instructions. Before dispatch
start `python -B tools/practice_transfer.py` once for practice 01. The generator
atomically publishes candidate-N.txt from the pack command. The helper archives
the digest and bounded packet outside the seats, then copies it to the checker.
The checker must compare the SHA-256 with the targeted REVIEW before unpacking.
No helper sends messages or executes candidate code. File delivery alone does
not establish a successful handoff. This helper trusts each seat's own writable
directory and has no lease, budget or acceptance enforcement. Do not reuse the
run directory or helper for an evaluated job. A transfer.stop file in the
private phase0 directory ends it.

Use `tools/record-practice.ps1` with the main BAND window visible. Keep it on
the practice room. Press q in the recording process when the run ends. Check
the decoded timeline against the transcript because static windows can omit
frames. Files are private under the phase0 recordings directory.

## Rehearsal after the P01 editor failure

The Linux sandbox had Codex but no apply_patch command. Before editing, each
new sandbox can run `python3 practice_editor.py` from its own workspace. The
helper invokes the bundled editor directly and verifies a patch in a disposable
workspace subdirectory. Pipe patches to `python3 practice_editor.py --apply`.
P02 proved that linking an executable in the agent home directory fails under
workspace restrictions. Verify changes with `codex sandbox -P :workspace`.
Optional BAND task writes are unnecessary for a targeted message handoff.

For a separately authorized P02 use a fresh room, the same mandate hashes and
`python -B tools/practice_transfer.py --run 02`. Only p02-candidate-N.txt
packets are eligible. The stop marker is transfer-02.stop. Verify each new
room's participants, record a separate video and export its full transcript.
For later authorized runs replace 02 throughout with 03 or 04. Never reuse
the operator's approval for a different attempt.

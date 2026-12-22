# HordeForge V5.1 | Implementation specification

**Final unified backend + Foundry Control frontend edition.**

**Dark Factory Hackathon · competition build and research extensions · 13 December 2026**

This is a proposed implementation contract for the team and its repository coding assistant. It revises `HordeForge_V5_Build_Spec.md` from 13 December. No repository, live integration, challenge tests or benchmark results were supplied. All `hf` and `hf-seat` commands below are interfaces to implement. Do not report them as working without evidence.

This unified edition adds the required team-owned read-only frontend (section 14), while preserving H3/H6 and the original competition safeguards. Sections 0–13 retain the V5.1 backend contract; additions integrate the observer without changing its guarantees. Section 14 is the complete frontend contract. The original V5 is a research reference, not a competing implementation requirement. For phase work, use this file alone as the authoritative specification.

**Build this first.** Give one job to a Boss in BAND Desktop. The Boss turns it into a testable stage, Generator A writes a change, and Discriminator A independently tests the exact snapshot. A small controller verifies the result, preserves the last good revision and tests a clean offline release. Make a failed check travel back to the generator in a real room before adding a second pair.

**What makes this HordeForge.** Keep independently reproduced counterexamples, reversible selection between immutable candidates, and an evidence trail from each requirement to the released tree. Distinguish testing a patch from accepting a complete service. The experimental question is whether a second strategy improves verified coverage per fixed budget.

## 0. Start here

Save this file as `SPEC.md` in the factory repository if adopting it. Keep V5 as the research reference. Work through [the phases](#12-build-plan) one at a time. Before changing files, read `AGENTS.md`, `STATUS.md`, current code and applicable instructions. Reuse working components. Record the current phase, checks actually run, outcomes, outstanding blockers, accepted revision and next task in at most 40 lines of `STATUS.md`. Use small reviewed diffs. Follow repository policy for commits.

The development assistant builds the factory. The competition seats receive only their own generic mandates, the authorized job and the minimum artifacts needed for that job. Keep this guide, development instructions, research fixtures and operator notes outside their loaded instruction paths. Do not paste this guide into the official room.

### 0.1 Changes from V5

| V5 decision | V5.1 competition default | Reason and promotion condition |
|---|---|---|
| Six roles and two pairs are P0 | Three active seats in profile H3. Retain all six roles in H6 | Fewer handoffs to debug. Use H6 only after an uninterrupted rehearsal and a useful measured result. |
| Pruner Q-learning is P0 | Use a deterministic selector. Run masked Q-learning separately in practice | A working update equation alone gives no evidence that the policy makes better decisions. |
| Model tiers L0–L4 and escalation | One fixed, locally verified model setting per active seat. Escalate verification when risk rises | Test additional profiles only where the actual runtime exposes the controls. |
| Generic transport plus agent dispatch | One native BAND delivery per handoff, with a separate controller authorization record | Avoid the receiver running once from the mention and again from local dispatch. |
| Git CAS and SQLite transactions | Journal each proposed ref advance, recover it, then expose the accepted result | A Git update and a database commit have different crash boundaries. |
| First scheduled clean release on Dec 19 | Rehearse export, recording and offline build on day one | Eligibility problems are expensive to discover on submission day. |

P0 means the recommended competition implementation. P1 means a measured optional enhancement. P2 means a research experiment. Only the organizer can set event eligibility rules. H3 and H6 are internal configuration names.

### 0.2 Navigation and scope

- **First rehearsal.** Read sections 1–3, then use the first three mandate blocks in section 4. Prove a real handoff and an independent check before building a scheduler.
- **Controller.** Implement sections 5–9 in small slices using the phase plan. Prioritize a single stage and a single candidate. A table defines stored information, not a requirement for a separate service per table.
- **Frontend.** Read section 14 and implement F0–F4 alongside phases 1–5. Keep it separate from the service and never replace BAND.
- **Release.** Run the relevant checks in section 10 and assemble the evidence in section 13. Skip section 11 until the competition path works.
- **If the bridge stalls.** Keep a genuine three-seat Desktop run working in isolated, authorized workspaces. Use a simple preconfigured verifier and immutable snapshots. Remove features whose guarantees cannot be enforced, disclose any missing controller guarantees and do not claim the full kernel. Preserve independent checks, the offline release and all event requirements. If isolation or autonomous execution cannot be established, stop that run with the evidence intact.

## 1. Complete the event checks before an evaluated run

The [December event page][event] takes precedence over general platform guidance. The public page still described the specific assignment as secret when reviewed on 13 December. Read the participant announcement and current rules at kickoff. Do not infer stage names, endpoint contracts, weights or a submission command from these examples.

| Item | Action | Evidence to retain |
|---|---|---|
| Time | Run during 14 December 18:00 to 21 December 18:00 CET, 2026, equivalent to 17:00 UTC on each date. Design and rehearse beforehand. Disclose reused assets. | UTC start and end, rule capture date, baseline revision, list of reused tools and licenses |
| Team and accounts | Confirm 1–6 people, age 18+, team registration, usable BAND and coding-provider access. | Registration check kept private |
| Coding seats | Use at least three distinct coding-agent seats together in BAND Desktop. Each needs its own generic mandate. The same runtime and model may be shared. | Roster with mandate paths and hashes, actual participant handles and meaningful turns |
| Autonomy | Post the authorized job once. No manual steering or permission decisions during the evaluated execution. | Keep the original footage and complete room export from that run |
| Service | Build and start in a clean container with outbound access unavailable. Follow the actual environment and test contract. | Build, readiness, functional and regression evidence for the final tree |
| Submission | Provide a public GitHub repository, mandate files, `FACTORY.md`, Desktop room export, PDF presentation, video, team name, project name and description. Work must be original and MIT-compliant. | Check the form from start to finish, including access without a BAND account |
| Judging | Report stage results, application quality and agent collaboration separately. | Actual tests, observed behavior and attributable handoffs. Leave official weights blank until released. |

The video must be **at most five minutes** and show the actual BAND Desktop room producing the solution plus a walkthrough. The event lists a YouTube link or upload. Prepare an upload as a fallback and check the form. A task-specific mandate, missing room recording or a clean service that fails to start puts the entry at risk of disqualification or zero credit. A transcript alone cannot satisfy the video requirement.

### 1.1 Resolve these at kickoff

- Capture the unmodified job, stage order, published tests, scoring rules, release interface, allowed starter files and applicable redistribution conditions. Record the source version and an exact byte digest.
- Check which base images, package mirrors or bundled dependencies the **judge** provides. Confirm the target platform, working directory, start command, protocol, health check, timeouts and any required persistence.
- Confirm what counts as an export, whether a full Desktop transcript is acceptable, the procedure for sensitive content, and whether fresh attempts or partial submissions are allowed. Never assume a rerun is authorized.
- If the organizer supplies later stages, follow its defined delivery procedure. Keep stage revisions separate. Never add your own mid-run guidance to repair the application.
- Use only authorized materials. Keep private tests, credentials, personal information and unapproved source files out of the public tree and room. If a format or redistribution rule is unclear, record the question and check with the organizer before publishing.


## 2. Run profiles and ownership

### 2.1 H3 is the baseline

| Component | Owns | Forbidden |
|---|---|---|
| Boss, coding seat | Derive requirements from the job, propose dependency order and acceptance checks, route ready work, inspect stage evidence | Editing candidates, bypassing a gate, self-certifying completion |
| Generator A, coding seat | Implement and repair in its assigned writable workspace, add development tests, submit a snapshot | Changing protected checks, budgets, accepted refs or another candidate |
| Discriminator A, coding seat | Independently read the frozen candidate and original requirements, author test proposals, reproduce and report failures | Editing the product or weakening the acceptance criteria |
| Kernel, ordinary software | Verify identity and state, authorize operations, store snapshots, execute checks, settle resources, apply integration, report results | Making semantic assumptions on behalf of reviewers or sending a second agent dispatch |
| Selector, ordinary software | Rank eligible candidate checkpoints under fixed rules and recommend retention | Adding spend, approving its own test results or counting as a seat |

The Boss should perform substantive engineering work, such as a dependency analysis or an executable acceptance plan. The checker should produce and evaluate independent checks. Decorative messages, receipt-only roles and scripted mocks do not count as meaningful collaboration.

```mermaid
flowchart TD
    J["One authorized job"] --> B["Boss plans one stage"]
    B -->|BAND| G["Generator A submits a snapshot"]
    G -->|BAND| D["Discriminator A proposes checks"]
    D --> K["Kernel runs independent checks"]
    K -->|Defect with budget| R["Checker sends a BAND repair request"]
    R --> G
    K -->|Checks pass| N["Checker reports to Boss via BAND"]
    N --> I["Boss requests verified integration"]
    I -->|More work| B
    I -->|Regression| P["Preserve last accepted checkpoint"]
    I -->|All stages ready| F["Clean offline build and service tests"]
    K -->|Blocked or exhausted| P
    F -->|Failed| P
    F -->|Passed| A["Record service result and evidence"]
```

Arrows to the kernel are scoped tool calls. Every transfer of work between seats must be an actual targeted BAND message. On a stage pass, the checker returns evidence to the Boss. The Boss requests integration and finalization through the kernel. A final-stage failure may re-enter repair only through a new authorized attempt with enough reserve. The diagram shows the conservative stop path.

### 2.2 H6 preserves the original architecture

Add Generator B, Discriminator B and the Pruner seat when the comparison is justified. H6 retains all six V5 identities. The Pruner seat compares evidence and proposes one permitted action. A deterministic policy function checks eligibility and applies a fixed tie-break. The kernel alone mutates state. A numerical policy never counts as a coding agent.

1. Activate the second pair only for an unresolved, high-value decision with a funded alternative and review. Before the official run, choose and freeze the profile. H3 never creates extra seats during execution.
2. Fork A and B from the same accepted parent with comparable initial limits. Give them different implementation strategies while keeping the objective and public information identical. If B starts late, record unequal spend and recheck both on the same suite before ranking.
3. Each checker tests its own pair. Send new confirmed checks through the kernel to a versioned union suite and evaluate both candidates again. Cross-check an opponent only after the independent attempts are saved.
4. Both checkers route the resulting evidence to the Pruner through BAND. It sends a reasoned action to the Boss, who requests kernel execution. If a pair cannot finish, retain its status and do not invent a comparison.
5. Suspend the losing alternative by immutable snapshot and manifest. Restore only after checking specification, base and suite compatibility. On a changed base, create a new candidate and validate again.

If capacity is limited, compare one A snapshot with its repaired successor in H3. This demonstrates reversible checkpointing, not independent two-pair competition.

## 3. Prove the BAND path first

Use [Desktop setup][install], [agent settings][agents], [room controls][rooms] and [mention routing][routing]. Desktop can launch Codex directly. The Python [Codex adapter][codex] is a separate integration path.

### 3.1 Windows and runtime preflight

1. On Windows x64, install the current supported BAND Desktop build. Confirm a supported coding runtime is installed and signed in. Verify Git, a compatible Python version, uv and a functioning Linux container engine. Record the actual versions and the selected local model configuration. Do not copy model IDs or price assumptions from V5.
2. In Desktop, enable the chosen provider under Settings → Integrations. Create three distinct agents with separate absolute working directories. Assign individual mandates and run each runtime check. Create a dedicated practice room. Check that the selected workspace boundaries are really enforced.
3. Permit the minimum tools and paths needed. Test a permitted snapshot submission and a denied write to a harmless test fixture representing protected state. If allowed work still prompts, fix the narrow permission or tool design before launch. Never grant blanket host access to keep a run moving.
4. Check [runtime settings][settings] for permission waits, unanswered questions, idle restart, room activity visibility and broadcast behavior. Use explicit delivery mentions. Ensure profile names and references in text do not trigger extra recipients. Limit displayed data before recording. Never rely on a display filter to sanitize a full export.
5. Conduct a small **unrelated** rehearsal with actual code, a plausible failing condition, a genuine independent check and an automated response. Test that the recipient can retrieve the candidate, requirements and logs. A scripted [routing tutorial][handoffs] is a connectivity check only.
6. In Room actions → Transcript → Download, choose **Full transcript** when available. Reopen the downloaded file and match the job, actors and handoffs to the recorded run. Desktop documents this action, while the [plan page][pricing] also lists on-demand export under Pro. Verify the actual account early. Preserve and clarify any required native export format. Do not assume a paid plan is necessary.

```powershell
# Local preflight examples. These tools must already be installed.
git --version
python --version
uv --version
docker version
band doctor
```

Desktop documents a 5,000-character composer limit. Keep the kickoff message concise. If the assignment is longer, use an authorized immutable job attachment or reference with a checked hash, following the organizer's delivery instructions. Test access from all seats first.

### 3.2 Exactly one path triggers a seat

Use native Desktop routing for H3. The sender requests a prepared handoff from the local controller, posts it once through BAND with one actual delivery mention, and returns. The recipient claims the referenced work through its scoped tool. No controller polling loop launches another coding runtime. An SDK implementation may replace this path only after proving the same Desktop-visible collaboration and evidence requirements.

A tool identity must come from an isolated seat channel, for example a per-worker OS identity and restricted IPC, never from a role string supplied by the model. Separate directories under one unrestricted user do not establish that boundary. Test the chosen Windows or Linux integration. If identity cannot be enforced, describe the limitation, restrict the prototype to practice and repair the boundary before claiming protected execution.

The proposed `hf-seat` client may access only the operations allowed by the caller's role. It receives short-lived work references, never the controller's database credentials or host container socket. No ordinary seat can use operator commands. Do not let a local claim or outbox intent stand in for proof that BAND delivered a message.


## 4. Generic seat mandates

Create a separate file for each enabled seat. The following six blocks are proposed file contents. Review them across two unrelated rehearsal jobs and against the [organizer's mandate guide][mandates]. Keep handles, actual paths, per-run budgets, application behavior, job-specific test expectations and endpoint details in the runtime job or an approved mapping. Apply the same review to any automatically loaded instructions.

### 4.1 `mandates/practice/boss.md`

```text
Owns
Read the supplied job. Propose traceable requirements, dependencies and independent acceptance checks. Order required work and preserve the release allowance.

Picks up work
Start from the authorized job or a verified stage report. Consult the current accepted snapshot and remaining limits.

Passes work on
Request one authorized assignment per ready owner. Mention the assigned generator in the room with the job references, goal, acceptance criteria and prepared work reference. After verification, request integration or final checks through the controller.

Stops or refuses
Never edit the product or approve your own proposal. Do not invent missing requirements. Record unresolved mandatory ambiguity, unavailable access or exhausted limits and preserve the last accepted result.
```

### 4.2 `mandates/practice/generator_a.md`

```text
Owns
Implement the smallest complete change in the assigned writable workspace. Keep existing accepted behavior intact. Write development checks appropriate to the change.

Picks up work
Claim a current assignment or a verified repair request. Read its source requirements, base snapshot, allowed scope and limits.

Passes work on
Submit an immutable candidate through the controller. Mention the assigned checker in the room with the work reference, candidate reference, relevant requirements, checks attempted and remaining uncertainties.

Stops or refuses
Decline expired assignments, out-of-scope writes and changes to protected checks. Do not claim acceptance from your own tests or continue after the allotted attempts.
```

### 4.3 `mandates/practice/discriminator_a.md`

```text
Owns
Inspect the frozen candidate and original requirements independently. Propose boundary, failure and regression checks in separate staging. Request isolated execution and examine the evidence.

Picks up work
Claim the generator's current candidate handoff. Verify that the supplied evidence identifies that candidate and the current job.

Passes work on
Send a confirmed defect to the assigned generator with the expectation, observation and reproduction reference. Send a passing or unresolved report to the designated decision owner. Use one targeted room handoff for each authorized decision.

Stops or refuses
Never edit the candidate, weaken a check or rely only on a generator's summary. Distinguish an infrastructure failure, an ambiguous requirement and a reproducible defect. Stop when repair is unfunded.
```

### 4.4 `mandates/generator_b.md`

```text
Owns
Develop an independent strategy from the assigned starting snapshot. State its assumptions and tradeoffs. Respect the common objective and resource limits.

Picks up work
Claim an authorized alternative assignment or a verified repair. Read only the permitted job, workspace and evidence.

Passes work on
Preserve the independent attempt before consulting other candidates. Submit a frozen snapshot and mention the assigned alternative checker with its references, checks and limitations.

Stops or refuses
Never modify another candidate, controller state or protected checks. Decline a stale base, missing scope or an exhausted allowance.
```

### 4.5 `mandates/discriminator_b.md`

```text
Owns
Review the independent alternative against the job. Look for an overlooked assumption, boundary or regression. Stage new checks separately for reproduction.

Picks up work
Claim the assigned alternative or an authorized cross-check. Confirm the snapshot and comparison conditions before interpreting evidence.

Passes work on
Return reproduced failures to the assigned generator. Send comparable evidence or a precise reason comparison failed to the designated decision owner through the room.

Stops or refuses
Do not edit candidates or protected tests. Decline stale evidence and comparisons on different requirements or environments. Respect remaining limits.
```

### 4.6 `mandates/pruner.md`

```text
Owns
Compare candidate evidence under the supplied decision rules. Explain the tradeoff, preserve recoverable alternatives and recommend only an available action.

Picks up work
Review comparable evidence from the assigned checkers and the controller's current allowance, legal actions and checkpoint references.

Passes work on
Mention the planner in the room with one recommendation, supporting references, uncertainty and the alternative to retain. The controller validates and performs state changes.

Stops or refuses
Never spend extra resources, delete a checkpoint, alter a policy or declare the product released. Refuse an unsupported comparison or an action outside the permitted set.
```

## 5. Handoff protocol and state

### 5.1 Use a small room message and a complete authorized packet

This example is synthetic practice data for an application-level envelope. It is not a BAND SDK request. Select the recipient using the actual BAND mention control. The local resolver maps opaque references to immutable objects after authorization.

```json
{
  "v": 1,
  "run": "practice-01",
  "stage": "stage-1",
  "task": "task-03",
  "attempt": 1,
  "lease": 7,
  "handoff": "ho-019",
  "parent_handoff": "ho-018",
  "kind": "REVIEW",
  "sender": "generator_a",
  "recipient": "discriminator_a",
  "spec_ref": "spec-01",
  "base_ref": "base-02",
  "candidate_ref": "candidate-03",
  "requirements": ["req-02"],
  "artifacts": ["manifest-03", "checks-03"],
  "summary": "Candidate ready for independent checks."
}
```

Enforce a strict versioned schema. Reject unexpected keys, duplicate identifiers with changed contents, oversized arrays or text, unknown recipients, wrong room, stale scope and unknown artifacts. An ID is a reference, never a path, argument list or permission. Hash the canonical payload. A distinct delivery can repeat a handoff, so deduplicate by the logical operation as well as native message ID when available.

### 5.2 Allowed message sequence

| Sender | Recipient | Kind | Controller condition |
|---|---|---|---|
| Job owner | Boss | JOB | Authorized run opened once, immutable job available |
| Boss | Assigned generator | ASSIGN | Ready dependencies, valid lease, work and review funded |
| Generator | Paired checker | REVIEW | Current frozen snapshot and original source references readable |
| Checker | Paired generator | REPAIR | Reproducible defect, new fenced attempt, sufficient cap |
| Checker | Boss in H3, Pruner in H6 | EVIDENCE | Current check report, including unresolved cases |
| Pruner in H6 | Boss | DECISION | Comparable inputs or an explicit reason to defer |
| Boss | Job owner or permitted status channel | RESULT | Machine status and immutable evidence references. No request for steering. |

H6 may also authorize a checker to review the opposing snapshot. Give it a new bounded REVIEW reference and preserve the comparison suite. Do not auto-reply to terminal notices, receipts or unrelated traffic.


### 5.3 Delivery and replay

1. **Prepare.** In one short local transaction, validate the role, task version and lease, reserve the needed resources, persist a unique handoff with expected recipient, and append an event. Return the committed reference to the sender.
2. **Send.** Only that seat posts the message once using BAND. Record the native receipt or ID when exposed. The outbox records intent and reconciliation state. It is not a second dispatcher.
3. **Claim.** Authenticate the receiving tool connection, compare the immutable envelope, atomically claim once and expose only scoped data. A duplicate returns the stored outcome or in-progress status. It never schedules a second operation. A claim may arrive before the send receipt.
4. **Reconcile.** When delivery is uncertain, consult supported receipts, prior claims and trusted history. Never automatically replay a billable action merely because a timeout elapsed. Keep unresolved reservations charged. A late claim after expiry cannot mutate state. If the run cannot resolve ambiguity autonomously, mark it blocked or incomplete and preserve evidence.
5. **Account.** Log sender, receiver, expected and actual work, references, timestamps and any native message ID. Reconcile with the full transcript. Without a trusted sender or delivery interface, clearly label what is controller-verified and what is verified by later transcript inspection.

### 5.4 Minimal data model

Use Python 3.12 or newer after compatibility checks, Pydantic v2 at untrusted boundaries, `asyncio` for waiting and worker management, local SQLite in WAL mode with one guarded writer, Git for immutable revisions and SHA-256 for content. Pin a working Python and lockfile after smoke testing. Keep all database users on one host and off network shares. Set foreign keys on every connection and choose a tested durability setting. Never hold a write transaction across a network, Git or test call.

| Table or object | Required fields and invariants |
|---|---|
| `runs` | Unique run, mode, profile, room, spec/config/mandate/model hashes, start, deadline, accepted ref, phase and terminal reason |
| `requirements` | Key by run, spec version and requirement ID. Preserve source byte range, hash, mandatory flag, behavior, checks and uncertainty |
| `tasks` | Task ID, stage, dependency IDs, read/write set, required checks, status, absolute attempt count, lease epoch and expiry |
| `handoffs` | Unique run and logical handoff, expected sender/recipient, payload digest, parent, state, expiry, optional native message ID unique per room |
| `reservations` | Unique operation and dimension, reserved upper amount, actual or unknown, outstanding amount, reconciliation state |
| `candidates` | Parent commit, staged commit and tree, manifest, owner, lease, spec and lifecycle. Immutable after snapshot |
| `evidence` | Candidate tree, spec, suite, harness, image, dependency, config and seed digests, requirement, expectation, observed output reference, verdict, duration and validity |
| `integration_intents` | Operation ID, expected ref and parent, proposed integrated commit, matching evidence, status. One unresolved intent per accepted ref |
| `events` | Append-only per-run sequence, operation ID, event kind, UTC time and redacted payload digest |
| `policy_transitions` | Research only. Unique transition, state, mask, action, next state and mask, reward components, evidence, before/after policy versions |

**Run lifecycle.** CREATED → PREFLIGHT → RUNNING → FINALIZING → COMPLETE, INCOMPLETE or BLOCKED. Permit early terminal BLOCKED or INCOMPLETE on a recorded reason. Terminal runs are immutable. Restart only a nonterminal run with matching fingerprints and allowed recovery.

**Task lifecycle.** PENDING → READY → LEASED → RUNNING → VERIFYING → ACCEPTED. VERIFYING may enter REPAIR → READY within limits. An unrecoverable task enters FAILED or BLOCKED. ACCEPTED requires verified integration. A failed stage never silently unblocks its dependents.

**Candidate lifecycle.** ACTIVE → FROZEN → ELIGIBLE → INTEGRATED. A frozen or eligible candidate can be SUSPENDED or REJECTED. Restoring a compatible suspension returns it to FROZEN for rechecking. A repair creates a new revision. Never edit the original evidence.

## 6. Scheduling and spending

### 6.1 Compile the job

For each requirement keep the original text span, acceptance behavior, dependencies and mandatory status. Have the Boss propose a plan and the checker compare it with the original. Reject unknown dependencies, cycles, duplicate IDs and omitted mandatory items. A schema-valid plan can still misunderstand the job. Keep uncovered clauses visible and mark ambiguity UNCERTAIN.

Use `graphlib.TopologicalSorter` to validate a frozen graph. Keep an indegree map and ready heap if needed. Rebuild the graph on a new authorized stage. Revalidate changed requirements, their dependents and shared contracts. Freeze pre-existing evidence under its original version. Never append tasks to a prepared sorter.

```python
def ready_key(mandatory, risk, remaining_path_ms, age_ticks, task_id):
    # heapq returns the smallest key. Larger risk, duration and age go first.
    return (0 if mandatory else 1, -risk, -remaining_path_ms, -age_ticks, task_id)

assert ready_key(True, 0, 1, 0, "m") < ready_key(False, 2, 99, 9, "o")
assert ready_key(True, 2, 1, 0, "a") < ready_key(True, 1, 10, 4, "b")
```

Propagate required priority to dependencies of mandatory work. Use a stable ID for ties. Recompute queued age at scheduling checkpoints or use enqueue order. Serialize overlapping writes including directory descendants, normalized case and shared build files. Default to one active implementation and one isolated test slot. Expand only with measured headroom.

### 6.2 Decide effort

- **Routine** work uses the fixed generator and independent stage check. Use deterministic tools for mechanical subtasks. A purely deterministic bypass is ineligible as the entire official run.
- **Uncertain or high-impact** work adds independent boundary and full regression checks. Unknown dependencies force a full check. Do not lower the verification floor to fit a smaller budget.
- **Stalled** work gets a revised plan or a funded alternative in H6. Stop after three implementation attempts per task including the initial one, or after two comparable non-improving repairs. Maintain these counters across retry, restoration and switching. Defer if the next attempt cannot include verification.
- **Research** profiles may restore V5 tiers and model routing. Compare `small_cost + (1 - p) × large_cost + incremental_check_cost` against direct large-model cost under the same correctness floor. For costs 2, 8 and 1, the small-first path needs `p > 3/8` to be cheaper. This is illustrative arithmetic. Require comparable historical observations and include failed attempts before using it.


**P1 after profiling.** Send short packets with source references, the current tree, constraints, compact failure excerpts and remaining allowance. Fetch original material on uncertainty. Use an affected-test index only for intermediate checks. Scope caches to deterministic evidence with the exact tree, suite, harness, environment, dependencies, configuration and seed. Bypass caches at release. A new stage or shared configuration change forces a full check. Track the overhead before keeping this optimization.

### 6.3 Account for what can actually be controlled

For each enforceable consumable dimension, permit development only when `spent + open_reservations + new_upper_bound + release_hold ≤ cap`. Perform check and reservation in one short write operation, such as a single-writer transaction using `BEGIN IMMEDIATE`. Use integer quantities and explicit units. Charge the complete assignment, expected review and required checks. A bound on active turns is independent of total admissions.

A release operation has its own reservation. Consume its hold once, never add it twice. Unknown actuals keep their reserved debit until resolved. If provider usage exceeds the estimate, record the overrun and stop new work. Do not equate local admission counts with model invocations. Native agents may consume tokens before a local claim. Mark unavailable provider information UNKNOWN and estimates ESTIMATED. Enforce a financial ceiling only where the provider and account actually support it.

For time, compare projected completion with a monotonic stop point. Record UTC timestamps separately. Account for queued tests and elapsed time. Protect enough wall time for a measured clean release, evidence checks and a contingency margin. Keep video editing and upload time outside the autonomous job. For capacity, cap simultaneous worker and container reservations, measured memory, PID count, CPU and scratch usage. Stop safely before disk pressure threatens the ledger.

**Illustrative check.** With 10 total units and 2 held for release, two simultaneous 5-unit development requests must result in exactly one admission from an empty ledger. A timed-out operation with unknown use does not immediately free those 5 units.

## 7. Verification, selection and recovery

### 7.1 Turn a counterexample into evidence

1. Freeze the generator's allowed changes into a content-addressed candidate. Record its expected parent, tree, spec, environment, manifest and lease. Submit only allowed regular files. Reject path traversal, unauthorized metadata, escaping links, reparse points, case collisions and oversized payloads.
2. Let the checker read that frozen snapshot and the original source requirements. It submits a proposed check to separate staging with a requirement ID, expected behavior, observed behavior, allowed test reference, candidate reference, seed and rationale.
3. Independently validate the expectation against an authorized oracle or unambiguous requirement. Reproduce in a clean, restricted runner. Treat assistant-authored tests and artifacts as untrusted. A repeatable test with a wrong expectation is still invalid. The checker cannot promote its own test into a protected suite.
4. Run basic checks, targeted tests, required behaviors, boundary cases and integration regressions. Use the full required suite for releases. Recheck a flaky observation with the same seed and fresh state, then mark it UNCERTAIN if unstable. Separate observed service failures from runner setup errors.
5. Assign VERIFIED, FAILED, UNCERTAIN or UNTESTED to each requirement. Verified coverage is `verified mandatory requirements / all current mandatory requirements`. Report an empty denominator as N/A pending scope review. Unknowns stay in the denominator. Report stage outcomes separately. Internal coverage is not the organizer's score.
6. Send a concise confirmed failure to the paired generator through BAND. Include exact authorized evidence references. Do not provide protected test internals. Deduplicate by behavior, requirement and reproduction digest. Repeated reporting earns no extra work credit.

**Practice-only example.** Suppose a toy job requires repeated imports to leave one copy. A first candidate handles the initial import but persists two copies on repetition. The checker records the two observations, reproduces from a fresh store and requests a repair. The generator submits a new immutable snapshot. The checker reruns both behaviors and unrelated regressions. Retain the first candidate for comparison. These are sample expectations, not observed project results or official challenge details.

### 7.2 Deterministic selector

Consider candidates only on comparable evidence. Require the same job version, parent, suite, harness, environment and applicable seed. Preserve the previous accepted tree throughout. Partition individual stage eligibility from full-service eligibility.

- A mandatory failure, unmet dependency or mandatory unknown bars acceptance of that stage. Cost can never override it. No eligible candidate means repair, restore or an explicit partial outcome.
- Among eligible options, prefer more verified optional behavior, then more predeclared robustness checks passed, then lower comparable observed resource use, then stable candidate ID. Ignore a cost dimension across the comparison if any contender lacks valid measurements.
- Among unfinished options, use newly verified mandatory behaviors and fewer unresolved regressions to choose the next funded attempt. If progress is tied and no attempt is funded, keep the best checkpoint and stop.
- Suspend at most one alternative per task initially. Pin all required evidence and accepted revisions. Evict only unreferenced temporary data. Never claim the alternative would have won without testing it.

### 7.3 Integrate without losing the accepted revision

Keep the canonical Git repository and release refs with the kernel. A writable linked worktree shares Git metadata, so provide workers with isolated copies or checked file snapshots. A path allowlist in a prompt is insufficient. Only the kernel creates a staged integration commit against the expected accepted parent. Check the exact integrated tree, including regressions, before changing the ref.

```text
1. Serialize integration for one run and ref. Validate current epoch and evidence.
2. Commit an INTENT row with operation, ref, expected parent, proposed commit and evidence digest.
3. Outside the database transaction, update the protected ref with Git compare-and-swap.
4. Read the actual ref. In a short transaction, record APPLIED and advance accepted state
   only if target and valid evidence agree. Preserve the previous revision.
5. Release the integration lock only after reconciliation. No downstream dispatch before it.
```

For step 3 use the argument vector `["git", "update-ref", accepted_ref, target_oid, expected_oid]` with server-owned refs and validated full object IDs. Initialize the run ref from a known parent once. Do not interpolate model data into a shell.

| Ref on startup with unresolved INTENT | Recovery |
|---|---|
| Equals target | Verify staged evidence, reconcile APPLIED once and settle outstanding reservations without billing twice |
| Equals expected parent | Recheck run, lease, spec and evidence. Retry the guarded update only if still authorized. Otherwise abandon the intent safely. |
| Different, missing or unverifiable | Freeze downstream work, retain both checkpoints, log a conflict. Rebase or recreate under a new task and rerun checks. Never force the ref. |

Fail closed when the evidence store disagrees with Git. Resolve pending intents before dispatching new work. A restored session recovers visible state, not hidden model memory.


## 8. Prove an offline release

Keep the connected factory separate from the judged service. The factory can use authorized BAND and model connections. The service must build and operate under the official network restriction. Never require a BAND account, provider key, host cache, model download or private package registry to start the judged application.

### 8.1 Factory and runner boundaries

- The trusted controller authorizes jobs. A restricted runner executes an allowlisted build or test template in a disposable environment. Never run candidate code, project install hooks or generated tests in the controller process. Do not mount the controller database, canonical Git store, secrets, host home or Docker socket into an untrusted process.
- Put the builder itself in a disposable, egress-denied environment. Apply CPU, RAM, PID, disk, output and wall-time limits. Prefer non-root execution, a minimal writable area, dropped capabilities and no privilege escalation. Do not let a generated container recipe grant itself host access. Use stricter isolation if required by the environment.
- Reject unauthorized network fetches and external build contexts. Use only judge-available base images and approved packaged dependencies with integrity records. For Python, an approved local dependency bundle and offline installation may be appropriate. A lockfile alone does not include package bytes.
- Keep the judge build context minimal. Use a fresh clone of the actual public revision or a byte-identical tracked snapshot, with no local caches or untracked inputs. Record the platform, allowed base digest, package hashes, build tool and service image identity.

### 8.2 Test the actual service

These are diagnostic examples for an isolated, pre-provisioned Docker test worker. Adapt the context, resources and interface to the released task. Do not run these examples on arbitrary untrusted recipes on a personal host.

```sh
docker buildx build --load --no-cache --network=none --tag hf-practice:check ./service
docker run --detach --name hf-practice-check --pull=never --network=none \
  --cap-drop=ALL --security-opt=no-new-privileges --pids-limit=128 \
  --cpus=1 --memory=512m hf-practice:check
```

- Docker's build network flag applies to `RUN` instructions. It cannot certify the whole builder was offline. Separately deny builder egress and check that all necessary base and frontend materials are available under the judge's conditions. An already warmed local build is weak evidence.
- A detached container ID does not establish readiness. Poll within a bounded deadline, check for early exit, execute at least one valid behavior and one invalid or boundary case using the organizer contract, then rerun the full required suite and test a clean restart.
- With Docker networking set to `none`, use a trusted loopback probe inside the network namespace or the official harness. For a service with no built-in probe, a separately provisioned test helper can share that namespace if allowed. Ordinary host port probing is unsuitable here. For a CLI job, test actual stdin, stdout and exit status instead.
- Save timeout, exit status, redacted logs, resource observations and probe results before the test worker cleans up only its own run-scoped resources. Distinguish an unavailable base image from a missing runtime asset. Both block release until resolved.

The final service tree must match exactly the tested tree. Adding packaging evidence must not change service inputs. Recheck the public checkout and digest after packaging. If the integrated service changes, run the complete release gate again under the event rules. Do not manually patch a recorded result.

## 9. Repository layout, interfaces and sample configuration

Use one public repository with a small service build context. Keep private operational data outside it.

```text
HordeForge/
  README.md                 # judge-first quick start and known limitations
  FACTORY.md                # role map, evidence, reuse and reproducibility
  AGENTS.md  STATUS.md  SPEC.md
  pyproject.toml  uv.lock
  configs/                  # public templates only
  mandates/                 # one file per enabled seat
  src/hordeforge/
    cli.py  contracts.py    # operator entry and data validation
    kernel.py  ledger.py    # trusted state, intent journal and budgets
    seat_tools.py           # scoped client boundary and role-specific operations
    band_bridge.py          # native handoff references, receipts, mock transport
    scheduler.py            # dependency order, attempts, leases
    workspace.py            # snapshot, integration and recovery
    checks.py  release.py   # isolated runner contract and release evidence
    selection.py            # deterministic first, experimental policy separately
    reporting.py            # evidence summaries and redacted public manifest
    observer/               # required read-only Foundry Control; see section 14
  service/                  # judged output, approved assets and build recipe
  tests/                    # controller, failure injection, contract, release
  examples/                 # unrelated fixtures, never loaded as mandates
  evidence/                 # approved public export, manifest, report and digests
  research/                 # optional policies and benchmark tasks
```

Do not blindly ignore the only room export. Explicitly allowlist reviewed public artifacts. Keep raw logs, credentials, private checkpoints, model sessions, sensitive recordings, local databases and secret-bearing config out of Git history. Only package the organizer-required authentic evidence after review. If the challenge dictates a different build context or file layout, use its contract.

### 9.1 CLI to implement

| Proposed command | Expected effect |
|---|---|
| `uv run hf doctor --config configs/practice.toml` | Report versions, missing inputs, permissions and transport status. Label a manual or unverified live check honestly. |
| `uv run hf run --config configs/practice.toml --job examples/toy.md` | Start an isolated rehearsal, clearly marked mock or live practice |
| `uv run hf prepare --config configs/event.toml` | Validate the actual launch profile and freeze a manifest. Arm the controller without silently posting the job. |
| `uv run hf status --run-id RUN_ID` | Read only. Show current stage, holds, outstanding work, last accepted tree and reasons. |
| `uv run hf resume --run-id RUN_ID` | Reconcile only an authorized nonterminal run before continuing. Never silently retry uncertain external work. |
| `uv run hf report --run-id RUN_ID --out report.json` | Produce service and submission status, stage evidence, usage confidence and blockers |
| `uv run hf observe --run-id RUN_ID --port 8765` | Start local read-only Foundry Control; no agent dispatch or state changes |
| `uv run hf check-package --manifest evidence/manifest.json` | Recompute hashes, compare service tree and room references, and identify missing public materials |

Authorized seat actions are `claim`, `read`, `propose-plan`, `snapshot`, `propose-check`, `evaluate`, `prepare-handoff`, `recommend` and `request-integration`. Map the permitted subset to each role in section 2. Authenticate before reading any referenced record. The controller performs all protected writes.

### 9.2 Practice-only configuration

```toml
[run]
mode = "practice"
profile = "H3"
transport = "mock"
seed = 42
model_switching = false
learning = false
exploration = 0.0

[limits]
max_concurrent_implementations = 1
max_test_containers = 1
max_total_admissions = 30
release_hold_admissions = 3
max_implementation_attempts_per_task = 3
max_nonimproving_repairs = 2
max_recovery_attempts = 2
max_suspended_alternatives = 1
wall_seconds = 1800
release_hold_seconds = 420
lease_seconds = 180
runner_cpus = 1
runner_memory_mib = 512
runner_pids = 128
scratch_mib = 2048
max_log_bytes_per_check = 65536
```

These are toy parameters. A lease is for a bounded operation. Renew only with confirmed progress before expiry and never beyond the absolute deadline. An initial budget must allow the full minimum handoff path plus test and release operations.

A live event profile must use real BAND Desktop collaboration, resolved handles, room and job identities, locked model settings, real allowance and provider-limit records, actual start and stop times, measured release reserve, approved runner commands, trusted workspace roots and verified evidence destinations. Reject mocks, expired times, unresolved placeholders, unsafe paths, an empty mandatory test plan or a missing seat. Use the organizer's kickoff mechanism to bind a job if its ID is only created at launch. Ensure an identical handoff rehearsal on this setup. No automatic purchases, installs, model changes or policy updates during a recorded attempt.


## 10. Verification matrix and definition of done

Implement tests with `pytest` and small independent fixtures. Use property tests for state transitions, budgets and selection. Tag mocks, local integration, live practice and evaluated runs distinctly. Store the command, observed result, runtime versions and redacted artifact hash for each executed check. Leave unexecuted tests marked pending.

| ID | Exercise | Expected result |
|---|---|---|
| T01 | Give two unrelated jobs the same mandates | No problem-specific hints or edits between jobs |
| T02 | Submit a cycle, a missing dependency and an uncovered required clause | Deterministic errors for invalid graphs. Missing coverage remains visible and blocks completion. |
| T03 | Queue optional high-risk work ahead of a mandatory prerequisite | Required chain dispatches first. Overlapping writes remain serialized. |
| T04 | Deliver an identical REVIEW twice, then change its payload under the same ID | One accepted operation, no duplicate spend, collision rejected |
| T05 | Let a stale worker return after lease expiry and assignment to a new epoch | Old result quarantined, accepted ref and current lease unchanged |
| T06 | Race two requests of 5 units with a cap of 10 and a release hold of 2 | One succeeds, one is rejected. Unknown usage stays charged. |
| T07 | Interrupt after reservation, after send and before receipt | Replay only safe local work. No blind resend, double charge or invisible loss. |
| T08 | Exercise mismatched identity, out-of-scope fixture write and oversized output | Denial and bounded logs. No protected files or host secrets exposed. |
| T09 | Provide a deterministic defect, a faulty expectation, a flaky check and a broken runner | Separate verified failure, invalid test, uncertainty and infrastructure status |
| T10 | Change a protected suite, shared dependency or authorized stage | Rebuild affected tasks. Stale passes and incomparable rewards cannot transfer. |
| T11 | Attempt two integrations against the same parent | First valid update accepted. Stale sibling rejected and retained for review. |
| T12 | Interrupt immediately before and immediately after Git CAS. Recover twice. | Correct old or new ref reconciled, one applied record and no repeated effects |
| T13 | Trigger an integration regression and exhaust the repair cap | Prior accepted commit preserved. Report incomplete with next failed requirement. |
| T14 | Build on a fresh isolated worker and exercise the real startup contract | Offline build, readiness, behaviors, full suite and restart pass on the final tree |
| T15 | Send one real task through Boss, generator and checker, then exercise a repair | Real room messages, matching snapshots and tests, successful authorized handoffs without steering |
| T16 | Remove the recording, change the packaged tree or use a filtered transcript in a practice package | Submission stays unready even if service tests passed |
| T17 | H6 only. Suspend and restore a competing checkpoint after a suite change | No decision on mismatched evidence. Revalidate both on the new suite. |
| T18 | Research only. Test all state encodings, masks, duplicate transitions and frozen policy | Only legal actions update once in practice. Zero changes to frozen policy. |

**Service status.** COMPLETE means every current mandatory requirement is verified on the integrated revision and the full clean release succeeds. INCOMPLETE preserves useful progress with unmet requirements. BLOCKED reports an unsafe or unavailable prerequisite. State exactly what failed and what was preserved.

**Entry status.** Track evidence completeness separately as PENDING, READY_FOR_REVIEW or MISSING_EVIDENCE. Readiness requires the authentic evaluated run, a matching export, actual room footage, working public materials and the current submission fields. A complete technical run may still be missing evidence. A partial application may still be worth submitting if allowed. Only record SUBMITTED after real platform confirmation.

Frontend acceptance scenarios U01–U10 in section 14.6 are additional team deliverable checks, not organizer test IDs. Keep their results separate from service and entry status.

## 11. Optional experiments after H3 works

### 11.1 Preserve the learning design without overclaiming

Keep V5's four ternary features and six actions. Store progress, gap in comparable verified coverage, remaining spendable fraction and uncertainty. Use base-three indexing and an explicit fallback for missing observations. Only compare at genuine candidate decisions. A single-candidate task need not supply a learning transition.

| Feature | Example bins frozen before practice evaluation |
|---|---|
| Progress | 0 for no gain or any new regression, 1 for positive gain without regression, 2 if coverage reaches 90% with no new regression. Apply bin 2 first. |
| Absolute coverage gap | 0 below 0.10, 1 from 0.10 through 0.30, 2 above 0.30 |
| Remaining spendable fraction | 0 below 0.25, 1 from 0.25 through 0.60, 2 above 0.60 |
| Uncertainty | Fraction of mandatory requirements uncertain or untested. Use the same boundaries as gap. |

Four features with three values each produce `3^4 = 81` states. Six actions yield 486 entries, or 1,944 bytes at four bytes per entry. Count how much of the table actual trajectories reach. Log actual visited state-action pairs, legal action masks, fallback rates and terminal outcomes. Different remaining attempts, dependency bottlenecks and restore costs can map to the same state.

Mask the six V5 actions before selection and bootstrap. Continue only funded active candidates, suspend only a recoverable live alternative, restore only a validated checkpoint, select only an eligible candidate and request budget only within the pre-authorized cap. No action may override the kernel. A budget request is internal to the Boss and cannot prompt the operator.

```python
def encode_state(p, g, b, u):
    if any(type(x) is not int or x not in (0, 1, 2) for x in (p, g, b, u)):
        raise ValueError("invalid feature")
    return ((p * 3 + g) * 3 + b) * 3 + u

def update_q(old, reward, next_values, legal, terminal, alpha=0.1, gamma=0.9):
    allowed = [x for x, ok in zip(next_values, legal, strict=True) if ok]
    if not terminal and not allowed:
        return None  # defer without training until resolved or terminal
    bootstrap = 0.0 if terminal else max(allowed)
    return old + alpha * (reward + gamma * bootstrap - old)

assert len({encode_state(p, g, b, u) for p in range(3) for g in range(3)
            for b in range(3) for u in range(3)}) == 81
assert abs(update_q(0.2, 0.5, [99, 0.4], [False, True], False) - 0.266) < 1e-9
assert abs(update_q(0.2, 0.5, [], [], True) - 0.230) < 1e-9
assert update_q(0.2, 0.5, [], [], False) is None
```

Validate the six-action shape and finite inputs in the storage layer. The reduced arrays above test arithmetic. Seed practice exploration and keep the Boss and verification rules fixed. Commit each unique transition, reward record and policy revision together. Rebuild any in-memory array from the ledger on restart. If data are missing, use the fixed selector and log the reason.

An optional practice reward retains V5's starting weights. Use `clip(2 × Δcoverage + 0.5 × Δrobustness - 0.25 × token_fraction - 0.25 × time_fraction - 2 × new_regressions + terminal, -5, 5)`. Use signed deltas over the same requirements and frozen checks. Robustness is the fraction of a predeclared robustness suite passed. Fractions use incremental consumption divided by nonzero declared run allowances. Count newly regressed mandatory behaviors once. Terminal is +1 for verified completion, −1 for exhaustion with unmet mandatory work, otherwise 0. If a necessary denominator or observation is unavailable, skip this update or start a separately versioned experiment. Never insert a fictitious zero.

### 11.2 Compare the right baselines

| Comparison | Isolated question |
|---|---|
| B0 single coding runtime, practice only, versus H3 | Does independent review help under the same total allowance? |
| H3 versus H6 with fixed selection | Does a second strategy and Pruner seat justify the added cost? This changes several factors at once. |
| Same H6 with fixed versus frozen learned selection | Does changing only the selector improve results? Hold all other options constant. |
| Fixed model versus one routing change | Does the cascade save measured cost without losing mandatory behavior? |

Choose unrelated fixtures covering a small edit, a multi-step behavior and a stateful invariant. Use separate tuning, validation and untouched local holdout jobs. Match starting tree, available models, evaluation version, limits and failure policy. Counterbalance order. Three tasks × three matched repeats × two configurations means **18 runs**. Reduce comparisons before sacrificing the release rehearsal. One matched pair is illustrative only.

Report per-run pass, partial and blocked outcomes, time, interventions, attempts, comparable verified coverage, regression count, actual or unavailable spend, evidence completeness and first-attempt success. Include ranges and sample counts. Promote an optional configuration only if it preserves mandatory behavior and independent evidence, respects the same caps and demonstrates a repeatable gain worth its complexity. An inconclusive comparison keeps H3. This is a project decision, not a scoring rule.


## 12. Build plan

Times are Budapest local time. These are engineering targets within the event window. Bring each gate forward when possible. Keep the last working profile intact.

| Phase | When | Implement and prove | If time slips |
|---|---|---|---|
| 0 | Before kickoff | Prepare profiles, generic mandates, accounts, restricted workspaces and an unrelated three-seat room exercise. Test recording and export. | Resolve BAND permissions and evidence access before optimization. |
| 1 | Dec 14 from 18:00 | Capture official inputs. Implement the job, manifest and minimal controller boundary. Test the service launch convention offline. | Fix the release environment first. Keep one model and one path. |
| 2 | Dec 15 | Complete a thin H3 path with one immutable patch, independent check, evidence return and real room references. | Cut parallel work and dynamic routing. Retain the checker. |
| 3 | Dec 16 | Add bounded repair, stage validation, budget holds and isolated runner. Exercise T01–T10. | Keep one implementation at a time and full tests. |
| 4 | Dec 17 | Finish journaled integration, interruption recovery and fresh offline release. Exercise T11–T14. | Disable caches and use a single accepted ref. No silent loss of audit records. |
| 5 | Dec 18 | Rehearse H3 from a clean start, including live routing, complete recording, downloaded export and package checks T15–T16. | Preserve H3. A missing export or failed startup outranks every experiment. |
| 6 | Dec 19 | Freeze the proven profile. Consider H6 only if already ready for matched testing. Capture the official run once allowed and ready. | Keep H3. Follow organizer policy for attempts. Document actual failures. |
| 7 | Dec 20–21 | Complete approved evidence, slides, video, public-clone checks and event form. Aim to submit by **Dec 21 at 15:00 CET**, three hours before close. | Prioritize a truthful submission under current rules. Never recreate the room history. |

**Frontend milestones integrated with the unchanged backend schedule:**

| Backend phase | Frontend milestone (see section 14.6 for full scope and gate) |
|---|---|
| 1 | Start F0 design/schema. |
| 2 | F1 live H3 view. |
| 3 | F2 evidence and budget views. |
| 4 | F3 release and recovery views. |
| 5 | F4 UI checks and demo. |
| 6 | F5 only if justified; freeze observer config. |

Complete the backend phase gate and its corresponding frontend gate before advancing. Preserve the existing fallback priorities: service correctness, authentic BAND collaboration and eligibility take precedence over UI polish. If an observer issue remains, record it as an unmet team deliverable and retain a truthful CLI/report fallback.

Suggested development prompt for each phase, outside the evaluated room, follows.

> Read the current status, repository guidance and the relevant phase of this specification. Implement only that phase, keeping the previous working path available. Run its checks and record exact outcomes and evidence. Mark anything you could not verify. Do not claim a live handoff from a simulation. Stop at the phase boundary with the next concrete task.

## 13. Evidence and submission

### 13.1 Produce one consistent package

- [ ] In `README.md` lead with the actual service build, start and test commands, prerequisites, approved offline inputs, supported platform and limitations. A judge can inspect and run the output without factory credentials.
- [ ] In `FACTORY.md` explain the problem, active seats, handoff order, mandate hashes, actual runtime choices, work boundaries, selection method, stage table, failed checks and fixes, reuse, costs and unresolved constraints. Identify disabled V5 features explicitly.
- [ ] In `evidence/manifest.json` link run, roster, room, job digest, profile, timestamps, accepted commit, **service subtree digest**, suite and environment digests, requirement evidence, export checksum and video timestamps. Avoid a self-referential commit hash. Record the final packaging commit separately in the submission record.
- [ ] Retain the complete authentic room export and original recording securely. Confirm any publication or redaction procedure before sharing. Do not publish secrets or unapproved data. Link the submitted export to the same run as the video, test report and application.
- [ ] Complete an original, MIT-compliant release and include applicable third-party notices. Check all public links from an unauthenticated view. Do not upload secrets, hidden tests or misleading screenshots.
- [ ] Include Foundry Control launch instructions, reviewed screenshots or replay if available, and actual U01–U10 results; distinguish observer status from official scoring.
- [ ] Prepare the PDF presentation and team/project details. Upload or link the required demo per the current form. Check the actual submission receipt and timestamp.

### 13.2 Suggested 4-minute 40-second demo

| Time | Show |
|---|---|
| 0:00–0:25 | The assigned task, success conditions and one initial input |
| 0:25–1:10 | The real Desktop room, distinct seats, planner decision and handoff |
| 1:10–2:20 | A genuine candidate check and repair if one occurred. Otherwise show a meaningful passing check and why it mattered. |
| 2:20–3:20 | The actual service working, including a boundary behavior and the offline release evidence |
| 3:20–4:10 | Stage outcomes, handoff references, exact revision and measured resource use |
| 4:10–4:40 | Limitations, remaining uncertainty and where judges can reproduce the result |

**Frontend integration into the same demo:** At 0:25–1:10, briefly show the matching Foundry Control graph alongside the authentic Desktop room. At 1:10–2:20, use Foundry Control to trace the genuine candidate check and repair if one occurred; otherwise show a meaningful passing check and why it mattered. Keep the original duration and all required footage.

Identify speed changes or cuts. Do not splice a practice repair into the official run. A public summary should distinguish measurements from plans, including reinforcement learning and model routing.

### 13.3 Source notes

Reviewed on 13 December 2026. Event-specific information comes from the expanded December event sections. The exact task, scoring weights, package environment and available account features require confirmation. The H3/H6 profiles, action limits, examples and deadlines before the official close are recommendations.

- [Challenge, scoring and rules][event] · [Submission checklist][submit] · [Allowed work][rules] · [General platform rules][general]
- [Starfield handoff tutorial][handoffs] · [Generic mandate guide][mandates]
- [Install Desktop][install] · [Agents and permissions][agents] · [Rooms and transcripts][rooms] · [Runtime settings][settings] · [Mention routing][routing] · [Plan limits][pricing] · [Codex SDK adapter][codex]
- [SQLite transaction behavior][transactions] · [WAL and local files][wal] · [Git reference updates][gitref] · [Git shared worktrees][worktrees] · [Python graph handling][graph]
- [Build networking and caches][build] · [Docker build inputs][inputs] · [Container networking][network] · [Runner limits][resources] · [Docker security][security]
- [Watkins and Dayan on Q-learning][qlearn] · [Hyperband][hyperband]. The papers motivate experiments. They do not establish an advantage for this design.

[event]: https://starfieldlabs.ai/ai-hackathons/dark-factory-hackathon
[submit]: https://starfieldlabs.ai/ai-hackathons/dark-factory-hackathon#body-submit
[rules]: https://starfieldlabs.ai/ai-hackathons/dark-factory-hackathon#body-details
[general]: https://starfieldlabs.ai/hackathon-rules
[handoffs]: https://starfieldlabs.ai/ai-tutorials/three-agents-band-room-hackathon
[mandates]: https://starfieldlabs.ai/ai-tutorials/write-agent-mandate-ai-hackathon-team
[install]: https://docs.band.ai/band-desktop/install
[agents]: https://docs.band.ai/band-desktop/agents
[rooms]: https://docs.band.ai/band-desktop/rooms
[settings]: https://docs.band.ai/band-desktop/settings
[routing]: https://docs.band.ai/features/routing-mentions
[pricing]: https://www.band.ai/pricing
[codex]: https://docs.band.ai/connect/codex
[transactions]: https://www.sqlite.org/lang_transaction.html
[wal]: https://sqlite.org/wal.html
[gitref]: https://git-scm.com/docs/git-update-ref
[worktrees]: https://git-scm.com/docs/git-worktree
[graph]: https://docs.python.org/3/library/graphlib.html
[build]: https://docs.docker.com/reference/cli/docker/buildx/build/
[inputs]: https://docs.docker.com/build/policies/
[network]: https://docs.docker.com/engine/network/drivers/none/
[resources]: https://docs.docker.com/engine/containers/resource_constraints/
[security]: https://docs.docker.com/engine/security/
[qlearn]: https://www.gatsby.ucl.ac.uk/~dayan/papers/wd92.html
[hyperband]: https://arxiv.org/abs/1603.06560


## 14. Required product interface — HordeForge / Foundry Control

This section is normative for the project, not a suggestion to build a second agent orchestrator. The dashboard is a read-only observation and evidence surface for the factory, separate from the generated service in `service/` and separate from BAND Desktop. It is a required **team deliverable**, not a newly invented organizer requirement. All H3/H6 rules, protected kernel boundaries and research gates above remain authoritative. Do not enable H6, RL or model switching to populate a screen. A beautiful H3 with authentic evidence is better than a fictional full system.

### 14.1 Product direction and visual design

Design a precise industrial engineering console, inspired by a machine control room, a Git history viewer and a test laboratory. The visual signature is **the forge floor plus a traceable evidence chain**. A judge should understand the current stage, who owns it, what failed, what changed and whether the accepted revision is safe in under 20 seconds. No chatbot window, generic AI landing page, gradient hero, glowing orb, stock imagery, decorative neural-network animation, excessive rounded cards, glassmorphism, emojis or fake terminal chatter. No generated marketing copy. Use real labels and explicit units.

Design tokens (CSS custom properties; dark default, no need to build a second theme):

| Token | Value / usage |
|---|---|
| `--canvas` / `--panel` / `--raised` | `#10171B` / `#182227` / `#202D33` |
| `--line` | `#34454D`, 1px separators; restrained 4–6px corner radius |
| `--text` / `--muted` | `#E9F0ED` / `#A5B6BC` |
| `--accent` | `#9ED6CC`, active selection and verified evidence links |
| `--pass` / `--warn` / `--fail` | `#85D4A3` / `#F2C177` / `#FF9B91` |
| `--idle` / `--role` | `#8C9DA5` / `#9AB8E6`; never use color alone |
| Typography | Local system sans (`Segoe UI`, system-ui, sans-serif); monospace for hashes, times, counts and code; tabular numerals |
| Scale | 12px metadata, 14px body, 16px section headings, 22–26px run title; 4/8/12/16/24/32px spacing |

Use a dense but legible desktop workspace; no grid of large KPI cards. At 1440×900, use a 216px navigation rail, a flexible center, a 320px contextual inspector; a 56px header and 44px status strip. Below 1200px collapse the inspector into a toggleable drawer; below 800px stack panels, preserve focus and use scrollable tables. Verify at 1440×900, 1280×720 and 390×844, plus 200% zoom. Aim for WCAG AA contrast, semantic landmarks, visible keyboard focus, text/icons for all status colors, reduced-motion support and keyboard-operable graph nodes (native buttons paired with SVG edges). Use line separators, short labels, real white space and strong left alignment. No constant animation: briefly highlight an actual changed node or edge; honor `prefers-reduced-motion`.

### 14.2 Screen architecture and interaction contract

```text
┌─────────────────────────────────────────────────────────────────────┐
│ HORDEFORGE / FOUNDRY CONTROL   Run / H3 / LIVE PRACTICE   ◉ connected│
├──────────────┬───────────────────────────────────┬──────────────────┤
│ Overview     │ Stage 02 / Verify                 │ Evidence inspector│
│ Forge floor  │ req-03 · candidate hash · status  │ Requirement source│
│ Evidence     │                                   │ Expected / actual │
│ Candidates   │     Boss ──→ Generator A          │ Candidate / suite │
│ Resources    │       ↑           ↓               │ Reproduction ref  │
│ Research     │       └── Discriminator A         │ Handoff reference │
│ Release      │          ↓ protected kernel       │ Provenance / time │
│              │     [accepted ref] [release gate]  │                  │
├──────────────┴───────────────────────────────────┴──────────────────┤
│ Stage rail / event timeline: ASSIGN → REVIEW → DEFECT → REPAIR ...    │
│ Spendable / release reserve | last accepted tree | last update / lag │
└─────────────────────────────────────────────────────────────────────┘
```

The above is a layout wireframe, not an actual run or measured values. Use the same selection state across views: selecting a task, candidate, requirement or event highlights its corresponding nodes and opens a deep-linkable inspector. Escape closes the drawer; browser back/forward restores selection. No destructive actions, prompt submission, model selection, pause/resume, retry, approval or editable parameters in the dashboard. Use the existing authorized CLI/BAND kickoff path outside the UI. A read-only view toggle is not a factory control.

| View | Required information and interactions | Priority |
|---|---|---|
| Overview / Forge floor | Run identity, mode, H3/H6, stage rail, current task, exact accepted ref, fixed-position topology, real handoff edge highlights, recent events, resource reserve and release status. Click a seat for mandate hash, model setting, assignment, last evidence and freshness. | P0 |
| Evidence lab | Requirement matrix with VERIFIED/FAILED/UNCERTAIN/UNTESTED; select a row for original clause (only approved text), expected vs observed, exact candidate and suite, reproduction metadata, linked repair and rerun. Distinguish invalid test, flaky test and infrastructure failure. Filter status; denominator includes unknown mandatory requirements. | P0 |
| Candidates / revision ledger | Parent → candidate → checked → accepted lineage, rejected/suspended/restored states, comparable suite badge, reason and ref. Show before/after repair of one H3 candidate without calling it a tournament. H6 adds side-by-side candidate comparison and pruner decisions only when active and comparable. | P0 basic; P1 H6 |
| Resources | Used/reserved/release-held/available for each measurable dimension; elapsed wall time and deadlines, CPU/RAM if sampled, admissions vs provider calls, reported tokens/cost vs estimates vs unknown. Charts show actual timestamped samples; never substitute zero for missing usage. | P0 budget strip + table; P1 charts |
| Release / evidence package | Stage acceptance separate from full service status; cold build, readiness, functional checks, regression, restart, exact tested tree; package manifest checklist, authentic transcript/recording references and blockers. Distinguish READY_FOR_REVIEW from SUBMITTED. | P0 |
| Research / policy lab | Explicitly label fixed selector, practice or frozen learned policy. Show observed action, legal mask, reason, reward components, skipped updates, Q-table visit counts, policy version, matched benchmark results with sample counts. Model routing only if implemented and measured; distinguish hypothetical expected savings from actual observations. | P1/P2 only after prerequisites |

H3 must visibly show Boss, Generator A and Discriminator A plus the kernel and release gate (ordinary software, not seats). Display H6 roles as disabled/not enrolled, not as agents with fabricated activity. A seat status is controller-observed state such as ASSIGNED, CLAIMED, VERIFYING, BLOCKED or UNKNOWN; it is not proof of provider inference. An edge lights only for a recorded handoff event, and its label indicates INTENT, CLAIMED or transcript-confirmed when known. Show last-known timestamp and connection status. For H6 use same stable node locations; inactive roles remain subdued. A real competition view should show the same job, suite and base, unequal budget warnings, and evidence-based decision. If comparison is invalid, show why instead of ranking.

Signature interaction: **Trace a repair**. Select a requirement → see the failed observation → open the immutable candidate and relevant check → jump to actual repair handoff → see the successor revision and rerun → follow its integration and final release. A timeline may replay only recorded public events from a chosen run, preserving order and timestamps; replay is clearly labeled, not live. Provide previous/next event and scrub to a recorded event; never launch a seat or mutate the run. P0 can use a simple linked list of evidence events; timeline replay is P1. Show empty/blocked/loading/stale states intentionally, not invented sample data.

### 14.3 Lightweight stack and repository contract

Use FastAPI + Uvicorn, Pydantic response DTOs, native browser ES modules, HTML/CSS and an inline SVG/HTML graph. Six fixed seats do not need a graph layout library; use stable coordinates and update edge/node classes. Use SVG sparklines and semantic tables for basic charts. Chart.js or Cytoscape.js may be added **only** if actual H6/benchmark complexity justifies them, pinned and locally served; no CDN. No React/Vite/Node toolchain, Tailwind, external fonts, WebSockets, Redis or duplicate database in P0. The backend remains Python/SQLite/Git. Frontend uses no LLM calls. Use `uv` to lock FastAPI/Uvicorn after a compatibility smoke test; FastAPI supports SSE in current documentation, but use `StreamingResponse` with explicit SSE framing if pinned version lacks `EventSourceResponse`. Sources: [FastAPI SSE][ui-sse], [MDN EventSource][ui-events].

```text
src/hordeforge/observer/
  __init__.py  app.py        # separate read-only ASGI app and static assets
  queries.py  schemas.py    # allowlisted projections, bounded queries and DTOs
  stream.py                 # durable sequence cursor, reconnect and heartbeat
  static/
    index.html  styles.css  app.js
    api.js  store.js  graph.js  views.js  format.js
    assets/                 # only approved local assets and notices
  # optional separate replay/export module after live view works
 tests/observer/            # API, reducer, security, performance and browser checks
```

Implement `uv run hf observe --run-id RUN_ID --port 8765` as a new CLI entry that starts only the observer. Default bind `127.0.0.1`; one process and no auto-reload during the run. It must not import code with worker-start side effects. Serve static assets same-origin. A separate local service identity receives only a sanitized read-only SQLite projection, not the canonical controller database, agent workspaces, host socket, provider keys or raw transcript. Use a single controller-side publication path: create a compact public event in the same transaction as the underlying state change (or derive from committed events); export sanitized read models with a durable high-water mark to a separate SQLite file using one writer. Never hold a kernel transaction open for network or UI access. If the projection lags/fails, factory work continues; show last published sequence, lag/STALE and incomplete evidence. No second dispatcher, command execution or mutation route. Don't put observer dependencies or assets in the judged service build context. Public replay/report artifacts require explicit review and redaction before distribution.

### 14.4 Read API and event semantics

All paths below are proposed interfaces to implement; nothing is running yet. Use schema version 1. Responses use JSON except SSE and static assets. IDs are opaque and validated. Return 404 for an unknown/unauthorized run or resource, 422 for invalid input, 503 for temporarily unavailable projection; return sanitized error strings. List queries bounded to default 50/max 200 records; cursor pagination by stable ID/sequence, never unbounded OFFSET scans. One snapshot read transaction ensures its `as_of_seq` matches all returned state. Index `(run_id, seq)`, `(run_id, requirement_id)`, `(run_id, candidate_id)` and relevant evidence refs. Short reads only.

| GET route | Contract |
|---|---|
| `/api/v1/runs/{run}/snapshot` | Profile, mode, lifecycle, sequence, projection time, seat states, stages, budget dimensions, accepted ref, release summary and capabilities |
| `/api/v1/runs/{run}/events?after=0&limit=50` | Ascending committed sanitized events; next cursor; earliest retained sequence |
| `/api/v1/runs/{run}/stream?after=0` | SSE; native `Last-Event-ID` takes precedence on reconnect; one stream per tab |
| `/api/v1/runs/{run}/requirements` | Paginated status, mandatory flag, approved source and linked evidence |
| `/api/v1/runs/{run}/candidates` | Immutable refs, lifecycle, comparison compatibility and decision reason |
| `/api/v1/runs/{run}/evidence/{id}` | Allowlisted expectation, observation, validity, refs and bounded redacted excerpts |
| `/api/v1/runs/{run}/resources` | Observed dimensions, provenance, caps, sampled series with bounded points |
| `/api/v1/runs/{run}/release` | Check outcomes and reviewed public manifest status |
| `/api/v1/runs/{run}/research` | Capability flags, measured transitions/results only; disabled reason otherwise |

Example sanitized event (synthetic fixture only):

```json
{"v":1,"run":"practice-01","seq":42,"utc":"2026-12-14T18:00:00Z","kind":"check.failed","actor":"discriminator_a","task":"task-03","candidate":"candidate-03","requirement":"req-02","evidence":"ev-12","handoff":"ho-019","status":"FAILED","source":"controller","summary":"Observed behavior differed from the recorded expectation."}
```

Map event kinds to actual controller transitions: run/status, assignment/claim, handoff intent/receipt, candidate freeze, check result, repair request, integration intent/applied, reservation/settlement, selection decision, optional policy update, release result. Document the mapping in `reporting.py`; never synthesize an event from animation or browser state. Every fact must be explainable by an evidence reference. Keep private prompts, hidden tests, secrets, absolute host paths and full stdout outside the public projection; use explicit allowlisted fields, bounded strings, safe text rendering (`textContent`, never raw HTML), local asset CSP, no cross-origin wildcard, loopback Host validation, and no arbitrary filesystem URLs. Locally approved artifacts can be linked by opaque IDs only. Do not expose a live server publicly; use a reviewed static replay or video for judges outside the host. Unknown cost uses `{value:null,confidence:"UNKNOWN",unit:"tokens"}`; actual and estimated measurements have distinct labels, source and timestamps.

**Stream algorithm.** Load snapshot at sequence S, then open stream with `after=S`. Query durable committed public events strictly greater than cursor in bounded batches (max 100), ordered by sequence; SSE `id` is that sequence. Use public per-run contiguous sequence numbers, or an explicit predecessor cursor if some private events are excluded. Browser reducer ignores duplicates and rejects gaps/out-of-order updates; on gap, run mismatch, expired retention or incompatible version request a fresh snapshot and reconnect. If a heartbeat is missed or fetch fails, display stale state and retry with capped exponential backoff; use a 15s comment heartbeat and a visible freshness timer based on last successful contact (comments do not emit browser events; send a separate lightweight heartbeat event or bounded health read for this indicator). Keep queries short and release read transactions before sleeping/sending. Poll projection at ~500–1000 ms if no supported notification; bounded per-client queue, disconnect slow clients and recover via cursor. Browser may switch to 2–5s polling of same endpoints when SSE unavailable. One stream only; cancel on run change and prevent late responses from old runs updating current state. Cap active observer connections initially at 3; no expensive polling per agent or per graph node.

### 14.5 Frontend optimization and targets

The control center must not compete with the factory for its own resources. Render only changed nodes and rows keyed by ID; state reducer O(1) average per simple event, graph layout O(V+E) once per profile (V ≤ 6 seats plus fixed software nodes), not per event. Build indexes for requirement/candidate lookups; filter O(n) over currently loaded records. Keep last 200 timeline events in memory and fetch older pages on demand. Cap resource series at 300 points per metric; retain full evidence on disk under existing retention rules, not browser memory. Batch DOM writes with requestAnimationFrame; update chart at most 1 Hz, avoid layout thrashing; no perpetual requestAnimationFrame loop. Public stream work proportional to new events and bounded concurrent clients, not entire history per tick. Projection must use incremental checkpointed updates; measure lag and cost; if live projection is unavailable, use redacted report refresh/replay with clear label. Do not relax verification or permission rules for display latency.

Suggested starting acceptance targets, to measure on actual hardware rather than claim: initial compressed local assets under 250 KiB without optional libraries; initial snapshot under 200 KiB; P95 visible event lag under 2s at 10 synthetic events/s for 10 minutes; no unbounded memory growth across 6,000 fixture events; P95 snapshot response under 250ms on rehearsal data; observer idle CPU under 3% of one logical core and RSS under 100 MiB if feasible. Measure via browser performance panel and psutil, compare factory with/without observer using same deterministic fixture; aim for <5% elapsed overhead, report actuals and degrade to polling or less frequent samples if necessary. These are engineering budgets, not proven guarantees or reasons to delay service submission.

### 14.6 Development phases and frontend-specific acceptance

| Slice | Implement only this slice | Gate before next slice |
|---|---|---|
| F0 (phase 1) | Design tokens, layout, empty/error states, schema + labeled fixture, read-only app startup. | Keyboard navigation, responsive layout, no backend mutation, no fake LIVE label. |
| F1 (phase 2) | Snapshot projection, H3 forge floor, live state, inspector, SSE/reconnect. | One real practice handoff appears with matching refs; duplicate/gap/reconnect checks pass. |
| F2 (phase 3) | Evidence lab, repair chain, candidate lineage, resource ledger and missing-data states. | Follow an actual failed check to its repaired successor or show honest unresolved state; budget math matches ledger. |
| F3 (phase 4) | Release screen, package readiness, recovery and stale display. | Final tree and release check refs match actual report; observer crash has no effect on controller. |
| F4 (phase 5) | Responsive/accessibility polish, performance profile, end-to-end screenshot checks, public evidence review and demo rehearsal. | Real run visible without secrets, no steering controls, no console errors, all P0 checks passed or gaps documented. |
| F5 (phase 6+, only if H3 done) | H6 comparison, policy lab, model routing evidence, optional replay/charts. | Only enable views supported by actual measurements; disabled capability explanations otherwise. |

P0 UI acceptance scenarios (pytest for API/projection; small pure-JS reducer tests via browser or existing JS runtime; Playwright optional dev-only if installed/pinned and browser available, otherwise record manual browser checks with exact viewport and result):

| ID | Exercise | Required result |
|---|---|---|
| U01 | Empty, practice mock, live practice, evaluated and terminal run fixtures | Accurate mode labels; no fabricated live status; disabled features explain why |
| U02 | Compare snapshot and evidence to actual H3 run | Seats, handoff provenance, stage, candidate and requirement refs match; kernel never counted as agent |
| U03 | Duplicate, reordered, missing events; reconnect after retention expiry | Deduplicate; recover snapshot; no duplicate spend or fabricated events |
| U04 | Change run while old fetch/stream is pending; disconnect observer | No cross-run state leakage; stale indicator; controller continues |
| U05 | Missing usage, failed/uncertain checks, invalid comparison, exhausted reserve | Unknown not zero; mandatory status visible; no fake rankings |
| U06 | Try POST, external Host, traversal, hostile HTML in logs, secret-containing source | Reject unsafe access; escape output; no protected data or mutation |
| U07 | Attempt dashboard crash/restart under active deterministic fixture | Controller unaffected; projection catches up or reports stale; no duplicate dispatch |
| U08 | Desktop/mobile/zoom, keyboard, reduced motion | No clipped essential content, accessible focus and status text; graph accessible as list |
| U09 | 10 min fixture load and real practice run | Record lag, CPU, RSS, assets and overhead; bounded history; no silent data loss |
| U10 | Release and package screen | Exact tested tree, evidence completeness and actual submission state shown separately |

A polished dashboard is not proof of autonomy. Retain the actual BAND recording/export and official service demo. During official execution freeze observer config, use only read-only selection/navigation, never pass instructions through it. If the UI fails, preserve the eligible run and use existing read-only CLI/report; disclose the missing required team deliverable. Do not risk a valid event entry to fix cosmetic defects. In the demo use the control center to explain a genuine handoff and evidence chain, then show the actual generated service. Do not swap in fixture screenshots as competition results.

### 14.7 Coding-agent operating instructions

Read only the relevant phase plus this section, existing `STATUS.md` and interfaces. Implement a thin vertical slice (one event from durable state to UI) before creating many components. Do not rewrite kernel, duplicate event dispatch, expose raw SQLite or invent analytics. Reuse existing reporting, state, IDs and configuration. Commit small diffs with tests. Record frontend check IDs, screenshots (reviewed), performance measurements, unresolved gaps and next slice in STATUS.md. Keep fixture data in tests/examples, labeled MOCK at all times. Stop at each phase boundary. No separate architecture version is needed.

[ui-sse]: https://fastapi.tiangolo.com/tutorial/server-sent-events/
[ui-events]: https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events

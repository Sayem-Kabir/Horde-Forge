# HordeForge factory

Team Panda used three BAND seats to build Exposure Stage 1. The Boss assigned
the task, Generator A committed the service, and Discriminator A reviewed
each frozen revision. The first revision passed eight public checks but
accepted a malformed pagination cursor and an invalid saved history.
After one repair, both inputs returned HTTP 422. A separate Docker run
confirmed that the failed import preserved the previous state.

The recorded run took 24 minutes 52 seconds. The collector reported 148,144
input tokens, 5,125,919 cache reads and 46,011 output tokens across three
sessions. Dollar cost was unavailable. The accepted revision was
`62422be`. Stage 1 passed all eight public checks. The Stage 2 probe failed.

See the [seat mandates](mandates/) and [run walkthrough](demo/index.html).
Codex prepared this summary from the run record and verification reports.

## Practice factory

The H3 profile separates assignment, implementation and independent review.
The Boss assigns a scoped task to Generator A. The generator identifies a
frozen candidate by digest. Discriminator A checks it against the original job
and returns evidence to the Boss or a confirmed repair request to the generator.
The local controller validates references, orders mandatory dependencies first
and protects release capacity. The observer reads sanitized projections only.

## Practice configuration

Saved BAND templates use Codex via the app server with gpt-6.3-astra and low
reasoning effort. The following SHA-256 digests identify the checked generic
mandates. Live effective settings must be confirmed for each room.

| Role | Mandate digest |
|---|---|
| Boss | c82050e5358f91f6fcff79a253e84cc7486d144dc074e840f3a0dc9c8c2d04f8 |
| Generator A | c97cb2010404d5504427afb61a89e5d1425a0b4ebda4d21e432c286173412359 |
| Discriminator A | 45dbf6b2b4f2f99ef8342cfeb7d245171f1e70806911cacd44a8467523f7bffa |

Seat workspaces are separate. A local relay copies bounded, digest-checked
packets without executing submitted code. A release must have a current verified
review, matching parent and evidence, and successful checks of the accepted tree.
Git compare-and-swap and the local intent journal protect the accepted checkpoint.
The practice controller allows one repair and accounts for checks in local units.
Provider token usage and financial cost are unknown. H6, dynamic model routing,
policy learning, autonomous paid retries and automatic submission are disabled.

## Evidence boundaries

| Exercise | Result |
|---|---|
| P04 elapsed time | Authentic prior private H3 exercise. A repair reduced 1440 equal-time defects to zero. See PHASE2.md and PHASE3.md. |
| Toy Stage 1 fixture | Local counter and offline release gate. All eight API checks passed on both final boots. See PHASE4.md. |
| P05 Toy Stage 1 | Fresh rehearsal pending. No claim that the earlier fixture was produced in this room. |

The two completed exercises have different sources. The local counter is excluded
from the P05 seat context. The supplied organizer scaffold and job are the P05
starting material. Only an unfiltered native export, original recording, actual
reviewed service tree and independent test report from that same run can support
a rehearsal claim. The operator must review private identifiers and footage
before any external sharing.

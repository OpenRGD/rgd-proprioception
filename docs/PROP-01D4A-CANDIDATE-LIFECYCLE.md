# PROP-0.1D.4A — Candidate Identity & Review Lifecycle

First increment of PROP-0.1D.4 — Review Candidate Lifecycle & Counterevidence
Protocol. Stacked on [PROP #12](https://github.com/OpenRGD/rgd-proprioception/pull/12)
exact ee453228461d93c5864662eac0c82daa251a5187. Synthetic documentary
dispositions only. No change to prior models, residual policies, owner
contracts, pins, runtime, packaging, or release.

## Candidate identity and origin

Both public functions recompute the actual 01D.3 residual review from the
frozen catalog, original held-out fixtures and explicit policy. A candidate
ref must uniquely resolve within that result; caller-supplied reports or
candidate objects are not accepted. The origin_ref commits to the lifecycle
version, exact catalog/review/replay/policy refs and full derived candidate.
It is the genesis head of an empty event chain. Changed evidence or policy
that changes the derived candidate cannot inherit the old history. A
numeric policy spelling alias remains canonical under the parent reviewer.

## Documentary transitions

| From | Action | To |
| --- | --- | --- |
| UNREVIEWED | OPEN_REVIEW | IN_REVIEW |
| IN_REVIEW or CONTESTED | CONTEST | CONTESTED |
| IN_REVIEW or CONTESTED | SUSPEND | SUSPENDED |
| SUSPENDED | RESUME | previous active state |
| any nonarchived state | ARCHIVE | ARCHIVED |

Every event requires explicit fixture actor_ref and reason_ref. The reason
is opaque, not a resolved document or authenticated reviewer rationale.
Optional episode refs may cite only existing episodes in the original
candidate lane (including neutral/incomplete evidence); exact unique
citations sorted canonically. Methodological contest can cite no episode.
No new counterevidence is admitted or classified here. All contest events
remain unresolved even after pause/resume or archive. No dismissal,
approval, acceptance, automatic resolution or replacement model action.
Archive is terminal for this history; it retains all events and candidate
content. This is a conservative local protocol choice, not a governance
or retention policy for the real robot.

## Event chain and review

CandidateReviewEvent is immutable. It binds candidate, origin, previous
head, one-based sequence, action, actor/reason references and episode
citations. Event_ref is SHA-256 of deterministic JSON over the version
and event payload. inspect_candidate_review recomputes the original
candidate and validates every supplied event, link, sequence, hash and
state transition. It returns a detached projection with current
documentary state, complete supplied history and unresolved contest refs.
Original approval_status stays UNREVIEWED.

append_candidate_review_event requires an explicit expected_head_ref,
including genesis for the first event. Recompute and validate the supplied
chain before appending, reject stale expected head relative to that chain,
return a new tuple; do not mutate history. Bound of 64 events, no automatic
compaction. Event order is logical list order, not time or chronology.
Identical input and append are deterministic; a content hash is neither
a signature nor a trusted timestamp. A caller can still fork a valid
prefix, truncate a tail, or recreate a valid chain without an independent
external anchor. There is no global head, durable ledger, authentication,
reviewer authorization, or complete-history guarantee. No external
persistence or export into Memory/Chronon.

## Scope of D.4

D.4A: candidate identity and documentary review history (this increment).
D.4B: counterevidence and alternative hypotheses; separately validated
evidence and explicit challenge resolution without selecting favorable
samples.
D.4C: isolated model revision candidate, immutable lineage from prior
model and reviewed evidence, no automatic replacement.
D.4D: untouched validation partition, comparative evaluation and explicit
knowledge revision acceptance boundary.

## Acceptance and gates

Inherited 277 distinct tests and exact owner pins unchanged. New tests
exercise candidate recomputation, chain identity, transition rejection,
stale supplied head, contest preservation, archive, citation scope,
determinism, bounds, forged events, documented fork/truncation limits
and no authority. CI via inherited Python 3.10/3.12 normal/-O.
Physical knowledge UNKNOWN; physical_execution HOLD; no approval,
calibration, authority, chronology, independent evidence or model update.
No private source reread or physical data.

Next proposed: PROP-0.1D.4B — Counterevidence & Alternative Hypotheses.

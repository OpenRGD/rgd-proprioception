# PROP-0.1D.4B — Counterevidence & Alternative Hypotheses

Synthetic documentary review candidate, stacked on [PROP #13](https://github.com/OpenRGD/rgd-proprioception/pull/13)
exact 61258d7c6b175da15d79132496e689e6f51710df. No changes to prior
models, policies, lifecycle events, owner contracts/pins or runtime.

## Dossier and third partition

inspect_counterevidence_review recomputes the original candidate and D.4A
history via inspect_candidate_review. Only an active supplied IN_REVIEW
or CONTESTED history can be used to form a dossier; archived and suspended
histories are not active. The original candidate, policy and head remain
unchanged. Recompute a separate D.3 residual review on the counterevidence
partition, using the same frozen catalog and policy. D.2 guards enforce
training disjointness for both original and counter partitions; reuse the
actual D.2 inventories to reject original/counter overlap across cohort,
trial, group, source record and declared digest, including all excluded or
unmatched rows. No silent deduplication or cherry-picking. Existing bounds
(16 cohorts, 256 rows per partition, 64 rows per cohort) remain in force.
An empty counter partition is admissible as no evidence, not success.
Origin metadata remains declared, not verified against source bytes.

All new episodes and cohort diagnostics are retained. Classify relative to
the original candidate's exact model and movement direction: same-sign
or opposite-sign policy exceedance, within-band, not comparable, other
model, other direction, unassigned target direction, or outside catalog.
No residual recomputation or change to the threshold. In particular a
within-band observation does not establish that the candidate was false;
the candidate is only a request to reexamine an expectation. Reuse D.3
group summaries. A same-sign replication status requires minimum declared
supporting groups, no opposite exceedance, no within-band or incomplete
rows in the target direction. Opposite exceedance takes precedence even
in an incomplete group. Other directions/models do not contribute. The
report separately exposes counts and group statuses. No pooling with
original evidence, causal inference, significance or temporal trend.

## Alternative hypotheses

Seven versioned unresolved research questions are always present:
model expectation inadequacy, context change, observation quality,
calibration applicability, transient response, method/provenance
limitation and other unresolved explanations. Each is content-identified
for the exact candidate and names discriminating evidence requirements.
These are local research questions, not admitted owner evidence roles,
predictions, causal conclusions or scores. No automatic attribution,
ranking or selection from residual signs. Requirements remain unadmitted.
The dossier_ref commits to the complete derived dossier (including
original lifecycle head, original refs, counter review/replay, all new
episodes, diagnostics, group results and question identities).

## Documentary contest dispositions

D.4A is unchanged. The new overlay is pinned to one exact dossier and
one original D.4A head. Each original contest can receive one explicit
SUSTAIN_CONTEST or WITHDRAW_CONTEST disposition. No dismissal, approval
or hypothesis acceptance. Withdrawal requires the same declared actor
label as the original contest, not proof of identity or authorization.
A distinct reviewer label may sustain a contest. All events require an
opaque fixture reason and one or more unique in-dossier hypothesis refs.
These citations frame questions, not proof. No ability to cite only
favorable new episodes: every event binds the full dossier. The overlay
has its own hash-linked event chain and expected supplied head guard
(64 events maximum), verified from original inputs on every inspection
or append. The original D.4A state and contest events stay intact.

OPEN or SUSTAINED_DOCUMENTARY contests are reported as blockers;
WITHDRAWN_DOCUMENTARY records an explicit documentary withdrawal, not
scientific resolution. Counter-replay nonconcordance and unassigned target
direction rows are separate blockers. Withdrawal cannot remove these.
An empty blocker list does not authorize model fitting, knowledge
revision or physical execution. New counterevidence or a new D.4A head
produces a different dossier; old dispositions do not transfer. The
previous dossier can be reconstructed from its original inputs. No
cross-dossier supersession, trusted global head, persistence, rollback
or fork detection, signature, authenticated reviewer or chronology.
All epistemic contest resolution and hypothesis acceptance flags remain
false. No external memory write or Chronon consolidation.

## Acceptance and gates

Inherited 312 distinct tests and exact owner pins unchanged. New tests
cover third-partition separation, entire-batch retention, contrary and
incomplete evidence, hypothesis requirements, documentary withdrawals
and sustained objections, stale heads, tampering, deterministic replay
and unchanged authority. Python 3.10/3.12 normal/-O via inherited CI.
All physical qualification remains UNKNOWN/HOLD. No private source
reread or physical data.

Next proposed: PROP-0.1D.4C — Isolated Model Revision Candidate.
Design exact revision lineage from the original frozen model and an
explicitly reviewed dossier; do not silently treat a documentary
withdrawal as acceptance. Keep the final D.4D validation partition
untouched and disjoint from training, original review and all revision
development/counterevidence data. No automatic replacement or operation.

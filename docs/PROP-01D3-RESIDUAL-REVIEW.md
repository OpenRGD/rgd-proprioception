# PROP-0.1D.3 — Residual Evidence & Model Revision Candidates

Synthetic candidate stacked on [PROP #11](https://github.com/OpenRGD/rgd-proprioception/pull/11)
exact 5f0265117231ed32a53576d4a9ac9e61a6f553ea. No owner contract/pin,
runtime, model fit, legacy migration or release change.

## Residual episodes

review_residual_evidence accepts the actual frozen catalog and bounded
held-out fixture cohorts, not a caller-supplied report. Recompute the
01D.2 replay, inheriting its full provenance split, exact domain matching
and 01D.1 residual arithmetic. Every declared trial becomes one episode
with exact origin, catalog/model/cohort content reference, direction,
prediction and observation dispositions, action outcome, expected/observed
displacement, residual and independent recovery result. Null means no
comparison, not zero. Unmatched domains and matched rows with unknown/zero
input direction remain explicit separate lanes, not revision evidence.

Episode_ref commits to the complete derived episode and cohort content
digest. It is independent of review policy and additional cohorts in the
batch; a modified source cohort changes the commitment. Repeated calls
with the same inputs are deterministic, not evidence of fresh experience.
No persistent storage, trusted chronology or cross-call deduplication.
No authenticated source identity, independence or physical residual claim.

## Explicit local review policy

ResidualReviewPolicy requires a positive exact decimal absolute threshold
in radians and an integer minimum of 2..256 distinct declared supporting
groups. There are no defaults. Normalize numeric aliases for the policy
commitment. Classify a comparable signed residual at or above the positive
threshold as POSITIVE_POLICY_EXCEEDANCE, at or below its negative as
NEGATIVE_POLICY_EXCEEDANCE, and the rest as WITHIN_POLICY_BAND. These are
synthetic review triggers, not uncertainty, safety, anomaly, wear or
calibration thresholds. Negative movement direction and negative residual
are different concepts.

Group only within one selected model and signed input direction. A group
supports a discrepancy sign only if every row assigned to that lane has
a comparable residual at or beyond the threshold in that sign. One group
counts once even across multiple cohorts; repeated trials are not new
groups. Incomplete, mixed-sign, mixed-within-band and neutral groups are
retained and do not support either sign. Rows without known direction
cannot be assigned to a direction; report those separately. A same-sign
candidate requires the policy minimum of supporting declared groups and
no opposite-sign exceedance anywhere in the lane, including incomplete
or mixed groups. Neutral or noncontradictory incomplete groups are not
a veto, but all their episodes remain attached. This deliberately
conservative local policy is not proof of significance or independence.
No pooled residual fit, chronological trend, causal attribution,
physical domain shift inference or automatic adjustment.

## Candidate and replay commitments

Each lane has an explicit status (no rows, no comparable evidence, no
policy exceedance, conflicting signs, insufficient group support, or
review candidate). A candidate commits to the exact model/direction,
discrepancy sign, supporting group refs, all lane episode refs, policy
and replay refs. It requests reexamination of a same-domain expectation.
It is UNREVIEWED, not a replacement model, proposed numeric parameter,
approval, correction, operational recommendation or change in knowledge.
review_ref binds replay_ref and policy_ref; the full batch remains visible
including domain mismatch diagnostics and excluded rows. Different models
or directions never pool support. The returned report is detached from
the frozen catalog. No memory/Chronon export or runtime write.

## Acceptance and gates

Inherited 240 distinct tests and exact owner pins unchanged. New tests
exercise threshold boundaries, disjoint groups, contradictions and
incomplete evidence, null versus zero, unsupported domains, direction
separation, alias rejection, deterministic content commitments and no
model updates. CI via inherited Python 3.10/3.12 normal/-O workflow.
All physical knowledge UNKNOWN, physical_execution HOLD, all authority
and approval false. No private source reread or physical data.

Next proposed: PROP-0.1D.4 — Review Candidate Lifecycle & Counterevidence
Protocol. Design explicit, immutable review dispositions, counterevidence
and proposed revision lineage, with a separate untouched validation
partition before any numeric revision candidate is evaluated. No
operational application, automatic Chronon consolidation or owner approval.

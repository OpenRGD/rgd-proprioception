# PROP-0.1D.2 — Predictive Applicability & Independent Replay

Synthetic candidate stacked on [PROP #10](https://github.com/OpenRGD/rgd-proprioception/pull/10)
exact 598d13f4d8c6e02e49f12142b022435bf77dc3f1. No modification to the
01D.1 model or its API, owner contracts/pins, runtime, or release path.

## Declared provenance split

Every SyntheticTrial, including excluded or incomplete rows, must have
exactly one TrialOrigin with its trial_ref, fixture group_ref, fixture
source_record_ref and declared_source_sha256_hex. The group is a
caller-declared acquisition/experiment family, the source ref and digest
refer to a per-trial source artifact, not to the whole group. Digest syntax
is checked, but no original source bytes are supplied or authenticated.
No 01C.1 evidence declaration is promoted to a numeric trial.

Within each partition: unique cohort and trial refs, exact origin join,
unique source record refs and declared source digests. Shared group refs
within a partition are allowed and counted as groups, not independent
samples. Across all training entries and all held-out cohorts, all five
namespaces must be disjoint (cohort, trial, group, source, digest). Refuse
the entire batch before comparison on any overlap, even if a different
model would be selected, a trial would be excluded, or the domain is
unmatched. No silent deduplication. Repeated numeric values with distinct
declared origins are not automatically duplicate observations; relabeling
all origin fields can still defeat this local check. No verified physical
independence, source access, source integrity, group membership, or
chronological prediction issuance. No persistent replay ledger.

## Exact predictive catalog

freeze_predictive_catalog creates one immutable 01D.1 model per exact
declared stratum. Reuse 01C.3 context/stratum checks and the 01D.1 fit;
catalog entries share body revision, joint coordinate/frame, method and
calibration, with explicit controller/condition/posture/load and exact
baseline/magnitude variation. Duplicate exact domain (including numeric
spelling aliases) or inconsistent condition label rejects. No ranking,
pooling, interpolation or cross-stratum fallback. Catalog holds at most 16
cohorts and 256 total rows; per-cohort 64 row bound unchanged. Same bounds
for replay, which may contain zero cohorts.

The SHA-256 catalog_ref commits to replay version, reference assumption,
ordered model refs and exact declared origin metadata. Every replay
reconstructs the catalog from its frozen training records and verifies
content consistency. No owner signature or trust in caller-provided digest
alone. References commit to the fixture, not to real identity. Training
support uses the unchanged 01D.1 two included rows per direction policy;
group counts are descriptive and impose no statistical adequacy claim.

## Replay and applicability diagnostics

replay_predictive_catalog validates the full supplied batch. Selection is
exact equality of body/slot/method/calibration, condition/controller,
posture/load, magnitude and baseline (numeric comparison via the existing
parser). It cannot use observed endpoints/outcomes or residual ranking.
A changed body revision/frame/method or other declared domain is visible
as named differences against each catalog model, not an inferred physical
change or diagnosis. No closest model selection. An unmatched cohort has
no selected model or comparison; keep its inherited observation description
without residuals. Matched cohorts use the actual 01D.1 evaluator, retaining
row-level abstentions, observation exclusions, residuals and separate
recovery. Insufficient directional support never falls back to another
model. Multiple held-out cohorts of the same domain remain separate;
only disposition/count summaries are aggregated, not residual distributions.
No automatic update, confidence threshold or drift classification.

The replay_ref binds the catalog_ref and canonical ordered held-out
content digests plus all origin declarations. Replaying the same supplied
batch produces the same report; this is reproducibility, not fresh or
independent evidence. It does not record previous calls or prevent a later
call from reusing a held-out source. New output-only API is a batch replay
review, not live inference or a standalone prediction issuance service.

## Acceptance and gates

Inherited 206 distinct tests and exact owner pins unchanged, new tests
cover split leakage across all models, source aliases, malformed origins,
domain abstention, unchanged exact residuals, deterministic replay and
forged catalog rejection. Python 3.10/3.12 normal/-O via inherited CI.
All physical qualification and authority false, predictive knowledge
UNKNOWN, physical_execution HOLD. No physical data or private legacy
archive access in this additive increment. No operational integration.

Next proposed: PROP-0.1D.3 — Residual Evidence & Model Revision Candidates:
retain residual episodes and distinguish repeated same-domain discrepancies
from unsupported domains, evidence holds and possible revision proposals.
No automatic learning or promotion; any uncertainty method must remain
separately justified and owner-qualified.

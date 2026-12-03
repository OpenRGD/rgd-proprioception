# PROP-0.1D.1 — Expected vs Observed Response

Synthetic candidate, stacked on [PROP #9](https://github.com/OpenRGD/rgd-proprioception/pull/9)
exact 9ed5d23cbe3f5bdc7a5f6a02cf4f13aa5590e7b9. No owner contract, source
pin, runtime, packaging, legacy migration or physical authority change.

## Scope and model

A first narrow endpoint predictor, not a fitted dynamic or causal body model.
Reuse the existing ConditionCohort, SyntheticTrial, exact directional analysis,
bounded decimal parser, context validation and descriptive statistics. Fit only
one declared stratum: body/revision, joint/coordinate/frame, controller,
condition, posture, load, method, calibration, exact baseline and magnitude.
Keep positive and negative realized applied-reference increments separate.
The expectation is the median signed endpoint displacement of included
training rows in the selected direction. At least two included rows per
direction are required by this explicit laboratory policy; it is not a
statistical adequacy, uncertainty, physical independence or safety threshold.
Missing/zero applied input, changed domain, missing baseline or insufficient
support abstain. No requested-input fallback, wrap, interpolation, extrapolation,
cross-direction borrowing, inverse model, automatic command or pair prediction.

## Freeze, predict, compare

fit_expected_response returns an immutable local model including the exact
training fixture, direction counts and estimates. Its content reference is
SHA-256 of deterministic JSON over the version, explicit lab policy,
reference assumption and complete training cohort, with rows sorted by
trial reference. Exact original decimal spelling and excluded rows remain
committed; lexical aliases may have different commitments but compare
numerically. The digest is not a signature or owner record. Evaluation
and standalone prediction rederive the model from the committed training
fixture, refusing inconsistent estimates or digest. No persistent registry,
trusted clock or external proof of a forecast having preceded observation.

PredictionQuery supplies only context, posture/load, realized-reference
increment and before position. It cannot consume the observed endpoint,
outcome or recovery. Thus this is a conditional expected displacement given
a supplied realized reference, not a forecast of command realization.
evaluate_expected_response uses a distinct held-out cohort and refuses any
training trial reference reused in held-out data (including excluded rows),
or reuse of the training cohort reference. Each cohort is bounded by the
parent 64-row limit. This disjointness is a local reference check, not
verification of distinct underlying data or independent sampling; the
synthetic author can still alias source data under another reference.

Reuse the inherited directional reviewer for held-out inclusion. A valid
prediction can coexist with an incomplete observation/outcome, but there is
then no residual. Out-of-domain cohorts abstain even if individual inputs
could match. A real zero is different from null. Per included comparable row:

    residual = observed signed displacement - expected signed displacement

Report signed and absolute residual summaries by direction (count, median,
raw MAD, min and max). No pooled error score, automatic success threshold,
confidence interval, failure diagnosis or adjustment of the original model.
No dispersion for singleton or empty sets. Recovery remains independently
described. Model ref and separate held-out content digest are available for
future replay; changed held-out endpoints cannot change the training estimate.

## Acceptance and open gates

New unit tests are added to the existing discovery workflow. The previous
175 distinct tests and exact owner pins remain unchanged, with Python
3.10/3.12 normal and -O. Physical identity, body applicability, realized
action, time, independence, metrology and uncertainty remain unverified.
All authority false; physical_execution HOLD; predictive knowledge UNKNOWN.
No physical residual or actual robot performance claim. Prior 01C.1
declarations remain nonnumerical. Private archive not republished or reread
for this additive increment; use previously reviewed public 01C.2/3 lineage.

Next proposed: PROP-0.1D.2 — Predictive Applicability & Independent Replay:
explicit provenance-group split, replay/alias guards, multi-stratum selection,
domain shift and abstention diagnostics without physical promotion.

# PROP-0.1C.2 — Directional Response & Repeatability

**Independent synthetic arithmetic lab / non-normative / no physical evidence.**
Parent [PROP #7](https://github.com/OpenRGD/rgd-proprioception/pull/7), exact
2e2c064965a98aeb16624f43cb41370ed1973f9c. All current owner-admitted action,
observation, time, metrology and actual behavioral-knowledge gates remain HOLD.

## Legacy math and disposition

Reviewed actual private Fedora source export (SHA-256 verified against the
previous host report), learning.py _joint_samples, _joint_metrics, _mad and
_joint_condition_profiles, plus gripper _metrics. No private source, record or
experimental numeric value copied. Preserve the scientific questions, not the
original heuristic acceptance semantics.

| Historical behavior | Replacement / intentional difference |
| --- | --- |
| observed/requested gain | Signed observed displacement / explicit synthetic realized input; requested stays a separate relation |
| median gain by direction | Exact direction-specific median, count, min/max and raw MAD |
| MAD default 0 for fewer than two samples | null for absent or singleton dispersion; repeated equal rows can have descriptive MAD 0, not certainty |
| normalized asymmetry with denominator floor | Signed difference of directional medians and its absolute magnitude only |
| default magnitude/response filters, sign thresholds | No built-in physical response threshold; exact zero, opposite/same sign, optional explicit fixture magnitude threshold |
| heuristic repeatability, confidence, deadband/hysteresis hypotheses | No scores, probabilities, metrological inference or parameter promotion |
| episode final minus baseline | Separate return error only for included main trial and explicitly COMPLETE recovery with a supplied return endpoint; signed and absolute distributions |
| rounded step/settle/controller grouping | Exact same declared body/revision/joint/coordinate/frame/controller/conditions/method/calibration, matched realized magnitude and baseline; mismatches excluded or refused, no silent pooling |

## Mathematical assumptions and API

`analyze_directional_fixture(reference_context, trials, *, reference_assumption,
magnitude_rad, baseline_rad, minimum_abs_response_rad=None)` accepts immutable
local SyntheticTrial records. Reuses 01C.1 TrialContext and outcome labels and
existing local scope/label validators. It does NOT consume 01C.1 StageClaim,
ObservationClaim, FixtureReviewer report or owner evidence; no positive
qualification can follow from a structurally complete declaration. The caller
must explicitly assert the *synthetic* common unwrapped angular-coordinate
assumption, in radians. No wrap resolution, unit conversion or physical origin
inference. Prefixes and dataclasses are a fixture convention, not a way to
authenticate origin. This is a pure laboratory function, not an ingestion API.

Exact plain decimal string domain: up to 12 integer and 12 fractional digits,
no exponents, binary floats, booleans or nonfinite values, at most 64 trials.
These are computational fixture limits, not operational limits or precision
claims. Fraction arithmetic and rational strings preserve exact division,
including nonterminating decimal ratios. No clipping, epsilon denominator or
implicit conversion. All context labels required, including controller digest.
Trial reference unique, exact context matching excluding trial reference,
explicit baseline and fixed positive realized magnitude. Duplicate references
reject; identical numeric values across distinct references do not establish
independent trials. Context labels are not metrology or current applicability.

For an included trial, x is the nonzero explicitly supplied applied-reference
increment in the common angular coordinate (the input in this fixture, not a
measured physical output, requested target, accepted plan, or dispatch receipt).
q0 is the before endpoint and q1 the after endpoint. This distinction avoids
using the same measured displacement as both numerator and denominator. Which
owner record can substantiate an applied reference and its relation to output
remains unresolved for actual hardware:

    delta = q1 - q0
    gain = delta / x
    g_d = median(gain_i in direction d)
    MAD_d = median(abs(gain_i - g_d)) when n_d >= 2
    signed asymmetry = g_positive - g_negative
    absolute asymmetry = abs(signed asymmetry)

Direction is sign(x), not sign(requested delta). A gain of zero means exactly
zero supplied arithmetic response; negative gain means opposite direction.
Optional positive minimum_abs_response_rad classifies nonzero magnitudes below
or at/above the supplied fixture threshold; without it no insufficient-response
claim is made. This threshold is not a physical deadband, tolerance, watchdog
or safety policy. All summaries are descriptive; no confidence interval,
independent-sample claim, inferred uncertainty, causal effect or prediction.

Main-trial inclusion requires claimed COMPLETE outcome, nonzero realized input
with exactly matched absolute magnitude, non-null endpoints and exactly
matched baseline. A rejected action with a nonzero realized-input claim is
contradictory and refused. Other noncomplete outcomes stay in outcome counts,
not zero responses. Missing input, zero input, mismatched magnitude, missing
observation and baseline mismatch have separate deterministic primary
dispositions (in that order after noncomplete outcome); presence indicators
and outcome labels retained. Requested input may be unknown; it never
substitutes for realization. No aggregate gain across directions or
normalization by a near-zero median.

For included trials with explicit COMPLETE recovery and supplied final
recovery endpoint qR, return_error = qR - q0. A missing, not requested,
noncomplete or unobserved recovery remains separate. No numeric return error
for excluded main trials, and recovery endpoint without an outcome or with
NOT_REQUESTED is refused. No success inference from zero signed median error;
absolute distribution also retained. A COMPLETE recovery claim remains a
fixture premise, not verified restoration or permission to move.

Per-direction gain, signed/absolute displacement, signed/absolute return
error have n, median, MAD, min and max; empty sets return null, singleton MAD
null. All rows ordered lexically by local trial ID (not chronology). Counters
partition declared trial rows, not independent samples; return dispositions
show the smaller denominator. All qualification/authority flags false;
freshness and behavioral knowledge UNKNOWN, physical_execution HOLD.

## Explicit exact-answer synthetic example

A fixture with |x|=0.4 rad and q0=0, positive deltas 0.2, 0.4, 0.6 rad,
negative deltas -0.2, -0.3 rad. Gains: positive 1/2, 1, 3/2; negative 1/2,
3/4. Median/MAD positive 1 and 1/2; negative 5/8 and 1/8. Signed and absolute
median difference 3/8. These invented values are not SO-101 observations.

## Acceptance and next gates

New tests use exact independently specified results, zero versus null,
realized versus requested direction, sign reversal, no implicit threshold,
singleton/empty/identical distributions, noncomplete and recovery outcomes,
cross-condition/magnitude/baseline isolation, exact fractional arithmetic,
bounds, duplicate IDs and refusal of 01C.1 declarations as numeric input.
Existing CI and all 107 prior methods unchanged; Python 3.10/3.12 normal/-O,
actual prior CAL/RI schema and producer pins. No external dependencies added.
No legacy full-suite replay, source data publication, owner numerical
conformance, packaging or deployment.

CAL/RI/Core requested returns were checked at the start; no new formal
adoption found in the inspected threads. This intentionally uses no owner
numeric evidence. CAL owns parameter metrology and uncertainty. Operation/
Somatic own realized input and outcome, RI original observations and access,
Chronograf qualified temporal relation, EVOL/Foundation applicability.
Do not connect this lab function to those records until actual reviewed
exchange, method, uncertainty and applicability are independently established.

Next: PROP-0.1C.3 — Conditional Response & Coupling (synthetic only if owner
gates remain held). Separate exact cohorts by controller, posture, load,
method and magnitude, and require explicit topology-scoped comparisons for
coupling. No causal inference or extrapolation from sparse strata.

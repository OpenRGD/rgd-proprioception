# PROP-0.1C.3 — Conditional Response & Coupling

**Local synthetic arithmetic only; no physical evidence, model fitting, or
operational permission.** Parent [PROP #8](https://github.com/OpenRGD/rgd-proprioception/pull/8)
exact e684094463e78d6f5c49e802e442edae8ec3942c.

## Legacy lineage

Reopened the verified private host archive (SHA-256 matches operator export)
and inspected learning._joint_condition_profiles, runtime.compare_joint_pair,
runtime.compare_simultaneity, test_joint_condition_profiles and test_joint_coupling.
Preserve separate conditions, solo and both sequential orders, simultaneous
same/opposed modes, non-target observations and recovery outcomes. In particular
the original tests distinguish incomplete comparison from no effect and final
recovery failure from completed measurement. Do not copy the commands, probes,
legacy ratios with small-signal cutoffs, effect thresholds, adaptive recenter,
confidence scores or physical values. The previous condition grouping rounded
requested step/settle, whereas this lab uses exact declared applied-reference
magnitude and explicit context. No historical physical result is recomputed.

## Conditional description (P6, P8)

ConditionCohort contains the actual 01C.2 TrialContext, explicit fixture
posture and load labels, magnitude, baseline, and SyntheticTrial tuple.
analyze_conditional_fixtures calls the original analyze_directional_fixture
once per cohort; no duplicated statistical implementation. Body revision,
joint/coordinate/frame, method and calibration must agree across the batch.
Controller, posture/load, condition reference, baseline and magnitude are
stratified. A single conditions_ref must not claim contradictory posture/load
labels. Duplicate exact declared strata (including numerically equivalent
decimal spellings), duplicate cohort IDs and reused trial references reject.
16 cohorts, 256 total rows, 32 explicitly requested ordered contrasts; parent
64-trial limit per cohort retained. No inferred grouping by time, averaging
across strata, matching tolerance, interpolation or causal attribution.
Opaque labels do not establish actual pose/load, timing or physical
applicability. The supplied contrast reports comparison minus reference
median gain separately by direction, sample counts, all differing declared
fields and null if either group lacks an included gain. A difference may
have multiple confounders. Even a single changed field does not prove a
causal effect. No fitted function or prediction.

## Pair description (P7)

PairContext explicitly names two distinct declared joints of the same body
revision using existing TrialContext labels, separate controller/calibration
references, common conditions/method, posture/load and comparison-window
references. Pair scope is a fixture declaration, not actual topology validation.
Each PairTrial supplies mode, two applied-reference increments, before/after
endpoints, reported outcome and optional separate recovery. All angular
values use the original bounded exact decimal parser and common-unwrapped
radian fixture assumption; exact Fraction arithmetic, original _stats median
and MAD; no conversion, wrap, epsilon or physical limits.

One review fixes a signed desired vector (both entries nonzero) and two-joint
baseline. Modes are SOLO_A (a,0), SOLO_B (0,b), SEQUENTIAL_A_THEN_B,
SEQUENTIAL_B_THEN_A, SIMULTANEOUS (all paired modes use a,b).
Both sequential order and simultaneity labels/window are premises, not verified
temporal relations. Same-sign and opposite-sign vector cohorts stay separate
by design. No pair selection, active-command API or experiment execution.
Maximum 64 pair rows, unique trial references, exact matching context.
Main inclusion requires COMPLETE claim, explicit matching vector including
zero on inactive axis, both non-null endpoints, exact two-joint baseline.
Unknown input, mismatch, missing endpoint, and noncomplete outcome remain
explicit exclusions; a rejected action with a nonzero applied reference is
refused. No partial endpoint pooling. Per-mode declared/included counts,
signed/absolute displacement, active-joint gain, signed/absolute recovery
error and disposition. Inactive-axis gain is undefined, never zero; its
endpoint displacement is reported as passive-axis drift within the selected
pair. Other joints NOT_EVALUATED.

For each observed coordinate j let S_Aj, S_Bj, Q_ABj, Q_BAj, M_j be the
median endpoint displacements of the respective modes. Descriptive contrasts:

    simultaneous minus sum of solo medians = M_j - S_Aj - S_Bj
    sequential order difference = Q_ABj - Q_BAj
    simultaneous minus mean of ordered medians = M_j - (Q_ABj + Q_BAj)/2

These are differences of marginal cohort summaries, not paired per-trial
effects, a coupling Jacobian, superposition law, identified mechanical
parameter or verified independence. The additive reference includes passive
drift in solo trials. Counts and dispersion remain visible in each mode.
A contrast is null unless each of its required modes has included rows.
No automatic classification of no coupling or significant interaction.
ALL_MODES_REPRESENTED_DESCRIPTIVE_ONLY refers to presence in the fixture,
not adequacy of replication or safety. A recovery claim remains independent
of a complete measurement; only a complete recovery with both endpoints
and an included main row contributes return error. No recovery command.

## Owner and conformance boundary

No new adoption of actual applied-reference/outcome, observation, time or
metrological contracts found in inspected CAL #30, RI #20 and Core #11
threads. 01C.1 declarations are not numerical inputs. Actual body/pair
applicability (EVOL/Foundation), input realization (Operation/Somatic),
observations/access (RI/PERIPH/adapter), time relation (Chronograf), and
metrology (CAL) remain HOLD. No duplicate estimator or owner schema/pin
change. All physical qualification and authority false, knowledge UNKNOWN.
No legacy source or private measurements published. Inherited CI runs new
and retained tests against exact previous schema/producer pins on Python
3.10/3.12 normal/-O. Tests include exact expected contrasts, no pooling,
missing/zero, passive drift, mismatched contexts, final recovery failure,
and refusal of unsupported numeric forms. No physical or legacy full-suite
replay.

Next: PROP-0.1D.1 — Expected vs Observed Response, with explicitly held-out
synthetic trials and a narrowly scoped prediction model; no actual physical
model until owner evidence and method acceptance.

"""Explicit strata of synthetic response data; no fitted body model."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from .body_state import ReviewError
from .response_evidence import TrialContext, _fixture_label
from .directional_response import (
    SyntheticTrial, analyze_directional_fixture, _condition, _number,
)

MAX_COHORTS = 16
MAX_TOTAL_TRIALS = 256
MAX_CONTRASTS = 32


@dataclass(frozen=True)
class ConditionCohort:
    cohort_ref: str
    context: TrialContext
    posture_ref: str
    load_ref: str
    magnitude_rad: str
    baseline_rad: str
    trials: tuple[SyntheticTrial, ...]


@dataclass(frozen=True)
class CohortContrast:
    reference_cohort_ref: str
    comparison_cohort_ref: str


def _stratum(cohort):
    if type(cohort) is not ConditionCohort:
        raise ReviewError("Expected explicit condition cohort")
    for value in (cohort.cohort_ref, cohort.posture_ref, cohort.load_ref):
        _fixture_label(value)
    _condition(cohort.context)
    if type(cohort.trials) is not tuple:
        raise ReviewError("Expected bounded trial tuple")
    magnitude = _number(cohort.magnitude_rad)
    baseline = _number(cohort.baseline_rad)
    if magnitude <= 0:
        raise ReviewError("Expected positive fixture magnitude")
    return {
        "posture_ref": cohort.posture_ref,
        "load_ref": cohort.load_ref,
        "controller_profile_sha256_hex": cohort.context.controller_profile_sha256_hex,
        "conditions_ref": cohort.context.conditions_ref,
        "magnitude_rad": str(magnitude),
        "baseline_rad": str(baseline),
    }


def _contrast(reference, comparison):
    a, b = reference["stratum"], comparison["stratum"]
    differences = [key for key in a if a[key] != b[key]]
    directions = {}
    for direction in ("POSITIVE", "NEGATIVE"):
        first = reference["description"]["directions"][direction]["gain"]
        second = comparison["description"]["directions"][direction]["gain"]
        difference = (None if first["median"] is None or second["median"] is None
                      else str(Fraction(second["median"]) - Fraction(first["median"])))
        directions[direction] = {
            "reference_n": first["n"],
            "comparison_n": second["n"],
            "comparison_minus_reference_median_gain": difference,
            "status": "UNAVAILABLE" if difference is None else "DESCRIPTIVE_ONLY",
        }
    return {
        "reference_cohort_ref": reference["cohort_ref"],
        "comparison_cohort_ref": comparison["cohort_ref"],
        "different_declared_fields": differences,
        "directions": directions,
        "causal_attribution_verified": False,
    }


def analyze_conditional_fixtures(cohorts: tuple[ConditionCohort, ...], *,
                                 reference_assumption: str,
                                 contrasts: tuple[CohortContrast, ...] = (),
                                 minimum_abs_response_rad: str | None = None) -> dict:
    """Compare only explicitly selected strata; retain every original cohort.

    Body revision, joint coordinate/frame, method and calibration must agree.
    Controller, posture, load, magnitude and baseline may differ. Distinct
    condition labels are not proof of actual posture/load or comparable time.
    No pooling, interpolation, independent-sample or causal inference.
    """
    if type(cohorts) is not tuple or not 1 <= len(cohorts) <= MAX_COHORTS:
        raise ReviewError("Invalid cohort collection bound")
    if type(contrasts) is not tuple or len(contrasts) > MAX_CONTRASTS:
        raise ReviewError("Invalid contrast collection bound")
    indexed, strata, condition_labels, condition_keys, trial_ids = {}, {}, {}, set(), set()
    anchor = None
    total = 0
    for cohort in cohorts:
        stratum = _stratum(cohort)
        context = cohort.context
        scope = (context.body, context.slot, context.method_ref, context.calibration_ref)
        if anchor is None:
            anchor = scope
        elif scope != anchor:
            raise ReviewError("Mixed body/coordinate/method/calibration scope")
        if cohort.cohort_ref in indexed:
            raise ReviewError("Duplicate cohort reference")
        conditions = (cohort.posture_ref, cohort.load_ref)
        if context.conditions_ref in condition_labels and condition_labels[context.conditions_ref] != conditions:
            raise ReviewError("Inconsistent condition label")
        condition_labels[context.conditions_ref] = conditions
        key = tuple(stratum.values())
        if key in condition_keys:
            raise ReviewError("Duplicate declared stratum; provide one cohort")
        condition_keys.add(key)
        total += len(cohort.trials)
        if total > MAX_TOTAL_TRIALS:
            raise ReviewError("Total fixture trial bound exceeded")
        for trial in cohort.trials:
            if type(trial) is not SyntheticTrial or type(trial.context) is not TrialContext:
                raise ReviewError("Expected synthetic trial")
            _condition(trial.context)
            if trial.context.trial_ref in trial_ids:
                raise ReviewError("Trial reference reused across cohorts")
            trial_ids.add(trial.context.trial_ref)
        indexed[cohort.cohort_ref] = cohort
        strata[cohort.cohort_ref] = stratum

    selected = set()
    for contrast in contrasts:
        if type(contrast) is not CohortContrast:
            raise ReviewError("Expected explicit contrast")
        a, b = contrast.reference_cohort_ref, contrast.comparison_cohort_ref
        _fixture_label(a)
        _fixture_label(b)
        if a == b or a not in indexed or b not in indexed or (a, b) in selected:
            raise ReviewError("Unknown, self or duplicate contrast")
        selected.add((a, b))

    results = {}
    for key in sorted(indexed):
        cohort = indexed[key]
        description = analyze_directional_fixture(
            cohort.context, cohort.trials, reference_assumption=reference_assumption,
            magnitude_rad=cohort.magnitude_rad, baseline_rad=cohort.baseline_rad,
            minimum_abs_response_rad=minimum_abs_response_rad,
        )
        results[key] = {"cohort_ref": key, "stratum": strata[key], "description": description}
    first = next(iter(results.values()))["description"]
    flags = {key: value for key, value in first.items()
             if key in ("mode", "number_encoding", "reference_assumption", "count_semantics",
                        "freshness", "behavioral_knowledge", "physical_execution")
             or (type(value) is bool and value is False)}
    return {
        **flags,
        "assessment_kind": "LOCAL_CONDITIONAL_DESCRIPTION",
        "declared_cohort_count": len(results),
        "declared_trial_count": total,
        "cohorts": list(results.values()),
        "contrasts": [_contrast(results[a], results[b]) for a, b in sorted(selected)],
        "pooling_performed": False,
        "interpolation_performed": False,
        "causal_attribution_verified": False,
    }

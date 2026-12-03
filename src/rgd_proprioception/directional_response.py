"""Exact descriptive arithmetic for independently supplied synthetic fixtures.

This does not consume, promote, or resolve 01C.1 evidence declarations.
All numeric input, origin and common-coordinate assumptions are supplied by
the fixture author, not inferred from physical observations or dispatch.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction
import re
from statistics import median

from .body_state import JointSlot, ReviewError, _label, _scope
from .response_evidence import OUTCOMES, RECOVERY_OUTCOMES, TrialContext, _context_fields

REFERENCE_ASSUMPTION = "SYNTHETIC_COMMON_UNWRAPPED_RAD"
INPUT_SEMANTICS = "SYNTHETIC_APPLIED_REFERENCE_INCREMENT_NOT_MEASURED_OUTPUT"
MAX_TRIALS = 64
NUMBER = re.compile(r"-?(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,12})?\Z")


@dataclass(frozen=True)
class SyntheticTrial:
    context: TrialContext
    requested_delta_rad: str | None
    realized_input_delta_rad: str | None
    position_before_rad: str | None
    position_after_rad: str | None
    outcome: str
    recovery_outcome: str | None = None
    position_after_recovery_rad: str | None = None


def _number(value, *, optional=False):
    if optional and value is None:
        return None
    if type(value) is not str or len(value) > 26 or NUMBER.fullmatch(value) is None:
        raise ReviewError("Expected bounded fixture decimal string")
    return Fraction(value)


def _condition(context):
    # Reuse the exact local context and label semantics from 01C.1/01A.1.
    # This is not a call to the response evidence reviewer or owner admission.
    _context_fields(context)
    _scope(context.body)
    if type(context.slot) is not JointSlot:
        raise ReviewError("Expected declared joint slot")
    for value in (context.slot.joint_ref, context.slot.coordinate_ref, context.slot.frame_ref):
        _label(value)
    if type(context.slot.applicability) is not str or context.slot.applicability != "APPLICABLE":
        raise ReviewError("Fixture slot applicability unresolved or excluded")
    if any(value is None for value in (context.controller_profile_sha256_hex,
                                       context.conditions_ref, context.method_ref,
                                       context.calibration_ref)):
        raise ReviewError("Incomplete fixture condition")


def _counts(values):
    return dict(sorted(Counter(values).items()))


def _stats(values):
    # No default zero for missing data or singleton dispersion.
    n = len(values)
    if not n:
        return {"n": 0, "median": None, "mad": None, "min": None, "max": None}
    center = median(values)
    return {
        "n": n,
        "median": str(center),
        "mad": str(median([abs(x - center) for x in values])) if n >= 2 else None,
        "min": str(min(values)),
        "max": str(max(values)),
    }


def _trial(trial, reference_context):
    if type(trial) is not SyntheticTrial:
        raise ReviewError("Expected synthetic numeric trial")
    _condition(trial.context)
    if replace(trial.context, trial_ref=reference_context.trial_ref) != reference_context:
        raise ReviewError("Mixed fixture condition")
    if type(trial.outcome) is not str or trial.outcome not in OUTCOMES:
        raise ReviewError("Invalid fixture outcome")
    recovery = trial.recovery_outcome
    if recovery is not None and (type(recovery) is not str or recovery not in RECOVERY_OUTCOMES):
        raise ReviewError("Invalid fixture recovery outcome")
    numbers = tuple(_number(value, optional=True) for value in (
        trial.requested_delta_rad, trial.realized_input_delta_rad,
        trial.position_before_rad, trial.position_after_rad,
        trial.position_after_recovery_rad,
    ))
    if recovery in (None, "NOT_REQUESTED") and numbers[-1] is not None:
        raise ReviewError("Recovery endpoint without declared recovery")
    if trial.outcome == "REJECTED" and numbers[1] not in (None, 0):
        raise ReviewError("Rejected action with nonzero realized input")
    return numbers


def _classify(trial, numbers, magnitude, baseline, threshold):
    requested, realized, before, after, returned = numbers
    direction = ("UNKNOWN" if realized is None else "ZERO_INPUT" if realized == 0
                 else "POSITIVE" if realized > 0 else "NEGATIVE")
    if trial.outcome != "COMPLETE":
        status = "NONCOMPLETE_ACTION_OUTCOME"
    elif realized is None:
        status = "REALIZED_INPUT_MISSING"
    elif realized == 0:
        status = "ZERO_REALIZED_INPUT"
    elif abs(realized) != magnitude:
        status = "REALIZED_MAGNITUDE_MISMATCH"
    elif before is None or after is None:
        status = "OBSERVATION_MISSING"
    elif before != baseline:
        status = "BASELINE_MISMATCH"
    else:
        status = "INCLUDED_SYNTHETIC"

    included = status == "INCLUDED_SYNTHETIC"
    response = after - before if included else None
    gain = response / realized if included else None
    if not included:
        alignment = amplitude = "NOT_EVALUATED"
    elif response == 0:
        alignment, amplitude = "ZERO_RESPONSE", "EXACT_ZERO"
    else:
        alignment = "SAME_SIGN" if gain > 0 else "OPPOSITE_SIGN"
        amplitude = ("NONZERO_THRESHOLD_UNSPECIFIED" if threshold is None else
                     "NONZERO_BELOW_FIXTURE_THRESHOLD" if abs(response) < threshold else
                     "NONZERO_AT_OR_ABOVE_FIXTURE_THRESHOLD")

    # Recovery is independent. A failed/incomplete return does not silently
    # become a zero error, or change the separately described main response.
    if trial.recovery_outcome is None:
        recovery_status = "RECOVERY_OUTCOME_MISSING"
    elif trial.recovery_outcome == "NOT_REQUESTED":
        recovery_status = "RECOVERY_NOT_REQUESTED"
    elif trial.recovery_outcome != "COMPLETE":
        recovery_status = "RECOVERY_NOT_COMPLETE"
    elif not included:
        recovery_status = "MAIN_TRIAL_NOT_INCLUDED"
    elif returned is None:
        recovery_status = "RECOVERY_OBSERVATION_MISSING"
    else:
        recovery_status = "RETURN_ERROR_DESCRIPTIVE"
    return_error = returned - before if recovery_status == "RETURN_ERROR_DESCRIPTIVE" else None
    request_relation = ("REQUEST_UNKNOWN" if requested is None else
                        "REALIZATION_UNKNOWN" if realized is None else
                        "EXACT_MATCH" if requested == realized else "DIFFERENT")
    return {
        "trial_ref": trial.context.trial_ref,
        "action_outcome": trial.outcome,
        "recovery_outcome": trial.recovery_outcome,
        "requested_realized_relation": request_relation,
        "realized_input_present": realized is not None,
        "before_present": before is not None,
        "after_present": after is not None,
        "recovery_position_present": returned is not None,
        "direction": direction,
        "inclusion_status": status,
        "alignment": alignment,
        "amplitude_class": amplitude,
        "response_delta_rad": None if response is None else str(response),
        "response_gain": None if gain is None else str(gain),
        "recovery_status": recovery_status,
        "return_error_rad": None if return_error is None else str(return_error),
    }


def _direction_summary(rows, direction):
    included = [row for row in rows
                if row["direction"] == direction and row["inclusion_status"] == "INCLUDED_SYNTHETIC"]
    gains = [Fraction(row["response_gain"]) for row in included]
    responses = [Fraction(row["response_delta_rad"]) for row in included]
    errors = [Fraction(row["return_error_rad"]) for row in included if row["return_error_rad"] is not None]
    return {
        "included_trials": len(included),
        "gain": _stats(gains),
        "signed_response_rad": _stats(responses),
        "absolute_response_rad": _stats([abs(x) for x in responses]),
        "alignment_counts": _counts(row["alignment"] for row in included),
        "amplitude_counts": _counts(row["amplitude_class"] for row in included),
        "signed_return_error_rad": _stats(errors),
        "absolute_return_error_rad": _stats([abs(x) for x in errors]),
        "return_error_dispositions": _counts(row["recovery_status"] for row in included),
    }


def analyze_directional_fixture(reference_context: TrialContext, trials: tuple[SyntheticTrial, ...],
                                *, reference_assumption: str, magnitude_rad: str,
                                baseline_rad: str, minimum_abs_response_rad: str | None = None) -> dict:
    """Describe a single matched synthetic angular cohort with exact arithmetic.

    The caller must supply a common unwrapped coordinate assumption. The
    context labels and numeric realization are fixture premises only; no
    observed/accepted input or owner evidence can be substituted for them.
    Realized input is the explicitly supplied applied-reference increment in
    the fixture, independent of the measured output endpoint displacement.
    No implicit matching tolerance, inferred threshold, normalization floor
    or statistical independence claim.
    """
    if type(reference_assumption) is not str or reference_assumption != REFERENCE_ASSUMPTION:
        raise ReviewError("Explicit synthetic common-coordinate assumption required")
    _condition(reference_context)
    if type(trials) is not tuple or len(trials) > MAX_TRIALS:
        raise ReviewError("Invalid trial collection bound")
    magnitude = _number(magnitude_rad)
    baseline = _number(baseline_rad)
    threshold = _number(minimum_abs_response_rad, optional=True)
    if magnitude <= 0 or (threshold is not None and threshold <= 0):
        raise ReviewError("Magnitude and optional threshold must be positive")

    # Validate all rows and reject duplicate trial references before analysis.
    checked = {}
    for trial in trials:
        numbers = _trial(trial, reference_context)
        key = trial.context.trial_ref
        if key in checked:
            raise ReviewError("Duplicate fixture trial reference")
        checked[key] = (trial, numbers)
    rows = [_classify(*checked[key], magnitude, baseline, threshold)
            for key in sorted(checked)]
    directions = {name: _direction_summary(rows, name) for name in ("POSITIVE", "NEGATIVE")}
    p, n = (directions[name]["gain"]["median"] for name in ("POSITIVE", "NEGATIVE"))
    difference = None if p is None or n is None else Fraction(p) - Fraction(n)
    included = sum(group["included_trials"] for group in directions.values())
    return {
        "mode": "SYNTHETIC_ARITHMETIC_ONLY",
        "assessment_kind": "LOCAL_DIRECTIONAL_DESCRIPTION",
        "reference_assumption": reference_assumption,
        "realized_input_semantics": INPUT_SEMANTICS,
        "number_encoding": "EXACT_RATIONAL_STRING",
        "count_semantics": "FIXTURE_ROWS_NOT_INDEPENDENT_EVIDENCE",
        "condition": {
            "subject_ref": reference_context.body.subject_ref,
            "revision_ref": reference_context.body.revision_ref,
            "joint_ref": reference_context.slot.joint_ref,
            "coordinate_ref": reference_context.slot.coordinate_ref,
            "frame_ref": reference_context.slot.frame_ref,
            "controller_profile_sha256_hex": reference_context.controller_profile_sha256_hex,
            "conditions_ref": reference_context.conditions_ref,
            "method_ref": reference_context.method_ref,
            "calibration_ref": reference_context.calibration_ref,
            "matched_magnitude_rad": str(magnitude),
            "matched_baseline_rad": str(baseline),
            "minimum_abs_response_rad": None if threshold is None else str(threshold),
        },
        "trial_count": len(rows),
        "included_trial_count": included,
        "excluded_trial_count": len(rows) - included,
        "inclusion_counts": _counts(row["inclusion_status"] for row in rows),
        "action_outcome_counts": _counts(row["action_outcome"] for row in rows),
        "recovery_outcome_counts": _counts(row["recovery_outcome"] or "NOT_SUPPLIED" for row in rows),
        "requested_realized_relation_counts": _counts(row["requested_realized_relation"] for row in rows),
        "directions": directions,
        "directional_comparison": {
            "both_directions_represented": difference is not None,
            "positive_minus_negative_median_gain": None if difference is None else str(difference),
            "absolute_median_gain_difference": None if difference is None else str(abs(difference)),
            "comparison_kind": "DESCRIPTIVE_NOT_CAUSAL",
        },
        "rows": rows,
        "freshness": "UNKNOWN",
        "behavioral_knowledge": "UNKNOWN",
        "response_analysis_qualified": False,
        "source_access_verified": False,
        "physical_identity_verified": False,
        "body_binding_verified": False,
        "controller_applicability_verified": False,
        "realized_action_verified": False,
        "time_qualified": False,
        "independence_verified": False,
        "uncertainty_qualified": False,
        "recovery_verified": False,
        "grants_actuation": False,
        "grants_operation_authorization": False,
        "may_arm_runtime": False,
        "physical_execution": "HOLD",
    }

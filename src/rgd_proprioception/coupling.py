"""Matched two-joint synthetic comparisons, never a motor experiment."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction

from .body_state import ReviewError
from .response_evidence import TrialContext, OUTCOMES, RECOVERY_OUTCOMES, _fixture_label
from .directional_response import REFERENCE_ASSUMPTION, _condition, _number, _stats

MODES = ("SOLO_A", "SOLO_B", "SEQUENTIAL_A_THEN_B", "SEQUENTIAL_B_THEN_A", "SIMULTANEOUS")
MAX_PAIR_TRIALS = 64


@dataclass(frozen=True)
class PairContext:
    a: TrialContext
    b: TrialContext
    pair_scope_ref: str
    posture_ref: str
    load_ref: str
    comparison_window_ref: str


@dataclass(frozen=True)
class PairTrial:
    context: PairContext
    trial_ref: str
    mode: str
    applied_input_rad: tuple[str | None, str | None]
    before_rad: tuple[str | None, str | None]
    after_rad: tuple[str | None, str | None]
    outcome: str
    recovery_outcome: str | None = None
    after_recovery_rad: tuple[str | None, str | None] | None = None


def _pair_context(context):
    if type(context) is not PairContext:
        raise ReviewError("Expected explicit pair context")
    for value in (context.pair_scope_ref, context.posture_ref, context.load_ref,
                  context.comparison_window_ref):
        _fixture_label(value)
    _condition(context.a)
    _condition(context.b)
    a, b = context.a, context.b
    if a.body != b.body or a.slot.joint_ref == b.slot.joint_ref:
        raise ReviewError("Pair must name two distinct joints of one declared body")
    if a.conditions_ref != b.conditions_ref or a.method_ref != b.method_ref:
        raise ReviewError("Pair requires common declared conditions and method")


def _vector(value, *, optional=False):
    if type(value) is not tuple or len(value) != 2:
        raise ReviewError("Expected explicit ordered pair of angular values")
    return tuple(_number(x, optional=optional) for x in value)


def _expected(mode, applied):
    a, b = applied
    return (a, Fraction(0)) if mode == "SOLO_A" else (Fraction(0), b) if mode == "SOLO_B" else applied


def _trial(case, context):
    if type(case) is not PairTrial or type(case.context) is not PairContext or case.context != context:
        raise ReviewError("Foreign or incompatible pair trial")
    _fixture_label(case.trial_ref)
    if type(case.mode) is not str or case.mode not in MODES:
        raise ReviewError("Unknown declared comparison mode")
    if type(case.outcome) is not str or case.outcome not in OUTCOMES:
        raise ReviewError("Unknown fixture outcome")
    recovery = case.recovery_outcome
    if recovery is not None and (type(recovery) is not str or recovery not in RECOVERY_OUTCOMES):
        raise ReviewError("Unknown fixture recovery outcome")
    applied, before, after = (_vector(x, optional=True)
                             for x in (case.applied_input_rad, case.before_rad, case.after_rad))
    returned = (None if case.after_recovery_rad is None
                else _vector(case.after_recovery_rad, optional=True))
    if returned is not None and recovery in (None, "NOT_REQUESTED"):
        raise ReviewError("Recovery endpoint without declared attempt")
    if case.outcome == "REJECTED" and any(x not in (None, 0) for x in applied):
        raise ReviewError("Rejected action with nonzero applied reference")
    return applied, before, after, returned


def _row(case, values, desired, baseline):
    applied, before, after, returned = values
    if case.outcome != "COMPLETE":
        status = "NONCOMPLETE_ACTION_OUTCOME"
    elif None in applied:
        status = "APPLIED_INPUT_MISSING"
    elif applied != _expected(case.mode, desired):
        status = "APPLIED_VECTOR_MISMATCH"
    elif None in before or None in after:
        status = "PAIR_OBSERVATION_MISSING"
    elif before != baseline:
        status = "PAIR_BASELINE_MISMATCH"
    else:
        status = "INCLUDED_SYNTHETIC"
    included = status == "INCLUDED_SYNTHETIC"
    delta = tuple(y-x for x,y in zip(before, after)) if included else (None,None)
    gain = tuple(d/x if x else None for d,x in zip(delta, applied)) if included else (None,None)
    if case.recovery_outcome is None:
        recovery = "RECOVERY_OUTCOME_MISSING"
    elif case.recovery_outcome == "NOT_REQUESTED":
        recovery = "RECOVERY_NOT_REQUESTED"
    elif case.recovery_outcome != "COMPLETE":
        recovery = "RECOVERY_NOT_COMPLETE"
    elif not included:
        recovery = "MAIN_TRIAL_NOT_INCLUDED"
    elif returned is None or None in returned:
        recovery = "RECOVERY_OBSERVATION_MISSING"
    else:
        recovery = "RETURN_ERROR_DESCRIPTIVE"
    error = tuple(r-q for r,q in zip(returned, before)) if recovery == "RETURN_ERROR_DESCRIPTIVE" else (None,None)

    def strings(values):
        return [None if x is None else str(x) for x in values]

    return {
        "trial_ref": case.trial_ref,
        "declared_mode": case.mode,
        "action_outcome": case.outcome,
        "recovery_outcome": case.recovery_outcome,
        "inclusion_status": status,
        "applied_input_present": [x is not None for x in applied],
        "before_present": [x is not None for x in before],
        "after_present": [x is not None for x in after],
        "endpoint_delta_rad": strings(delta),
        "active_joint_gain": strings(gain),
        "recovery_status": recovery,
        "return_error_rad": strings(error),
    }


def _axis_stats(rows, field, axis, absolute=False):
    values = [Fraction(row[field][axis]) for row in rows if row[field][axis] is not None]
    return _stats([abs(x) for x in values] if absolute else values)


def _mode_summary(rows, mode, joints):
    group = [row for row in rows if row["declared_mode"] == mode]
    included = [row for row in group if row["inclusion_status"] == "INCLUDED_SYNTHETIC"]
    return {
        "declared_trials": len(group),
        "included_trials": len(included),
        "inclusion_counts": dict(sorted(Counter(row["inclusion_status"] for row in group).items())),
        "recovery_dispositions": dict(sorted(Counter(row["recovery_status"] for row in included).items())),
        "axes": {
            joint: {
                "endpoint_delta_rad": _axis_stats(included, "endpoint_delta_rad", axis),
                "absolute_endpoint_delta_rad": _axis_stats(included, "endpoint_delta_rad", axis, True),
                "active_joint_gain": _axis_stats(included, "active_joint_gain", axis),
                "return_error_rad": _axis_stats(included, "return_error_rad", axis),
                "absolute_return_error_rad": _axis_stats(included, "return_error_rad", axis, True),
            } for axis, joint in enumerate(joints)
        },
    }


def _comparison(modes, joint):
    def med(mode):
        value = modes[mode]["axes"][joint]["endpoint_delta_rad"]["median"]
        return None if value is None else Fraction(value)

    a, b, ab, ba, simultaneous = (med(mode) for mode in MODES)

    def description(values, f):
        if any(value is None for value in values):
            return {"status": "UNAVAILABLE", "delta_rad": None}
        return {"status": "DESCRIPTIVE_ONLY", "delta_rad": str(f(*values))}

    return {
        "simultaneous_minus_sum_of_solo_medians": description((simultaneous,a,b), lambda s,x,y:s-x-y),
        "sequential_ab_minus_ba": description((ab,ba), lambda x,y:x-y),
        "simultaneous_minus_mean_of_ordered_sequential_medians": description(
            (simultaneous,ab,ba), lambda s,x,y:s-(x+y)/2),
    }


def analyze_coupling_fixture(context: PairContext, trials: tuple[PairTrial, ...], *,
                             reference_assumption: str,
                             desired_applied_rad: tuple[str,str],
                             baseline_rad: tuple[str,str]) -> dict:
    """One exact signed pair vector, declared common endpoint window.

    Mode labels are supplied fixture premises, not proof of simultaneity or
    order. The pair is explicitly scoped; no topology resolution, inferred
    active joint list, effect threshold, causality or execution.
    """
    if type(reference_assumption) is not str or reference_assumption != REFERENCE_ASSUMPTION:
        raise ReviewError("Explicit synthetic common-coordinate assumption required")
    _pair_context(context)
    if type(trials) is not tuple or len(trials) > MAX_PAIR_TRIALS:
        raise ReviewError("Invalid pair trial bound")
    desired, baseline = _vector(desired_applied_rad), _vector(baseline_rad)
    if 0 in desired:
        raise ReviewError("Both pair reference increments must be nonzero")
    checked = {}
    for case in trials:
        values = _trial(case, context)
        if case.trial_ref in checked:
            raise ReviewError("Duplicate pair trial reference")
        checked[case.trial_ref] = (case, values)
    rows = [_row(*checked[key], desired, baseline) for key in sorted(checked)]
    joints = (context.a.slot.joint_ref, context.b.slot.joint_ref)
    modes = {mode: _mode_summary(rows, mode, joints) for mode in MODES}
    missing = [mode for mode in MODES if modes[mode]["included_trials"] == 0]
    included = sum(group["included_trials"] for group in modes.values())
    return {
        "mode": "SYNTHETIC_ARITHMETIC_ONLY",
        "assessment_kind": "LOCAL_PAIR_RESPONSE_DESCRIPTION",
        "reference_assumption": reference_assumption,
        "number_encoding": "EXACT_RATIONAL_STRING",
        "count_semantics": "FIXTURE_ROWS_NOT_INDEPENDENT_EVIDENCE",
        "pair_scope_ref": context.pair_scope_ref,
        "subject_ref": context.a.body.subject_ref,
        "revision_ref": context.a.body.revision_ref,
        "joint_order": list(joints),
        "coordinates": [context.a.slot.coordinate_ref, context.b.slot.coordinate_ref],
        "frames": [context.a.slot.frame_ref, context.b.slot.frame_ref],
        "controllers": [context.a.controller_profile_sha256_hex, context.b.controller_profile_sha256_hex],
        "calibrations": [context.a.calibration_ref, context.b.calibration_ref],
        "conditions_ref": context.a.conditions_ref,
        "method_ref": context.a.method_ref,
        "posture_ref": context.posture_ref,
        "load_ref": context.load_ref,
        "comparison_window_ref": context.comparison_window_ref,
        "desired_applied_rad": [str(x) for x in desired],
        "baseline_rad": [str(x) for x in baseline],
        "signed_pair_pattern": "SAME_SIGN" if desired[0]*desired[1] > 0 else "OPPOSITE_SIGN",
        "declared_trials": len(rows),
        "included_trials": included,
        "excluded_trials": len(rows)-included,
        "missing_or_unrepresented_modes": missing,
        "comparison_status": "PARTIAL_OR_EMPTY" if missing else "ALL_MODES_REPRESENTED_DESCRIPTIVE_ONLY",
        "modes": modes,
        "per_joint_contrasts": {joint: _comparison(modes, joint) for joint in joints},
        "non_target_drift_within_pair": {
            "SOLO_A": {"joint_ref": joints[1],
                       "signed_rad": modes["SOLO_A"]["axes"][joints[1]]["endpoint_delta_rad"],
                       "absolute_rad": modes["SOLO_A"]["axes"][joints[1]]["absolute_endpoint_delta_rad"]},
            "SOLO_B": {"joint_ref": joints[0],
                       "signed_rad": modes["SOLO_B"]["axes"][joints[0]]["endpoint_delta_rad"],
                       "absolute_rad": modes["SOLO_B"]["axes"][joints[0]]["absolute_endpoint_delta_rad"]},
        },
        "non_target_outside_pair": "NOT_EVALUATED",
        "rows": rows,
        "freshness": "UNKNOWN",
        "behavioral_knowledge": "UNKNOWN",
        "topology_verified": False,
        "mode_timing_verified": False,
        "time_qualified": False,
        "independence_verified": False,
        "causal_attribution_verified": False,
        "uncertainty_qualified": False,
        "physical_identity_verified": False,
        "body_binding_verified": False,
        "controller_applicability_verified": False,
        "realized_action_verified": False,
        "response_analysis_qualified": False,
        "source_access_verified": False,
        "recovery_verified": False,
        "grants_actuation": False,
        "grants_operation_authorization": False,
        "may_arm_runtime": False,
        "physical_execution": "HOLD",
    }

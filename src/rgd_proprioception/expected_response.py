"""Frozen exact-stratum endpoint predictions for synthetic fixtures only.

No owner evidence, time qualification, uncertainty estimate or command API.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from fractions import Fraction
import hashlib
import json

from .body_state import ReviewError
from .response_evidence import TrialContext, _fixture_label
from .conditional_response import ConditionCohort, _stratum
from .directional_response import (
    REFERENCE_ASSUMPTION, analyze_directional_fixture, _condition, _number, _stats,
)

MODEL_VERSION = "PROP-0.1D.1/median-endpoint/v1"
MIN_INCLUDED_PER_DIRECTION = 2
DIRECTIONS = ("POSITIVE", "NEGATIVE")


@dataclass(frozen=True)
class DirectionEstimate:
    direction: str
    included_count: int
    expected_delta_rad: str | None


@dataclass(frozen=True)
class ExpectedResponseModel:
    training: ConditionCohort
    reference_assumption: str
    model_ref: str
    estimates: tuple[DirectionEstimate, ...]


@dataclass(frozen=True)
class PredictionQuery:
    """Only supplied input and starting state, never an output or outcome."""
    context: TrialContext
    posture_ref: str
    load_ref: str
    realized_input_delta_rad: str | None
    position_before_rad: str | None


def _flags():
    return {
        "mode": "SYNTHETIC_PREDICTION_ONLY",
        "model_version": MODEL_VERSION,
        "number_encoding": "EXACT_RATIONAL_STRING",
        "count_semantics": "FIXTURE_ROWS_NOT_INDEPENDENT_EVIDENCE",
        "freshness": "UNKNOWN",
        "behavioral_knowledge": "UNKNOWN",
        "predictive_knowledge": "UNKNOWN",
        "prediction_qualified": False,
        "response_analysis_qualified": False,
        "source_access_verified": False,
        "physical_identity_verified": False,
        "body_binding_verified": False,
        "controller_applicability_verified": False,
        "realized_action_verified": False,
        "time_qualified": False,
        "independence_verified": False,
        "uncertainty_qualified": False,
        "physical_execution": "HOLD",
        "grants_actuation": False,
        "grants_operation_authorization": False,
        "may_arm_runtime": False,
        "interpolation_performed": False,
        "extrapolation_performed": False,
    }


def _description(cohort, assumption):
    _stratum(cohort)
    return analyze_directional_fixture(
        cohort.context, cohort.trials, reference_assumption=assumption,
        magnitude_rad=cohort.magnitude_rad, baseline_rad=cohort.baseline_rad,
    )


def _ordered(cohort):
    return replace(cohort, trials=tuple(sorted(cohort.trials,
                                              key=lambda t: t.context.trial_ref)))


def _commitment(cohort, assumption, lane):
    # Local content commitment, not a signature, authority or publication.
    # Preserve exact decimal spellings and excluded rows as supplied.
    data = {"version": MODEL_VERSION, "lane": lane,
            "minimum_included_per_direction": MIN_INCLUDED_PER_DIRECTION,
            "reference_assumption": assumption, "cohort": asdict(cohort)}
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode("ascii")).hexdigest()


def fit_expected_response(training: ConditionCohort, *,
                          reference_assumption: str) -> ExpectedResponseModel:
    """Fit a constant median endpoint displacement per matched signed input.

    The minimum row count is an explicit local lab policy, not evidence of
    independence, adequacy of replication or uncertainty.
    """
    description = _description(training, reference_assumption)
    ordered = _ordered(training)
    estimates = []
    for direction in DIRECTIONS:
        summary = description["directions"][direction]["signed_response_rad"]
        count = summary["n"]
        estimates.append(DirectionEstimate(
            direction, count,
            summary["median"] if count >= MIN_INCLUDED_PER_DIRECTION else None,
        ))
    return ExpectedResponseModel(
        ordered, reference_assumption,
        _commitment(ordered, reference_assumption, "TRAINING"),
        tuple(estimates),
    )


def _verified(model):
    if type(model) is not ExpectedResponseModel:
        raise ReviewError("Expected local synthetic model")
    # Never trust a caller-supplied estimate or commitment; use the rederived
    # value even when an equivalent representation was provided.
    derived = fit_expected_response(model.training,
                                    reference_assumption=model.reference_assumption)
    if derived != model:
        raise ReviewError("Model content mismatch")
    return derived


def _training_refs(model):
    return {t.context.trial_ref for t in model.training.trials}


def _context_matches(first, second):
    return replace(first, trial_ref=second.trial_ref) == second


def _prediction(model, query):
    if type(query) is not PredictionQuery:
        raise ReviewError("Expected input-only synthetic prediction query")
    _condition(query.context)
    _fixture_label(query.posture_ref)
    _fixture_label(query.load_ref)
    realized = _number(query.realized_input_delta_rad, optional=True)
    before = _number(query.position_before_rad, optional=True)
    if query.context.trial_ref in _training_refs(model):
        raise ReviewError("Training trial reference reused for prediction")
    train = model.training
    direction = ("UNKNOWN" if realized is None else "ZERO_INPUT" if realized == 0
                 else "POSITIVE" if realized > 0 else "NEGATIVE")
    estimate = next((e for e in model.estimates if e.direction == direction), None)
    if (not _context_matches(query.context, train.context)
            or query.posture_ref != train.posture_ref or query.load_ref != train.load_ref):
        status = "OUTSIDE_DECLARED_CONTEXT"
    elif realized is None:
        status = "REALIZED_INPUT_MISSING"
    elif realized == 0:
        status = "ZERO_REALIZED_INPUT"
    elif abs(realized) != _number(train.magnitude_rad):
        status = "OUTSIDE_DECLARED_MAGNITUDE"
    elif before is None:
        status = "BASELINE_MISSING"
    elif before != _number(train.baseline_rad):
        status = "OUTSIDE_DECLARED_BASELINE"
    elif estimate is None or estimate.expected_delta_rad is None:
        status = "INSUFFICIENT_TRAINING_ROWS"
    else:
        status = "PREDICTED_SYNTHETIC"
    return {
        **_flags(),
        "model_ref": model.model_ref,
        "trial_ref": query.context.trial_ref,
        "direction": direction,
        "training_included_count": None if estimate is None else estimate.included_count,
        "prediction_status": status,
        "expected_delta_rad": (estimate.expected_delta_rad
                               if status == "PREDICTED_SYNTHETIC" else None),
    }


def predict_expected_response(model: ExpectedResponseModel, query: PredictionQuery) -> dict:
    """Conditional endpoint estimate; no future realized input is inferred."""
    return _prediction(_verified(model), query)


def evaluate_expected_response(model: ExpectedResponseModel,
                               held_out: ConditionCohort) -> dict:
    """Compare frozen predictions with separate, explicitly declared rows.

    Distinct references are a local split guard, not proof of data independence.
    The held-out endpoints never contribute to fitting the model.
    """
    model = _verified(model)
    description = _description(held_out, model.reference_assumption)
    held_out = _ordered(held_out)
    if (held_out.cohort_ref == model.training.cohort_ref
            or _training_refs(model).intersection(t.context.trial_ref for t in held_out.trials)):
        raise ReviewError("Training and held-out fixture references overlap")
    training_stratum = _stratum(model.training)
    matching_stratum = (_context_matches(held_out.context, model.training.context)
                        and _stratum(held_out) == training_stratum)
    results = []
    for trial, observed in zip(held_out.trials, description["rows"]):
        query = PredictionQuery(trial.context, held_out.posture_ref, held_out.load_ref,
                                trial.realized_input_delta_rad, trial.position_before_rad)
        prediction = _prediction(model, query)
        status = prediction["prediction_status"]
        expected = prediction["expected_delta_rad"]
        if not matching_stratum:
            status, expected = "OUTSIDE_DECLARED_STRATUM", None
        actual = observed["response_delta_rad"]
        if expected is not None and actual is not None:
            residual = str(Fraction(actual) - Fraction(expected))
            comparison = "COMPARED_SYNTHETIC"
        else:
            residual = None
            comparison = "PREDICTION_ABSTAINED" if expected is None else "OBSERVATION_NOT_INCLUDED"
        results.append({
            "trial_ref": trial.context.trial_ref,
            "direction": prediction["direction"],
            "training_included_count": prediction["training_included_count"],
            "prediction_status": status,
            "observation_status": observed["inclusion_status"],
            "action_outcome": observed["action_outcome"],
            "comparison_status": comparison,
            "expected_delta_rad": expected,
            "observed_delta_rad": actual,
            "residual_rad": residual,
            "absolute_residual_rad": None if residual is None else str(abs(Fraction(residual))),
            "recovery_status": observed["recovery_status"],
            "return_error_rad": observed["return_error_rad"],
        })
    summaries = {}
    for direction in DIRECTIONS:
        rows = [r for r in results if r["direction"] == direction]
        residuals = [Fraction(r["residual_rad"]) for r in rows if r["residual_rad"] is not None]
        summaries[direction] = {
            "declared_rows": len(rows),
            "compared_rows": len(residuals),
            "signed_residual_rad": _stats(residuals),
            "absolute_residual_rad": _stats([abs(x) for x in residuals]),
        }
    return {
        **_flags(),
        "assessment_kind": "LOCAL_HELD_OUT_ENDPOINT_COMPARISON",
        "reference_assumption": model.reference_assumption,
        "model_ref": model.model_ref,
        "training_cohort_ref": model.training.cohort_ref,
        "held_out_cohort_ref": held_out.cohort_ref,
        "held_out_content_sha256": _commitment(held_out, model.reference_assumption, "HELD_OUT"),
        "declared_stratum_match": matching_stratum,
        "split_semantics": "DISJOINT_DECLARED_TRIAL_REFERENCES_ONLY",
        "training_trial_count": len(model.training.trials),
        "held_out_trial_count": len(results),
        "compared_trial_count": sum(r["residual_rad"] is not None for r in results),
        "uncompared_trial_count": sum(r["residual_rad"] is None for r in results),
        "training_estimates": [asdict(e) for e in model.estimates],
        "directions": summaries,
        "rows": results,
    }

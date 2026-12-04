"""Reserved synthetic paired validation and review-only knowledge recommendation.

No trusted preregistration, physical independence, model promotion, or runtime
authority. All decisions are scoped to one frozen directional challenger.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from fractions import Fraction

from .body_state import ReviewError
from .conditional_response import MAX_TOTAL_TRIALS
from .directional_response import _counts, _number
from .expected_response import (
    DIRECTIONS, _commitment, _flags, evaluate_expected_response,
)
from .model_revision import (
    ReservedValidationCohort, freeze_validation_reservation, inspect_isolated_revision,
)
from .predictive_replay import _hash, _partition, replay_predictive_catalog
from .response_evidence import _digest, _fixture_label

VALIDATION_VERSION = "PROP-0.1D.4D/paired-group-validation/v1"
COMPARATOR = "PAIRED_ABSOLUTE_ERROR_EQUAL_GROUP_WEIGHT"


@dataclass(frozen=True)
class ComparatorPolicy:
    minimum_declared_groups: int
    material_error_difference_rad: str


@dataclass(frozen=True)
class ValidationProtocol:
    revision_ref: str
    reservation_ref: str
    original_model_ref: str
    challenger_model_ref: str
    target_direction: str
    comparator: str
    policy: ComparatorPolicy
    actor_ref: str
    reason_ref: str
    protocol_ref: str


def _policy(policy):
    if type(policy) is not ComparatorPolicy:
        raise ReviewError("Explicit comparator policy required")
    if (type(policy.minimum_declared_groups) is not int
            or not 2 <= policy.minimum_declared_groups <= MAX_TOTAL_TRIALS):
        raise ReviewError("Invalid minimum declared validation groups")
    margin = _number(policy.material_error_difference_rad)
    if margin <= 0:
        raise ReviewError("Positive exact synthetic comparison margin required")
    return margin


def freeze_validation_protocol(catalog, original: tuple, counterevidence: tuple, *,
                               policy, candidate_ref: str, history: tuple, dispositions: tuple,
                               revision, comparator_policy: ComparatorPolicy,
                               actor_ref: str, reason_ref: str) -> ValidationProtocol:
    """Bind the comparator and exact revision without receiving validation data."""
    _policy(comparator_policy)
    _fixture_label(actor_ref)
    _fixture_label(reason_ref)
    verified = inspect_isolated_revision(
        catalog, original, counterevidence, policy=policy, candidate_ref=candidate_ref,
        history=history, dispositions=dispositions, revision=revision,
    )
    fields = {
        "revision_ref": verified["revision_ref"],
        "reservation_ref": verified["reservation_ref"],
        "original_model_ref": verified["original_model_ref"],
        "challenger_model_ref": verified["challenger_model_ref"],
        "target_direction": verified["target_direction"],
        "comparator": COMPARATOR,
        "policy": comparator_policy,
        "actor_ref": actor_ref,
        "reason_ref": reason_ref,
    }
    # Bind exact policy spelling, no hidden defaults or tuning on reveal.
    ref = _hash({"version": VALIDATION_VERSION, "protocol": {
        **fields, "policy": asdict(comparator_policy),
    }})
    return ValidationProtocol(**fields, protocol_ref=ref)


def _reveal(catalog, revision, validation):
    # Reuse the actual D.2 structural and provenance checks. Numeric
    # validation is done by the inherited replay only after reconciliation.
    items, _ = _partition(validation, catalog.reference_assumption, training=False)
    revealed = freeze_validation_reservation(tuple(
        ReservedValidationCohort(item.cohort.cohort_ref,
                                 _commitment(item.cohort, catalog.reference_assumption, "HELD_OUT"),
                                 item.origins)
        for item in items
    ))
    if revealed != revision.reservation:
        raise ReviewError("Revealed validation manifest does not match reservation")
    return items


def _paired_rows(catalog, revision, items, replay):
    origins = {o.trial_ref: o for item in items for o in item.origins}
    cohorts = {item.cohort.cohort_ref: item.cohort for item in items}
    rows, diagnostics = [], []
    for cohort in replay["cohorts"]:
        selected = cohort["selected_model_ref"]
        matching = selected == revision.original_model_ref
        old_rows, new_rows = {}, {}
        if matching:
            old_rows = {r["trial_ref"]: r for r in cohort["comparison"]["rows"]}
            new = evaluate_expected_response(revision.challenger, cohorts[cohort["cohort_ref"]])
            if not new["declared_stratum_match"]:
                raise ReviewError("Challenger validation domain mismatch")
            new_rows = {r["trial_ref"]: r for r in new["rows"]}
            if set(old_rows) != set(new_rows):
                raise ReviewError("Paired validation row identity mismatch")
        diagnostics.append({
            "cohort_ref": cohort["cohort_ref"],
            "held_out_content_sha256": cohort["held_out_content_sha256"],
            "selected_model_ref": selected,
            "selection_status": cohort["selection_status"],
            "domain_differences": cohort["domain_differences"],
        })
        for observed in cohort["observation_description"]["rows"]:
            ref = observed["trial_ref"]
            old = old_rows.get(ref)
            new = new_rows.get(ref)
            direction = observed["direction"]
            expected_old = expected_new = error_old = error_new = gain = None
            if selected is None:
                status = "OUTSIDE_TARGET_DOMAIN"
            elif not matching:
                status = "OTHER_MODEL"
            elif direction not in DIRECTIONS:
                status = "TARGET_DIRECTION_UNASSIGNED"
            elif direction != revision.direction:
                status = "NON_TARGET_DIRECTION"
            else:
                for key in ("direction", "observed_delta_rad", "observation_status",
                            "action_outcome", "recovery_status", "return_error_rad"):
                    if old[key] != new[key]:
                        raise ReviewError("Paired validation observation mismatch")
                expected_old, expected_new = old["expected_delta_rad"], new["expected_delta_rad"]
                if (old["comparison_status"] == "COMPARED_SYNTHETIC"
                        and new["comparison_status"] == "COMPARED_SYNTHETIC"):
                    error_old = old["absolute_residual_rad"]
                    error_new = new["absolute_residual_rad"]
                    gain = str(Fraction(error_old) - Fraction(error_new))
                    status = "PAIRED_COMPARISON"
                else:
                    # Do not score either model on a row excluded by one.
                    status = "TARGET_NOT_COMPARABLE"
            rows.append({
                "cohort_ref": cohort["cohort_ref"],
                "origin": asdict(origins[ref]),
                "selected_model_ref": selected,
                "direction": direction,
                "status": status,
                "observation_status": observed["inclusion_status"],
                "action_outcome": observed["action_outcome"],
                "observed_delta_rad": observed["response_delta_rad"],
                "original_prediction_status": old["prediction_status"] if old else None,
                "challenger_prediction_status": (new["prediction_status"] if new and
                                                  direction == revision.direction else None),
                "original_expected_delta_rad": expected_old,
                "challenger_expected_delta_rad": expected_new,
                "original_absolute_error_rad": error_old,
                "challenger_absolute_error_rad": error_new,
                "paired_improvement_rad": gain,
                "recovery_status": observed["recovery_status"],
                "return_error_rad": observed["return_error_rad"],
            })
    return rows, diagnostics


def _mean(values):
    return sum(values, Fraction(0)) / len(values) if values else None


def _encoded(value):
    return None if value is None else str(value)


def _summary(rows, policy):
    margin = _policy(policy)
    counts = _counts(row["status"] for row in rows)
    # Scope is determined by the declared model and input direction, never
    # by whether a row helps the challenger. Keep all other rows in report.
    target = [r for r in rows if r["status"] in (
        "PAIRED_COMPARISON", "TARGET_NOT_COMPARABLE", "TARGET_DIRECTION_UNASSIGNED")]
    grouped = {}
    for row in target:
        grouped.setdefault(row["origin"]["group_ref"], []).append(row)
    summaries, means = [], []
    all_gains = []
    for ref, members in sorted(grouped.items()):
        valid = [r for r in members if r["status"] == "PAIRED_COMPARISON"]
        old_errors = [Fraction(r["original_absolute_error_rad"]) for r in valid]
        new_errors = [Fraction(r["challenger_absolute_error_rad"]) for r in valid]
        gains = [Fraction(r["paired_improvement_rad"]) for r in valid]
        complete = len(valid) == len(members)
        mean = _mean(gains) if complete else None
        if mean is not None:
            means.append(mean)
        all_gains.extend(gains)
        summaries.append({
            "group_ref": ref,
            "declared_row_count": len(members),
            "compared_row_count": len(valid),
            "complete_target_group": complete,
            "original_mean_absolute_error_rad": _encoded(_mean(old_errors)) if complete else None,
            "challenger_mean_absolute_error_rad": _encoded(_mean(new_errors)) if complete else None,
            "mean_paired_improvement_rad": _encoded(mean),
            "material_challenger_regression_rows": sum(x <= -margin for x in gains),
            "material_original_regression_rows": sum(x >= margin for x in gains),
            "trial_refs": sorted(r["origin"]["trial_ref"] for r in members),
        })
    # Equal weight per declared group, not per trial; no significance claim.
    all_complete = bool(target) and len(target) == len(all_gains)
    enough = len(summaries) >= policy.minimum_declared_groups
    if not target:
        result = "NO_TARGET_ROWS"
    elif not all_complete:
        result = "INCOMPLETE_TARGET_EVIDENCE"
    elif not enough:
        result = "INSUFFICIENT_GROUP_SUPPORT"
    elif all(x >= margin for x in means) and not any(x <= -margin for x in all_gains):
        result = "CHALLENGER_PREFERRED_SYNTHETIC"
    elif all(x <= -margin for x in means) and not any(x >= margin for x in all_gains):
        result = "ORIGINAL_PREFERRED_SYNTHETIC"
    elif all(abs(x) < margin for x in all_gains):
        result = "WITHIN_POLICY_MARGIN"
    else:
        result = "INCONCLUSIVE_MIXED_OR_WEAK"
    return {
        "validation_status": result,
        "status_counts": counts,
        "target_declared_row_count": len(target),
        "paired_row_count": len(all_gains),
        "target_declared_group_count": len(summaries),
        "complete_group_count": len(means),
        "equal_group_mean_improvement_rad": _encoded(_mean(means)) if all_complete else None,
        "material_challenger_regression_rows": sum(x <= -margin for x in all_gains),
        "material_original_regression_rows": sum(x >= margin for x in all_gains),
        "groups": summaries,
    }


def evaluate_reserved_validation(catalog, original: tuple, counterevidence: tuple, validation: tuple, *,
                                 policy, candidate_ref: str, history: tuple, dispositions: tuple,
                                 revision, protocol: ValidationProtocol,
                                 expected_protocol_ref: str) -> dict:
    """Reconcile the complete reveal, then compare the same eligible rows.

    The expected ref is a local commitment guard, not a trusted external
    preregistration receipt or proof that the caller did not see endpoints.
    """
    _digest(expected_protocol_ref)
    if type(protocol) is not ValidationProtocol:
        raise ReviewError("Frozen validation protocol required")
    derived = freeze_validation_protocol(
        catalog, original, counterevidence, policy=policy, candidate_ref=candidate_ref,
        history=history, dispositions=dispositions, revision=revision,
        comparator_policy=protocol.policy, actor_ref=protocol.actor_ref, reason_ref=protocol.reason_ref,
    )
    if derived != protocol or protocol.protocol_ref != expected_protocol_ref:
        raise ReviewError("Validation protocol commitment mismatch")
    items = _reveal(catalog, revision, validation)
    # The D.4C reconstruction already checks all five declared namespaces
    # against all development partitions; the reveal matches that reservation.
    replay = replay_predictive_catalog(catalog, items)
    rows, diagnostics = _paired_rows(catalog, revision, items, replay)
    summary = _summary(rows, protocol.policy)
    payload = {
        "protocol_ref": protocol.protocol_ref,
        "revision_ref": revision.revision_ref,
        "reservation_ref": revision.reservation.reservation_ref,
        "validation_replay_ref": replay["replay_ref"],
        "original_model_ref": revision.original_model_ref,
        "challenger_model_ref": revision.challenger.model_ref,
        "target_direction": revision.direction,
        "comparator": COMPARATOR,
        "comparator_policy": asdict(protocol.policy),
        "validation_row_count": len(rows),
        "rows": rows,
        "cohort_diagnostics": diagnostics,
        **summary,
    }
    result_ref = _hash({"version": VALIDATION_VERSION, "validation_result": payload})
    preferred = summary["validation_status"] == "CHALLENGER_PREFERRED_SYNTHETIC"
    recommendation = None
    if preferred:
        value = {
            "validation_result_ref": result_ref,
            "revision_ref": revision.revision_ref,
            "original_model_ref": revision.original_model_ref,
            "challenger_model_ref": revision.challenger.model_ref,
            "target_direction": revision.direction,
            "scope": "EXACT_DECLARED_TARGET_DOMAIN_ONLY",
            "recommendation_kind": "REVIEW_CHALLENGER_FOR_KNOWLEDGE_REVISION",
            "approval_status": "UNREVIEWED",
        }
        recommendation = {"recommendation_ref": _hash({
            "version": VALIDATION_VERSION, "recommendation": value}), **value}
    return {
        **_flags(),
        "assessment_kind": "LOCAL_RESERVED_PAIRED_VALIDATION",
        "validation_version": VALIDATION_VERSION,
        **payload,
        "validation_result_ref": result_ref,
        "revision_recommendation": recommendation,
        "knowledge_disposition": ("REVIEW_CHALLENGER" if preferred else
                                  "KEEP_ORIGINAL_REFERENCE"),
        "validation_manifest_reconciled": True,
        "declared_four_partition_overlap_absent": True,
        "validation_contents_verified": True,
        "validation_performed": True,
        "protocol_commitment_verified": True,
        "trusted_preregistration_verified": False,
        "validation_untouched_verified": False,
        "reservation_enforced_externally": False,
        "source_digest_bytes_verified": False,
        "source_group_membership_verified": False,
        "chronological_order_verified": False,
        "actor_identity_verified": False,
        "actor_authorization_verified": False,
        "reason_ref_resolved": False,
        "persistent_validation_history": False,
        "persistent_replay_detection": False,
        "statistical_significance_established": False,
        "hypothesis_accepted": False,
        "causal_attribution_verified": False,
        "epistemic_contests_resolved": False,
        "non_target_directions": "NOT_PROPOSED_USE_ORIGINAL_ONLY",
        "original_model_replaced": False,
        "approval_status": "UNREVIEWED",
        "revision_approved": False,
        "revision_applied": False,
        "automatic_model_update_performed": False,
        "grants_calibration": False,
        "grants_safety_decision": False,
    }

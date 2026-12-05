"""Synthetic residual episodes and review-only model revision candidates.

No chronological drift inference, metrological threshold, automatic refit,
persistent ledger or physical authority. Recompute the actual 01D.2 replay.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from fractions import Fraction

from .body_state import ReviewError
from .conditional_response import MAX_TOTAL_TRIALS
from .directional_response import _counts, _number
from .expected_response import DIRECTIONS, _flags
from .predictive_replay import _hash, replay_predictive_catalog

REVIEW_VERSION = "PROP-0.1D.3/residual-review/v1"


@dataclass(frozen=True)
class ResidualReviewPolicy:
    absolute_residual_threshold_rad: str
    minimum_supporting_declared_groups: int


def _policy(policy):
    if type(policy) is not ResidualReviewPolicy:
        raise ReviewError("Explicit synthetic residual review policy required")
    threshold = _number(policy.absolute_residual_threshold_rad)
    minimum = policy.minimum_supporting_declared_groups
    if threshold <= 0 or type(minimum) is not int or not 2 <= minimum <= MAX_TOTAL_TRIALS:
        raise ReviewError("Invalid synthetic review policy")
    return threshold, minimum, {
        "absolute_residual_threshold_rad": str(threshold),
        "minimum_supporting_declared_groups": minimum,
        "threshold_boundary": "AT_OR_ABOVE",
        "policy_semantics": "LOCAL_REVIEW_TRIGGER_NOT_METROLOGY_OR_SAFETY",
    }


def _residual_class(value, threshold):
    if value is None:
        return "NOT_COMPARABLE"
    residual = Fraction(value)
    if residual >= threshold:
        return "POSITIVE_POLICY_EXCEEDANCE"
    if residual <= -threshold:
        return "NEGATIVE_POLICY_EXCEEDANCE"
    return "WITHIN_POLICY_BAND"


def _episode(catalog_ref, cohort, origin, observed, comparison):
    if comparison is None:
        disposition = "OUTSIDE_CATALOG_DOMAIN"
        prediction_status = "OUTSIDE_CATALOG_DOMAIN"
        expected = residual = absolute = None
    else:
        disposition = comparison["comparison_status"]
        prediction_status = comparison["prediction_status"]
        expected = comparison["expected_delta_rad"]
        residual = comparison["residual_rad"]
        absolute = comparison["absolute_residual_rad"]
    value = {
        "catalog_ref": catalog_ref,
        "model_ref": cohort["selected_model_ref"],
        "cohort_ref": cohort["cohort_ref"],
        "held_out_content_sha256": cohort["held_out_content_sha256"],
        "origin": asdict(origin),
        "direction": observed["direction"],
        "disposition": disposition,
        "prediction_status": prediction_status,
        "observation_status": observed["inclusion_status"],
        "action_outcome": observed["action_outcome"],
        "expected_delta_rad": expected,
        "observed_delta_rad": observed["response_delta_rad"],
        "residual_rad": residual,
        "absolute_residual_rad": absolute,
        "recovery_status": observed["recovery_status"],
        "return_error_rad": observed["return_error_rad"],
    }
    # The episode identity does not depend on review policy or the presence
    # of other cohorts in the current batch. It commits to the source cohort.
    return {"episode_ref": _hash({"version": REVIEW_VERSION, "episode": value}), **value}


def _group_summary(group_ref, episodes):
    classes = _counts(row["residual_class"] for row in episodes)
    n = len(episodes)
    pos = classes.get("POSITIVE_POLICY_EXCEEDANCE", 0)
    neg = classes.get("NEGATIVE_POLICY_EXCEEDANCE", 0)
    if classes.get("NOT_COMPARABLE", 0):
        status = "INCOMPLETE_COMPARISONS"
    elif pos == n:
        status = "SUPPORTS_POSITIVE_DISCREPANCY"
    elif neg == n:
        status = "SUPPORTS_NEGATIVE_DISCREPANCY"
    elif pos and neg:
        status = "MIXED_EXCEEDANCE_SIGNS"
    elif pos or neg:
        status = "MIXED_WITHIN_GROUP"
    else:
        status = "WITHIN_POLICY_BAND"
    return {
        "group_ref": group_ref,
        "group_status": status,
        "declared_row_count": n,
        "compared_row_count": n - classes.get("NOT_COMPARABLE", 0),
        "residual_class_counts": classes,
        "episode_refs": sorted(row["episode_ref"] for row in episodes),
    }


def _lane(model_ref, direction, episodes, minimum, policy_ref, replay_ref):
    indexed = {}
    for row in episodes:
        indexed.setdefault(row["origin"]["group_ref"], []).append(row)
    groups = [_group_summary(k, indexed[k]) for k in sorted(indexed)]
    positive = [g["group_ref"] for g in groups
                if g["group_status"] == "SUPPORTS_POSITIVE_DISCREPANCY"]
    negative = [g["group_ref"] for g in groups
                if g["group_status"] == "SUPPORTS_NEGATIVE_DISCREPANCY"]
    classes = _counts(row["residual_class"] for row in episodes)
    compared = len(episodes) - classes.get("NOT_COMPARABLE", 0)
    pos = classes.get("POSITIVE_POLICY_EXCEEDANCE", 0)
    neg = classes.get("NEGATIVE_POLICY_EXCEEDANCE", 0)
    sign, supporting = None, []
    if not episodes:
        status = "NO_DECLARED_ROWS"
    elif not compared:
        status = "NO_COMPARABLE_EVIDENCE"
    elif pos and neg:
        # Even a contradictory row in a mixed or incomplete group vetoes a
        # directional candidate. Do not select only favorable groups.
        status = "CONFLICTING_EXCEEDANCE_SIGNS"
    elif not (pos or neg):
        status = "NO_POLICY_EXCEEDANCE"
    elif len(positive) >= minimum:
        status, sign, supporting = "REVIEW_CANDIDATE", "POSITIVE", positive
    elif len(negative) >= minimum:
        status, sign, supporting = "REVIEW_CANDIDATE", "NEGATIVE", negative
    else:
        status = "INSUFFICIENT_GROUP_SUPPORT"
    refs = sorted(row["episode_ref"] for row in episodes)
    candidate = None
    if sign is not None:
        payload = {
            "model_ref": model_ref,
            "direction": direction,
            "discrepancy_sign": sign,
            "supporting_declared_group_refs": supporting,
            "all_lane_episode_refs": refs,
            "policy_ref": policy_ref,
            "replay_ref": replay_ref,
            "review_kind": "REEXAMINE_SAME_DOMAIN_EXPECTATION",
            "approval_status": "UNREVIEWED",
        }
        candidate = {"candidate_ref": _hash({"version": REVIEW_VERSION,
                                              "candidate": payload}), **payload}
    return {
        "model_ref": model_ref,
        "direction": direction,
        "review_status": status,
        "declared_row_count": len(episodes),
        "compared_row_count": compared,
        "uncompared_row_count": len(episodes) - compared,
        "declared_group_count": len(groups),
        "positive_supporting_group_refs": positive,
        "negative_supporting_group_refs": negative,
        "residual_class_counts": classes,
        "groups": groups,
        "episode_refs": refs,
        "candidate": candidate,
    }


def review_residual_evidence(catalog, held_out: tuple, *, policy: ResidualReviewPolicy) -> dict:
    """Derive review candidates from one bounded, validated synthetic replay.

    A candidate is a question for subsequent review, not a proposed numeric
    replacement, calibrated parameter, causal diagnosis or authorization.
    """
    threshold, minimum, policy_view = _policy(policy)
    policy_ref = _hash({"version": REVIEW_VERSION, "policy": policy_view})
    # Never accept a supplied report/residual/candidate. All split, model and
    # observation validation is performed by the parent implementation.
    replay = replay_predictive_catalog(catalog, held_out)
    origins = {o.trial_ref: o for item in held_out for o in item.origins}
    episodes = []
    diagnostics = []
    for cohort in replay["cohorts"]:
        comparison = cohort["comparison"]
        comparisons = ({} if comparison is None else
                       {r["trial_ref"]: r for r in comparison["rows"]})
        for observed in cohort["observation_description"]["rows"]:
            trial_ref = observed["trial_ref"]
            row = _episode(replay["catalog_ref"], cohort, origins[trial_ref],
                           observed, comparisons[trial_ref] if comparison is not None else None)
            episodes.append({**row, "residual_class": _residual_class(row["residual_rad"], threshold)})
        diagnostics.append({
            "cohort_ref": cohort["cohort_ref"],
            "declared_domain": cohort["declared_domain"],
            "selection_status": cohort["selection_status"],
            "selected_model_ref": cohort["selected_model_ref"],
            "domain_differences": cohort["domain_differences"],
            "declared_row_count": cohort["held_out_trial_count"],
            "compared_row_count": cohort["compared_trial_count"],
        })

    lanes = []
    for model in replay["models"]:
        for direction in DIRECTIONS:
            selected = [r for r in episodes
                        if r["model_ref"] == model["model_ref"] and r["direction"] == direction]
            lanes.append(_lane(model["model_ref"], direction, selected, minimum,
                               policy_ref, replay["replay_ref"]))
    candidates = [lane["candidate"] for lane in lanes if lane["candidate"] is not None]
    review_ref = _hash({"version": REVIEW_VERSION, "policy_ref": policy_ref,
                        "replay_ref": replay["replay_ref"]})
    return {
        **_flags(),
        "assessment_kind": "LOCAL_SYNTHETIC_RESIDUAL_REVIEW",
        "review_version": REVIEW_VERSION,
        "catalog_ref": replay["catalog_ref"],
        "replay_ref": replay["replay_ref"],
        "review_ref": review_ref,
        "policy_ref": policy_ref,
        "policy": policy_view,
        "split_semantics": replay["split_semantics"],
        "declared_partition_overlap_absent": replay["declared_partition_overlap_absent"],
        "source_digest_bytes_verified": False,
        "source_group_membership_verified": False,
        "prediction_preceded_observation_verified": False,
        "persistent_replay_detection": False,
        "chronological_order_verified": False,
        "drift_identified": False,
        "causal_attribution_verified": False,
        "automatic_model_update_performed": False,
        "revision_approved": False,
        "revision_applied": False,
        "grants_calibration": False,
        "grants_safety_decision": False,
        "candidate_is_numeric_replacement": False,
        "episode_count": len(episodes),
        "compared_episode_count": replay["compared_trial_count"],
        "uncompared_episode_count": replay["uncompared_trial_count"],
        "disposition_counts": _counts(row["disposition"] for row in episodes),
        "unmatched_episode_refs": sorted(row["episode_ref"] for row in episodes
                                         if row["model_ref"] is None),
        "unassigned_direction_episode_refs": sorted(row["episode_ref"] for row in episodes
                                                     if row["model_ref"] is not None
                                                     and row["direction"] not in DIRECTIONS),
        "candidate_count": len(candidates),
        "lane_reviews": lanes,
        "cohort_diagnostics": diagnostics,
        "episodes": episodes,
        "candidates": candidates,
    }

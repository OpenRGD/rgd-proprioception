"""Synthetic counterevidence dossier and documentary contest dispositions.

Compose the actual D.4A lifecycle, D.3 residual review and D.2 partition
guards. No causal inference, reviewer authentication, global history,
physical evidence, hypothesis acceptance, model revision or authority.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

from .body_state import ReviewError
from .candidate_lifecycle import MAX_REVIEW_EVENTS, inspect_candidate_review
from .directional_response import _counts
from .expected_response import DIRECTIONS, _flags
from .predictive_replay import _hash, _partition
from .residual_review import review_residual_evidence
from .response_evidence import _digest, _fixture_label

COUNTEREVIDENCE_VERSION = "PROP-0.1D.4B/counterevidence-dossier/v1"
DISPOSITION_ACTIONS = frozenset({"SUSTAIN_CONTEST", "WITHDRAW_CONTEST"})

# Questions, not causal labels assigned to a residual. Required evidence
# roles are research requirements, not owner contracts or admitted evidence.
QUESTION_CATALOG = (
    ("MODEL_EXPECTATION_INADEQUATE", (
        "MATCHED_REPEAT_OBSERVATIONS", "UNTOUCHED_COMPARATOR_VALIDATION",
    )),
    ("CONTEXT_CHANGE", (
        "QUALIFIED_CONTEXT_AND_LOAD_OBSERVATIONS", "MATCHED_CONTEXT_COMPARISON",
    )),
    ("OBSERVATION_QUALITY", (
        "ORIGINAL_SENSOR_SOURCE_AND_STATUS", "INDEPENDENT_REFERENCE_OBSERVATION",
    )),
    ("CALIBRATION_APPLICABILITY", (
        "EXACT_CALIBRATION_REVISION_AND_APPLICABILITY", "INDEPENDENT_METROLOGY",
    )),
    ("TRANSIENT_RESPONSE", (
        "QUALIFIED_TIME_RELATION", "REPEATED_MATCHED_WINDOW_OBSERVATIONS",
    )),
    ("METHOD_OR_PROVENANCE_LIMITATION", (
        "SOURCE_AND_GROUP_PROVENANCE_VERIFICATION", "INDEPENDENT_METHOD_REPLAY",
    )),
    ("OTHER_UNRESOLVED", (
        "EXPLICIT_DISCRIMINATING_METHOD", "QUALIFIED_RELEVANT_EVIDENCE",
    )),
)


@dataclass(frozen=True)
class ContestDispositionEvent:
    candidate_ref: str
    dossier_ref: str
    previous_ref: str
    sequence: int
    contest_event_ref: str
    action: str
    actor_ref: str
    reason_ref: str
    hypothesis_refs: tuple[str, ...]
    event_ref: str


def _questions(candidate_ref):
    result = []
    for kind, requirements in QUESTION_CATALOG:
        value = {
            "candidate_ref": candidate_ref,
            "hypothesis_kind": kind,
            "discriminating_evidence_required": requirements,
            "status": "UNRESOLVED",
        }
        result.append({
            "hypothesis_ref": _hash({"version": COUNTEREVIDENCE_VERSION, "question": value}),
            **value,
            "causal_attribution_verified": False,
            "required_evidence_admitted": False,
        })
    return result


def _relation(row, candidate):
    if row["model_ref"] is None:
        return "OUTSIDE_CATALOG_DOMAIN"
    if row["model_ref"] != candidate["model_ref"]:
        return "OTHER_MODEL"
    if row["direction"] not in DIRECTIONS:
        return "TARGET_DIRECTION_UNASSIGNED"
    if row["direction"] != candidate["direction"]:
        return "OTHER_DIRECTION"
    kind = row["residual_class"]
    if kind == "NOT_COMPARABLE":
        return "TARGET_NOT_COMPARABLE"
    if kind == "WITHIN_POLICY_BAND":
        return "WITHIN_POLICY_BAND"
    if kind == candidate["discrepancy_sign"] + "_POLICY_EXCEEDANCE":
        return "SAME_SIGN_EXCEEDANCE"
    return "OPPOSITE_SIGN_EXCEEDANCE"


def _replication_summary(episodes, lane, candidate, minimum):
    counts = _counts(row["candidate_relation"] for row in episodes)
    same = counts.get("SAME_SIGN_EXCEEDANCE", 0)
    opposite = counts.get("OPPOSITE_SIGN_EXCEEDANCE", 0)
    within = counts.get("WITHIN_POLICY_BAND", 0)
    incomplete = counts.get("TARGET_NOT_COMPARABLE", 0)
    groups_key = ("positive_supporting_group_refs" if candidate["discrepancy_sign"] == "POSITIVE"
                  else "negative_supporting_group_refs")
    supporting = lane[groups_key]
    if opposite:
        status = "OPPOSITE_EXCEEDANCE_PRESENT"
    elif same and within:
        status = "MIXED_SAME_SIGN_AND_WITHIN_BAND"
    elif not (same or within):
        status = ("NO_COMPARABLE_TARGET_ROWS" if incomplete
                  else "NO_TARGET_DIRECTION_ROWS")
    elif within:
        status = "WITHIN_BAND_OBSERVED"
    elif incomplete:
        status = "INCOMPLETE_TARGET_COMPARISONS"
    elif len(supporting) >= minimum:
        status = "SAME_SIGN_GROUP_SUPPORT"
    else:
        status = "INSUFFICIENT_GROUP_SUPPORT"
    return {
        "replication_status": status,
        "relation_counts": counts,
        "target_declared_row_count": same + opposite + within + incomplete,
        "target_compared_row_count": same + opposite + within,
        "same_sign_supporting_declared_group_refs": supporting,
        "target_lane_review_status": lane["review_status"],
        "target_groups": lane["groups"],
    }


def _dossier(catalog, original, counterevidence, policy, candidate_ref, history):
    lifecycle = inspect_candidate_review(catalog, original, policy=policy,
                                         candidate_ref=candidate_ref, history=history)
    if lifecycle["review_status"] not in ("IN_REVIEW", "CONTESTED"):
        raise ReviewError("Counterevidence dossier requires an active supplied review")
    # D.3 validates original against training via D.4A above, and the new
    # replay below validates counterevidence against all training models.
    # Check the third pair of partitions explicitly with the actual D.2
    # inventory. No held-out rows (even unmatched/excluded) may be reused.
    _, original_inventory = _partition(original, catalog.reference_assumption, training=False)
    _, counter_inventory = _partition(counterevidence, catalog.reference_assumption, training=False)
    for key in ("cohort", "trial", "group", "source", "digest"):
        if original_inventory[key] & counter_inventory[key]:
            raise ReviewError("Original/counterevidence " + key + " overlap")
    counter = review_residual_evidence(catalog, counterevidence, policy=policy)
    candidate = lifecycle["candidate"]
    lane = next(q for q in counter["lane_reviews"]
                if q["model_ref"] == candidate["model_ref"]
                and q["direction"] == candidate["direction"])
    episodes = [{**row, "candidate_relation": _relation(row, candidate)}
                for row in counter["episodes"]]
    questions = _questions(candidate_ref)
    value = {
        "candidate_ref": candidate_ref,
        "catalog_ref": lifecycle["catalog_ref"],
        "origin_ref": lifecycle["origin_ref"],
        "lifecycle_head_ref": lifecycle["head_ref"],
        "lifecycle_status": lifecycle["review_status"],
        "original_review_ref": lifecycle["review_ref"],
        "original_replay_ref": lifecycle["replay_ref"],
        "original_candidate_episode_refs": candidate["all_lane_episode_refs"],
        "original_contest_event_refs": lifecycle["unresolved_contest_event_refs"],
        "model_ref": candidate["model_ref"],
        "direction": candidate["direction"],
        "discrepancy_sign": candidate["discrepancy_sign"],
        "policy_ref": lifecycle["policy_ref"],
        "policy": counter["policy"],
        "counter_review_ref": counter["review_ref"],
        "counter_replay_ref": counter["replay_ref"],
        "counter_episode_count": counter["episode_count"],
        "counter_declared_group_count": len(counter_inventory["group"]),
        "counter_episodes": episodes,
        "counter_cohort_diagnostics": counter["cohort_diagnostics"],
        "hypotheses": questions,
        **_replication_summary(episodes, lane, candidate,
                              counter["policy"]["minimum_supporting_declared_groups"]),
    }
    return {"dossier_ref": _hash({"version": COUNTEREVIDENCE_VERSION, "dossier": value}),
            **value}, lifecycle


def _event_hash(value):
    return _hash({"version": COUNTEREVIDENCE_VERSION, "disposition_event": value})


def _fields(dossier, contests, disposed, contest_ref, action, actor_ref,
            reason_ref, hypothesis_refs):
    _digest(contest_ref)
    if contest_ref not in contests or contest_ref in disposed:
        raise ReviewError("Unknown or already disposed contest in supplied dossier")
    if type(action) is not str or action not in DISPOSITION_ACTIONS:
        raise ReviewError("Unknown documentary contest disposition")
    _fixture_label(actor_ref)
    _fixture_label(reason_ref)
    if action == "WITHDRAW_CONTEST" and actor_ref != contests[contest_ref]["actor_ref"]:
        raise ReviewError("Withdrawal requires original declared contest actor")
    allowed = {q["hypothesis_ref"] for q in dossier["hypotheses"]}
    if type(hypothesis_refs) is not tuple or not 1 <= len(hypothesis_refs) <= len(allowed):
        raise ReviewError("Explicit bounded hypothesis citations required")
    seen = set()
    for ref in hypothesis_refs:
        _digest(ref)
        if ref not in allowed or ref in seen:
            raise ReviewError("Foreign or duplicate hypothesis citation")
        seen.add(ref)
    return tuple(sorted(seen))


def _contests(lifecycle):
    return {e["event_ref"]: e for e in lifecycle["events"] if e["action"] == "CONTEST"}


def _reduce(dossier, lifecycle, dispositions):
    if type(dispositions) is not tuple or len(dispositions) > MAX_REVIEW_EVENTS:
        raise ReviewError("Invalid bounded disposition history")
    contests = _contests(lifecycle)
    head, disposed, events = dossier["dossier_ref"], {}, []
    for sequence, event in enumerate(dispositions, start=1):
        if type(event) is not ContestDispositionEvent:
            raise ReviewError("Expected immutable contest disposition event")
        for ref in (event.candidate_ref, event.dossier_ref, event.previous_ref, event.event_ref):
            _digest(ref)
        if (event.candidate_ref != dossier["candidate_ref"]
                or event.dossier_ref != dossier["dossier_ref"] or event.previous_ref != head
                or type(event.sequence) is not int or event.sequence != sequence):
            raise ReviewError("Disposition identity, predecessor or sequence mismatch")
        canonical = _fields(dossier, contests, disposed, event.contest_event_ref,
                            event.action, event.actor_ref, event.reason_ref, event.hypothesis_refs)
        if canonical != event.hypothesis_refs:
            raise ReviewError("Noncanonical hypothesis citation order")
        payload = asdict(event)
        claimed = payload.pop("event_ref")
        if _event_hash(payload) != claimed:
            raise ReviewError("Disposition event content mismatch")
        head = claimed
        disposed[event.contest_event_ref] = event.action
        events.append({**payload, "event_ref": claimed})
    return head, disposed, events


def inspect_counterevidence_review(catalog, original: tuple, counterevidence: tuple, *,
                                    policy, candidate_ref: str, history: tuple,
                                    dispositions: tuple[ContestDispositionEvent, ...] = ()) -> dict:
    """Recompute a dossier and its supplied documentary disposition overlay."""
    dossier, lifecycle = _dossier(catalog, original, counterevidence, policy, candidate_ref, history)
    head, disposed, events = _reduce(dossier, lifecycle, dispositions)
    contest_states = []
    for ref in dossier["original_contest_event_refs"]:
        action = disposed.get(ref)
        status = ("SUSTAINED_DOCUMENTARY" if action == "SUSTAIN_CONTEST" else
                  "WITHDRAWN_DOCUMENTARY" if action == "WITHDRAW_CONTEST" else "OPEN")
        contest_states.append({"contest_event_ref": ref, "disposition_status": status})
    blockers = []
    if any(c["disposition_status"] == "OPEN" for c in contest_states):
        blockers.append("OPEN_CONTESTS")
    if any(c["disposition_status"] == "SUSTAINED_DOCUMENTARY" for c in contest_states):
        blockers.append("SUSTAINED_CONTESTS")
    if dossier["replication_status"] != "SAME_SIGN_GROUP_SUPPORT":
        blockers.append("COUNTER_REPLAY_NOT_CONCORDANT_BY_POLICY")
    if dossier["relation_counts"].get("TARGET_DIRECTION_UNASSIGNED", 0):
        blockers.append("UNASSIGNED_TARGET_DIRECTION_ROWS")
    return {
        **_flags(),
        "assessment_kind": "LOCAL_SYNTHETIC_COUNTEREVIDENCE_REVIEW",
        "counterevidence_version": COUNTEREVIDENCE_VERSION,
        **dossier,
        "original_lifecycle": lifecycle,
        "disposition_head_ref": head,
        "disposition_events": events,
        "contest_states": contest_states,
        "documentary_review_blockers": blockers,
        "declared_three_partition_overlap_absent": True,
        "source_digest_bytes_verified": False,
        "source_group_membership_verified": False,
        "prediction_preceded_observation_verified": False,
        "chronological_order_verified": False,
        "actor_identity_verified": False,
        "actor_authorization_verified": False,
        "reason_ref_resolved": False,
        "global_head_verified": False,
        "history_completeness_verified": False,
        "persistent_history": False,
        "persistent_replay_detection": False,
        "causal_attribution_verified": False,
        "hypothesis_ranked": False,
        "hypothesis_accepted": False,
        "epistemic_contests_resolved": False,
        "validation_partition_reserved": False,
        "candidate_is_numeric_replacement": False,
        "approval_status": "UNREVIEWED",
        "revision_approved": False,
        "revision_applied": False,
        "automatic_model_update_performed": False,
        "grants_calibration": False,
        "grants_safety_decision": False,
    }


def append_contest_disposition(catalog, original: tuple, counterevidence: tuple, *,
                               policy, candidate_ref: str, history: tuple,
                               dispositions: tuple[ContestDispositionEvent, ...],
                               expected_head_ref: str, contest_event_ref: str,
                               action: str, actor_ref: str, reason_ref: str,
                               hypothesis_refs: tuple[str, ...],
                               ) -> tuple[ContestDispositionEvent, ...]:
    """Append a documentary disposition to one exact supplied dossier history.

    Withdrawal by matching declared actor label is not authenticated consent.
    Sustained/withdrawn are not scientific verdicts or model approvals.
    """
    _digest(expected_head_ref)
    dossier, lifecycle = _dossier(catalog, original, counterevidence, policy, candidate_ref, history)
    head, disposed, _ = _reduce(dossier, lifecycle, dispositions)
    if expected_head_ref != head:
        raise ReviewError("Expected disposition head mismatch")
    if len(dispositions) >= MAX_REVIEW_EVENTS:
        raise ReviewError("Disposition history bound reached")
    canonical = _fields(dossier, _contests(lifecycle), disposed, contest_event_ref,
                        action, actor_ref, reason_ref, hypothesis_refs)
    payload = {
        "candidate_ref": candidate_ref, "dossier_ref": dossier["dossier_ref"],
        "previous_ref": head, "sequence": len(dispositions) + 1,
        "contest_event_ref": contest_event_ref, "action": action,
        "actor_ref": actor_ref, "reason_ref": reason_ref,
        "hypothesis_refs": canonical,
    }
    return dispositions + (ContestDispositionEvent(**payload, event_ref=_event_hash(payload)),)

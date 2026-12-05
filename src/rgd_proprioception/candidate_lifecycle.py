"""Synthetic candidate review history; documentary dispositions only.

No authentication, persistence, trusted chronology, counterevidence admission,
model revision or operational permission. Recompute the actual 01D.3 review.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

from .body_state import ReviewError
from .conditional_response import MAX_TOTAL_TRIALS
from .expected_response import _flags
from .predictive_replay import _hash
from .residual_review import review_residual_evidence
from .response_evidence import _digest, _fixture_label

LIFECYCLE_VERSION = "PROP-0.1D.4A/candidate-review-lifecycle/v1"
MAX_REVIEW_EVENTS = 64
ACTIONS = frozenset({"OPEN_REVIEW", "CONTEST", "SUSPEND", "RESUME", "ARCHIVE"})


@dataclass(frozen=True)
class CandidateReviewEvent:
    candidate_ref: str
    origin_ref: str
    previous_ref: str
    sequence: int
    action: str
    actor_ref: str
    reason_ref: str
    episode_refs: tuple[str, ...]
    event_ref: str


def _origin(catalog, held_out, policy, candidate_ref):
    _digest(candidate_ref)
    report = review_residual_evidence(catalog, held_out, policy=policy)
    matches = [c for c in report["candidates"] if c["candidate_ref"] == candidate_ref]
    if len(matches) != 1:
        raise ReviewError("Candidate not uniquely derived from supplied residual review")
    candidate = matches[0]
    value = {
        "catalog_ref": report["catalog_ref"],
        "review_ref": report["review_ref"],
        "replay_ref": report["replay_ref"],
        "policy_ref": report["policy_ref"],
        "candidate": candidate,
    }
    origin_ref = _hash({"version": LIFECYCLE_VERSION, "origin": value})
    return origin_ref, value


def _fields(action, actor_ref, reason_ref, episode_refs, allowed):
    if type(action) is not str or action not in ACTIONS:
        raise ReviewError("Unknown documentary review action")
    _fixture_label(actor_ref)
    _fixture_label(reason_ref)
    if type(episode_refs) is not tuple or len(episode_refs) > MAX_TOTAL_TRIALS:
        raise ReviewError("Invalid cited episode collection")
    seen = set()
    for ref in episode_refs:
        _digest(ref)
        if ref not in allowed or ref in seen:
            raise ReviewError("Foreign or duplicate candidate episode citation")
        seen.add(ref)
    return tuple(sorted(seen))


def _transition(status, suspended_from, action):
    if status == "ARCHIVED":
        raise ReviewError("Archived review history is terminal")
    if action == "OPEN_REVIEW" and status == "UNREVIEWED":
        return "IN_REVIEW", None
    if action == "CONTEST" and status in ("IN_REVIEW", "CONTESTED"):
        return "CONTESTED", None
    if action == "SUSPEND" and status in ("IN_REVIEW", "CONTESTED"):
        return "SUSPENDED", status
    if action == "RESUME" and status == "SUSPENDED":
        # A pause does not dismiss a challenge. No resolution action in 4A.
        return suspended_from, None
    if action == "ARCHIVE":
        return "ARCHIVED", None
    raise ReviewError("Invalid candidate review transition")


def _event_hash(value):
    return _hash({"version": LIFECYCLE_VERSION, "event": value})


def _reduce(origin_ref, origin, history):
    if type(history) is not tuple or len(history) > MAX_REVIEW_EVENTS:
        raise ReviewError("Invalid bounded review history")
    candidate = origin["candidate"]
    allowed = frozenset(candidate["all_lane_episode_refs"])
    head, status, suspended_from = origin_ref, "UNREVIEWED", None
    challenges, events = [], []
    for sequence, event in enumerate(history, start=1):
        if type(event) is not CandidateReviewEvent:
            raise ReviewError("Expected immutable candidate review event")
        for ref in (event.candidate_ref, event.origin_ref, event.previous_ref, event.event_ref):
            _digest(ref)
        if (event.candidate_ref != candidate["candidate_ref"]
                or event.origin_ref != origin_ref or event.previous_ref != head
                or type(event.sequence) is not int or event.sequence != sequence):
            raise ReviewError("Review event identity, predecessor or sequence mismatch")
        canonical = _fields(event.action, event.actor_ref, event.reason_ref,
                            event.episode_refs, allowed)
        if canonical != event.episode_refs:
            raise ReviewError("Noncanonical cited episode order")
        payload = asdict(event)
        claimed = payload.pop("event_ref")
        if _event_hash(payload) != claimed:
            raise ReviewError("Review event content mismatch")
        status, suspended_from = _transition(status, suspended_from, event.action)
        if event.action == "CONTEST":
            challenges.append(event.event_ref)
        head = event.event_ref
        events.append({**payload, "event_ref": claimed})
    return head, status, suspended_from, challenges, events


def inspect_candidate_review(catalog, held_out: tuple, *, policy, candidate_ref: str,
                             history: tuple[CandidateReviewEvent, ...] = ()) -> dict:
    """Derive a detached state from a candidate and its supplied event chain."""
    origin_ref, origin = _origin(catalog, held_out, policy, candidate_ref)
    head, status, suspended_from, challenges, events = _reduce(origin_ref, origin, history)
    return {
        **_flags(),
        "assessment_kind": "LOCAL_CANDIDATE_REVIEW_HISTORY",
        "lifecycle_version": LIFECYCLE_VERSION,
        "origin_ref": origin_ref,
        "head_ref": head,
        **origin,
        "review_status": status,
        "suspended_from": suspended_from,
        "approval_status": "UNREVIEWED",
        "event_count": len(events),
        "events": events,
        "unresolved_contest_event_refs": challenges,
        "counterevidence_admission": "NOT_IMPLEMENTED",
        "event_order_semantics": "SUPPLIED_LOGICAL_SEQUENCE_NOT_TIME",
        "actor_semantics": "UNVERIFIED_FIXTURE_DECLARATION",
        "source_digest_bytes_verified": False,
        "source_group_membership_verified": False,
        "prediction_preceded_observation_verified": False,
        "chronological_order_verified": False,
        "actor_identity_verified": False,
        "actor_authorization_verified": False,
        "reason_ref_resolved": False,
        "external_history_anchor_verified": False,
        "history_completeness_verified": False,
        "global_head_verified": False,
        "persistent_history": False,
        "persistent_replay_detection": False,
        "contests_resolved": False,
        "candidate_is_numeric_replacement": False,
        "revision_approved": False,
        "revision_applied": False,
        "automatic_model_update_performed": False,
        "grants_calibration": False,
        "grants_safety_decision": False,
    }


def append_candidate_review_event(catalog, held_out: tuple, *, policy, candidate_ref: str,
                                  history: tuple[CandidateReviewEvent, ...],
                                  expected_head_ref: str, action: str, actor_ref: str,
                                  reason_ref: str, episode_refs: tuple[str, ...] = (),
                                  ) -> tuple[CandidateReviewEvent, ...]:
    """Append to a verified supplied history, not to a global persistent log.

    A caller must present the expected head even for the first event. This
    detects stale expectations relative to the supplied chain, not forks or
    rollback against an external head. Reasons are opaque fixture references;
    an existing episode citation is not a new counterevidence submission.
    """
    _digest(expected_head_ref)
    origin_ref, origin = _origin(catalog, held_out, policy, candidate_ref)
    head, status, suspended_from, _, _ = _reduce(origin_ref, origin, history)
    if expected_head_ref != head:
        raise ReviewError("Expected review head mismatch")
    if len(history) >= MAX_REVIEW_EVENTS:
        raise ReviewError("Review history bound reached")
    canonical = _fields(action, actor_ref, reason_ref, episode_refs,
                        frozenset(origin["candidate"]["all_lane_episode_refs"]))
    _transition(status, suspended_from, action)
    payload = {
        "candidate_ref": candidate_ref,
        "origin_ref": origin_ref,
        "previous_ref": head,
        "sequence": len(history) + 1,
        "action": action,
        "actor_ref": actor_ref,
        "reason_ref": reason_ref,
        "episode_refs": canonical,
    }
    event = CandidateReviewEvent(**payload, event_ref=_event_hash(payload))
    return history + (event,)

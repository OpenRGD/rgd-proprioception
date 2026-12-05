"""Local supplied-record response trial review; not a physical evidence ABI."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import re

from .body_state import (
    AVAILABILITY, MAX_RECORD, BodyScope, JointSlot, FixtureLink,
    FixtureReviewer, ReviewError, _label,
)

STAGE_ROLES = (
    "REQUESTED_ACTION", "ACCEPTED_ACTION", "DISPATCH_RECEIPT",
    "REALIZED_ACTION", "ACTION_OUTCOME", "TEMPORAL_RELATION",
    "RECOVERY_OUTCOME",
)
OBS_ROLES = ("OBSERVATION_BEFORE", "OBSERVATION_AFTER")
ROLES = STAGE_ROLES + OBS_ROLES
REQUIRED = tuple(role for role in ROLES if role != "RECOVERY_OUTCOME")
OUTCOMES = frozenset({"COMPLETE", "INCOMPLETE", "ABORTED", "FAILED", "REJECTED", "UNKNOWN"})
RECOVERY_OUTCOMES = OUTCOMES | {"NOT_REQUESTED"}
HELD = frozenset({"WITHHELD", "REDACTED", "ERASED"})
MAX_DECLARATIONS = 32


@dataclass(frozen=True)
class TrialContext:
    body: BodyScope
    slot: JointSlot
    trial_ref: str
    controller_profile_sha256_hex: str | None
    conditions_ref: str | None
    method_ref: str | None
    calibration_ref: str | None


@dataclass(frozen=True)
class StageClaim:
    """Opaque fixture artifact declaration, not a validated owner record."""
    context: TrialContext
    role: str
    availability: str
    record_ref: str | None = None
    declared_raw_sha256_hex: str | None = None
    reported_outcome: str | None = None


@dataclass(frozen=True)
class ObservationClaim:
    context: TrialContext
    role: str
    link: FixtureLink


def _fixture_label(value):
    _label(value)
    if not value.startswith("fixture."):
        raise ReviewError("Only fixture references are supported")


def _digest(value):
    if type(value) is not str or re.fullmatch(r"[a-f0-9]{64}", value) is None:
        raise ReviewError("Invalid declared raw digest")


def _context_fields(context):
    if type(context) is not TrialContext:
        raise ReviewError("Expected trial context")
    _fixture_label(context.trial_ref)
    if context.controller_profile_sha256_hex is not None:
        _digest(context.controller_profile_sha256_hex)
    for value in (context.conditions_ref, context.method_ref, context.calibration_ref):
        if value is not None:
            _fixture_label(value)


def _availability(value):
    if type(value) is not str or value not in AVAILABILITY:
        raise ReviewError("Invalid availability declaration")


def _stage_preflight(claim):
    if type(claim.role) is not str or claim.role not in STAGE_ROLES:
        raise ReviewError("Unknown stage role")
    _availability(claim.availability)
    if claim.availability != "SUPPLIED":
        if any(value is not None for value in
               (claim.record_ref, claim.declared_raw_sha256_hex, claim.reported_outcome)):
            raise ReviewError("Unavailable stage must not carry metadata")
        return
    _fixture_label(claim.record_ref)
    _digest(claim.declared_raw_sha256_hex)
    outcome_set = (OUTCOMES if claim.role == "ACTION_OUTCOME" else
                   RECOVERY_OUTCOMES if claim.role == "RECOVERY_OUTCOME" else None)
    if outcome_set is None:
        if claim.reported_outcome is not None:
            raise ReviewError("Outcome label on non-outcome role")
    elif type(claim.reported_outcome) is not str or claim.reported_outcome not in outcome_set:
        raise ReviewError("Unknown outcome claim")


def _observation_preflight(claim, context):
    if type(claim.role) is not str or claim.role not in OBS_ROLES:
        raise ReviewError("Unknown observation role")
    link = claim.link
    if type(link) is not FixtureLink:
        raise ReviewError("Expected existing fixture link")
    slot = context.slot
    if (link.scope != context.body or link.joint_ref != slot.joint_ref
            or link.coordinate_ref != slot.coordinate_ref or link.frame_ref != slot.frame_ref):
        raise ReviewError("Foreign observation attachment")
    _availability(link.availability)
    records = (link.cal_position_bytes, link.ri_reference_bytes)
    if link.availability != "SUPPLIED":
        if any(raw is not None for raw in records):
            raise ReviewError("Unavailable observation must not carry bytes")
    elif (all(raw is None for raw in records) or
          any(raw is not None and (type(raw) is not bytes or not 0 < len(raw) <= MAX_RECORD)
              for raw in records)):
        raise ReviewError("Invalid observation record bound")


def _availability_of(claim):
    return claim.link.availability if type(claim) is ObservationClaim else claim.availability


def _metadata_aliases(stages):
    supplied = [x for x in stages if x.availability == "SUPPLIED"]
    refs = Counter(x.record_ref for x in supplied)
    hashes = Counter(x.declared_raw_sha256_hex for x in supplied)
    return {
        "stage_ref_reused": any(n > 1 for n in refs.values()),
        "declared_stage_digest_reused": any(n > 1 for n in hashes.values()),
    }


def _obs_summary(row):
    cal, ri = row["historical_position_claim"], row["ri_reference_metadata"]
    return {
        "position_lane": ("NO_CLAIM_IN_LINK" if cal is None else
                          "NULL_CLAIM" if cal["position_rad_decimal"] is None else "VALUE_CLAIM"),
        "reference_kind_claim": None if cal is None else cal["reference_kind"],
        "evidence_ids_resolved": None if cal is None else cal["evidence_ids_resolved"],
        "ri_lane": "NO_REFERENCE_IN_LINK" if ri is None else "UNBOUND_METADATA",
        "qualification": "UNQUALIFIED_LEGACY_CLAIMS",
    }


def _pair_review(observations):
    before, after = (observations.get(role) for role in OBS_ROLES)
    result = {
        "position_claim_pair": "NOT_ESTABLISHED",
        "declared_tick_relation": "UNKNOWN",
        "reference_kind_relation": "UNKNOWN",
        "cal_record_digest_reused": None,
        "cal_evidence_id_overlap": None,
        "both_cal_evidence_id_lists_nonempty": None,
        "ri_observation_id_reused": None,
        "ri_payload_digest_reused": None,
        "ri_reference_digest_reused": None,
        "independence_verified": False,
        "causal_association_verified": False,
        "qualified_temporal_relation": False,
    }
    if before is None or after is None:
        return result
    ca, cb = (row["historical_position_claim"] for row in (before, after))
    ra, rb = (row["ri_reference_metadata"] for row in (before, after))
    if ra is not None and rb is not None:
        for key, field in (
            ("ri_observation_id_reused", "observation_id"),
            ("ri_payload_digest_reused", "payload_sha256_hex"),
            ("ri_reference_digest_reused", "reference_record_sha256"),
        ):
            result[key] = ra[field] == rb[field]
    if ca is None or cb is None:
        return result
    result["cal_record_digest_reused"] = ca["record_sha256"] == cb["record_sha256"]
    result["cal_evidence_id_overlap"] = bool(set(ca["evidence_ids"]) & set(cb["evidence_ids"]))
    result["both_cal_evidence_id_lists_nonempty"] = bool(ca["evidence_ids"] and cb["evidence_ids"])
    a_kind, b_kind = ca["reference_kind"], cb["reference_kind"]
    if "unknown" not in (a_kind, b_kind):
        result["reference_kind_relation"] = "SAME_LABEL" if a_kind == b_kind else "DIFFERENT_LABELS"
    a_tick, b_tick = (c["observed_at_monotonic_ns_decimal"] for c in (ca, cb))
    if any(c["boot_id"].strip().lower() in ("", "unknown", "none", "null") for c in (ca, cb)):
        result["declared_tick_relation"] = "UNKNOWN_BOOT_LABEL"
    elif ca["boot_id"] != cb["boot_id"]:
        result["declared_tick_relation"] = "DIFFERENT_BOOT_LABELS"
    elif a_tick is None or b_tick is None:
        result["declared_tick_relation"] = "MISSING_TICK"
    else:
        result["declared_tick_relation"] = (
            "INCREASING_TICKS_SAME_BOOT_LABEL" if int(a_tick) < int(b_tick)
            else "NONINCREASING_TICKS_SAME_BOOT_LABEL"
        )
    if ca["position_rad_decimal"] is not None and cb["position_rad_decimal"] is not None:
        result["position_claim_pair"] = "TWO_VALUE_CLAIMS_NOT_QUALIFIED"
    return result


class ResponseEvidenceReviewer:
    """One local synthetic trial; compose existing CAL/RI fixture validation.

    A complete declaration is not admitted evidence. No owner record is
    resolved or authenticated, no quantities compared, no model fitted.
    """

    def __init__(self, *, cal_schema_bytes: bytes, ri_schema_bytes: bytes):
        self._fixture = FixtureReviewer(cal_schema_bytes=cal_schema_bytes,
                                        ri_schema_bytes=ri_schema_bytes)

    def review(self, context: TrialContext,
               claims: tuple[StageClaim | ObservationClaim, ...]) -> dict:
        _context_fields(context)
        base = self._fixture.review(context.body, (context.slot,), ())
        if type(claims) is not tuple or len(claims) > MAX_DECLARATIONS:
            raise ReviewError("Invalid declaration bound")
        if claims and context.slot.applicability != "APPLICABLE":
            raise ReviewError("Claims on unresolved or excluded slot")
        groups = {role: [] for role in ROLES}
        # Preflight the whole trial before reading any observation content.
        for claim in claims:
            if type(claim) not in (StageClaim, ObservationClaim):
                raise ReviewError("Invalid declaration type")
            if type(claim.context) is not TrialContext or claim.context != context:
                raise ReviewError("Mixed trial, controller or condition context")
            if type(claim) is StageClaim:
                _stage_preflight(claim)
            else:
                _observation_preflight(claim, context)
            groups[claim.role].append(claim)

        held = any(_availability_of(claim) in HELD for claim in claims)
        ambiguous = any(len(group) > 1 for group in groups.values())
        aliases = _metadata_aliases([x for x in claims if type(x) is StageClaim])
        blocked = held or ambiguous or any(aliases.values())
        stages, observations = {}, {}
        for role, group in groups.items():
            entry = {"declaration_status": "MISSING", "availability_claims": [],
                     "inspection_status": "NOT_INSPECTED", "reported_outcome": None,
                     "observation_summary": None}
            entry["availability_claims"] = sorted({_availability_of(x) for x in group})
            if len(group) > 1:
                entry["declaration_status"] = "AMBIGUOUS_DECLARATIONS"
            elif group:
                claim = group[0]
                entry["declaration_status"] = _availability_of(claim)
                if _availability_of(claim) == "SUPPLIED" and not blocked:
                    if type(claim) is StageClaim:
                        entry["inspection_status"] = "OPAQUE_DECLARATION_ONLY"
                        entry["reported_outcome"] = claim.reported_outcome
                    else:
                        checked = self._fixture.review(context.body, (context.slot,), (claim.link,))
                        row = checked["rows"][0]
                        observations[role] = row
                        entry["inspection_status"] = "INSPECTED_UNQUALIFIED_FIXTURE"
                        entry["observation_summary"] = _obs_summary(row)
            stages[role] = entry
        pair = _pair_review(observations)
        # Compare only the raw-byte digest domains, not unrelated ID strings.
        # Declared stage digests are unverified even when they match real bytes.
        declared_digests = {x.declared_raw_sha256_hex for x in claims
                            if type(x) is StageClaim and x.availability == "SUPPLIED"}
        observation_digests = set()
        for row in observations.values():
            if row["historical_position_claim"] is not None:
                observation_digests.add(row["historical_position_claim"]["record_sha256"])
            if row["ri_reference_metadata"] is not None:
                observation_digests.add(row["ri_reference_metadata"]["reference_record_sha256"])
                observation_digests.add(row["ri_reference_metadata"]["payload_sha256_hex"])
        cross_lane_reuse = (bool(declared_digests & observation_digests)
                            if observations else None)
        outcome = stages["ACTION_OUTCOME"]["reported_outcome"]
        context_gaps = [name for name in (
            "controller_profile_sha256_hex", "conditions_ref", "method_ref", "calibration_ref"
        ) if getattr(context, name) is None]
        missing = [role for role in REQUIRED if stages[role]["declaration_status"] != "SUPPLIED"]
        rejected_with_downstream = (
            outcome == "REJECTED" and any(stages[role]["declaration_status"] == "SUPPLIED"
                                         for role in ("ACCEPTED_ACTION", "DISPATCH_RECEIPT", "REALIZED_ACTION"))
        )
        pair_alias = any(pair[name] is True for name in (
            "cal_record_digest_reused", "cal_evidence_id_overlap", "ri_observation_id_reused",
            "ri_payload_digest_reused", "ri_reference_digest_reused"
        ))
        if context.slot.applicability != "APPLICABLE":
            status = ("OUTSIDE_DECLARED_SLOT" if context.slot.applicability == "NOT_APPLICABLE"
                      else "APPLICABILITY_UNKNOWN")
        elif held:
            status = "HELD_NO_INSPECTION"
        elif ambiguous:
            status = "AMBIGUOUS_DECLARATIONS"
        elif any(aliases.values()) or rejected_with_downstream or pair_alias or cross_lane_reuse is True:
            status = "REVIEW_DECLARATION_CONFLICT_OR_REUSE"
        elif outcome is not None and outcome != "COMPLETE":
            status = "NONCOMPLETE_OUTCOME_CLAIM"
        elif (missing or context_gaps or outcome is None or
              pair["position_claim_pair"] != "TWO_VALUE_CLAIMS_NOT_QUALIFIED" or
              pair["declared_tick_relation"] != "INCREASING_TICKS_SAME_BOOT_LABEL" or
              pair["reference_kind_relation"] != "SAME_LABEL" or
              pair["both_cal_evidence_id_lists_nonempty"] is not True):
            status = "INCOMPLETE_OR_INCOMPARABLE_DECLARATIONS"
        else:
            status = "DECLARED_TRIAL_METADATA_COMPLETE_NOT_QUALIFIED"

        return {
            **{key: value for key, value in base.items() if key != "rows"},
            "assessment_kind": "LOCAL_RESPONSE_TRIAL_FIXTURE",
            "trial_ref": context.trial_ref,
            "joint_ref": context.slot.joint_ref,
            "coordinate_ref": context.slot.coordinate_ref,
            "frame_ref": context.slot.frame_ref,
            "declared_applicability": context.slot.applicability,
            "review_status": status,
            "context_gaps": context_gaps,
            "missing_or_unresolved_required_roles": missing,
            "hold_declared": held,
            "ambiguous_roles": [role for role, group in groups.items() if len(group) > 1],
            "stage_reuse_diagnostics": aliases,
            "declared_stage_digest_matches_observation_digest": cross_lane_reuse,
            "rejected_with_downstream_declarations": rejected_with_downstream,
            "stages": stages,
            "observation_pair": pair,
            "physical_execution": "HOLD",
            "response_analysis_qualified": False,
            "realized_action_verified": False,
            "recovery_verified": False,
            "controller_applicability_verified": False,
            "behavioral_knowledge": "UNKNOWN",
        }

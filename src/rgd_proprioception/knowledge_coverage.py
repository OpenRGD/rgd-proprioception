"""Epistemic coverage of a declared fixture, not physical readiness.

The only input path is the existing 0.1A.1 reviewer. Counts describe
declared slots and inspected claim lanes, never independent samples,
authenticated body components, observable capabilities or safety.
"""
from __future__ import annotations

from collections import Counter, defaultdict

from .body_state import BodyScope, JointSlot, FixtureLink, FixtureReviewer

DIMENSIONS = ("structural", "observational", "behavioral", "predictive")


def _counts(values):
    return dict(sorted(Counter(values).items()))


def _dimension(knowledge, evidence, basis):
    return {"knowledge_status": knowledge, "evidence_status": evidence,
            "basis": basis}


def _reference_reuse(rows):
    # Diagnostic equality only, within the inspected local fixture.
    refs = [row["ri_reference_metadata"] for row in rows
            if row["ri_reference_metadata"] is not None]
    ids = Counter(ref["observation_id"] for ref in refs)
    payloads = Counter(ref["payload_sha256_hex"] for ref in refs)
    records = Counter(ref["reference_record_sha256"] for ref in refs)
    variants = defaultdict(set)
    for ref in refs:
        variants[ref["observation_id"]].add(ref["reference_record_sha256"])
    return ids, payloads, records, variants


def _observational(row, reuse):
    state = row["evidence_status"]
    claim = row["historical_position_claim"]
    ref = row["ri_reference_metadata"]
    inspected = state == "SUPPLIED_UNQUALIFIED_FIXTURE"
    if not inspected:
        cal_lane = ri_lane = "NOT_INSPECTED"
    else:
        cal_lane = ("NO_CLAIM_IN_LINK" if claim is None else
                    "NULL_CLAIM" if claim["position_rad_decimal"] is None else
                    "VALUE_CLAIM")
        ri_lane = "NO_REFERENCE_IN_LINK" if ref is None else "UNBOUND_METADATA"

    flags = None
    if ref is not None:
        ids, payloads, records, variants = reuse
        oid = ref["observation_id"]
        flags = {
            "observation_id_repeated": ids[oid] > 1,
            "payload_digest_repeated": payloads[ref["payload_sha256_hex"]] > 1,
            "reference_record_digest_repeated": records[ref["reference_record_sha256"]] > 1,
            "same_id_distinct_record_bytes": len(variants[oid]) > 1,
        }
    basis = {
        "NOT_APPLICABLE": "DECLARED_FIXTURE_EXCLUSION",
        "APPLICABILITY_UNKNOWN": "DECLARED_APPLICABILITY_UNRESOLVED",
        "SUPPLIED_UNQUALIFIED_FIXTURE": "UNQUALIFIED_CLAIM_OR_METADATA_ONLY",
        "AMBIGUOUS_LINKS": "NO_LINK_SELECTED",
    }.get(state, "NO_INSPECTED_EVIDENCE")
    return {
        **_dimension(row["current_knowledge"], state, basis),
        "availability_claims": list(row["availability_claims"]),
        "legacy_position_lane": cal_lane,
        "legacy_reference_kind_claim": None if claim is None else claim["reference_kind"],
        "legacy_evidence_ids_resolved": None if claim is None else claim["evidence_ids_resolved"],
        "ri_reference_lane": ri_lane,
        "ri_reference_reuse_within_fixture": flags,
        "cross_record_association": row["cross_record_association"],
    }


def _row(source, reuse):
    applicability = source["declared_applicability"]
    knowledge = source["current_knowledge"]
    structural = _dimension(knowledge, "DECLARED_" + applicability,
                            "DECLARED_SLOT_ONLY_NO_MODEL_VERIFICATION")
    if applicability == "NOT_APPLICABLE":
        behavioral = _dimension(knowledge, "NOT_APPLICABLE", "DECLARED_FIXTURE_EXCLUSION")
        predictive = _dimension(knowledge, "NOT_APPLICABLE", "DECLARED_FIXTURE_EXCLUSION")
    elif applicability == "UNKNOWN":
        behavioral = _dimension(knowledge, "APPLICABILITY_UNKNOWN",
                                "DECLARED_APPLICABILITY_UNRESOLVED")
        predictive = _dimension(knowledge, "APPLICABILITY_UNKNOWN",
                                "DECLARED_APPLICABILITY_UNRESOLVED")
    else:
        behavioral = _dimension(knowledge, "METHOD_NOT_IMPLEMENTED",
                                "REALIZED_ACTION_RESPONSE_REVIEW_REQUIRED")
        predictive = _dimension(knowledge, "METHOD_NOT_IMPLEMENTED",
                                "CONDITIONAL_MODEL_VALIDATION_REQUIRED")
    return {
        "joint_ref": source["joint_ref"],
        "coordinate_ref": source["coordinate_ref"],
        "frame_ref": source["frame_ref"],
        "declared_applicability": applicability,
        "dimensions": {
            "structural": structural,
            "observational": _observational(source, reuse),
            "behavioral": behavioral,
            "predictive": predictive,
        },
    }


class KnowledgeCoverageReviewer:
    """Compose the actual fixture reviewer; never trust a supplied report.

    This is a local Python interface, not a wire or access-control boundary.
    No extra evidence parser, owner resolver, clock, store or active procedure.
    """

    def __init__(self, *, cal_schema_bytes: bytes, ri_schema_bytes: bytes):
        self._fixture = FixtureReviewer(cal_schema_bytes=cal_schema_bytes,
                                        ri_schema_bytes=ri_schema_bytes)

    def review(self, scope: BodyScope, slots: tuple[JointSlot, ...],
               links: tuple[FixtureLink, ...]) -> dict:
        reviewed = self._fixture.review(scope, slots, links)
        sources = reviewed["rows"]
        reuse = _reference_reuse(sources)
        rows = [_row(source, reuse) for source in sources]

        dimensions = {}
        for name in DIMENSIONS:
            selected = [row["dimensions"][name] for row in rows]
            dimensions[name] = {
                "knowledge_counts": _counts(row["knowledge_status"] for row in selected),
                "evidence_counts": _counts(row["evidence_status"] for row in selected),
            }
        obs = [row["dimensions"]["observational"] for row in rows]
        dimensions["observational"].update({
            "legacy_position_lane_counts": _counts(row["legacy_position_lane"] for row in obs),
            "ri_reference_lane_counts": _counts(row["ri_reference_lane"] for row in obs),
            "declared_reference_kind_counts": _counts(
                row["legacy_reference_kind_claim"] for row in obs
                if row["legacy_reference_kind_claim"] is not None),
        })
        return {
            **{key: value for key, value in reviewed.items() if key != "rows"},
            "assessment_kind": "LOCAL_EPISTEMIC_COVERAGE_FIXTURE",
            "count_semantics": "DECLARED_SLOT_COUNTS_NOT_INDEPENDENT_EVIDENCE",
            "scope_counts": {
                "declared_slots": len(rows),
                "declared_applicable": sum(row["declared_applicability"] == "APPLICABLE" for row in rows),
                "declared_not_applicable": sum(row["declared_applicability"] == "NOT_APPLICABLE" for row in rows),
                "applicability_unknown": sum(row["declared_applicability"] == "UNKNOWN" for row in rows),
            },
            "dimensions": dimensions,
            "rows": rows,
        }

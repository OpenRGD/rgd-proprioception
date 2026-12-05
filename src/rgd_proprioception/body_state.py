"""Pure fixture projection; NOT a live body-state or evidence admission API."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
import hashlib
import json
import re

from jsonschema import Draft202012Validator

CAL_BLOB = "36c8ced9a6c940d56212174803b7c01e2d8c959d"
RI_BLOB = "3d92e074e71593bf6db0a735394c628ea131668d"
MAX_U64 = (1 << 64) - 1
MAX_RECORD = 4096
MAX_SLOTS = 32
MAX_LINKS = 64
AVAILABILITY = frozenset({"SUPPLIED", "MISSING", "WITHHELD", "REDACTED", "ERASED", "UNKNOWN"})
APPLICABILITY = frozenset({"APPLICABLE", "NOT_APPLICABLE", "UNKNOWN"})


class ReviewError(ValueError):
    """Invalid or out-of-scope fixture input; never includes payload bytes."""


def _label(value):
    if type(value) is not str or re.fullmatch(r"[A-Za-z0-9._:-]{1,128}", value) is None:
        raise ReviewError("Invalid fixture label")


def _pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ReviewError("Duplicate JSON member")
        result[key] = value
    return result


def _nonfinite(_):
    raise ReviewError("Nonfinite JSON number")


def _parse(raw, limit):
    if type(raw) is not bytes or not 0 < len(raw) <= limit:
        raise ReviewError("Invalid record byte bound")
    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                         parse_float=Decimal, parse_constant=_nonfinite)
    except (ValueError, UnicodeError, RecursionError, ArithmeticError):
        raise ReviewError("Invalid bounded JSON record") from None
    if type(obj) is not dict:
        raise ReviewError("Expected object")
    return obj


def _validator(raw, blob):
    if type(raw) is not bytes or not 0 < len(raw) <= 16384:
        raise ReviewError("Invalid owner schema byte bound")
    # Git blob identity is a source pin, not authentication or authority.
    prefix = ("blob " + str(len(raw))).encode("ascii") + bytes([0])
    if hashlib.sha1(prefix + raw, usedforsecurity=False).hexdigest() != blob:
        raise ReviewError("Owner schema pin mismatch")
    schema = _parse(raw, 16384)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def _validated(raw, validator):
    obj = _parse(raw, MAX_RECORD)
    try:
        valid = validator.is_valid(obj)
    except (ValueError, TypeError, RecursionError, ArithmeticError):
        raise ReviewError("Owner schema validation failed") from None
    if not valid:
        raise ReviewError("Owner schema rejected record")
    return obj


def _tick(value):
    if value is None:
        return None
    if type(value) is not int or not 0 <= value <= MAX_U64:
        raise ReviewError("Tick or sequence outside local u64 fixture domain")
    return str(value)


def _decimal(value):
    if value is None:
        return None
    if type(value) not in (int, Decimal):
        raise ReviewError("Invalid angular number")
    number = Decimal(value)
    if (not number.is_finite() or len(number.as_tuple().digits) > 38
            or abs(number.as_tuple().exponent) > 100 or abs(number.adjusted()) > 100):
        raise ReviewError("Angular claim outside local decimal fixture domain")
    return str(number)


@dataclass(frozen=True)
class BodyScope:
    subject_ref: str
    revision_ref: str


@dataclass(frozen=True)
class JointSlot:
    joint_ref: str
    coordinate_ref: str
    frame_ref: str
    applicability: str


@dataclass(frozen=True)
class FixtureLink:
    scope: BodyScope
    joint_ref: str
    coordinate_ref: str
    frame_ref: str
    availability: str
    cal_position_bytes: bytes | None = None
    ri_reference_bytes: bytes | None = None


def _scope(scope):
    if type(scope) is not BodyScope:
        raise ReviewError("Expected fixture body scope")
    for value in (scope.subject_ref, scope.revision_ref):
        _label(value)
        if not value.startswith("fixture."):
            raise ReviewError("Only explicit fixture scope is supported")


class FixtureReviewer:
    """Consumes exact supplied owner record bytes under a declared fixture scope.

    No resolver, hardware, current-state determination, owner access decision,
    unit conversion or cross-record association. All results are local lab views.
    """

    def __init__(self, *, cal_schema_bytes: bytes, ri_schema_bytes: bytes):
        self._cal = _validator(cal_schema_bytes, CAL_BLOB)
        self._ri = _validator(ri_schema_bytes, RI_BLOB)

    def review(self, scope: BodyScope, slots: tuple[JointSlot, ...],
               links: tuple[FixtureLink, ...]) -> dict:
        _scope(scope)
        if type(slots) is not tuple or not 0 < len(slots) <= MAX_SLOTS:
            raise ReviewError("Invalid slot bound")
        if type(links) is not tuple or len(links) > MAX_LINKS:
            raise ReviewError("Invalid link bound")
        by_joint = {}
        for slot in slots:
            if type(slot) is not JointSlot:
                raise ReviewError("Invalid slot")
            for value in (slot.joint_ref, slot.coordinate_ref, slot.frame_ref):
                _label(value)
            if (type(slot.applicability) is not str or slot.applicability not in APPLICABILITY
                    or slot.joint_ref in by_joint):
                raise ReviewError("Invalid applicability or duplicate joint")
            by_joint[slot.joint_ref] = slot

        groups = {key: [] for key in by_joint}
        # Preflight all declarations before inspecting any supplied record.
        for link in links:
            if type(link) is not FixtureLink:
                raise ReviewError("Invalid link")
            _scope(link.scope)
            for value in (link.joint_ref, link.coordinate_ref, link.frame_ref):
                _label(value)
            slot = by_joint.get(link.joint_ref)
            if (link.scope != scope or slot is None
                    or link.coordinate_ref != slot.coordinate_ref
                    or link.frame_ref != slot.frame_ref):
                raise ReviewError("Foreign or incompatible fixture attachment")
            if slot.applicability != "APPLICABLE":
                raise ReviewError("Link on non-applicable or unresolved slot")
            if type(link.availability) is not str or link.availability not in AVAILABILITY:
                raise ReviewError("Invalid supplied availability claim")
            records = (link.cal_position_bytes, link.ri_reference_bytes)
            if link.availability != "SUPPLIED":
                if any(raw is not None for raw in records):
                    raise ReviewError("Held or unknown link must not carry bytes")
            else:
                if all(raw is None for raw in records):
                    raise ReviewError("Supplied link has no records")
                for raw in records:
                    if raw is not None and (type(raw) is not bytes or not 0 < len(raw) <= MAX_RECORD):
                        raise ReviewError("Invalid supplied record bound")
            groups[link.joint_ref].append(link)

        rows = []
        for slot in slots:
            row = {
                "joint_ref": slot.joint_ref,
                "coordinate_ref": slot.coordinate_ref,
                "frame_ref": slot.frame_ref,
                "declared_applicability": slot.applicability,
                "current_knowledge": "NOT_APPLICABLE" if slot.applicability == "NOT_APPLICABLE" else "UNKNOWN",
                "current_position": None,
                "evidence_status": "MISSING",
                "availability_claims": [],
                "historical_position_claim": None,
                "ri_reference_metadata": None,
                "cross_record_association": "UNRESOLVED",
            }
            group = groups[slot.joint_ref]
            row["availability_claims"] = sorted({item.availability for item in group})
            if slot.applicability == "NOT_APPLICABLE":
                row["evidence_status"] = "NOT_APPLICABLE"
            elif slot.applicability == "UNKNOWN":
                row["evidence_status"] = "APPLICABILITY_UNKNOWN"
            elif len(group) > 1:
                # Do not choose first/latest, deduplicate, or inspect ambiguous content.
                row["evidence_status"] = "AMBIGUOUS_LINKS"
            elif len(group) == 1:
                link = group[0]
                row["evidence_status"] = link.availability
                if link.availability == "SUPPLIED":
                    self._attach(row, link)
                    row["evidence_status"] = "SUPPLIED_UNQUALIFIED_FIXTURE"
            rows.append(row)
        return {
            "mode": "SYNTHETIC_FIXTURE_ONLY",
            "scope": {"subject_ref": scope.subject_ref, "revision_ref": scope.revision_ref},
            "rows": rows,
            "freshness": "UNKNOWN",
            "physical_identity_verified": False,
            "source_access_verified": False,
            "time_qualified": False,
            "body_binding_verified": False,
            "grants_actuation": False,
            "grants_operation_authorization": False,
            "may_arm_runtime": False,
        }

    def _attach(self, row, link):
        if link.cal_position_bytes is not None:
            raw = link.cal_position_bytes
            claim = _validated(raw, self._cal)
            if claim["joint_ref"] != link.joint_ref:
                raise ReviewError("CAL position joint mismatch")
            row["historical_position_claim"] = {
                "record_sha256": hashlib.sha256(raw).hexdigest(),
                "position_rad_decimal": _decimal(claim["position_rad"]),
                "reference_kind": claim["reference_kind"],
                "boot_id": claim["boot_id"],
                "observed_at_monotonic_ns_decimal": _tick(claim["observed_at_monotonic_ns"]),
                "evidence_ids": list(claim["evidence_ids"]),
                "evidence_ids_resolved": False,
                "qualification": "UNQUALIFIED_LEGACY_CLAIM",
            }
        if link.ri_reference_bytes is not None:
            raw = link.ri_reference_bytes
            ref = _validated(raw, self._ri)
            if ref["origin_status"] == "source_claimed_physical":
                raise ReviewError("Physical-origin claim outside fixture profile")
            row["ri_reference_metadata"] = {
                "reference_record_sha256": hashlib.sha256(raw).hexdigest(),
                "observation_id": ref["observation_id"],
                "source_id": ref["source_id"],
                "modality": ref["modality"],
                "reference_frame_id": ref["reference_frame_id"],
                "sample_sequence_decimal": _tick(ref["sample_sequence"]),
                "payload_sha256_hex": ref["payload_sha256_hex"],
                "payload_media_type": ref["payload_media_type"],
                "payload_size_bytes_decimal": _tick(ref["payload_size_bytes"]),
                "origin_status": ref["origin_status"],
                "integrity_status": ref["integrity_status"],
                "clock_domain_id": ref["time"]["clock_domain_id"],
                "boot_id": ref["time"]["boot_id"],
                "received_monotonic_ns_decimal": _tick(ref["time"]["received_monotonic_ns"]),
                "source_measurement_time": None,
                "qualification": "UNBOUND_REFERENCE_METADATA",
            }

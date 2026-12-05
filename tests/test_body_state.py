"""Synthetic-only tests against exact pinned CAL and RI owner sources."""
import hashlib
import json
import os
from pathlib import Path
import unittest
from dataclasses import replace

from rgd_proprioception.body_state import BodyScope, JointSlot, FixtureLink, FixtureReviewer, ReviewError
from reality_ingress.consumer_ref import unverified_ref_from_envelope
from reality_ingress.generic import SAMPLE_SCHEMA, canonical_json, envelope_from_sample, validate_sample


def encoded(value):
    return json.dumps(value, separators=(",", ":"), allow_nan=False).encode("utf-8")


CAL_SCHEMA = Path(os.environ["PROP_CAL_SCHEMA"]).read_bytes()
RI_SCHEMA = Path(os.environ["PROP_RI_SCHEMA"]).read_bytes()
SCOPE = BodyScope("fixture.arm", "fixture.rev1")
SLOT = JointSlot("joint.a", "coordinate.a", "frame.a", "APPLICABLE")


def cal(**changes):
    obj = {"joint_ref": "joint.a", "boot_id": "fixture.boot", "position_rad": 0.125,
           "reference_kind": "absolute_encoder", "evidence_ids": ["fixture.evidence"],
           "observed_at_monotonic_ns": 2**64 - 1}
    obj.update(changes)
    return encoded(obj)


def ri():
    sample = {
        "schema_ref_str": SAMPLE_SCHEMA,
        "producer_str": "fixture.proprioception",
        "source": {"source_id_str": "fixture.source", "modality_str": "joint_state",
                   "reference_frame_id_str": "fixture.source.frame", "sample_sequence_uint": 2**53 + 1},
        "temporal_binding": {"received_monotonic_ns": 2**64 - 1,
                             "received_unix_estimate_ns": 0, "host_wall_pair_span_ns": 0,
                             "clock_domain_ref": {"clock_kind_enum_str": "MONOTONIC",
                                                  "clock_domain_id_str": "fixture.receipt",
                                                  "boot_id_str": "fixture.receipt.boot"},
                             "source_time": None, "source_time_status_str": "UNKNOWN_NOT_EXPOSED_BY_SOURCE"},
        "payload": {"fixture": True},
    }
    validate_sample(sample)
    raw = canonical_json(sample)
    digest = hashlib.sha256(raw).hexdigest()
    env = envelope_from_sample(sample, digest, "fixture-not-resolved", len(raw))
    return unverified_ref_from_envelope(env)


def link(**changes):
    obj = FixtureLink(SCOPE, SLOT.joint_ref, SLOT.coordinate_ref, SLOT.frame_ref, "SUPPLIED", cal())
    return replace(obj, **changes)


class BodyStateTests(unittest.TestCase):
    def setUp(self):
        self.reviewer = FixtureReviewer(cal_schema_bytes=CAL_SCHEMA, ri_schema_bytes=RI_SCHEMA)

    def report(self, *links, slots=(SLOT,)):
        result = self.reviewer.review(SCOPE, slots, links)
        self.assertEqual(result["mode"], "SYNTHETIC_FIXTURE_ONLY")
        self.assertEqual(result["freshness"], "UNKNOWN")
        for key in ("physical_identity_verified", "source_access_verified", "time_qualified",
                    "body_binding_verified", "grants_actuation", "grants_operation_authorization", "may_arm_runtime"):
            self.assertIs(result[key], False)
        for row in result["rows"]:
            self.assertIsNone(row["current_position"])
            self.assertEqual(row["cross_record_association"], "UNRESOLVED")
        return result

    def row(self, *links):
        return self.report(*links)["rows"][0]

    def test_missing_is_unknown_not_zero(self):
        row = self.row()
        self.assertEqual(row["current_knowledge"], "UNKNOWN")
        self.assertEqual(row["evidence_status"], "MISSING")

    def test_not_applicable_explicit(self):
        row = self.report(slots=(replace(SLOT, applicability="NOT_APPLICABLE"),))["rows"][0]
        self.assertEqual(row["current_knowledge"], "NOT_APPLICABLE")
        self.assertEqual(row["evidence_status"], "NOT_APPLICABLE")

    def test_unresolved_applicability(self):
        row = self.report(slots=(replace(SLOT, applicability="UNKNOWN"),))["rows"][0]
        self.assertEqual(row["current_knowledge"], "UNKNOWN")
        self.assertEqual(row["evidence_status"], "APPLICABILITY_UNKNOWN")

    def test_legacy_value_claim_not_current(self):
        raw = cal()
        row = self.row(link(cal_position_bytes=raw))
        claim = row["historical_position_claim"]
        self.assertEqual(claim["record_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(claim["position_rad_decimal"], "0.125")
        self.assertEqual(claim["observed_at_monotonic_ns_decimal"], str(2**64 - 1))
        self.assertIs(claim["evidence_ids_resolved"], False)
        self.assertEqual(row["current_knowledge"], "UNKNOWN")

    def test_zero_relative_unknown_and_null_are_distinct(self):
        for kind, value in (("relative_only", 0), ("unknown", None), ("verified_homing", 0)):
            with self.subTest(kind=kind):
                claim = self.row(link(cal_position_bytes=cal(reference_kind=kind, position_rad=value)))["historical_position_claim"]
                self.assertEqual(claim["reference_kind"], kind)
                self.assertEqual(claim["position_rad_decimal"], None if value is None else "0")

    def test_actual_ri_producer_metadata_not_joint_state(self):
        owner_ref = ri()
        raw = encoded(owner_ref)
        row = self.row(link(cal_position_bytes=None, ri_reference_bytes=raw))
        ref = row["ri_reference_metadata"]
        self.assertEqual(ref["reference_record_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(ref["observation_id"], owner_ref["observation_id"])
        self.assertEqual(ref["payload_sha256_hex"], owner_ref["payload_sha256_hex"])
        self.assertEqual(ref["origin_status"], "unknown")
        self.assertEqual(ref["sample_sequence_decimal"], str(2**53 + 1))
        self.assertEqual(ref["received_monotonic_ns_decimal"], str(2**64 - 1))
        self.assertIsNone(row["historical_position_claim"])

    def test_both_records_do_not_establish_association(self):
        row = self.row(link(ri_reference_bytes=encoded(ri())))
        self.assertEqual(row["historical_position_claim"]["boot_id"], "fixture.boot")
        self.assertEqual(row["ri_reference_metadata"]["boot_id"], "fixture.receipt.boot")
        self.assertEqual(row["cross_record_association"], "UNRESOLVED")

    def test_hold_states_preserved(self):
        for state in ("WITHHELD", "REDACTED", "ERASED", "UNKNOWN", "MISSING"):
            with self.subTest(state=state):
                row = self.row(link(availability=state, cal_position_bytes=None))
                self.assertEqual(row["evidence_status"], state)
                self.assertIsNone(row["historical_position_claim"])

    def test_held_bytes_refused_even_when_ambiguous(self):
        with self.assertRaises(ReviewError):
            self.row(link(), link(availability="WITHHELD", cal_position_bytes=b"not parsed"))

    def test_ambiguous_order_independent_no_parse(self):
        a = link(cal_position_bytes=b"invalid")
        b = link(availability="REDACTED", cal_position_bytes=None)
        x, y = self.row(a, b), self.row(b, a)
        self.assertEqual(x, y)
        self.assertEqual(x["evidence_status"], "AMBIGUOUS_LINKS")
        self.assertEqual(x["availability_claims"], ["REDACTED", "SUPPLIED"])

    def test_no_latest_even_identical_links(self):
        self.assertEqual(self.row(link(), link())["evidence_status"], "AMBIGUOUS_LINKS")

    def test_scope_and_coordinate_rejected(self):
        for changes in ({"scope": BodyScope("fixture.arm", "fixture.rev2")},
                        {"joint_ref": "foreign"}, {"coordinate_ref": "foreign"}, {"frame_ref": "foreign"}):
            with self.subTest(changes=changes), self.assertRaises(ReviewError):
                self.row(link(**changes))

    def test_nonfixture_scope_rejected(self):
        with self.assertRaises(ReviewError):
            self.reviewer.review(BodyScope("robot.real", "fixture.rev1"), (SLOT,), ())

    def test_nonapplicable_or_unknown_slot_link_rejected(self):
        for kind in ("NOT_APPLICABLE", "UNKNOWN"):
            with self.subTest(kind=kind), self.assertRaises(ReviewError):
                self.report(link(), slots=(replace(SLOT, applicability=kind),))

    def test_duplicate_slot_rejected(self):
        with self.assertRaises(ReviewError):
            self.report(slots=(SLOT, SLOT))

    def test_cal_joint_mismatch_rejected(self):
        with self.assertRaises(ReviewError):
            self.row(link(cal_position_bytes=cal(joint_ref="other")))

    def test_cal_owner_schema_and_numeric_rejection(self):
        for raw in (cal(position_rad=True), cal(position_rad="0"), cal(extra=True),
                    cal(observed_at_monotonic_ns=True), cal(observed_at_monotonic_ns=2**64),
                    cal(reference_kind="native_count"), b'{"a":1,"a":2}', b'{"a":NaN}',
                    cal().replace(b"0.125", b"1e999")):
            with self.subTest(raw=raw), self.assertRaises(ReviewError):
                self.row(link(cal_position_bytes=raw))

    def test_ri_owner_schema_blocks_authority_and_physical_claims(self):
        for key, value in (("source_verified", True), ("robot_binding_verified", True),
                           ("history_committed", True), ("actuation_enabled", True),
                           ("origin_status", "source_claimed_physical"), ("sample_sequence", True),
                           ("sample_sequence", 2**64), ("schema_version", "other")):
            with self.subTest(key=key), self.assertRaises(ReviewError):
                ref = ri()
                ref[key] = value
                self.row(link(cal_position_bytes=None, ri_reference_bytes=encoded(ref)))

    def test_source_time_or_anchor_claim_rejected(self):
        for key in ("source_measurement_time", "chronograf_anchor_ref"):
            ref = ri()
            ref["time"][key] = "fixture.invented"
            with self.subTest(key=key), self.assertRaises(ReviewError):
                self.row(link(ri_reference_bytes=encoded(ref)))

    def test_exact_owner_schema_pin(self):
        with self.assertRaises(ReviewError):
            FixtureReviewer(cal_schema_bytes=CAL_SCHEMA+b" ", ri_schema_bytes=RI_SCHEMA)
        with self.assertRaises(ReviewError):
            FixtureReviewer(cal_schema_bytes=CAL_SCHEMA, ri_schema_bytes=RI_SCHEMA+b" ")

    def test_record_and_collection_bounds(self):
        for raw in (b"", b"x"*4097, bytearray(cal())):
            with self.subTest(type=type(raw)), self.assertRaises(ReviewError):
                self.row(link(cal_position_bytes=raw))
        with self.assertRaises(ReviewError):
            self.report(*([link()]*65))
        with self.assertRaises(ReviewError):
            self.report(slots=tuple(replace(SLOT, joint_ref=f"joint.{i}") for i in range(33)))

    def test_supplied_without_records_rejected(self):
        with self.assertRaises(ReviewError):
            self.row(link(cal_position_bytes=None))

    def test_declared_order_and_repeatable_projection(self):
        slots = (replace(SLOT, joint_ref="joint.z"), SLOT)
        one = self.report(link(), slots=slots)
        two = self.report(link(), slots=slots)
        self.assertEqual(one, two)
        self.assertEqual([x["joint_ref"] for x in one["rows"]], ["joint.z", "joint.a"])
        one["rows"][1]["historical_position_claim"]["evidence_ids"].append("local.mutation")
        self.assertEqual(self.report(link(), slots=slots), two)


if __name__ == "__main__":
    unittest.main()

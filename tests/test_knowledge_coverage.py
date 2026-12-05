"""Exercise the actual 01A.1 reviewer, owner schemas and RI fixture producer."""
from dataclasses import replace
import json
import unittest
from unittest.mock import patch

from rgd_proprioception.body_state import BodyScope, FixtureLink, FixtureReviewer, ReviewError
from rgd_proprioception.knowledge_coverage import DIMENSIONS, KnowledgeCoverageReviewer
from test_body_state import CAL_SCHEMA, RI_SCHEMA, SCOPE, SLOT, cal, encoded, link, ri


def other(name, applicability="APPLICABLE"):
    return replace(SLOT, joint_ref="joint." + name, coordinate_ref="coordinate." + name,
                   frame_ref="frame." + name, applicability=applicability)


def attached(slot, cal_bytes=None, ri_bytes=None, availability="SUPPLIED"):
    return FixtureLink(SCOPE, slot.joint_ref, slot.coordinate_ref, slot.frame_ref,
                       availability, cal_bytes, ri_bytes)


class KnowledgeCoverageTests(unittest.TestCase):
    def setUp(self):
        self.reviewer = KnowledgeCoverageReviewer(cal_schema_bytes=CAL_SCHEMA,
                                                   ri_schema_bytes=RI_SCHEMA)

    def review(self, *links, slots=(SLOT,)):
        result = self.reviewer.review(SCOPE, slots, links)
        self.assertEqual(result["mode"], "SYNTHETIC_FIXTURE_ONLY")
        self.assertEqual(result["freshness"], "UNKNOWN")
        self.assertEqual(result["count_semantics"], "DECLARED_SLOT_COUNTS_NOT_INDEPENDENT_EVIDENCE")
        for key in ("physical_identity_verified", "source_access_verified", "time_qualified",
                    "body_binding_verified", "grants_actuation", "grants_operation_authorization",
                    "may_arm_runtime"):
            self.assertIs(result[key], False)
        for row in result["rows"]:
            expected = "NOT_APPLICABLE" if row["declared_applicability"] == "NOT_APPLICABLE" else "UNKNOWN"
            self.assertEqual(tuple(row["dimensions"]), DIMENSIONS)
            for dimension in row["dimensions"].values():
                self.assertEqual(dimension["knowledge_status"], expected)
            self.assertEqual(row["dimensions"]["observational"]["cross_record_association"], "UNRESOLVED")
        for dim in result["dimensions"].values():
            self.assertEqual(sum(dim["knowledge_counts"].values()), len(slots))
            self.assertEqual(sum(dim["evidence_counts"].values()), len(slots))
        return result

    def obs(self, *links):
        return self.review(*links)["rows"][0]["dimensions"]["observational"]

    def test_missing_is_unknown_all_dimensions(self):
        report = self.review()
        row = report["rows"][0]["dimensions"]
        self.assertEqual(row["structural"]["evidence_status"], "DECLARED_APPLICABLE")
        self.assertEqual(row["observational"]["evidence_status"], "MISSING")
        self.assertEqual(row["behavioral"]["evidence_status"], "METHOD_NOT_IMPLEMENTED")
        self.assertEqual(row["predictive"]["evidence_status"], "METHOD_NOT_IMPLEMENTED")
        for dim in report["dimensions"].values():
            self.assertEqual(dim["knowledge_counts"], {"UNKNOWN": 1})

    def test_structure_is_only_declaration(self):
        row = self.review(link())["rows"][0]["dimensions"]["structural"]
        self.assertEqual(row["basis"], "DECLARED_SLOT_ONLY_NO_MODEL_VERIFICATION")
        self.assertEqual(row["knowledge_status"], "UNKNOWN")

    def test_explicit_not_applicable(self):
        report = self.review(slots=(other("b", "NOT_APPLICABLE"),))
        self.assertEqual(report["scope_counts"], {"declared_slots": 1, "declared_applicable": 0,
                        "declared_not_applicable": 1, "applicability_unknown": 0})
        for dim in report["dimensions"].values():
            self.assertEqual(dim["knowledge_counts"], {"NOT_APPLICABLE": 1})

    def test_unknown_applicability_not_excluded(self):
        report = self.review(slots=(other("b", "UNKNOWN"),))
        self.assertEqual(report["scope_counts"]["applicability_unknown"], 1)
        self.assertEqual(report["scope_counts"]["declared_slots"], 1)
        for dim in report["dimensions"].values():
            self.assertEqual(dim["knowledge_counts"], {"UNKNOWN": 1})
        self.assertEqual(report["rows"][0]["dimensions"]["behavioral"]["evidence_status"],
                         "APPLICABILITY_UNKNOWN")

    def test_value_and_zero_claim_never_qualified(self):
        for value in (0, 0.125):
            with self.subTest(value=value):
                row = self.obs(link(cal_position_bytes=cal(position_rad=value)))
                self.assertEqual(row["legacy_position_lane"], "VALUE_CLAIM")
                self.assertEqual(row["knowledge_status"], "UNKNOWN")
                self.assertEqual(row["ri_reference_lane"], "NO_REFERENCE_IN_LINK")

    def test_null_claim_not_missing_or_value(self):
        row = self.obs(link(cal_position_bytes=cal(position_rad=None)))
        self.assertEqual(row["legacy_position_lane"], "NULL_CLAIM")
        self.assertEqual(row["evidence_status"], "SUPPLIED_UNQUALIFIED_FIXTURE")
        self.assertNotEqual(row["legacy_position_lane"], self.obs()["legacy_position_lane"])

    def test_reference_kind_preserved_only_as_claim(self):
        for kind in ("relative_only", "unknown", "absolute_encoder", "verified_homing", "external_measurement"):
            with self.subTest(kind=kind):
                row = self.obs(link(cal_position_bytes=cal(reference_kind=kind)))
                self.assertEqual(row["legacy_reference_kind_claim"], kind)
                self.assertIs(row["legacy_evidence_ids_resolved"], False)
                self.assertEqual(row["knowledge_status"], "UNKNOWN")

    def test_actual_ri_metadata_only_not_observation(self):
        row = self.obs(link(cal_position_bytes=None, ri_reference_bytes=encoded(ri())))
        self.assertEqual(row["legacy_position_lane"], "NO_CLAIM_IN_LINK")
        self.assertEqual(row["ri_reference_lane"], "UNBOUND_METADATA")
        self.assertEqual(row["knowledge_status"], "UNKNOWN")
        self.assertEqual(row["ri_reference_reuse_within_fixture"], {
            "observation_id_repeated": False, "payload_digest_repeated": False,
            "reference_record_digest_repeated": False, "same_id_distinct_record_bytes": False})

    def test_coattached_matching_labels_do_not_establish_association(self):
        ref = ri()
        ref["reference_frame_id"] = SLOT.frame_ref
        ref["time"]["boot_id"] = "fixture.boot"
        row = self.obs(link(ri_reference_bytes=encoded(ref)))
        self.assertEqual(row["legacy_position_lane"], "VALUE_CLAIM")
        self.assertEqual(row["ri_reference_lane"], "UNBOUND_METADATA")
        self.assertEqual(row["cross_record_association"], "UNRESOLVED")

    def test_shared_reference_counts_slots_not_unique_samples(self):
        b = other("b")
        raw = encoded(ri())
        report = self.review(attached(SLOT, ri_bytes=raw), attached(b, ri_bytes=raw), slots=(SLOT,b))
        self.assertEqual(report["dimensions"]["observational"]["ri_reference_lane_counts"], {"UNBOUND_METADATA": 2})
        for row in report["rows"]:
            flags = row["dimensions"]["observational"]["ri_reference_reuse_within_fixture"]
            self.assertIs(flags["observation_id_repeated"], True)
            self.assertIs(flags["payload_digest_repeated"], True)
            self.assertIs(flags["reference_record_digest_repeated"], True)
            self.assertIs(flags["same_id_distinct_record_bytes"], False)

    def test_different_ids_same_payload_not_independent(self):
        b = other("b")
        first = ri()
        second = dict(first, observation_id="obs_" + "f"*32)
        report = self.review(attached(SLOT, ri_bytes=encoded(first)),
                             attached(b, ri_bytes=encoded(second)), slots=(SLOT,b))
        for row in report["rows"]:
            flags = row["dimensions"]["observational"]["ri_reference_reuse_within_fixture"]
            self.assertIs(flags["observation_id_repeated"], False)
            self.assertIs(flags["payload_digest_repeated"], True)

    def test_same_id_distinct_bytes_not_latest(self):
        b = other("b")
        first = ri()
        second = dict(first, sample_sequence=8)
        report = self.review(attached(SLOT, ri_bytes=encoded(first)),
                             attached(b, ri_bytes=encoded(second)), slots=(SLOT,b))
        for row in report["rows"]:
            flags = row["dimensions"]["observational"]["ri_reference_reuse_within_fixture"]
            self.assertIs(flags["same_id_distinct_record_bytes"], True)
            self.assertIs(flags["reference_record_digest_repeated"], False)

    def test_hold_states_and_uninspected_lanes(self):
        for state in ("WITHHELD", "REDACTED", "ERASED", "UNKNOWN", "MISSING"):
            with self.subTest(state=state):
                row = self.obs(link(availability=state, cal_position_bytes=None))
                self.assertEqual(row["evidence_status"], state)
                self.assertEqual(row["availability_claims"], [state])
                self.assertEqual(row["legacy_position_lane"], "NOT_INSPECTED")
                self.assertEqual(row["ri_reference_lane"], "NOT_INSPECTED")
                self.assertIsNone(row["ri_reference_reuse_within_fixture"])

    def test_ambiguity_order_invariance_and_no_inspection(self):
        a = link(cal_position_bytes=b"invalid")
        b = link(availability="WITHHELD", cal_position_bytes=None)
        one, two = self.review(a,b), self.review(b,a)
        self.assertEqual(one, two)
        row = one["rows"][0]["dimensions"]["observational"]
        self.assertEqual(row["evidence_status"], "AMBIGUOUS_LINKS")
        self.assertEqual(row["legacy_position_lane"], "NOT_INSPECTED")
        self.assertEqual(row["availability_claims"], ["SUPPLIED", "WITHHELD"])

    def test_identical_multiple_links_never_selected(self):
        self.assertEqual(self.obs(link(),link())["evidence_status"], "AMBIGUOUS_LINKS")

    def test_mixed_scope_counts_partition_each_dimension(self):
        b, c, d, e, f = other("b"), other("c"), other("d", "UNKNOWN"), other("e","NOT_APPLICABLE"), other("f")
        report = self.review(link(), attached(b, ri_bytes=encoded(ri())),
                             attached(c, availability="REDACTED"), slots=(SLOT,b,c,d,e,f))
        self.assertEqual(report["scope_counts"], {"declared_slots": 6, "declared_applicable": 4,
                        "declared_not_applicable": 1, "applicability_unknown": 1})
        self.assertEqual(report["dimensions"]["observational"]["evidence_counts"], {
            "SUPPLIED_UNQUALIFIED_FIXTURE": 2, "REDACTED": 1, "MISSING": 1,
            "APPLICABILITY_UNKNOWN": 1, "NOT_APPLICABLE": 1})
        self.assertEqual(report["dimensions"]["observational"]["legacy_position_lane_counts"], {
            "VALUE_CLAIM": 1, "NO_CLAIM_IN_LINK": 1, "NOT_INSPECTED": 4})
        for dim in report["dimensions"].values():
            self.assertEqual(dim["knowledge_counts"], {"UNKNOWN": 5, "NOT_APPLICABLE": 1})

    def test_behavioral_predictive_never_inferred_from_coverage(self):
        report = self.review(link(ri_reference_bytes=encoded(ri())))
        row = report["rows"][0]["dimensions"]
        self.assertEqual(row["behavioral"]["evidence_status"], "METHOD_NOT_IMPLEMENTED")
        self.assertEqual(row["predictive"]["evidence_status"], "METHOD_NOT_IMPLEMENTED")
        self.assertNotEqual(row["behavioral"]["basis"], row["predictive"]["basis"])

    def test_no_values_or_evidence_identifiers_in_coverage_output(self):
        ref = ri()
        ref["source_id"] = "fixture.unique.source.marker"
        report = self.review(link(cal_position_bytes=cal(position_rad=0.87654321,
                             evidence_ids=["fixture.unique.evidence.marker"]),
                             ri_reference_bytes=encoded(ref)))
        data = json.dumps(report)
        for token in ("0.87654321", "fixture.unique.source.marker", "fixture.unique.evidence.marker",
                      ref["observation_id"], ref["payload_sha256_hex"], "current_position"):
            self.assertNotIn(token, data)

    def test_no_global_score_safety_or_readiness_output(self):
        report = self.review(link(ri_reference_bytes=encoded(ri())))
        data = json.dumps(report)
        for forbidden in ("coverage_percent", "overall_score", "readiness", "SAFE_KINEMATIC_ENVELOPE_COMPLETE",
                          "confidence_probability", "prearm_ready", "arm_allowed"):
            self.assertNotIn(forbidden, data)

    def test_uses_existing_reviewer_and_propagates_refusal(self):
        with patch.object(FixtureReviewer, "review", autospec=True, side_effect=ReviewError("fixture refused")) as review:
            with self.assertRaises(ReviewError):
                self.reviewer.review(SCOPE, (SLOT,), ())
            review.assert_called_once_with(self.reviewer._fixture, SCOPE, (SLOT,), ())

    def test_scope_and_nonapplicability_refusals_inherited(self):
        for item in (link(scope=BodyScope("fixture.arm","fixture.other")), link(frame_ref="foreign"),
                     link(availability="WITHHELD", cal_position_bytes=b"x")):
            with self.subTest(item=item), self.assertRaises(ReviewError):
                self.review(item)
        with self.assertRaises(ReviewError):
            self.review(link(), slots=(replace(SLOT,applicability="UNKNOWN"),))
        with self.assertRaises(ReviewError):
            self.reviewer.review(BodyScope("real.arm","fixture.rev"), (SLOT,), ())

    def test_schema_rejections_and_exact_pins_inherited(self):
        with self.assertRaises(ReviewError):
            KnowledgeCoverageReviewer(cal_schema_bytes=CAL_SCHEMA+b" ", ri_schema_bytes=RI_SCHEMA)
        with self.assertRaises(ReviewError):
            self.review(link(cal_position_bytes=cal(position_rad=True)))
        ref = dict(ri(), source_verified=True)
        with self.assertRaises(ReviewError):
            self.review(link(ri_reference_bytes=encoded(ref)))
        ref = dict(ri(), origin_status="source_claimed_physical")
        with self.assertRaises(ReviewError):
            self.review(link(ri_reference_bytes=encoded(ref)))

    def test_collection_bounds_and_duplicate_slots_inherited(self):
        with self.assertRaises(ReviewError):
            self.review(slots=(SLOT,SLOT))
        with self.assertRaises(ReviewError):
            self.review(*([link()]*65))
        with self.assertRaises(ReviewError):
            self.review(slots=tuple(other(str(i)) for i in range(33)))
        report = self.review(slots=tuple(other(str(i)) for i in range(32)))
        self.assertEqual(report["scope_counts"]["declared_slots"], 32)

    def test_deterministic_order_and_detached_results(self):
        slots = (other("z"), SLOT)
        one = self.review(link(), slots=slots)
        two = self.review(link(), slots=slots)
        self.assertEqual(one, two)
        self.assertEqual([x["joint_ref"] for x in one["rows"]], ["joint.z", "joint.a"])
        one["rows"][1]["dimensions"]["observational"]["availability_claims"].append("local.mutation")
        one["dimensions"]["structural"]["knowledge_counts"]["UNKNOWN"] = 0
        self.assertEqual(self.review(link(), slots=slots), two)


if __name__ == "__main__":
    unittest.main()

"""Synthetic questions using the original 01B.1 reviewer and CAL registry."""
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from rgd_proprioception.body_state import BodyScope, ReviewError
from rgd_proprioception.knowledge_coverage import KnowledgeCoverageReviewer
from rgd_proprioception.research_protocol import (
    CAL_REGISTRY_BLOB, CAL_REGISTRY_PATH, LEGACY_PROTOCOL_ID, QUESTIONS,
    ResearchProtocolReviewer,
)
from test_body_state import CAL_SCHEMA, RI_SCHEMA, SCOPE, SLOT, cal, encoded, link, ri
from test_knowledge_coverage import other, attached

REGISTRY = (Path(os.environ["PROP_CAL_SCHEMA"]).resolve().parents[1] / CAL_REGISTRY_PATH).read_bytes()
CAL_PROCEDURES = {p["procedure_id"]: p for p in json.loads(REGISTRY)["procedures"]}
LEGACY_NAMES = (
    "Body identity and semantic geometry", "Controller provenance", "Static holding",
    "Small-signal amplitude map", "Progressive operational-range discovery", "Temporal response",
    "Pose and load sensitivity", "Cross-joint and simultaneous-actuation coupling",
    "Controller characterization", "Semantic grounding and task proprioception",
)


class ResearchProtocolTests(unittest.TestCase):
    def setUp(self):
        self.reviewer = ResearchProtocolReviewer(cal_schema_bytes=CAL_SCHEMA, ri_schema_bytes=RI_SCHEMA,
                                                 cal_registry_bytes=REGISTRY)

    def report(self, *links, slots=(SLOT,)):
        result = self.reviewer.review(SCOPE, slots, links)
        self.assertEqual(result["mode"], "SYNTHETIC_FIXTURE_ONLY")
        self.assertEqual(result["freshness"], "UNKNOWN")
        self.assertEqual(result["physical_execution"], "HOLD")
        for key in ("physical_identity_verified", "source_access_verified", "time_qualified",
                    "body_binding_verified", "grants_actuation", "grants_operation_authorization",
                    "may_arm_runtime", "question_dispatch_enabled", "calibration_procedure_execution_enabled"):
            self.assertIs(result[key], False)
        for q in result["questions"]:
            self.assertEqual(q["answer_status"], "UNRESOLVED")
            self.assertEqual(q["physical_execution"], "HOLD")
            self.assertTrue(q["evidence_requirements"])
            self.assertTrue(all(r["status"] == "NOT_ESTABLISHED_BY_FIXTURE" for r in q["evidence_requirements"]))
            self.assertEqual(len({r["local_role_id"] for r in q["evidence_requirements"]}),
                             len(q["evidence_requirements"]))
            for ref in q["cal_referrals"]:
                self.assertEqual(ref["selection_status"], "NOT_SELECTED_OR_EVALUATED")
                self.assertEqual(ref["physical_execution"], "HOLD")
                self.assertIs(ref["grants_authority"], False)
        return result

    def phase(self, phase_id, *links, slots=(SLOT,)):
        return next(q for q in self.report(*links, slots=slots)["questions"] if q["phase_id"] == phase_id)

    def test_exact_ten_historical_phases_not_executable_plan(self):
        report = self.report()
        self.assertEqual(report["legacy_protocol_id"], LEGACY_PROTOCOL_ID)
        self.assertEqual([q["phase_id"] for q in report["questions"]], [f"P{i}" for i in range(10)])
        self.assertEqual(tuple(q["legacy_name"] for q in report["questions"]), LEGACY_NAMES)
        self.assertEqual([q["phase_id"] for q in report["questions"] if q["legacy_optional"]], ["P8"])

    def test_catalog_roles_distinct_and_owner_scoped(self):
        for q in self.report()["questions"]:
            self.assertTrue(q["question"].endswith("?"))
            for role in q["evidence_requirements"]:
                self.assertTrue(role["owners"])
                self.assertTrue(role["evidence_needed"])
                self.assertNotIn(role["local_role_id"], {r["role"] for r in json.loads(REGISTRY)["roles"]})

    def test_registry_exact_raw_commitment(self):
        ref = self.report()["cal_registry"]
        self.assertEqual(ref["git_blob"], CAL_REGISTRY_BLOB)
        self.assertEqual(ref["raw_sha256"], hashlib.sha256(REGISTRY).hexdigest())

    def test_registry_pin_refuses_even_lexical_change(self):
        for raw in (REGISTRY + b" ", b"{}", b"", bytearray(REGISTRY), b"x" * 65537):
            with self.subTest(kind=type(raw), size=len(raw)), self.assertRaises(ReviewError):
                ResearchProtocolReviewer(cal_schema_bytes=CAL_SCHEMA, ri_schema_bytes=RI_SCHEMA,
                                         cal_registry_bytes=raw)

    def test_actual_cal_referral_fields_preserved(self):
        digest = hashlib.sha256(REGISTRY).hexdigest()
        for q in self.report()["questions"]:
            for ref in q["cal_referrals"]:
                pid = ref["procedure_ref"]["ref"].removeprefix("cal-procedure:")
                self.assertIn(pid, CAL_PROCEDURES)
                p = CAL_PROCEDURES[pid]
                self.assertEqual(ref["procedure_ref"]["raw_sha256"], digest)
                self.assertEqual(ref["procedure_version"], p["version"])
                for key in ("output_families", "required_context", "required_estimation_roles",
                            "required_validation_method", "required_validation_roles", "acquisition_class"):
                    self.assertEqual(ref[key], p[key])

    def test_range_referral_is_observed_interval_only(self):
        p4 = self.phase("P4")
        self.assertEqual([r["procedure_ref"]["ref"] for r in p4["cal_referrals"]], ["cal-procedure:CAL-PROC-RANGE-01"])
        self.assertEqual(p4["cal_referrals"][0]["output_families"],
                         ["joint.observed_range_lower", "joint.observed_range_upper"])
        self.assertIn("do not establish connected corridors", p4["interpretation_limit"])

    def test_encoder_spacing_and_hysteresis_roles_not_promoted(self):
        p3 = self.phase("P3", link())
        refs = {r["procedure_ref"]["ref"]: r for r in p3["cal_referrals"]}
        enc = refs["cal-procedure:CAL-PROC-ENCODER-01"]
        hyst = refs["cal-procedure:CAL-PROC-HYSTERESIS-01"]
        self.assertIn("native_encoder_observation", enc["required_estimation_roles"])
        self.assertNotIn("observed_sample_spacing", enc["required_estimation_roles"])
        self.assertIn("response_observation", hyst["required_estimation_roles"])
        self.assertNotIn("response_hypothesis", hyst["required_estimation_roles"])
        self.assertEqual(hyst["acquisition_class"], "active_method_not_defined")
        self.assertEqual(hyst["required_validation_roles"], ["independent_reference"])

    def test_no_invented_cal_procedure_for_timing_or_controller_or_coupling(self):
        for pid in ("P1", "P2", "P5", "P7", "P8", "P9"):
            self.assertEqual(self.phase(pid)["cal_referrals"], [])

    def test_all_current_questions_unresolved_with_supplied_claims(self):
        result = self.report(link(ri_reference_bytes=encoded(ri())))
        for q in result["questions"]:
            if q["targets"] is not None:
                self.assertEqual(q["targets"][0]["question_applicability"], "UNKNOWN")
                self.assertEqual(q["targets"][0]["answer_status"], "UNRESOLVED")

    def test_mixed_scope_preserved_no_automatic_phase_applicability(self):
        b, c = other("b", "UNKNOWN"), other("c", "NOT_APPLICABLE")
        report = self.report(link(), slots=(SLOT,b,c))
        self.assertEqual(report["scope_counts"], {"declared_slots": 3, "declared_applicable": 1,
                        "declared_not_applicable": 1, "applicability_unknown": 1})
        targets = report["questions"][0]["targets"]
        self.assertEqual([x["declared_slot_applicability"] for x in targets], ["APPLICABLE", "UNKNOWN", "NOT_APPLICABLE"])
        self.assertEqual([x["question_applicability"] for x in targets], ["UNKNOWN", "UNKNOWN", "OUTSIDE_DECLARED_SLOT"])

    def test_all_excluded_does_not_close_whole_body_question(self):
        result = self.report(slots=(other("b", "NOT_APPLICABLE"),))
        self.assertEqual(result["scope_counts"]["declared_applicable"], 0)
        self.assertTrue(all(q["answer_status"] == "UNRESOLVED" for q in result["questions"]))

    def test_held_states_distinct(self):
        for state in ("WITHHELD", "REDACTED", "ERASED", "UNKNOWN", "MISSING"):
            with self.subTest(state=state):
                p0 = self.phase("P0", link(availability=state, cal_position_bytes=None))
                self.assertEqual(p0["targets"][0]["dimension_context"]["observational"], state)

    def test_ambiguous_evidence_not_selected_order_independent(self):
        a = link(cal_position_bytes=b"not parsed")
        b = link(availability="WITHHELD", cal_position_bytes=None)
        self.assertEqual(self.report(a,b), self.report(b,a))
        self.assertEqual(self.phase("P0", a,b)["targets"][0]["dimension_context"]["observational"], "AMBIGUOUS_LINKS")

    def test_null_zero_and_ri_metadata_keep_coverage_distinctions(self):
        cases = [(link(cal_position_bytes=cal(position_rad=None)), "NULL_CLAIM"),
                 (link(cal_position_bytes=cal(position_rad=0)), "VALUE_CLAIM"),
                 (link(cal_position_bytes=None, ri_reference_bytes=encoded(ri())), "NO_CLAIM_IN_LINK")]
        for item, expected in cases:
            report = self.report(item)
            self.assertEqual(report["dimensions"]["observational"]["legacy_position_lane_counts"], {expected: 1})
            self.assertEqual(report["dimensions"]["observational"]["knowledge_counts"], {"UNKNOWN": 1})

    def test_pair_scope_unresolved_even_for_single_or_no_applicable_slots(self):
        for slots in ((SLOT,), (SLOT, other("b")), (other("c","NOT_APPLICABLE"),)):
            p7 = self.phase("P7", slots=slots)
            self.assertEqual(p7["scope_status"], "UNRESOLVED_PAIR_SELECTION")
            self.assertIsNone(p7["targets"])
            self.assertIn("TOPOLOGY_AND_PAIR_SCOPE", [r["local_role_id"] for r in p7["evidence_requirements"]])

    def test_task_scope_not_inferred_from_joint_metadata(self):
        p9 = self.phase("P9", link(ri_reference_bytes=encoded(ri())))
        self.assertEqual(p9["scope_status"], "UNRESOLVED_TASK_SCOPE")
        self.assertIsNone(p9["targets"])
        self.assertIn("MULTIMODAL_ASSOCIATION", [r["local_role_id"] for r in p9["evidence_requirements"]])

    def test_behavioral_questions_require_realized_not_requested_only(self):
        for pid in ("P2", "P3", "P5", "P6", "P7", "P8", "P9"):
            roles = {r["local_role_id"]: r for r in self.phase(pid)["evidence_requirements"]}
            self.assertIn("REALIZED_ACTION_OUTCOME", roles)
            self.assertIn("CONTROLLER_CONTEXT", roles)
            self.assertIn("QUALIFIED_TEMPORAL_RELATION", roles)
            self.assertIn("actually realized", roles["REALIZED_ACTION_OUTCOME"]["evidence_needed"])

    def test_no_experiment_commands_defaults_or_readiness_fields(self):
        result = self.report(link())
        forbidden = {"commands", "command", "execute", "next_stage_id", "priority", "step_deg",
                     "default_amplitudes_deg", "default_settle_s", "ready", "prearm_ready",
                     "arm_allowed", "overall_score", "coverage_percent", "goal", "grant"}
        def walk(obj):
            if isinstance(obj, dict):
                self.assertFalse(forbidden.intersection(obj))
                for value in obj.values():
                    walk(value)
            elif isinstance(obj, list):
                for value in obj:
                    walk(value)
        walk(result)
        text = json.dumps(result)
        self.assertNotIn("--execute", text)
        self.assertNotIn("SAFE_KINEMATIC_ENVELOPE_COMPLETE", text)

    def test_no_source_values_or_record_ids_in_question_view(self):
        ref = ri()
        ref["source_id"] = "fixture.unique.source.marker"
        report = self.report(link(cal_position_bytes=cal(position_rad=0.87654321,
                             evidence_ids=["fixture.unique.evidence.marker"]),
                             ri_reference_bytes=encoded(ref)))
        data = json.dumps(report)
        for token in ("0.87654321", "fixture.unique.source.marker", "fixture.unique.evidence.marker",
                      ref["observation_id"], ref["payload_sha256_hex"]):
            self.assertNotIn(token, data)

    def test_original_coverage_is_called_once(self):
        original = self.reviewer._coverage.review
        with patch.object(self.reviewer._coverage, "review", wraps=original) as review:
            self.report(link())
            review.assert_called_once_with(SCOPE, (SLOT,), (link(),))

    def test_parent_refusal_propagates_no_fallback(self):
        with patch.object(KnowledgeCoverageReviewer, "review", autospec=True,
                          side_effect=ReviewError("parent refused")) as review:
            with self.assertRaises(ReviewError):
                self.reviewer.review(SCOPE, (SLOT,), ())
            review.assert_called_once_with(self.reviewer._coverage, SCOPE, (SLOT,), ())

    def test_inherited_pins_scope_and_unavailable_bytes_refusals(self):
        with self.assertRaises(ReviewError):
            ResearchProtocolReviewer(cal_schema_bytes=CAL_SCHEMA+b" ", ri_schema_bytes=RI_SCHEMA,
                                     cal_registry_bytes=REGISTRY)
        for item in (link(scope=BodyScope("fixture.arm","fixture.other")),
                     link(availability="WITHHELD", cal_position_bytes=b"x"),
                     link(cal_position_bytes=cal(position_rad=True))):
            with self.subTest(item=item), self.assertRaises(ReviewError):
                self.report(item)
        with self.assertRaises(ReviewError):
            self.reviewer.review(BodyScope("real.arm","fixture.rev"), (SLOT,), ())

    def test_preserves_parent_scope_counts_and_dimension_summary(self):
        b = other("b")
        raw = encoded(ri())
        links = (attached(SLOT, ri_bytes=raw), attached(b, ri_bytes=raw))
        slots = (SLOT,b)
        expected = KnowledgeCoverageReviewer(cal_schema_bytes=CAL_SCHEMA, ri_schema_bytes=RI_SCHEMA).review(SCOPE, slots, links)
        result = self.report(*links, slots=slots)
        self.assertEqual(result["scope_counts"], expected["scope_counts"])
        self.assertEqual(result["dimensions"], expected["dimensions"])
        self.assertEqual(result["count_semantics"], expected["count_semantics"])

    def test_repeatable_order_and_detached_catalog_and_targets(self):
        slots = (other("z"), SLOT)
        one = self.report(link(), slots=slots)
        two = self.report(link(), slots=slots)
        self.assertEqual(one, two)
        self.assertEqual([t["joint_ref"] for t in one["questions"][0]["targets"]], ["joint.z", "joint.a"])
        one["questions"][0]["cal_referrals"][0]["output_families"].append("local.mutation")
        one["questions"][0]["evidence_requirements"][0]["owners"].clear()
        one["questions"][0]["targets"].clear()
        self.assertEqual(self.report(link(), slots=slots), two)

    def test_bounded_slots_and_no_fabricated_coverage_report(self):
        with self.assertRaises(ReviewError):
            self.report(slots=(SLOT,SLOT))
        with self.assertRaises(ReviewError):
            self.report(*([link()]*65))
        with self.assertRaises(ReviewError):
            self.report(slots=tuple(other(str(i)) for i in range(33)))
        with self.assertRaises(TypeError):
            self.reviewer.review(SCOPE, (SLOT,), (), coverage_report={"all_known": True})


if __name__ == "__main__":
    unittest.main()

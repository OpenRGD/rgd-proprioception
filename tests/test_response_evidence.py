"""Supplied synthetic response declarations; actual inherited CAL/RI checks."""
from dataclasses import replace
import hashlib
import json
import unittest
from unittest.mock import patch

from rgd_proprioception.body_state import BodyScope, FixtureReviewer, ReviewError
from rgd_proprioception.response_evidence import (
    TrialContext, StageClaim, ObservationClaim, ResponseEvidenceReviewer, ROLES,
    STAGE_ROLES, OBS_ROLES, REQUIRED,
)
from test_body_state import CAL_SCHEMA, RI_SCHEMA, SCOPE, SLOT, cal, encoded, link, ri

CONTEXT = TrialContext(SCOPE, SLOT, "fixture.trial.a", "a"*64,
                       "fixture.conditions.a", "fixture.method.a", "fixture.calibration.a")


def stage(role, context=CONTEXT, **changes):
    outcome = ("COMPLETE" if role == "ACTION_OUTCOME" else
               "NOT_REQUESTED" if role == "RECOVERY_OUTCOME" else None)
    return replace(StageClaim(context, role, "SUPPLIED", "fixture." + role.lower(),
                              hashlib.sha256(role.encode()).hexdigest(), outcome), **changes)


def observation(role, context=CONTEXT, **changes):
    before = role == OBS_ROLES[0]
    raw = cal(position_rad=0 if before else 0.125,
              evidence_ids=["fixture.before" if before else "fixture.after"],
              observed_at_monotonic_ns=2**64 - (2 if before else 1))
    item = link(scope=context.body, joint_ref=context.slot.joint_ref,
                coordinate_ref=context.slot.coordinate_ref, frame_ref=context.slot.frame_ref,
                cal_position_bytes=raw)
    return ObservationClaim(context, role, replace(item, **changes))


def full(context=CONTEXT):
    return tuple(stage(role, context) for role in STAGE_ROLES if role != "RECOVERY_OUTCOME") + tuple(
        observation(role, context) for role in OBS_ROLES)


def alter(items, role, value):
    return tuple(value if item.role == role else item for item in items)


class ResponseEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.reviewer = ResponseEvidenceReviewer(cal_schema_bytes=CAL_SCHEMA, ri_schema_bytes=RI_SCHEMA)

    def report(self, *claims, context=CONTEXT):
        result = self.reviewer.review(context, claims)
        self.assertEqual(result["mode"], "SYNTHETIC_FIXTURE_ONLY")
        self.assertEqual(result["freshness"], "UNKNOWN")
        self.assertEqual(result["physical_execution"], "HOLD")
        self.assertEqual(result["behavioral_knowledge"], "UNKNOWN")
        for key in ("physical_identity_verified", "source_access_verified", "time_qualified",
                    "body_binding_verified", "grants_actuation", "grants_operation_authorization",
                    "may_arm_runtime", "response_analysis_qualified", "realized_action_verified",
                    "recovery_verified", "controller_applicability_verified"):
            self.assertIs(result[key], False)
        for key in ("independence_verified", "causal_association_verified", "qualified_temporal_relation"):
            self.assertIs(result["observation_pair"][key], False)
        self.assertEqual(tuple(result["stages"]), ROLES)
        return result

    def test_complete_metadata_is_not_qualified(self):
        r = self.report(*full())
        self.assertEqual(r["review_status"], "DECLARED_TRIAL_METADATA_COMPLETE_NOT_QUALIFIED")
        self.assertEqual(r["missing_or_unresolved_required_roles"], [])
        self.assertEqual(r["stages"]["REALIZED_ACTION"]["inspection_status"], "OPAQUE_DECLARATION_ONLY")
        self.assertEqual(r["observation_pair"]["position_claim_pair"], "TWO_VALUE_CLAIMS_NOT_QUALIFIED")

    def test_requested_accepted_dispatched_and_realized_distinct(self):
        r = self.report(stage("REQUESTED_ACTION"), stage("ACCEPTED_ACTION"), stage("DISPATCH_RECEIPT"))
        self.assertEqual(r["stages"]["REALIZED_ACTION"]["declaration_status"], "MISSING")
        self.assertIn("REALIZED_ACTION", r["missing_or_unresolved_required_roles"])
        self.assertEqual(r["review_status"], "INCOMPLETE_OR_INCOMPARABLE_DECLARATIONS")

    def test_complete_report_does_not_fill_missing_realization(self):
        r = self.report(*(x for x in full() if x.role != "REALIZED_ACTION"))
        self.assertEqual(r["stages"]["ACTION_OUTCOME"]["reported_outcome"], "COMPLETE")
        self.assertEqual(r["review_status"], "INCOMPLETE_OR_INCOMPARABLE_DECLARATIONS")

    def test_noncomplete_outcomes_preserved(self):
        for status in ("INCOMPLETE", "ABORTED", "FAILED", "UNKNOWN"):
            with self.subTest(status=status):
                r = self.report(*alter(full(), "ACTION_OUTCOME", stage("ACTION_OUTCOME", reported_outcome=status)))
                self.assertEqual(r["review_status"], "NONCOMPLETE_OUTCOME_CLAIM")
                self.assertEqual(r["stages"]["ACTION_OUTCOME"]["reported_outcome"], status)

    def test_rejected_with_downstream_claims_not_complete(self):
        r = self.report(*alter(full(), "ACTION_OUTCOME", stage("ACTION_OUTCOME", reported_outcome="REJECTED")))
        self.assertIs(r["rejected_with_downstream_declarations"], True)
        self.assertEqual(r["review_status"], "REVIEW_DECLARATION_CONFLICT_OR_REUSE")

    def test_rejected_without_downstream_not_zero_response(self):
        r = self.report(stage("REQUESTED_ACTION"), stage("ACTION_OUTCOME", reported_outcome="REJECTED"))
        self.assertEqual(r["review_status"], "NONCOMPLETE_OUTCOME_CLAIM")
        self.assertEqual(r["observation_pair"]["position_claim_pair"], "NOT_ESTABLISHED")

    def test_recovery_independent_of_completion(self):
        r = self.report(*full())
        self.assertEqual(r["stages"]["RECOVERY_OUTCOME"]["declaration_status"], "MISSING")
        for outcome in ("FAILED", "COMPLETE", "NOT_REQUESTED"):
            r = self.report(*full(), stage("RECOVERY_OUTCOME", reported_outcome=outcome))
            self.assertEqual(r["stages"]["RECOVERY_OUTCOME"]["reported_outcome"], outcome)
            self.assertIs(r["recovery_verified"], False)

    def test_context_fields_missing_not_defaulted(self):
        ctx = replace(CONTEXT, controller_profile_sha256_hex=None, conditions_ref=None,
                      method_ref=None, calibration_ref=None)
        r = self.report(*full(ctx), context=ctx)
        self.assertEqual(len(r["context_gaps"]), 4)
        self.assertEqual(r["review_status"], "INCOMPLETE_OR_INCOMPARABLE_DECLARATIONS")

    def test_mixed_trial_controller_conditions_or_body_refused(self):
        for ctx in (replace(CONTEXT, trial_ref="fixture.other"),
                    replace(CONTEXT, controller_profile_sha256_hex="b"*64),
                    replace(CONTEXT, conditions_ref="fixture.other"),
                    replace(CONTEXT, body=BodyScope("fixture.arm","fixture.rev2")),
                    replace(CONTEXT, method_ref="fixture.other"),
                    replace(CONTEXT, calibration_ref="fixture.other")):
            with self.subTest(ctx=ctx), self.assertRaises(ReviewError):
                self.report(stage("REQUESTED_ACTION", ctx))

    def test_nonfixture_context_or_malformed_digest_refused(self):
        for ctx in (replace(CONTEXT, trial_ref="real.trial"),
                    replace(CONTEXT, controller_profile_sha256_hex="A"*64),
                    replace(CONTEXT, method_ref="real.method")):
            with self.subTest(ctx=ctx), self.assertRaises(ReviewError):
                self.report(context=ctx)

    def test_held_whole_trial_no_observation_parsed(self):
        for state in ("WITHHELD", "REDACTED", "ERASED"):
            with self.subTest(state=state):
                hold = StageClaim(CONTEXT, "TEMPORAL_RELATION", state)
                invalid = observation(OBS_ROLES[0], cal_position_bytes=b"not parsed")
                r = self.report(hold, invalid, stage("ACTION_OUTCOME"))
                self.assertEqual(r["review_status"], "HELD_NO_INSPECTION")
                self.assertEqual(r["stages"][OBS_ROLES[0]]["inspection_status"], "NOT_INSPECTED")
                self.assertIsNone(r["stages"]["ACTION_OUTCOME"]["reported_outcome"])

    def test_unavailable_stages_cannot_carry_reference_or_outcome(self):
        for state in ("MISSING", "UNKNOWN", "WITHHELD", "REDACTED", "ERASED"):
            with self.subTest(state=state), self.assertRaises(ReviewError):
                self.report(stage("ACTION_OUTCOME", availability=state))

    def test_held_observation_cannot_carry_bytes(self):
        with self.assertRaises(ReviewError):
            self.report(observation(OBS_ROLES[0], availability="WITHHELD"))

    def test_ambiguous_stage_or_endpoint_never_selected(self):
        a = stage("REQUESTED_ACTION")
        b = StageClaim(CONTEXT, "REQUESTED_ACTION", "UNKNOWN")
        c = observation(OBS_ROLES[0], cal_position_bytes=b"not parsed")
        self.assertEqual(self.report(a,b,c), self.report(b,c,a))
        self.assertEqual(self.report(a,b,c)["review_status"], "AMBIGUOUS_DECLARATIONS")
        self.assertEqual(self.report(c,c)["review_status"], "AMBIGUOUS_DECLARATIONS")

    def test_stage_aliases_distinguished_and_block_inspection(self):
        a = stage("REQUESTED_ACTION")
        for change, flag in (({"record_ref": a.record_ref}, "stage_ref_reused"),
                             ({"declared_raw_sha256_hex": a.declared_raw_sha256_hex}, "declared_stage_digest_reused")):
            with self.subTest(flag=flag):
                r = self.report(a, stage("ACCEPTED_ACTION", **change),
                                observation(OBS_ROLES[0], cal_position_bytes=b"not parsed"))
                self.assertIs(r["stage_reuse_diagnostics"][flag], True)
                self.assertEqual(r["review_status"], "REVIEW_DECLARATION_CONFLICT_OR_REUSE")

    def test_same_cal_record_and_evidence_aliases_flagged(self):
        a = observation(OBS_ROLES[0])
        b = observation(OBS_ROLES[1], cal_position_bytes=a.link.cal_position_bytes)
        r = self.report(a,b)
        self.assertIs(r["observation_pair"]["cal_record_digest_reused"], True)
        self.assertIs(r["observation_pair"]["cal_evidence_id_overlap"], True)
        self.assertEqual(r["review_status"], "REVIEW_DECLARATION_CONFLICT_OR_REUSE")

    def test_shared_ri_ref_metadata_not_independent(self):
        raw = encoded(ri())
        r = self.report(observation(OBS_ROLES[0], ri_reference_bytes=raw),
                        observation(OBS_ROLES[1], ri_reference_bytes=raw))
        for flag in ("ri_observation_id_reused", "ri_payload_digest_reused", "ri_reference_digest_reused"):
            self.assertIs(r["observation_pair"][flag], True)

    def test_different_ri_ids_same_payload_not_independent(self):
        first = ri()
        second = dict(first, observation_id="obs_" + "f"*32)
        r = self.report(observation(OBS_ROLES[0], ri_reference_bytes=encoded(first)),
                        observation(OBS_ROLES[1], ri_reference_bytes=encoded(second)))
        self.assertIs(r["observation_pair"]["ri_observation_id_reused"], False)
        self.assertIs(r["observation_pair"]["ri_payload_digest_reused"], True)

    def test_zero_is_value_null_is_not_zero(self):
        r = self.report(*full())
        self.assertEqual(r["stages"][OBS_ROLES[0]]["observation_summary"]["position_lane"], "VALUE_CLAIM")
        after = observation(OBS_ROLES[1], cal_position_bytes=cal(position_rad=None, evidence_ids=["fixture.after"]))
        r = self.report(*alter(full(), OBS_ROLES[1], after))
        self.assertEqual(r["observation_pair"]["position_claim_pair"], "NOT_ESTABLISHED")
        self.assertEqual(r["review_status"], "INCOMPLETE_OR_INCOMPARABLE_DECLARATIONS")

    def test_ri_metadata_only_never_position_pair(self):
        after = observation(OBS_ROLES[1], cal_position_bytes=None, ri_reference_bytes=encoded(ri()))
        r = self.report(*alter(full(), OBS_ROLES[1], after))
        self.assertEqual(r["stages"][OBS_ROLES[1]]["observation_summary"]["ri_lane"], "UNBOUND_METADATA")
        self.assertEqual(r["observation_pair"]["position_claim_pair"], "NOT_ESTABLISHED")

    def test_u64_declared_ticks_not_float_rounded(self):
        r = self.report(*full())
        self.assertEqual(r["observation_pair"]["declared_tick_relation"], "INCREASING_TICKS_SAME_BOOT_LABEL")

    def test_missing_reversed_equal_and_different_boot_ticks(self):
        cases = (
            ({"observed_at_monotonic_ns":None}, "MISSING_TICK"),
            ({"observed_at_monotonic_ns":2**64-2}, "NONINCREASING_TICKS_SAME_BOOT_LABEL"),
            ({"observed_at_monotonic_ns":0}, "NONINCREASING_TICKS_SAME_BOOT_LABEL"),
            ({"boot_id":"fixture.other.boot"}, "DIFFERENT_BOOT_LABELS"),
        )
        for changes, expected in cases:
            with self.subTest(changes=changes):
                raw = cal(evidence_ids=["fixture.after"], **changes)
                r = self.report(*alter(full(), OBS_ROLES[1], observation(OBS_ROLES[1], cal_position_bytes=raw)))
                self.assertEqual(r["observation_pair"]["declared_tick_relation"], expected)
                self.assertEqual(r["review_status"], "INCOMPLETE_OR_INCOMPARABLE_DECLARATIONS")

    def test_reference_kind_label_difference_or_unknown_not_comparable(self):
        for kind, expected in (("relative_only","DIFFERENT_LABELS"),("unknown","UNKNOWN")):
            raw = cal(reference_kind=kind, evidence_ids=["fixture.after"])
            r = self.report(*alter(full(), OBS_ROLES[1], observation(OBS_ROLES[1], cal_position_bytes=raw)))
            self.assertEqual(r["observation_pair"]["reference_kind_relation"], expected)
            self.assertEqual(r["review_status"], "INCOMPLETE_OR_INCOMPARABLE_DECLARATIONS")

    def test_empty_evidence_id_list_cannot_complete_shape(self):
        raw = cal(evidence_ids=[])
        r = self.report(*alter(full(), OBS_ROLES[1], observation(OBS_ROLES[1], cal_position_bytes=raw)))
        self.assertIs(r["observation_pair"]["both_cal_evidence_id_lists_nonempty"], False)
        self.assertEqual(r["review_status"], "INCOMPLETE_OR_INCOMPARABLE_DECLARATIONS")

    def test_unknown_boot_labels_are_not_a_clock_relation(self):
        before = observation(OBS_ROLES[0], cal_position_bytes=cal(
            boot_id="unknown", evidence_ids=["fixture.before"], observed_at_monotonic_ns=1))
        after = observation(OBS_ROLES[1], cal_position_bytes=cal(
            boot_id="unknown", evidence_ids=["fixture.after"], observed_at_monotonic_ns=2))
        r = self.report(*alter(alter(full(), OBS_ROLES[0], before), OBS_ROLES[1], after))
        self.assertEqual(r["observation_pair"]["declared_tick_relation"], "UNKNOWN_BOOT_LABEL")
        self.assertEqual(r["review_status"], "INCOMPLETE_OR_INCOMPARABLE_DECLARATIONS")

    def test_stage_digest_reuse_of_actual_observation_bytes_flagged(self):
        item = observation(OBS_ROLES[0])
        digest = hashlib.sha256(item.link.cal_position_bytes).hexdigest()
        r = self.report(*alter(full(), "REQUESTED_ACTION",
                               stage("REQUESTED_ACTION", declared_raw_sha256_hex=digest)))
        self.assertIs(r["declared_stage_digest_matches_observation_digest"], True)
        self.assertEqual(r["review_status"], "REVIEW_DECLARATION_CONFLICT_OR_REUSE")

    def test_ri_payload_digest_not_a_second_independent_stage(self):
        ref = ri()
        obs = observation(OBS_ROLES[0], ri_reference_bytes=encoded(ref))
        r = self.report(obs, stage("REALIZED_ACTION", declared_raw_sha256_hex=ref["payload_sha256_hex"]))
        self.assertIs(r["declared_stage_digest_matches_observation_digest"], True)
        self.assertEqual(r["review_status"], "REVIEW_DECLARATION_CONFLICT_OR_REUSE")

    def test_real_owner_schema_rejection_propagates(self):
        with self.assertRaises(ReviewError):
            self.report(observation(OBS_ROLES[0], cal_position_bytes=cal(position_rad=True)))
        with self.assertRaises(ReviewError):
            self.report(observation(OBS_ROLES[0], ri_reference_bytes=encoded(dict(ri(), source_verified=True))))

    def test_foreign_endpoint_preflight_even_when_held(self):
        with self.assertRaises(ReviewError):
            self.report(StageClaim(CONTEXT, "REQUESTED_ACTION", "ERASED"),
                        observation(OBS_ROLES[0], frame_ref="foreign"))

    def test_unknown_roles_invalid_outcomes_and_reference_format(self):
        for claim in (stage("OTHER"), stage("REQUESTED_ACTION", reported_outcome="COMPLETE"),
                      stage("ACTION_OUTCOME", reported_outcome="SUCCESS"),
                      stage("REQUESTED_ACTION", record_ref="real.ref"),
                      stage("REQUESTED_ACTION", declared_raw_sha256_hex="x")):
            with self.subTest(claim=claim), self.assertRaises(ReviewError):
                self.report(claim)

    def test_slot_exclusion_and_unknown_applicability(self):
        for kind, expected in (("NOT_APPLICABLE","OUTSIDE_DECLARED_SLOT"), ("UNKNOWN","APPLICABILITY_UNKNOWN")):
            ctx = replace(CONTEXT, slot=replace(SLOT, applicability=kind))
            self.assertEqual(self.report(context=ctx)["review_status"], expected)
            with self.assertRaises(ReviewError):
                self.report(stage("REQUESTED_ACTION", ctx), context=ctx)

    def test_bounds_and_exact_owner_schema_pin(self):
        with self.assertRaises(ReviewError):
            self.report(*([stage("REQUESTED_ACTION")]*33))
        with self.assertRaises(ReviewError):
            self.report(observation(OBS_ROLES[0], cal_position_bytes=b"x"*4097))
        with self.assertRaises(ReviewError):
            ResponseEvidenceReviewer(cal_schema_bytes=CAL_SCHEMA+b" ", ri_schema_bytes=RI_SCHEMA)

    def test_actual_reviewer_reused_no_second_parser(self):
        original = self.reviewer._fixture.review
        with patch.object(self.reviewer._fixture, "review", wraps=original) as review:
            self.report(*full())
            self.assertEqual(review.call_count, 3)
        with patch.object(FixtureReviewer, "review", autospec=True, side_effect=ReviewError("refused")):
            with self.assertRaises(ReviewError):
                self.report(*full())

    def test_no_values_or_evidence_identifiers_or_action_api(self):
        raw = cal(position_rad=0.87654321, evidence_ids=["fixture.unique.evidence.marker"])
        r = self.report(stage("REQUESTED_ACTION", record_ref="fixture.unique.stage.marker"),
                        observation(OBS_ROLES[0], cal_position_bytes=raw))
        text = json.dumps(r)
        for token in ("0.87654321", "fixture.unique.evidence.marker", "fixture.unique.stage.marker",
                      "requested_delta", "observed_delta", "gain", "confidence_probability",
                      "prearm_ready", "arm_allowed", "--execute"):
            self.assertNotIn(token, text)

    def test_order_invariant_detached_results(self):
        claims = full()
        one, two = self.report(*claims), self.report(*reversed(claims))
        self.assertEqual(one, two)
        one["stages"][OBS_ROLES[0]]["availability_claims"].clear()
        one["observation_pair"]["independence_verified"] = True
        self.assertEqual(self.report(*claims), two)


if __name__ == "__main__":
    unittest.main()

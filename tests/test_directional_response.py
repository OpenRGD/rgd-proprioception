"""Independent exact-answer fixture cases; no historical physical numeric data."""
from dataclasses import replace
from decimal import Decimal
from fractions import Fraction
import json
import unittest

from rgd_proprioception.body_state import BodyScope, ReviewError
from rgd_proprioception.directional_response import (
    SyntheticTrial, analyze_directional_fixture, REFERENCE_ASSUMPTION, MAX_TRIALS,
)
from rgd_proprioception.response_evidence import StageClaim
from test_response_evidence import CONTEXT, stage


def trial(name, realized="0.4", after="0.2", **changes):
    ctx = replace(CONTEXT, trial_ref="fixture." + name)
    item = SyntheticTrial(ctx, "0.6", realized, "0", after, "COMPLETE")
    return replace(item, **changes)


class DirectionalResponseTests(unittest.TestCase):
    def report(self, *rows, context=CONTEXT, magnitude="0.4", baseline="0", threshold=None):
        result = analyze_directional_fixture(context, rows,
            reference_assumption=REFERENCE_ASSUMPTION, magnitude_rad=magnitude,
            baseline_rad=baseline, minimum_abs_response_rad=threshold)
        self.assertEqual(result["mode"], "SYNTHETIC_ARITHMETIC_ONLY")
        self.assertEqual(result["number_encoding"], "EXACT_RATIONAL_STRING")
        self.assertEqual(result["realized_input_semantics"],
                         "SYNTHETIC_APPLIED_REFERENCE_INCREMENT_NOT_MEASURED_OUTPUT")
        self.assertEqual(result["physical_execution"], "HOLD")
        self.assertEqual(result["behavioral_knowledge"], "UNKNOWN")
        self.assertEqual(result["freshness"], "UNKNOWN")
        for field in ("response_analysis_qualified", "source_access_verified",
                      "physical_identity_verified", "body_binding_verified",
                      "controller_applicability_verified", "realized_action_verified",
                      "time_qualified", "independence_verified", "uncertainty_qualified",
                      "recovery_verified", "grants_actuation", "grants_operation_authorization",
                      "may_arm_runtime"):
            self.assertIs(result[field], False)
        self.assertEqual(result["trial_count"], len(rows))
        self.assertEqual(sum(result["inclusion_counts"].values()), len(rows))
        self.assertEqual(sum(result["action_outcome_counts"].values()), len(rows))
        self.assertEqual(sum(result["recovery_outcome_counts"].values()), len(rows))
        self.assertEqual(result["included_trial_count"] + result["excluded_trial_count"], len(rows))
        self.assertEqual(sum(x["included_trials"] for x in result["directions"].values()),
                         result["included_trial_count"])
        return result

    def test_exact_directional_median_mad_and_asymmetry(self):
        r = self.report(trial("a", after="0.2"), trial("b", after="0.4"), trial("c", after="0.6"),
                        trial("d", "-0.4", "-0.2"), trial("e", "-0.4", "-0.3"))
        self.assertEqual(r["directions"]["POSITIVE"]["gain"],
                         {"n":3,"median":"1","mad":"1/2","min":"1/2","max":"3/2"})
        self.assertEqual(r["directions"]["NEGATIVE"]["gain"],
                         {"n":2,"median":"5/8","mad":"1/8","min":"1/2","max":"3/4"})
        self.assertEqual(r["directional_comparison"]["positive_minus_negative_median_gain"], "3/8")
        self.assertEqual(r["directional_comparison"]["absolute_median_gain_difference"], "3/8")
        self.assertIs(r["directional_comparison"]["both_directions_represented"], True)

    def test_gain_uses_realized_not_requested(self):
        r = self.report(trial("a", requested_delta_rad="0.8"))
        self.assertEqual(r["rows"][0]["response_gain"], "1/2")
        self.assertEqual(r["rows"][0]["requested_realized_relation"], "DIFFERENT")
        self.assertEqual(r["directions"]["POSITIVE"]["gain"]["median"], "1/2")

    def test_direction_uses_realized_not_requested(self):
        r = self.report(trial("a", "-0.4", "-0.2"))
        self.assertEqual(r["rows"][0]["direction"], "NEGATIVE")
        self.assertEqual(r["rows"][0]["alignment"], "SAME_SIGN")

    def test_requested_unknown_does_not_invent_realized(self):
        r = self.report(trial("a", requested_delta_rad=None))
        self.assertEqual(r["rows"][0]["requested_realized_relation"], "REQUEST_UNKNOWN")
        self.assertEqual(r["rows"][0]["response_gain"], "1/2")
        r = self.report(trial("b", realized=None))
        self.assertEqual(r["rows"][0]["inclusion_status"], "REALIZED_INPUT_MISSING")
        self.assertIsNone(r["rows"][0]["response_gain"])

    def test_zero_realized_input_never_divided(self):
        r = self.report(trial("a", "0", "0.2"))
        self.assertEqual(r["rows"][0]["direction"], "ZERO_INPUT")
        self.assertEqual(r["rows"][0]["inclusion_status"], "ZERO_REALIZED_INPUT")
        self.assertIsNone(r["rows"][0]["response_gain"])

    def test_exact_zero_response_distinct_from_missing(self):
        r = self.report(trial("a", after="0"), trial("b", after=None))
        self.assertEqual(r["rows"][0]["amplitude_class"], "EXACT_ZERO")
        self.assertEqual(r["rows"][0]["response_gain"], "0")
        self.assertEqual(r["rows"][1]["inclusion_status"], "OBSERVATION_MISSING")
        self.assertIsNone(r["rows"][1]["response_gain"])

    def test_nonzero_below_threshold_not_zero_or_deadband(self):
        r = self.report(trial("a", after="0.01"), threshold="0.05")
        self.assertEqual(r["rows"][0]["response_gain"], "1/40")
        self.assertEqual(r["rows"][0]["amplitude_class"], "NONZERO_BELOW_FIXTURE_THRESHOLD")
        self.assertNotIn("deadband", json.dumps(r))

    def test_no_default_threshold_and_exact_threshold_boundary(self):
        r = self.report(trial("a", after="0.000000000001"))
        self.assertEqual(r["rows"][0]["amplitude_class"], "NONZERO_THRESHOLD_UNSPECIFIED")
        self.assertEqual(r["rows"][0]["response_gain"], "1/400000000000")
        r = self.report(trial("a", after="0.05"), threshold="0.05")
        self.assertEqual(r["rows"][0]["amplitude_class"], "NONZERO_AT_OR_ABOVE_FIXTURE_THRESHOLD")

    def test_opposite_sign_preserved_even_if_small(self):
        r = self.report(trial("a", after="-0.01"), trial("b", "-0.4", "0.2"), threshold="0.05")
        self.assertEqual(r["rows"][0]["response_gain"], "-1/40")
        self.assertEqual(r["rows"][0]["alignment"], "OPPOSITE_SIGN")
        self.assertEqual(r["rows"][0]["amplitude_class"], "NONZERO_BELOW_FIXTURE_THRESHOLD")
        self.assertEqual(r["rows"][1]["response_gain"], "-1/2")

    def test_empty_and_singleton_dispersion_unavailable(self):
        r = self.report()
        self.assertEqual(r["directions"]["POSITIVE"]["gain"],
                         {"n":0,"median":None,"mad":None,"min":None,"max":None})
        r = self.report(trial("a"))
        self.assertEqual(r["directions"]["POSITIVE"]["gain"]["median"], "1/2")
        self.assertIsNone(r["directions"]["POSITIVE"]["gain"]["mad"])
        self.assertIsNone(r["directional_comparison"]["absolute_median_gain_difference"])

    def test_repeated_values_zero_mad_not_certainty(self):
        r = self.report(trial("a"), trial("b"))
        self.assertEqual(r["directions"]["POSITIVE"]["gain"]["mad"], "0")
        self.assertIs(r["independence_verified"], False)
        self.assertIs(r["uncertainty_qualified"], False)

    def test_both_directions_singletons_are_descriptive_only(self):
        r = self.report(trial("a", after="0.2"), trial("b", "-0.4", "-0.3"))
        self.assertEqual(r["directional_comparison"]["positive_minus_negative_median_gain"], "-1/4")
        self.assertEqual(r["directional_comparison"]["absolute_median_gain_difference"], "1/4")
        self.assertIsNone(r["directions"]["NEGATIVE"]["gain"]["mad"])

    def test_magnitude_mismatch_never_mixed(self):
        r = self.report(trial("a"), trial("b", "0.400000000001"))
        self.assertEqual(r["included_trial_count"], 1)
        self.assertEqual(r["rows"][1]["inclusion_status"], "REALIZED_MAGNITUDE_MISMATCH")

    def test_baseline_mismatch_never_mixed(self):
        r = self.report(trial("a"), trial("b", position_before_rad="0.000000000001"))
        self.assertEqual(r["included_trial_count"], 1)
        self.assertEqual(r["rows"][1]["inclusion_status"], "BASELINE_MISMATCH")
        r = self.report(trial("c", after="1.2", position_before_rad="1"), baseline="1")
        self.assertEqual(r["rows"][0]["response_delta_rad"], "1/5")

    def test_exact_numeric_equality_not_string_grouping(self):
        r = self.report(trial("a", "0.400", position_before_rad="-0.0"), magnitude="0.40", baseline="0.000")
        self.assertEqual(r["included_trial_count"], 1)

    def test_noncomplete_outcomes_preserved_not_zero(self):
        r = self.report(*(trial(str(i), outcome=outcome, realized=None if outcome=="REJECTED" else "0.4")
                          for i,outcome in enumerate(("INCOMPLETE","ABORTED","FAILED","REJECTED","UNKNOWN"))))
        self.assertEqual(r["included_trial_count"], 0)
        self.assertEqual(r["inclusion_counts"], {"NONCOMPLETE_ACTION_OUTCOME": 5})
        self.assertTrue(all(row["response_gain"] is None for row in r["rows"]))

    def test_rejected_nonzero_realization_conflict_refused(self):
        with self.assertRaises(ReviewError):
            self.report(trial("a", outcome="REJECTED"))

    def test_signed_and_absolute_return_errors_distinct(self):
        r = self.report(trial("a", recovery_outcome="COMPLETE", position_after_recovery_rad="0.1"),
                        trial("b", recovery_outcome="COMPLETE", position_after_recovery_rad="-0.1"))
        g = r["directions"]["POSITIVE"]
        self.assertEqual(g["signed_return_error_rad"]["median"], "0")
        self.assertEqual(g["signed_return_error_rad"]["mad"], "1/10")
        self.assertEqual(g["absolute_return_error_rad"]["median"], "1/10")

    def test_recovery_status_independent_of_main_response(self):
        rows = (trial("a"), trial("b", recovery_outcome="NOT_REQUESTED"),
                trial("c", recovery_outcome="FAILED", position_after_recovery_rad="0"),
                trial("d", recovery_outcome="COMPLETE"),
                trial("e", recovery_outcome="COMPLETE", position_after_recovery_rad="0"))
        r = self.report(*rows)
        self.assertEqual(r["included_trial_count"], 5)
        self.assertEqual([x["recovery_status"] for x in r["rows"]],
                         ["RECOVERY_OUTCOME_MISSING","RECOVERY_NOT_REQUESTED","RECOVERY_NOT_COMPLETE",
                          "RECOVERY_OBSERVATION_MISSING","RETURN_ERROR_DESCRIPTIVE"])
        self.assertEqual(r["directions"]["POSITIVE"]["signed_return_error_rad"]["n"], 1)
        self.assertEqual(r["rows"][-1]["return_error_rad"], "0")

    def test_recovery_requires_main_included(self):
        r = self.report(trial("a", outcome="ABORTED", recovery_outcome="COMPLETE",
                              position_after_recovery_rad="0"))
        self.assertEqual(r["rows"][0]["recovery_status"], "MAIN_TRIAL_NOT_INCLUDED")
        self.assertIsNone(r["rows"][0]["return_error_rad"])

    def test_recovery_endpoint_without_attempt_refused(self):
        for state in (None, "NOT_REQUESTED"):
            with self.subTest(state=state), self.assertRaises(ReviewError):
                self.report(trial("a", recovery_outcome=state, position_after_recovery_rad="0"))

    def test_exact_rational_not_rounded_or_clamped(self):
        r = self.report(trial("a", "0.3", "1"), magnitude="0.3")
        self.assertEqual(r["rows"][0]["response_gain"], "10/3")
        r = self.report(trial("a", "0.000000000001", "0.1"), magnitude="0.000000000001")
        self.assertEqual(r["rows"][0]["response_gain"], "100000000000")

    def test_incomplete_condition_refused(self):
        for key in ("controller_profile_sha256_hex", "conditions_ref", "method_ref", "calibration_ref"):
            with self.subTest(key=key), self.assertRaises(ReviewError):
                self.report(context=replace(CONTEXT, **{key:None}))

    def test_mixed_context_refused_not_pooled(self):
        for changes in ({"body": BodyScope("fixture.arm","fixture.rev2")},
                        {"slot": replace(CONTEXT.slot, frame_ref="frame.other")},
                        {"controller_profile_sha256_hex":"b"*64},
                        {"conditions_ref":"fixture.other"}, {"method_ref":"fixture.other"},
                        {"calibration_ref":"fixture.other"}):
            item = trial("a")
            with self.subTest(changes=changes), self.assertRaises(ReviewError):
                self.report(replace(item, context=replace(item.context, **changes)))

    def test_excluded_unknown_or_nonfixture_scope_refused(self):
        for ctx in (replace(CONTEXT, body=BodyScope("robot.real","fixture.rev")),
                    replace(CONTEXT, slot=replace(CONTEXT.slot, applicability="UNKNOWN")),
                    replace(CONTEXT, slot=replace(CONTEXT.slot, applicability="NOT_APPLICABLE"))):
            with self.subTest(ctx=ctx), self.assertRaises(ReviewError):
                self.report(context=ctx)

    def test_common_coordinate_assumption_mandatory(self):
        for assumption in (None, "VERIFIED_PHYSICAL", "rad"):
            with self.subTest(assumption=assumption), self.assertRaises(ReviewError):
                analyze_directional_fixture(CONTEXT, (), reference_assumption=assumption,
                                            magnitude_rad="0.4", baseline_rad="0")

    def test_invalid_decimal_and_nonfinite_refused(self):
        for value in (True, 1, 0.4, Decimal("0.4"), Fraction(1,2), "NaN", "Infinity",
                      "1e-3", "1/2", " 0.4", "+0.4", "00.4", "1.0000000000001", "1234567890123"):
            with self.subTest(value=value), self.assertRaises(ReviewError):
                self.report(trial("a", after=value))

    def test_positive_magnitude_and_optional_threshold(self):
        for value in ("0", "-0.1", None, True):
            with self.subTest(value=value), self.assertRaises(ReviewError):
                self.report(magnitude=value)
        for value in ("0", "-0.1", True):
            with self.subTest(value=value), self.assertRaises(ReviewError):
                self.report(threshold=value)

    def test_outcome_labels_checked(self):
        for changes in ({"outcome":"SUCCESS"},{"outcome":True},{"recovery_outcome":"SUCCESS"}):
            with self.subTest(changes=changes), self.assertRaises(ReviewError):
                self.report(trial("a", **changes))

    def test_duplicate_trial_id_refused_not_counted(self):
        with self.assertRaises(ReviewError):
            self.report(trial("a"), trial("a", after="0.3"))

    def test_bounded_collection_and_no_evidence_declaration_conversion(self):
        with self.assertRaises(ReviewError):
            self.report(*(trial(str(i)) for i in range(MAX_TRIALS+1)))
        r = self.report(*(trial(str(i)) for i in range(MAX_TRIALS)))
        self.assertEqual(r["included_trial_count"], MAX_TRIALS)
        for item in (stage("REALIZED_ACTION"), {"review_status":"DECLARED_TRIAL_METADATA_COMPLETE_NOT_QUALIFIED"}):
            with self.subTest(item=type(item)), self.assertRaises(ReviewError):
                self.report(item)

    def test_order_invariant_detached_output(self):
        rows = (trial("b","-0.4","-0.2"),trial("a"))
        one, two = self.report(*rows), self.report(*reversed(rows))
        self.assertEqual(one, two)
        one["directions"]["POSITIVE"]["gain"]["median"] = "999"
        one["rows"].clear()
        self.assertEqual(self.report(*rows), two)

    def test_no_confidence_score_parameter_or_readiness_claim(self):
        r = self.report(trial("a"))
        text = json.dumps(r)
        for token in ("confidence_probability","repeatability_score","possible_hysteresis",
                      "safe_envelope","prearm_ready","arm_allowed","calibrated_gain"):
            self.assertNotIn(token, text)


if __name__ == "__main__":
    unittest.main()

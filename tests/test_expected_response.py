"""Frozen endpoint model and held-out comparison, synthetic only."""
from dataclasses import replace
from fractions import Fraction
import unittest

from rgd_proprioception.body_state import BodyScope, JointSlot, ReviewError
from rgd_proprioception.response_evidence import TrialContext
from rgd_proprioception.conditional_response import ConditionCohort
from rgd_proprioception.directional_response import REFERENCE_ASSUMPTION, SyntheticTrial
from rgd_proprioception.expected_response import (
    DirectionEstimate, PredictionQuery, fit_expected_response,
    predict_expected_response, evaluate_expected_response,
)

CTX = TrialContext(BodyScope("fixture.body", "fixture.rev1"),
                   JointSlot("joint.a", "coordinate.a", "frame.a", "APPLICABLE"),
                   "fixture.anchor", "a"*64, "fixture.condition",
                   "fixture.method", "fixture.cal")


def row(name, after="0.2", realized="0.4", before="0", outcome="COMPLETE",
        requested="0.9", **changes):
    return replace(SyntheticTrial(replace(CTX, trial_ref="fixture.row."+name),
                                  requested, realized, before, after, outcome),
                   **changes)


def cohort(name, *rows):
    return ConditionCohort("fixture.cohort."+name, CTX, "fixture.pose", "fixture.load",
                           "0.4", "0", rows)


def training():
    return cohort("train", row("a","0.1"), row("b","0.3"),
                  row("c","-0.1","-0.4"), row("d","-0.5","-0.4"))


def fit(c=None):
    return fit_expected_response(training() if c is None else c,
                                 reference_assumption=REFERENCE_ASSUMPTION)


def query(name="q", realized="0.4", before="0", **changes):
    return replace(PredictionQuery(replace(CTX, trial_ref="fixture.row."+name),
                                  "fixture.pose", "fixture.load", realized, before),
                   **changes)


class ExpectedResponseTests(unittest.TestCase):
    def test_exact_directional_estimates(self):
        m = fit()
        self.assertEqual(m.estimates, (DirectionEstimate("POSITIVE",2,"1/5"),
                                       DirectionEstimate("NEGATIVE",2,"-3/10")))

    def test_input_only_prediction_and_sign(self):
        m = fit()
        a = predict_expected_response(m, query())
        b = predict_expected_response(m, query(realized="-0.4"))
        self.assertEqual(a["expected_delta_rad"],"1/5")
        self.assertEqual(b["expected_delta_rad"],"-3/10")
        self.assertEqual(a["prediction_status"],"PREDICTED_SYNTHETIC")

    def test_residual_signed_and_absolute(self):
        r = evaluate_expected_response(fit(), cohort("test",row("t","0.16")))
        a = r["rows"][0]
        self.assertEqual(a["observed_delta_rad"],"4/25")
        self.assertEqual(a["residual_rad"],"-1/25")
        self.assertEqual(a["absolute_residual_rad"],"1/25")
        self.assertEqual(r["compared_trial_count"],1)

    def test_negative_residual_uses_observed_minus_expected(self):
        r = evaluate_expected_response(fit(),cohort("test",row("t","-0.2","-0.4")))
        self.assertEqual(r["rows"][0]["residual_rad"],"1/10")
        self.assertEqual(r["directions"]["NEGATIVE"]["signed_residual_rad"]["median"],"1/10")

    def test_zero_response_not_missing(self):
        r = evaluate_expected_response(fit(),cohort("test",row("t","0")))
        self.assertEqual(r["rows"][0]["observed_delta_rad"],"0")
        self.assertEqual(r["rows"][0]["residual_rad"],"-1/5")

    def test_zero_prediction_not_missing(self):
        m = fit(cohort("train",row("a","0"),row("b","0")))
        r = evaluate_expected_response(m,cohort("test",row("t","0")))
        self.assertEqual(r["rows"][0]["residual_rad"],"0")
        self.assertEqual(r["compared_trial_count"],1)

    def test_empty_and_singleton_abstention(self):
        for c in (cohort("train"),cohort("train",row("a"))):
            with self.subTest(c=c):
                p = predict_expected_response(fit(c),query())
                self.assertEqual(p["prediction_status"],"INSUFFICIENT_TRAINING_ROWS")
                self.assertIsNone(p["expected_delta_rad"])

    def test_no_opposite_direction_borrowing(self):
        m = fit(cohort("train",row("a"),row("b")))
        p = predict_expected_response(m,query(realized="-0.4"))
        self.assertEqual(p["prediction_status"],"INSUFFICIENT_TRAINING_ROWS")

    def test_training_exclusions_not_support(self):
        m = fit(cohort("train",row("a"),row("b",outcome="FAILED"),
                       row("c",after=None),row("d",realized="0.5")))
        self.assertEqual(m.estimates[0].included_count,1)
        self.assertIsNone(m.estimates[0].expected_delta_rad)

    def test_no_requested_input_fallback(self):
        p = predict_expected_response(fit(),query(realized=None))
        self.assertEqual(p["prediction_status"],"REALIZED_INPUT_MISSING")
        r = evaluate_expected_response(fit(),cohort("test",row("t",realized=None)))
        self.assertIsNone(r["rows"][0]["residual_rad"])

    def test_zero_input_abstention(self):
        self.assertEqual(predict_expected_response(fit(),query(realized="0"))
                         ["prediction_status"],"ZERO_REALIZED_INPUT")

    def test_magnitude_outside_domain(self):
        for value in ("0.399","0.401","0.8"):
            with self.subTest(value=value):
                self.assertEqual(predict_expected_response(fit(),query(realized=value))
                                 ["prediction_status"],"OUTSIDE_DECLARED_MAGNITUDE")

    def test_baseline_outside_or_missing(self):
        for value, expected in (("0.1","OUTSIDE_DECLARED_BASELINE"),(None,"BASELINE_MISSING")):
            self.assertEqual(predict_expected_response(fit(),query(before=value))
                             ["prediction_status"],expected)

    def test_exact_numeric_alias_matching(self):
        p = predict_expected_response(fit(),query(realized="0.400",before="-0.00"))
        self.assertEqual(p["expected_delta_rad"],"1/5")

    def test_all_context_fields_guarded(self):
        m = fit()
        for change in (
            {"body":BodyScope("fixture.body","fixture.rev2")},
            {"slot":replace(CTX.slot,joint_ref="joint.b")},
            {"slot":replace(CTX.slot,coordinate_ref="coordinate.b")},
            {"slot":replace(CTX.slot,frame_ref="frame.b")},
            {"controller_profile_sha256_hex":"b"*64},
            {"conditions_ref":"fixture.other"},
            {"method_ref":"fixture.other"},
            {"calibration_ref":"fixture.other"},
        ):
            with self.subTest(change=change):
                q = query(context=replace(query().context,**change))
                self.assertEqual(predict_expected_response(m,q)["prediction_status"],
                                 "OUTSIDE_DECLARED_CONTEXT")
        for change in ({"posture_ref":"fixture.other"},{"load_ref":"fixture.other"}):
            self.assertEqual(predict_expected_response(m,query(**change))["prediction_status"],
                             "OUTSIDE_DECLARED_CONTEXT")

    def test_declared_cohort_mismatch_even_if_input_matches(self):
        c = replace(cohort("test",row("t")),magnitude_rad="0.5")
        r = evaluate_expected_response(fit(),c)
        self.assertFalse(r["declared_stratum_match"])
        self.assertEqual(r["rows"][0]["prediction_status"],"OUTSIDE_DECLARED_STRATUM")
        self.assertIsNone(r["rows"][0]["residual_rad"])

    def test_foreign_stratum_does_not_compare_even_valid_observation(self):
        c = replace(cohort("test",row("t")),load_ref="fixture.other")
        r = evaluate_expected_response(fit(),c)
        self.assertEqual(r["rows"][0]["observed_delta_rad"],"1/5")
        self.assertIsNone(r["rows"][0]["residual_rad"])

    def test_missing_after_does_not_change_prediction(self):
        r = evaluate_expected_response(fit(),cohort("test",row("t",after=None)))
        a = r["rows"][0]
        self.assertEqual(a["expected_delta_rad"],"1/5")
        self.assertEqual(a["comparison_status"],"OBSERVATION_NOT_INCLUDED")
        self.assertIsNone(a["residual_rad"])

    def test_noncomplete_outcome_no_residual(self):
        for outcome in ("FAILED","INCOMPLETE","ABORTED","UNKNOWN"):
            r = evaluate_expected_response(fit(),cohort("test",row("t",outcome=outcome)))
            self.assertEqual(r["rows"][0]["expected_delta_rad"],"1/5")
            self.assertIsNone(r["rows"][0]["residual_rad"])

    def test_recovery_independent(self):
        a = row("t",recovery_outcome="FAILED")
        r = evaluate_expected_response(fit(),cohort("test",a))["rows"][0]
        self.assertEqual(r["residual_rad"],"0")
        self.assertEqual(r["recovery_status"],"RECOVERY_NOT_COMPLETE")
        self.assertIsNone(r["return_error_rad"])

    def test_training_ref_reuse_rejected_including_excluded(self):
        m = fit(cohort("train",row("a"),row("b",after=None)))
        for name in ("a","b"):
            with self.assertRaises(ReviewError):
                evaluate_expected_response(m,cohort("test",row(name,"0.9")))
            with self.assertRaises(ReviewError):
                predict_expected_response(m,query(name=name))

    def test_cohort_ref_reuse_rejected(self):
        with self.assertRaises(ReviewError):
            evaluate_expected_response(fit(),cohort("train",row("t")))

    def test_duplicate_held_out_refs_rejected(self):
        with self.assertRaises(ReviewError):
            evaluate_expected_response(fit(),cohort("test",row("t"),row("t")))

    def test_frozen_model_does_not_fit_to_holdout(self):
        m = fit()
        a = evaluate_expected_response(m,cohort("test",row("t","0.1")))
        b = evaluate_expected_response(m,cohort("test",row("t","0.9")))
        self.assertEqual(a["model_ref"],b["model_ref"])
        self.assertEqual(a["training_estimates"],b["training_estimates"])
        self.assertEqual(a["rows"][0]["expected_delta_rad"],b["rows"][0]["expected_delta_rad"])
        self.assertNotEqual(a["held_out_content_sha256"],b["held_out_content_sha256"])

    def test_model_provenance_order_invariant_and_sensitive(self):
        c = training()
        self.assertEqual(fit(c),fit(replace(c,trials=c.trials[::-1])))
        altered = replace(c,trials=(replace(c.trials[0],requested_delta_rad="0.8"),)+c.trials[1:])
        self.assertNotEqual(fit(c).model_ref,fit(altered).model_ref)
        self.assertEqual(fit(c).estimates,fit(altered).estimates)

    def test_forged_model_ref_or_estimate_refused(self):
        m = fit()
        for bad in (replace(m,model_ref="0"*64),
                    replace(m,estimates=(DirectionEstimate("POSITIVE",2,"99"),m.estimates[1]))):
            with self.assertRaises(ReviewError):
                predict_expected_response(bad,query())

    def test_empty_holdout_and_singleton_stats(self):
        r = evaluate_expected_response(fit(),cohort("test"))
        self.assertEqual(r["compared_trial_count"],0)
        self.assertIsNone(r["directions"]["POSITIVE"]["signed_residual_rad"]["median"])
        r = evaluate_expected_response(fit(),cohort("test",row("t")))
        self.assertIsNone(r["directions"]["POSITIVE"]["signed_residual_rad"]["mad"])

    def test_separate_direction_residual_summaries_and_order(self):
        m = fit()
        a,b,c = row("a1","0.1"),row("b1","0.3"),row("c1","-0.4","-0.4")
        r = evaluate_expected_response(m,cohort("test",a,b,c))
        self.assertEqual(r,evaluate_expected_response(m,cohort("test",c,b,a)))
        self.assertEqual(r["directions"]["POSITIVE"]["signed_residual_rad"]["median"],"0")
        self.assertEqual(r["directions"]["POSITIVE"]["absolute_residual_rad"]["median"],"1/10")
        self.assertEqual(r["directions"]["NEGATIVE"]["signed_residual_rad"]["median"],"-1/10")

    def test_flags_never_promote_physical_knowledge_or_authority(self):
        m = fit()
        for r in (predict_expected_response(m,query()),
                  evaluate_expected_response(m,cohort("test",row("t")))):
            self.assertEqual(r["predictive_knowledge"],"UNKNOWN")
            self.assertEqual(r["physical_execution"],"HOLD")
            for flag in ("prediction_qualified","independence_verified","time_qualified",
                         "uncertainty_qualified","grants_actuation","may_arm_runtime",
                         "grants_operation_authorization","source_access_verified",
                         "interpolation_performed","extrapolation_performed"):
                self.assertIs(r[flag],False)

    def test_malformed_queries_and_unqualified_cohorts_refused(self):
        for value in (0.4,True,"NaN","1/2","1e-1"):
            with self.subTest(value=value), self.assertRaises(ReviewError):
                predict_expected_response(fit(),query(realized=value))
        with self.assertRaises(ReviewError):
            fit_expected_response(training(),reference_assumption="physical")
        with self.assertRaises(ReviewError):
            evaluate_expected_response(fit(),cohort("test",*(row(str(i)) for i in range(65))))

    def test_returned_report_is_detached(self):
        m = fit()
        c = cohort("test",row("t"))
        r = evaluate_expected_response(m,c)
        r["rows"][0]["expected_delta_rad"] = "999"
        r["training_estimates"].clear()
        self.assertEqual(evaluate_expected_response(m,c)["rows"][0]["expected_delta_rad"],"1/5")


if __name__ == "__main__":
    unittest.main()

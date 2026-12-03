"""Exact-answer conditional fixture tests; reuse original arithmetic."""
from dataclasses import replace
import unittest
from unittest.mock import patch

from rgd_proprioception.body_state import BodyScope, ReviewError
from rgd_proprioception.conditional_response import (
    ConditionCohort, CohortContrast, analyze_conditional_fixtures,
)
from rgd_proprioception.directional_response import REFERENCE_ASSUMPTION
from test_directional_response import trial
from test_response_evidence import CONTEXT


def cohort(name, *, after="0.2", controller="a"*64, pose="fixture.pose.a",
           load="fixture.load.a", magnitude="0.4", baseline="0",
           empty=False):
    ctx = replace(CONTEXT, trial_ref="fixture.anchor."+name,
                  conditions_ref="fixture.condition."+name,
                  controller_profile_sha256_hex=controller)
    row = trial(name, realized=magnitude, after=after, position_before_rad=baseline)
    row = replace(row, context=replace(ctx, trial_ref="fixture.row."+name))
    return ConditionCohort("fixture.cohort."+name,ctx,pose,load,magnitude,baseline,
                           () if empty else (row,))


def contrast(a,b):
    return CohortContrast(a.cohort_ref,b.cohort_ref)


class ConditionalResponseTests(unittest.TestCase):
    def review(self,*items,contrasts=()):
        result = analyze_conditional_fixtures(items, reference_assumption=REFERENCE_ASSUMPTION,
                                               contrasts=contrasts)
        self.assertEqual(result["mode"],"SYNTHETIC_ARITHMETIC_ONLY")
        self.assertEqual(result["behavioral_knowledge"],"UNKNOWN")
        self.assertEqual(result["physical_execution"],"HOLD")
        for flag in ("pooling_performed","interpolation_performed","causal_attribution_verified",
                     "response_analysis_qualified","grants_actuation","may_arm_runtime",
                     "uncertainty_qualified","source_access_verified"):
            self.assertIs(result[flag],False)
        return result

    def test_exact_conditional_contrast_reuses_directional_math(self):
        a,b = cohort("a"),cohort("b",after="0.4",load="fixture.load.b")
        r = self.review(a,b,contrasts=(contrast(a,b),))
        c = r["contrasts"][0]
        self.assertEqual(c["directions"]["POSITIVE"]["comparison_minus_reference_median_gain"],"1/2")
        self.assertEqual(c["directions"]["POSITIVE"]["reference_n"],1)
        self.assertEqual(c["directions"]["NEGATIVE"]["status"],"UNAVAILABLE")
        self.assertEqual(c["different_declared_fields"],["load_ref","conditions_ref"])
        self.assertEqual(r["declared_trial_count"],2)

    def test_no_automatic_pairwise_contrasts_or_pool(self):
        r = self.review(cohort("a"),cohort("b"),cohort("c"))
        self.assertEqual(r["contrasts"],[])
        self.assertEqual([x["description"]["included_trial_count"] for x in r["cohorts"]],[1,1,1])

    def test_multiple_changed_factors_kept_explicit(self):
        a,b = cohort("a"),cohort("b",controller="b"*64,pose="fixture.pose.b",
                                  load="fixture.load.b",magnitude="0.8",baseline="1",after="1.2")
        c = self.review(a,b,contrasts=(contrast(a,b),))["contrasts"][0]
        self.assertEqual(set(c["different_declared_fields"]),
                         {"posture_ref","load_ref","controller_profile_sha256_hex",
                          "conditions_ref","magnitude_rad","baseline_rad"})
        self.assertIs(c["causal_attribution_verified"],False)

    def test_missing_cohort_response_never_zero(self):
        a,b = cohort("a"),cohort("b",empty=True)
        c = self.review(a,b,contrasts=(contrast(a,b),))["contrasts"][0]
        self.assertIsNone(c["directions"]["POSITIVE"]["comparison_minus_reference_median_gain"])
        self.assertEqual(c["directions"]["POSITIVE"]["comparison_n"],0)

    def test_conflicting_condition_label_rejected(self):
        a,b = cohort("a"),cohort("b",pose="fixture.other")
        with self.assertRaises(ReviewError):
            self.review(a,replace(b,context=replace(b.context,conditions_ref=a.context.conditions_ref),trials=()))

    def test_duplicate_stratum_even_lexical_numeric_alias(self):
        a = cohort("a")
        b = replace(a,cohort_ref="fixture.cohort.b",magnitude_rad="0.400",baseline_rad="-0.0",trials=())
        with self.assertRaises(ReviewError):
            self.review(a,b)

    def test_duplicate_cohort_ref_rejected(self):
        a,b = cohort("a"),cohort("b")
        with self.assertRaises(ReviewError):
            self.review(a,replace(b,cohort_ref=a.cohort_ref))

    def test_trial_id_reuse_across_strata_rejected(self):
        a,b = cohort("a"),cohort("b")
        reused = replace(b.trials[0], context=replace(b.trials[0].context,trial_ref=a.trials[0].context.trial_ref))
        with self.assertRaises(ReviewError):
            self.review(a,replace(b,trials=(reused,)))

    def test_foreign_body_coordinate_method_or_calibration_refused(self):
        a,b = cohort("a"),cohort("b",empty=True)
        for changes in ({"body":BodyScope("fixture.arm","fixture.rev2")},
                        {"slot":replace(b.context.slot,frame_ref="frame.other")},
                        {"method_ref":"fixture.other"},{"calibration_ref":"fixture.other"}):
            with self.subTest(changes=changes), self.assertRaises(ReviewError):
                self.review(a,replace(b,context=replace(b.context,**changes)))

    def test_unknown_self_or_duplicate_contrast_rejected(self):
        a,b = cohort("a"),cohort("b")
        for selected in ((contrast(a,a),),(CohortContrast(a.cohort_ref,"fixture.absent"),),
                         (contrast(a,b),contrast(a,b))):
            with self.subTest(selected=selected), self.assertRaises(ReviewError):
                self.review(a,b,contrasts=selected)

    def test_parent_refusal_propagates(self):
        with patch("rgd_proprioception.conditional_response.analyze_directional_fixture",
                   side_effect=ReviewError("parent refused")) as review:
            with self.assertRaises(ReviewError):
                self.review(cohort("a"))
            review.assert_called_once()

    def test_parent_exact_magnitude_and_baseline_inclusion(self):
        a = cohort("a")
        r = self.review(replace(a,trials=(replace(a.trials[0],realized_input_delta_rad="0.5"),)))
        self.assertEqual(r["cohorts"][0]["description"]["inclusion_counts"],
                         {"REALIZED_MAGNITUDE_MISMATCH":1})

    def test_order_invariant_and_detached(self):
        a,b = cohort("a"),cohort("b")
        one = self.review(a,b,contrasts=(contrast(a,b),contrast(b,a)))
        two = self.review(b,a,contrasts=(contrast(b,a),contrast(a,b)))
        self.assertEqual(one,two)
        one["cohorts"][0]["description"]["rows"].clear()
        self.assertEqual(self.review(a,b,contrasts=(contrast(a,b),contrast(b,a))),two)

    def test_bounds_and_fixture_context(self):
        with self.assertRaises(ReviewError):
            self.review()
        with self.assertRaises(ReviewError):
            self.review(*(cohort(str(i),empty=True) for i in range(17)))
        with self.assertRaises(ReviewError):
            self.review(replace(cohort("a"),posture_ref="real.pose"))
        a = cohort("a")
        with self.assertRaises(ReviewError):
            self.review(replace(a,trials=tuple(a.trials*257)))


if __name__ == "__main__":
    unittest.main()

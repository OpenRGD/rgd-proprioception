"""Matched synthetic pair arithmetic, with explicit missing-data tests."""
from dataclasses import replace
import json
import unittest

from rgd_proprioception.body_state import BodyScope, ReviewError
from rgd_proprioception.coupling import PairContext, PairTrial, MODES, analyze_coupling_fixture
from rgd_proprioception.directional_response import REFERENCE_ASSUMPTION
from test_response_evidence import CONTEXT
from test_knowledge_coverage import other

PAIR = PairContext(CONTEXT, replace(CONTEXT,slot=other("b"),controller_profile_sha256_hex="b"*64),
                   "fixture.pair.review","fixture.pose","fixture.load","fixture.window")

VALUES = {
    "SOLO_A": (("0.4","0"),("0.3","0.1")),
    "SOLO_B": (("0","0.4"),("0.05","0.2")),
    "SEQUENTIAL_A_THEN_B": (("0.4","0.4"),("0.4","0.3")),
    "SEQUENTIAL_B_THEN_A": (("0.4","0.4"),("0.2","0.4")),
    "SIMULTANEOUS": (("0.4","0.4"),("0.2","0.1")),
}


def case(initial_mode,name=None,**changes):
    applied,after = VALUES[initial_mode]
    return replace(PairTrial(PAIR,"fixture."+(name or initial_mode),initial_mode,applied,
                             ("0","0"),after,"COMPLETE"),**changes)


def full():
    return tuple(case(mode) for mode in MODES)


class CouplingTests(unittest.TestCase):
    def review(self,*cases,context=PAIR,desired=("0.4","0.4"),baseline=("0","0")):
        r = analyze_coupling_fixture(context,cases,reference_assumption=REFERENCE_ASSUMPTION,
                                      desired_applied_rad=desired,baseline_rad=baseline)
        self.assertEqual(r["mode"],"SYNTHETIC_ARITHMETIC_ONLY")
        self.assertEqual(r["physical_execution"],"HOLD")
        self.assertEqual(r["behavioral_knowledge"],"UNKNOWN")
        for key in ("topology_verified","mode_timing_verified","time_qualified","independence_verified",
                    "causal_attribution_verified","uncertainty_qualified","response_analysis_qualified",
                    "realized_action_verified","recovery_verified","source_access_verified",
                    "grants_actuation","grants_operation_authorization","may_arm_runtime"):
            self.assertIs(r[key],False)
        self.assertEqual(r["declared_trials"],len(cases))
        self.assertEqual(r["included_trials"]+r["excluded_trials"],len(cases))
        self.assertEqual(sum(m["declared_trials"] for m in r["modes"].values()),len(cases))
        return r

    def test_exact_matched_mode_contrasts(self):
        r = self.review(*full())
        self.assertEqual(r["comparison_status"],"ALL_MODES_REPRESENTED_DESCRIPTIVE_ONLY")
        self.assertEqual(r["joint_order"],["joint.a","joint.b"])
        a,b = (r["per_joint_contrasts"][x] for x in r["joint_order"])
        self.assertEqual(a["simultaneous_minus_sum_of_solo_medians"]["delta_rad"],"-3/20")
        self.assertEqual(b["simultaneous_minus_sum_of_solo_medians"]["delta_rad"],"-1/5")
        self.assertEqual(a["sequential_ab_minus_ba"]["delta_rad"],"1/5")
        self.assertEqual(b["sequential_ab_minus_ba"]["delta_rad"],"-1/10")
        self.assertEqual(a["simultaneous_minus_mean_of_ordered_sequential_medians"]["delta_rad"],"-1/10")
        self.assertEqual(b["simultaneous_minus_mean_of_ordered_sequential_medians"]["delta_rad"],"-1/4")

    def test_passive_joint_drift_not_gain(self):
        r = self.review(case("SOLO_A"),case("SOLO_B"))
        self.assertEqual(r["non_target_drift_within_pair"]["SOLO_A"]["signed_rad"]["median"],"1/10")
        self.assertEqual(r["non_target_drift_within_pair"]["SOLO_B"]["signed_rad"]["median"],"1/20")
        self.assertIsNone(r["modes"]["SOLO_A"]["axes"]["joint.b"]["active_joint_gain"]["median"])
        self.assertEqual(r["non_target_outside_pair"],"NOT_EVALUATED")

    def test_missing_modes_no_zero_effect(self):
        r = self.review(case("SIMULTANEOUS"))
        self.assertEqual(r["comparison_status"],"PARTIAL_OR_EMPTY")
        self.assertEqual(len(r["missing_or_unrepresented_modes"]),4)
        for contrast in r["per_joint_contrasts"]["joint.a"].values():
            self.assertEqual(contrast,{"status":"UNAVAILABLE","delta_rad":None})

    def test_partial_contrast_only_when_its_requisites_present(self):
        r = self.review(case("SEQUENTIAL_A_THEN_B"),case("SEQUENTIAL_B_THEN_A"))
        a = r["per_joint_contrasts"]["joint.a"]
        self.assertEqual(a["sequential_ab_minus_ba"]["delta_rad"],"1/5")
        self.assertIsNone(a["simultaneous_minus_mean_of_ordered_sequential_medians"]["delta_rad"])
        self.assertEqual(r["comparison_status"],"PARTIAL_OR_EMPTY")

    def test_signed_pair_pattern_and_exact_vector_match(self):
        r = self.review(case("SIMULTANEOUS",applied_input_rad=("0.4","-0.4"),after_rad=("0.2","-0.2")),
                        desired=("0.4","-0.4"))
        self.assertEqual(r["signed_pair_pattern"],"OPPOSITE_SIGN")
        self.assertEqual(r["modes"]["SIMULTANEOUS"]["axes"]["joint.b"]["active_joint_gain"]["median"],"1/2")
        r = self.review(case("SIMULTANEOUS"),desired=("0.4","-0.4"))
        self.assertEqual(r["rows"][0]["inclusion_status"],"APPLIED_VECTOR_MISMATCH")

    def test_zero_on_passive_axis_required_not_assumed(self):
        r = self.review(case("SOLO_A",applied_input_rad=("0.4",None)))
        self.assertEqual(r["rows"][0]["inclusion_status"],"APPLIED_INPUT_MISSING")
        r = self.review(case("SOLO_A",applied_input_rad=("0.4","0.000000000001")))
        self.assertEqual(r["rows"][0]["inclusion_status"],"APPLIED_VECTOR_MISMATCH")

    def test_incomplete_or_missing_pair_endpoint_refused_from_statistics(self):
        a = case("SOLO_A",after_rad=("0.3",None))
        b = case("SOLO_B",outcome="ABORTED")
        r = self.review(a,b)
        self.assertEqual(r["included_trials"],0)
        self.assertEqual(r["modes"]["SOLO_A"]["inclusion_counts"],{"PAIR_OBSERVATION_MISSING":1})
        self.assertEqual(r["modes"]["SOLO_B"]["inclusion_counts"],{"NONCOMPLETE_ACTION_OUTCOME":1})

    def test_zero_response_preserved_not_missing(self):
        r = self.review(case("SIMULTANEOUS",after_rad=("0","0")))
        self.assertEqual(r["rows"][0]["active_joint_gain"],["0","0"])
        self.assertEqual(r["included_trials"],1)

    def test_baseline_and_exact_numeric_matching(self):
        r = self.review(case("SOLO_A",before_rad=("-0.0","0.000"),applied_input_rad=("0.400","0.0")),
                        case("SOLO_B",before_rad=("0","0.000000000001")))
        self.assertEqual(r["included_trials"],1)
        self.assertEqual(r["modes"]["SOLO_B"]["inclusion_counts"],{"PAIR_BASELINE_MISMATCH":1})

    def test_recovery_failure_preserves_measurement(self):
        cases = tuple(replace(x,recovery_outcome="FAILED") if x.mode=="SIMULTANEOUS" else x for x in full())
        r = self.review(*cases)
        self.assertEqual(r["included_trials"],5)
        self.assertEqual(r["comparison_status"],"ALL_MODES_REPRESENTED_DESCRIPTIVE_ONLY")
        self.assertEqual(r["modes"]["SIMULTANEOUS"]["recovery_dispositions"],{"RECOVERY_NOT_COMPLETE":1})
        self.assertIsNone(r["modes"]["SIMULTANEOUS"]["axes"]["joint.a"]["return_error_rad"]["median"])

    def test_signed_absolute_recovery_and_missing_endpoint(self):
        a = case("SOLO_A","a",recovery_outcome="COMPLETE",after_recovery_rad=("0.1","-0.2"))
        b = case("SOLO_A","b",recovery_outcome="COMPLETE",after_recovery_rad=("-0.1","0.2"))
        c = case("SOLO_A","c",recovery_outcome="COMPLETE",after_recovery_rad=(None,"0"))
        mode = self.review(a,b,c)["modes"]["SOLO_A"]
        self.assertEqual(mode["axes"]["joint.a"]["return_error_rad"]["median"],"0")
        self.assertEqual(mode["axes"]["joint.a"]["absolute_return_error_rad"]["median"],"1/10")
        self.assertEqual(mode["axes"]["joint.a"]["return_error_rad"]["n"],2)
        self.assertEqual(mode["recovery_dispositions"],{"RECOVERY_OBSERVATION_MISSING":1,"RETURN_ERROR_DESCRIPTIVE":2})

    def test_recovery_endpoint_without_attempt_rejected(self):
        for state in (None,"NOT_REQUESTED"):
            with self.subTest(state=state),self.assertRaises(ReviewError):
                self.review(case("SOLO_A",recovery_outcome=state,after_recovery_rad=("0","0")))

    def test_exact_median_mad_for_repetitions(self):
        r = self.review(case("SOLO_A","a",after_rad=("0.2","0.1")),
                        case("SOLO_A","b",after_rad=("0.4","0.1")))
        gain = r["modes"]["SOLO_A"]["axes"]["joint.a"]["active_joint_gain"]
        self.assertEqual(gain,{"n":2,"median":"3/4","mad":"1/4","min":"1/2","max":"1"})

    def test_singleton_dispersion_and_empty_modes(self):
        r = self.review(case("SOLO_A"))
        self.assertIsNone(r["modes"]["SOLO_A"]["axes"]["joint.a"]["endpoint_delta_rad"]["mad"])
        self.assertEqual(r["modes"]["SOLO_B"]["axes"]["joint.a"]["endpoint_delta_rad"]["n"],0)
        self.assertIsNone(r["modes"]["SOLO_B"]["axes"]["joint.a"]["endpoint_delta_rad"]["median"])

    def test_no_causal_claim_even_exact_zero_contrast(self):
        r = self.review(case("SOLO_A"),case("SOLO_B"),
                        case("SIMULTANEOUS",after_rad=("0.35","0.3")))
        c = r["per_joint_contrasts"]["joint.a"]["simultaneous_minus_sum_of_solo_medians"]
        self.assertEqual(c,{"status":"DESCRIPTIVE_ONLY","delta_rad":"0"})
        self.assertNotIn("NO_EFFECT",json.dumps(r))

    def test_explicit_pair_no_same_joint_or_foreign_revision(self):
        for ctx in (replace(PAIR,b=PAIR.a),
                    replace(PAIR,b=replace(PAIR.b,body=BodyScope("fixture.arm","fixture.rev2"))),
                    replace(PAIR,b=replace(PAIR.b,conditions_ref="fixture.other")),
                    replace(PAIR,b=replace(PAIR.b,method_ref="fixture.other"))):
            with self.subTest(ctx=ctx),self.assertRaises(ReviewError):
                self.review(context=ctx)

    def test_pair_context_mismatch_in_trial(self):
        for ctx in (replace(PAIR,comparison_window_ref="fixture.other"),
                    replace(PAIR,posture_ref="fixture.other"),
                    replace(PAIR,load_ref="fixture.other"),
                    replace(PAIR,b=replace(PAIR.b,controller_profile_sha256_hex="c"*64))):
            with self.subTest(ctx=ctx),self.assertRaises(ReviewError):
                self.review(case("SOLO_A",context=ctx))

    def test_explicit_fixture_scope_and_input_required(self):
        with self.assertRaises(ReviewError):
            self.review(context=replace(PAIR,pair_scope_ref="real.pair"))
        with self.assertRaises(ReviewError):
            self.review(desired=("0","0.4"))
        with self.assertRaises(ReviewError):
            analyze_coupling_fixture(PAIR,(),reference_assumption="VERIFIED_PHYSICAL",
                                     desired_applied_rad=("0.4","0.4"),baseline_rad=("0","0"))

    def test_invalid_values_roles_and_outcomes(self):
        for changes in ({"applied_input_rad":(True,"0")},{"before_rad":("NaN","0")},
                        {"after_rad":("0.1",)},{"mode":"OTHER"},{"outcome":"SUCCESS"},
                        {"outcome":"REJECTED"},{"recovery_outcome":"SUCCESS"}):
            with self.subTest(changes=changes),self.assertRaises(ReviewError):
                self.review(case("SOLO_A",**changes))

    def test_duplicate_and_bound(self):
        with self.assertRaises(ReviewError):
            self.review(case("SOLO_A"),case("SOLO_A"))
        with self.assertRaises(ReviewError):
            self.review(*(case("SOLO_A",str(i)) for i in range(65)))

    def test_order_invariant_detached(self):
        one,two = self.review(*full()),self.review(*reversed(full()))
        self.assertEqual(one,two)
        one["rows"].clear()
        self.assertEqual(self.review(*full()),two)


if __name__ == "__main__":
    unittest.main()

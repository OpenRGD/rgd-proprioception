"""Residual episode and review-only candidate tests over real synthetic replay."""
from dataclasses import replace
import unittest

from rgd_proprioception.body_state import BodyScope, ReviewError
from rgd_proprioception.residual_review import ResidualReviewPolicy, review_residual_evidence
from test_predictive_replay import CTX, alter_origin, freeze, make, training

POLICY = ResidualReviewPolicy("0.1",2)


def review(*items, catalog=None, policy=POLICY):
    return review_residual_evidence(freeze(make("train")) if catalog is None else catalog,
                                    items,policy=policy)


def lane(report,direction="POSITIVE",index=0):
    return [x for x in report["lane_reviews"] if x["direction"]==direction][index]


def negative_training():
    a=make("train",values=("-0.1","-0.3"),realized="-0.4")
    return freeze(a)


class ResidualReviewTests(unittest.TestCase):
    def test_two_groups_same_sign_candidate_includes_all_lane_episodes(self):
        r=review(make("a",values=("0.31","0.4")),make("b",values=("0.5",)))
        q=lane(r)
        self.assertEqual(q["review_status"],"REVIEW_CANDIDATE")
        self.assertEqual(q["declared_group_count"],2)
        self.assertEqual(r["candidate_count"],1)
        c=r["candidates"][0]
        self.assertEqual(c["discrepancy_sign"],"POSITIVE")
        self.assertEqual(c["supporting_declared_group_refs"],["fixture.group.a","fixture.group.b"])
        self.assertEqual(c["all_lane_episode_refs"],sorted(x["episode_ref"] for x in r["episodes"]))
        self.assertEqual(c["approval_status"],"UNREVIEWED")
        self.assertNotIn("replacement_delta_rad",c)

    def test_negative_residual_candidate_not_negative_direction(self):
        r=review(make("a",values=("0.05",)),make("b",values=("0",)))
        self.assertEqual(r["candidates"][0]["direction"],"POSITIVE")
        self.assertEqual(r["candidates"][0]["discrepancy_sign"],"NEGATIVE")

    def test_negative_direction_separate(self):
        m=negative_training()
        r=review(make("a",values=("-0.4",),realized="-0.4"),
                 make("b",values=("-0.5",),realized="-0.4"),catalog=m)
        self.assertEqual(lane(r,"NEGATIVE")["review_status"],"REVIEW_CANDIDATE")
        self.assertEqual(lane(r)["review_status"],"NO_DECLARED_ROWS")
        self.assertEqual(r["candidates"][0]["discrepancy_sign"],"NEGATIVE")

    def test_threshold_exact_inclusive_both_signs(self):
        for value,sign in (("0.3","POSITIVE"),("0.1","NEGATIVE")):
            with self.subTest(value=value):
                r=review(make("a",values=(value,)),make("b",values=(value,)))
                self.assertEqual(r["candidates"][0]["discrepancy_sign"],sign)
                self.assertEqual(r["episodes"][0]["absolute_residual_rad"],"1/10")

    def test_below_threshold_and_zero_are_comparable(self):
        r=review(make("a",values=("0.299","0.2","0.101")))
        self.assertEqual(lane(r)["review_status"],"NO_POLICY_EXCEEDANCE")
        self.assertEqual(r["compared_episode_count"],3)
        self.assertEqual(r["episodes"][1]["residual_rad"],"0")
        self.assertEqual(r["candidate_count"],0)

    def test_many_rows_same_group_not_many_groups(self):
        r=review(make("a",values=("0.4",)*8))
        self.assertEqual(lane(r)["review_status"],"INSUFFICIENT_GROUP_SUPPORT")
        self.assertEqual(lane(r)["declared_group_count"],1)

    def test_same_group_across_cohorts_counted_once(self):
        r=review(make("a",values=("0.4",)),make("b",values=("0.5",),group="fixture.group.a"))
        self.assertEqual(lane(r)["positive_supporting_group_refs"],["fixture.group.a"])
        self.assertEqual(r["candidate_count"],0)

    def test_minimum_group_policy_explicit(self):
        a,b,c=(make(n,values=("0.4",)) for n in ("a","b","c"))
        p=ResidualReviewPolicy("0.1",3)
        self.assertEqual(review(a,b,policy=p)["candidate_count"],0)
        self.assertEqual(review(a,b,c,policy=p)["candidate_count"],1)

    def test_opposite_sign_veto_even_with_majority_support(self):
        r=review(make("a",values=("0.4",)),make("b",values=("0.5",)),
                 make("c",values=("0.01",)))
        self.assertEqual(lane(r)["review_status"],"CONFLICTING_EXCEEDANCE_SIGNS")
        self.assertEqual(r["candidate_count"],0)

    def test_opposite_sign_in_incomplete_group_still_vetoes(self):
        r=review(make("a",values=("0.4",)),make("b",values=("0.4",)),
                 make("c",values=("0.01",None)))
        q=lane(r)
        self.assertEqual(q["review_status"],"CONFLICTING_EXCEEDANCE_SIGNS")
        self.assertEqual(q["groups"][-1]["group_status"],"INCOMPLETE_COMPARISONS")

    def test_mixed_group_with_neutral_row_does_not_support(self):
        r=review(make("a",values=("0.4","0.21")),make("b",values=("0.4",)))
        self.assertEqual(lane(r)["groups"][0]["group_status"],"MIXED_WITHIN_GROUP")
        self.assertEqual(lane(r)["positive_supporting_group_refs"],["fixture.group.b"])
        self.assertEqual(r["candidate_count"],0)

    def test_mixed_signs_within_group(self):
        r=review(make("a",values=("0.4","0.01")))
        self.assertEqual(lane(r)["groups"][0]["group_status"],"MIXED_EXCEEDANCE_SIGNS")
        self.assertEqual(r["candidate_count"],0)

    def test_incomplete_group_not_supporting(self):
        r=review(make("a",values=("0.4",None)),make("b",values=("0.5",)))
        self.assertEqual(lane(r)["groups"][0]["group_status"],"INCOMPLETE_COMPARISONS")
        self.assertEqual(r["candidate_count"],0)
        self.assertEqual(r["uncompared_episode_count"],1)

    def test_neutral_groups_not_hidden_and_do_not_veto(self):
        r=review(make("a",values=("0.4",)),make("b",values=("0.5",)),make("c",values=("0.2",)))
        self.assertEqual(r["candidate_count"],1)
        self.assertEqual(lane(r)["groups"][-1]["group_status"],"WITHIN_POLICY_BAND")
        self.assertEqual(len(r["candidates"][0]["all_lane_episode_refs"]),3)

    def test_incomplete_noncontradictory_group_visible_with_candidate(self):
        r=review(make("a",values=("0.4",)),make("b",values=("0.5",)),make("c",values=(None,)))
        self.assertEqual(r["candidate_count"],1)
        self.assertEqual(lane(r)["groups"][-1]["group_status"],"INCOMPLETE_COMPARISONS")
        self.assertEqual(len(r["candidates"][0]["all_lane_episode_refs"]),3)

    def test_noncomplete_outcome_and_missing_observation_not_zero(self):
        r=review(make("a",values=("0.4",None),outcomes=("FAILED","COMPLETE")))
        self.assertEqual(lane(r)["review_status"],"NO_COMPARABLE_EVIDENCE")
        for e in r["episodes"]:
            self.assertEqual(e["disposition"],"OBSERVATION_NOT_INCLUDED")
            self.assertIsNone(e["residual_rad"])
            self.assertEqual(e["residual_class"],"NOT_COMPARABLE")

    def test_model_support_abstention_not_revision_evidence(self):
        r=review(make("a",values=("0.9",)),catalog=freeze(make("train",values=("0.2",))))
        e=r["episodes"][0]
        self.assertEqual(e["prediction_status"],"INSUFFICIENT_TRAINING_ROWS")
        self.assertEqual(e["disposition"],"PREDICTION_ABSTAINED")
        self.assertIsNone(e["residual_rad"])
        self.assertEqual(r["candidate_count"],0)

    def test_outside_domain_no_residual_even_with_large_observation(self):
        r=review(make("a",magnitude="0.5",values=("9",)))
        e=r["episodes"][0]
        self.assertEqual(e["disposition"],"OUTSIDE_CATALOG_DOMAIN")
        self.assertEqual(e["observed_delta_rad"],"9")
        self.assertIsNone(e["model_ref"])
        self.assertIsNone(e["residual_rad"])
        self.assertEqual(r["unmatched_episode_refs"],[e["episode_ref"]])
        self.assertEqual(r["cohort_diagnostics"][0]["domain_differences"][0]
                         ["different_declared_fields"],["magnitude_rad"])

    def test_unknown_and_zero_input_separate_unassigned_rows(self):
        a=make("a",values=("0.4","0.5"))
        a=replace(a,cohort=replace(a.cohort,trials=(
            replace(a.cohort.trials[0],realized_input_delta_rad=None),
            replace(a.cohort.trials[1],realized_input_delta_rad="0"))))
        r=review(a)
        self.assertEqual(len(r["unassigned_direction_episode_refs"]),2)
        self.assertEqual({e["direction"] for e in r["episodes"]},{"UNKNOWN","ZERO_INPUT"})
        self.assertEqual(lane(r)["review_status"],"NO_DECLARED_ROWS")

    def test_row_magnitude_mismatch_remains_incomplete_group(self):
        r=review(make("a",values=("0.4",),realized="0.6"))
        self.assertEqual(r["episodes"][0]["prediction_status"],"OUTSIDE_DECLARED_MAGNITUDE")
        self.assertEqual(lane(r)["groups"][0]["group_status"],"INCOMPLETE_COMPARISONS")

    def test_recovery_failure_not_reinterpreted_as_main_response(self):
        a=make("a",values=("0.4",))
        a=replace(a,cohort=replace(a.cohort,trials=(
            replace(a.cohort.trials[0],recovery_outcome="FAILED"),)))
        r=review(a)
        self.assertEqual(r["episodes"][0]["recovery_status"],"RECOVERY_NOT_COMPLETE")
        self.assertEqual(r["episodes"][0]["residual_rad"],"1/5")
        self.assertIsNone(r["episodes"][0]["return_error_rad"])

    def test_group_support_not_pooled_across_models(self):
        a,b=training()
        x=make("a",values=("0.5",))
        y=make("b",ctx=b.cohort.context,load=b.cohort.load_ref,values=("0.7",))
        r=review(x,y,catalog=freeze(a,b))
        self.assertEqual(r["candidate_count"],0)
        self.assertEqual(lane(r,index=0)["positive_supporting_group_refs"],["fixture.group.a"])
        self.assertEqual(lane(r,index=1)["positive_supporting_group_refs"],["fixture.group.b"])

    def test_group_support_not_pooled_across_directions(self):
        a=make("train",values=("0.1","0.3","-0.1","-0.3"))
        a=replace(a,cohort=replace(a.cohort,trials=tuple(
            replace(t,realized_input_delta_rad="-0.4") if i>=2 else t
            for i,t in enumerate(a.cohort.trials))))
        r=review(make("a",values=("0.4",)),make("b",values=("-0.4",),realized="-0.4"),
                 catalog=freeze(a))
        self.assertEqual(r["candidate_count"],0)
        self.assertEqual(lane(r)["compared_row_count"],1)
        self.assertEqual(lane(r,"NEGATIVE")["compared_row_count"],1)

    def test_parent_split_guard_applies_to_excluded_rows(self):
        a=make("train")
        t=alter_origin(make("test",values=(None,)),group_ref=a.origins[0].group_ref)
        with self.assertRaises(ReviewError):
            review(t,catalog=freeze(a))

    def test_parent_alias_guard_applies_to_unmatched_domains(self):
        a=make("train")
        t=alter_origin(make("test",magnitude="0.5"),
                       declared_source_sha256_hex=a.origins[0].declared_source_sha256_hex)
        with self.assertRaises(ReviewError):
            review(t,catalog=freeze(a))

    def test_parent_forged_catalog_ref_rejected(self):
        with self.assertRaises(ReviewError):
            review(make("test"),catalog=replace(freeze(make("train")),catalog_ref="0"*64))

    def test_supplied_reports_not_accepted(self):
        with self.assertRaises(ReviewError):
            review({"episodes":[],"residual_rad":"99"})

    def test_invalid_policy_values_refused(self):
        for threshold in ("0","-0.1","NaN","1/10",0.1,True,None):
            with self.subTest(threshold=threshold),self.assertRaises(ReviewError):
                review(policy=ResidualReviewPolicy(threshold,2))
        for minimum in (0,1,257,2.0,True,None):
            with self.subTest(minimum=minimum),self.assertRaises(ReviewError):
                review(policy=ResidualReviewPolicy("0.1",minimum))
        with self.assertRaises(ReviewError):
            review(policy=None)

    def test_policy_numeric_aliases_canonical_and_episode_policy_independent(self):
        a,b=make("a",values=("0.4",)),make("b",values=("0.5",))
        r=review(a,b)
        self.assertEqual(r,review(a,b,policy=ResidualReviewPolicy("0.100",2)))
        q=review(a,b,policy=ResidualReviewPolicy("0.4",2))
        self.assertNotEqual(r["policy_ref"],q["policy_ref"])
        self.assertNotEqual(r["review_ref"],q["review_ref"])
        self.assertEqual([x["episode_ref"] for x in r["episodes"]],
                         [x["episode_ref"] for x in q["episodes"]])
        self.assertEqual(q["candidate_count"],0)

    def test_episode_identity_stable_in_additional_batch(self):
        a,b=make("a",values=("0.4",)),make("b",values=("0.5",))
        x,y=review(a),review(a,b)
        self.assertEqual(x["episodes"][0]["episode_ref"],y["episodes"][0]["episode_ref"])
        self.assertNotEqual(x["replay_ref"],y["replay_ref"])

    def test_changed_endpoint_and_origin_change_episode_commitment(self):
        a=make("a",values=("0.4",))
        x=review(a)["episodes"][0]["episode_ref"]
        self.assertNotEqual(x,review(make("a",values=("0.5",)))["episodes"][0]["episode_ref"])
        self.assertNotEqual(x,review(alter_origin(a,group_ref="fixture.other"))
                            ["episodes"][0]["episode_ref"])

    def test_order_invariant_replay_and_candidate(self):
        a,b=make("a",values=("0.4","0.5")),make("b",values=("0.6",))
        reverse=replace(a,cohort=replace(a.cohort,trials=a.cohort.trials[::-1]),
                        origins=a.origins[::-1])
        self.assertEqual(review(a,b),review(b,reverse))

    def test_repeat_call_is_not_new_evidence(self):
        a,b=make("a",values=("0.4",)),make("b",values=("0.5",))
        r=review(a,b)
        self.assertEqual(r,review(a,b))
        self.assertFalse(r["persistent_replay_detection"])

    def test_empty_batch_no_candidate_and_empty_unmatched_cohort_diagnostic(self):
        r=review(make("a",magnitude="0.5",values=()))
        self.assertEqual(r["episode_count"],0)
        self.assertEqual(r["candidate_count"],0)
        self.assertEqual(r["cohort_diagnostics"][0]["selection_status"],"NO_EXACT_STRATUM")
        self.assertEqual(review()["episodes"],[])

    def test_episode_partition_and_lane_counts(self):
        r=review(make("a",values=("0.4",None)),make("b",magnitude="0.5",values=("0.4",)))
        self.assertEqual(r["episode_count"],3)
        self.assertEqual(r["compared_episode_count"]+r["uncompared_episode_count"],3)
        refs=[ref for q in r["lane_reviews"] for ref in q["episode_refs"]]
        refs+=r["unmatched_episode_refs"]+r["unassigned_direction_episode_refs"]
        self.assertEqual(sorted(refs),sorted(e["episode_ref"] for e in r["episodes"]))

    def test_frozen_model_not_updated_and_reports_detached(self):
        m=freeze(make("train"))
        a,b=make("a",values=("0.4",)),make("b",values=("0.5",))
        before=m.entries[0].model.estimates
        r=review(a,b,catalog=m)
        r["episodes"].clear()
        r["candidates"].clear()
        self.assertEqual(m.entries[0].model.estimates,before)
        self.assertEqual(review(a,b,catalog=m)["candidate_count"],1)

    def test_all_physical_and_revision_authority_flags_false(self):
        r=review(make("a",values=("0.4",)),make("b",values=("0.5",)))
        self.assertEqual(r["physical_execution"],"HOLD")
        self.assertEqual(r["predictive_knowledge"],"UNKNOWN")
        self.assertTrue(r["declared_partition_overlap_absent"])
        for flag in ("independence_verified","time_qualified","uncertainty_qualified",
                     "source_digest_bytes_verified","source_group_membership_verified",
                     "prediction_preceded_observation_verified","chronological_order_verified",
                     "drift_identified","causal_attribution_verified","revision_approved",
                     "revision_applied","automatic_model_update_performed","grants_actuation",
                     "may_arm_runtime","grants_operation_authorization","grants_calibration",
                     "grants_safety_decision","candidate_is_numeric_replacement"):
            self.assertIs(r[flag],False)


if __name__=="__main__":
    unittest.main()

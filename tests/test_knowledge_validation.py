"""Paired validation over the exact reserved synthetic fourth partition."""
from dataclasses import replace
import unittest
from unittest.mock import patch

from rgd_proprioception.body_state import ReviewError
from rgd_proprioception.knowledge_validation import (
    ComparatorPolicy, freeze_validation_protocol, evaluate_reserved_validation,
)
from test_candidate_lifecycle import Fixture
from test_model_revision import Lab, reserve
from test_predictive_replay import alter_origin, freeze, make, training

POLICY = ComparatorPolicy(2,"0.05")


def validation(*values):
    return tuple(make("v."+str(i),values=(value,)) for i,value in enumerate(values))


class Experiment:
    def __init__(self, items, *, lab=None, comparator=POLICY):
        self.items=items
        self.lab=Lab(reservation=reserve(*items)) if lab is None else lab
        self.revision=self.lab.build()
        self.protocol=self.freeze(comparator)

    def inputs(self):
        f=self.lab.f
        return dict(policy=f.policy,candidate_ref=f.ref,history=self.lab.history,
                    dispositions=self.lab.dispositions,revision=self.revision)

    def freeze(self, comparator=POLICY, **changes):
        args=dict(**self.inputs(),comparator_policy=comparator,
                  actor_ref="fixture.validator",reason_ref="fixture.reason")
        args.update(changes)
        f=self.lab.f
        return freeze_validation_protocol(f.catalog,f.held_out,self.lab.counter,**args)

    def evaluate(self, items=None, **changes):
        args=dict(**self.inputs(),protocol=self.protocol,
                  expected_protocol_ref=self.protocol.protocol_ref)
        args.update(changes)
        f=self.lab.f
        return evaluate_reserved_validation(f.catalog,f.held_out,self.lab.counter,
                                            self.items if items is None else items,**args)


class KnowledgeValidationTests(unittest.TestCase):
    def test_challenger_preference_exact_paired_errors_and_review_only(self):
        e=Experiment(validation("0.4","0.5"))
        r=e.evaluate()
        self.assertEqual(r["validation_status"],"CHALLENGER_PREFERRED_SYNTHETIC")
        self.assertEqual(r["rows"][0]["original_absolute_error_rad"],"1/5")
        self.assertEqual(r["rows"][0]["challenger_absolute_error_rad"],"1/20")
        self.assertEqual(r["rows"][0]["paired_improvement_rad"],"3/20")
        self.assertEqual(r["equal_group_mean_improvement_rad"],"1/5")
        self.assertEqual(r["paired_row_count"],2)
        self.assertEqual(r["knowledge_disposition"],"REVIEW_CHALLENGER")
        self.assertEqual(r["revision_recommendation"]["approval_status"],"UNREVIEWED")
        self.assertEqual(r["revision_recommendation"]["validation_result_ref"],r["validation_result_ref"])

    def test_original_preference_keeps_reference(self):
        r=Experiment(validation("0.2","0.15")).evaluate()
        self.assertEqual(r["validation_status"],"ORIGINAL_PREFERRED_SYNTHETIC")
        self.assertEqual(r["knowledge_disposition"],"KEEP_ORIGINAL_REFERENCE")
        self.assertIsNone(r["revision_recommendation"])

    def test_equal_error_is_within_margin_not_evidence_of_equivalence(self):
        r=Experiment(validation("0.325","0.325")).evaluate()
        self.assertEqual(r["validation_status"],"WITHIN_POLICY_MARGIN")
        self.assertEqual(r["equal_group_mean_improvement_rad"],"0")
        self.assertIsNone(r["revision_recommendation"])

    def test_conflicting_groups_no_preference(self):
        r=Experiment(validation("0.45","0.2")).evaluate()
        self.assertEqual(r["validation_status"],"INCONCLUSIVE_MIXED_OR_WEAK")
        self.assertEqual(r["material_challenger_regression_rows"],1)

    def test_inclusive_margin_boundary(self):
        r=Experiment(validation("0.35","0.35")).evaluate()
        self.assertEqual(r["equal_group_mean_improvement_rad"],"1/20")
        self.assertEqual(r["validation_status"],"CHALLENGER_PREFERRED_SYNTHETIC")
        r=Experiment(validation("0.3","0.3")).evaluate()
        self.assertEqual(r["validation_status"],"ORIGINAL_PREFERRED_SYNTHETIC")

    def test_weak_group_blocks_preference_despite_positive_mean(self):
        r=Experiment(validation("0.45","0.33")).evaluate()
        self.assertEqual(r["validation_status"],"INCONCLUSIVE_MIXED_OR_WEAK")

    def test_material_row_regression_veto_even_if_all_group_means_positive(self):
        items=(make("v.a",values=("0.45","0.45","0.3")),
               make("v.b",values=("0.45",)))
        r=Experiment(items).evaluate()
        self.assertGreater(float(__import__("fractions").Fraction(
            r["groups"][0]["mean_paired_improvement_rad"])),0.05)
        self.assertEqual(r["material_challenger_regression_rows"],1)
        self.assertEqual(r["validation_status"],"INCONCLUSIVE_MIXED_OR_WEAK")

    def test_equal_group_weight_not_row_weight(self):
        items=(make("v.a",values=("0.45",)*8),make("v.b",values=("0.35",)))
        r=Experiment(items).evaluate()
        self.assertEqual(r["equal_group_mean_improvement_rad"],"3/20")
        self.assertEqual(r["paired_row_count"],9)

    def test_same_group_across_cohorts_counts_once(self):
        items=(make("v.a",values=("0.45",)),make("v.b",values=("0.45",),group="fixture.group.v.a"))
        r=Experiment(items).evaluate()
        self.assertEqual(r["target_declared_group_count"],1)
        self.assertEqual(r["validation_status"],"INSUFFICIENT_GROUP_SUPPORT")

    def test_minimum_groups_explicit(self):
        r=Experiment(validation("0.45","0.45"),comparator=ComparatorPolicy(3,"0.05")).evaluate()
        self.assertEqual(r["validation_status"],"INSUFFICIENT_GROUP_SUPPORT")

    def test_missing_and_failed_rows_block_even_if_other_groups_win(self):
        for bad in (make("v.bad",values=(None,)),
                    make("v.bad",values=("0.45",),outcomes=("FAILED",))):
            r=Experiment(validation("0.45","0.45")+(bad,)).evaluate()
            self.assertEqual(r["validation_status"],"INCOMPLETE_TARGET_EVIDENCE")
            self.assertEqual(r["target_declared_row_count"],3)
            self.assertEqual(r["paired_row_count"],2)
            self.assertIsNone(r["equal_group_mean_improvement_rad"])
            self.assertIsNone(r["rows"][-1]["paired_improvement_rad"])

    def test_missing_or_zero_input_cannot_be_ignored(self):
        a=make("v.bad",values=("0.45","0.45"))
        a=replace(a,cohort=replace(a.cohort,trials=(
            replace(a.cohort.trials[0],realized_input_delta_rad=None),
            replace(a.cohort.trials[1],realized_input_delta_rad="0"))))
        r=Experiment(validation("0.45","0.45")+(a,)).evaluate()
        self.assertEqual(r["validation_status"],"INCOMPLETE_TARGET_EVIDENCE")
        self.assertEqual(r["status_counts"]["TARGET_DIRECTION_UNASSIGNED"],2)

    def test_magnitude_mismatch_target_row_incomplete(self):
        r=Experiment(validation("0.45","0.45")+(make("v.bad",realized="0.5"),)).evaluate()
        self.assertEqual(r["validation_status"],"INCOMPLETE_TARGET_EVIDENCE")
        self.assertEqual(r["status_counts"]["TARGET_NOT_COMPARABLE"],2)

    def test_outside_domain_retained_and_no_target_distinguished(self):
        items=(make("v.a",magnitude="0.5",values=("9",)),)
        r=Experiment(items).evaluate()
        self.assertEqual(r["validation_status"],"NO_TARGET_ROWS")
        self.assertEqual(r["rows"][0]["status"],"OUTSIDE_TARGET_DOMAIN")
        self.assertEqual(r["rows"][0]["observed_delta_rad"],"9")
        self.assertIsNone(r["rows"][0]["paired_improvement_rad"])

    def test_other_model_direction_and_unknown_domain_not_pooled(self):
        a,b=training()
        f=Fixture(catalog=freeze(a,b))
        items=validation("0.45","0.45")+(make("v.other",ctx=b.cohort.context,
               load=b.cohort.load_ref,values=("0.9",)),
               make("v.negative",values=("-0.4",),realized="-0.4"),
               make("v.outside",magnitude="0.5",values=("9",)))
        r=Experiment(items,lab=Lab(f=f,reservation=reserve(*items))).evaluate()
        self.assertEqual(r["validation_status"],"CHALLENGER_PREFERRED_SYNTHETIC")
        self.assertEqual(r["paired_row_count"],2)
        self.assertEqual(r["validation_row_count"],5)
        for status in ("OTHER_MODEL","NON_TARGET_DIRECTION","OUTSIDE_TARGET_DOMAIN"):
            self.assertEqual(r["status_counts"][status],1)

    def test_negative_direction_comparison_exact(self):
        f=Fixture(catalog=freeze(make("train",values=("-0.1","-0.3"),realized="-0.4")),
                  held_out=(make("a",values=("-0.4",),realized="-0.4"),
                            make("b",values=("-0.5",),realized="-0.4")))
        counter=(make("c",values=("-0.4",),realized="-0.4"),
                 make("d",values=("-0.5",),realized="-0.4"))
        items=(make("v.a",values=("-0.4",),realized="-0.4"),
               make("v.b",values=("-0.5",),realized="-0.4"))
        r=Experiment(items,lab=Lab(f=f,counter=counter,reservation=reserve(*items))).evaluate()
        self.assertEqual(r["target_direction"],"NEGATIVE")
        self.assertEqual(r["validation_status"],"CHALLENGER_PREFERRED_SYNTHETIC")
        self.assertEqual(r["rows"][0]["paired_improvement_rad"],"3/20")

    def test_recovery_failure_remains_separate(self):
        a=make("v.a",values=("0.45",))
        a=replace(a,cohort=replace(a.cohort,trials=(
            replace(a.cohort.trials[0],recovery_outcome="FAILED"),)))
        r=Experiment((a,make("v.b",values=("0.45",)))).evaluate()
        self.assertEqual(r["rows"][0]["recovery_status"],"RECOVERY_NOT_COMPLETE")
        self.assertIsNone(r["rows"][0]["return_error_rad"])
        self.assertEqual(r["validation_status"],"CHALLENGER_PREFERRED_SYNTHETIC")

    def test_missing_extra_or_substituted_cohort_rejected(self):
        items=validation("0.45","0.45")
        e=Experiment(items)
        for reveal in ((),items[:1],items+(make("v.extra"),),
                       (make("v.other",values=("0.45",)),items[1])):
            with self.subTest(reveal=reveal),self.assertRaises(ReviewError):
                e.evaluate(reveal)

    def test_changed_endpoint_even_with_same_origin_rejected_before_replay(self):
        items=validation("0.45","0.45")
        e=Experiment(items)
        changed=(make("v.0",values=("0.46",)),items[1])
        with patch("rgd_proprioception.knowledge_validation.replay_predictive_catalog") as replay:
            with self.assertRaisesRegex(ReviewError,"manifest"):
                e.evaluate(changed)
            replay.assert_not_called()

    def test_changed_origin_metadata_even_same_numeric_content_rejected(self):
        items=validation("0.45","0.45")
        e=Experiment(items)
        for changes in ({"group_ref":"fixture.changed"},
                        {"source_record_ref":"fixture.changed"},
                        {"declared_source_sha256_hex":"0"*64}):
            with self.subTest(changes=changes),self.assertRaises(ReviewError):
                e.evaluate((alter_origin(items[0],**changes),items[1]))

    def test_lexical_numeric_alias_in_reveal_not_same_content(self):
        e=Experiment(validation("0.45","0.45"))
        with self.assertRaises(ReviewError):
            e.evaluate(validation("0.450","0.45"))

    def test_reveal_order_canonical(self):
        items=(make("v.a",values=("0.45","0.46")),make("v.b",values=("0.45",)))
        e=Experiment(items)
        reverse=replace(items[0],cohort=replace(items[0].cohort,trials=items[0].cohort.trials[::-1]),
                        origins=items[0].origins[::-1])
        self.assertEqual(e.evaluate(),e.evaluate((items[1],reverse)))

    def test_malformed_reserved_numeric_data_still_refused_after_reveal(self):
        e=Experiment(validation("NaN","0.45"))
        with self.assertRaises(ReviewError):
            e.evaluate()

    def test_policy_requires_explicit_positive_decimal_and_group_bound(self):
        e=Experiment(validation("0.45","0.45"))
        for margin in ("0","-0.1","NaN","1/20",0.05,True,None):
            with self.subTest(margin=margin),self.assertRaises(ReviewError):
                e.freeze(ComparatorPolicy(2,margin))
        for groups in (1,0,257,2.0,True,None):
            with self.subTest(groups=groups),self.assertRaises(ReviewError):
                e.freeze(ComparatorPolicy(groups,"0.05"))
        with self.assertRaises(ReviewError):
            e.freeze(None)

    def test_freeze_is_deterministic_metadata_only(self):
        e=Experiment(validation("0.45","0.45"))
        self.assertEqual(e.freeze(),e.protocol)
        self.assertNotEqual(e.freeze(ComparatorPolicy(2,"0.1")).protocol_ref,e.protocol.protocol_ref)
        self.assertNotEqual(e.freeze(actor_ref="fixture.other").protocol_ref,e.protocol.protocol_ref)
        self.assertNotEqual(e.freeze(ComparatorPolicy(2,"0.050")).protocol_ref,e.protocol.protocol_ref)
        for changes in ({"actor_ref":"real.actor"},{"reason_ref":None}):
            with self.assertRaises(ReviewError):
                e.freeze(**changes)

    def test_stale_expected_protocol_and_policy_tampering_refused(self):
        e=Experiment(validation("0.45","0.45"))
        with self.assertRaises(ReviewError):
            e.evaluate(expected_protocol_ref="0"*64)
        forged=replace(e.protocol,policy=ComparatorPolicy(2,"0.1"))
        with self.assertRaises(ReviewError):
            e.evaluate(protocol=forged)
        new=e.freeze(ComparatorPolicy(2,"0.1"))
        with self.assertRaises(ReviewError):
            e.evaluate(protocol=new)

    def test_protocol_not_transferable_to_other_revision_reservation(self):
        a=Experiment(validation("0.45","0.45"))
        b=Experiment(validation("0.2","0.2"))
        with self.assertRaises(ReviewError):
            b.evaluate(protocol=a.protocol,expected_protocol_ref=a.protocol.protocol_ref)

    def test_forged_revision_refused_before_reveal(self):
        e=Experiment(validation("0.45","0.45"))
        with self.assertRaises(ReviewError):
            e.evaluate(revision=replace(e.revision,revision_ref="0"*64))

    def test_no_report_input_and_no_automatic_revision(self):
        e=Experiment(validation("0.45","0.45"))
        r=e.evaluate()
        with self.assertRaises(ReviewError):
            e.evaluate(r)
        self.assertEqual(e.lab.f.catalog.entries[0].model.estimates[0].expected_delta_rad,"1/5")
        self.assertEqual(e.revision.challenger.estimates[0].expected_delta_rad,"9/20")

    def test_repeat_result_and_recommendation_deterministic_detached(self):
        e=Experiment(validation("0.45","0.45"))
        r=e.evaluate()
        self.assertEqual(r,e.evaluate())
        r["rows"].clear()
        r["revision_recommendation"]["approval_status"]="APPROVED"
        self.assertEqual(e.evaluate()["revision_recommendation"]["approval_status"],"UNREVIEWED")
        self.assertFalse(e.evaluate()["persistent_replay_detection"])

    def test_no_physical_promotion_even_with_challenger_preference(self):
        r=Experiment(validation("0.45","0.45")).evaluate()
        self.assertEqual(r["physical_execution"],"HOLD")
        self.assertEqual(r["predictive_knowledge"],"UNKNOWN")
        self.assertTrue(r["validation_manifest_reconciled"])
        self.assertTrue(r["protocol_commitment_verified"])
        self.assertTrue(r["validation_performed"])
        for flag in ("trusted_preregistration_verified","validation_untouched_verified",
                     "reservation_enforced_externally","source_digest_bytes_verified",
                     "source_group_membership_verified","chronological_order_verified",
                     "actor_identity_verified","actor_authorization_verified",
                     "persistent_validation_history","statistical_significance_established",
                     "hypothesis_accepted","causal_attribution_verified","epistemic_contests_resolved",
                     "independence_verified","time_qualified","uncertainty_qualified",
                     "original_model_replaced","revision_approved","revision_applied",
                     "automatic_model_update_performed","grants_actuation","may_arm_runtime",
                     "grants_operation_authorization","grants_calibration","grants_safety_decision"):
            self.assertIs(r[flag],False)


if __name__=="__main__":
    unittest.main()

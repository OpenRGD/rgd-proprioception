"""Declared provenance partition and exact model replay conformance."""
from dataclasses import replace
import hashlib
import unittest

from rgd_proprioception.body_state import BodyScope, JointSlot, ReviewError
from rgd_proprioception.response_evidence import TrialContext
from rgd_proprioception.conditional_response import ConditionCohort
from rgd_proprioception.directional_response import REFERENCE_ASSUMPTION, SyntheticTrial
from rgd_proprioception.predictive_replay import (
    TrialOrigin, ProvenancedCohort, freeze_predictive_catalog, replay_predictive_catalog,
)

CTX = TrialContext(BodyScope("fixture.body","fixture.rev1"),
                   JointSlot("joint.a","coordinate.a","frame.a","APPLICABLE"),
                   "fixture.anchor", "a"*64, "fixture.condition.a", "fixture.method", "fixture.cal")


def make(name, *, ctx=CTX, posture="fixture.pose.a", load="fixture.load.a",
         magnitude="0.4", baseline="0", values=("0.1","0.3"), realized=None,
         outcomes=None, group=None):
    rows = []
    origins = []
    for i, after in enumerate(values):
        key = name+"."+str(i)
        trial_ref = "fixture.trial."+key
        rows.append(SyntheticTrial(replace(ctx, trial_ref=trial_ref),
                                   "0.9", magnitude if realized is None else realized,
                                   baseline, after,
                                   "COMPLETE" if outcomes is None else outcomes[i]))
        origins.append(TrialOrigin(trial_ref, group or "fixture.group."+name,
                                   "fixture.source."+key,
                                   hashlib.sha256(key.encode("ascii")).hexdigest()))
    return ProvenancedCohort(ConditionCohort("fixture.cohort."+name,ctx,posture,load,
                                             magnitude,baseline,tuple(rows)),tuple(origins))


def training():
    a = make("train.a")
    b = make("train.b",ctx=replace(CTX,conditions_ref="fixture.condition.b"),
             load="fixture.load.b",values=("0.3","0.5"))
    return a,b


def freeze(*items):
    return freeze_predictive_catalog(items,reference_assumption=REFERENCE_ASSUMPTION)


def run(catalog,*items):
    return replay_predictive_catalog(catalog,items)


def alter_origin(item, **changes):
    return replace(item,origins=(replace(item.origins[0],**changes),)+item.origins[1:])


class PredictiveReplayTests(unittest.TestCase):
    def test_exact_model_selection_in_two_conditions(self):
        a,b = training()
        ca = make("test.a",values=("0.16",))
        cb = make("test.b",ctx=b.cohort.context,load=b.cohort.load_ref,values=("0.48",))
        m = freeze(a,b)
        r = run(m,ca,cb)
        self.assertEqual(r["matched_cohort_count"],2)
        self.assertEqual(r["compared_trial_count"],2)
        self.assertEqual(r["cohorts"][0]["selected_model_ref"],m.entries[0].model.model_ref)
        self.assertEqual(r["cohorts"][1]["selected_model_ref"],m.entries[1].model.model_ref)
        self.assertEqual(r["cohorts"][0]["comparison"]["rows"][0]["residual_rad"],"-1/25")
        self.assertEqual(r["cohorts"][1]["comparison"]["rows"][0]["residual_rad"],"2/25")

    def test_selection_not_driven_by_observed_endpoint(self):
        m = freeze(*training())
        a = run(m,make("test",values=("0.2",)))
        b = run(m,make("test",values=("0.4",)))
        self.assertEqual(a["cohorts"][0]["selected_model_ref"],b["cohorts"][0]["selected_model_ref"])
        self.assertEqual(a["models"],b["models"])
        self.assertNotEqual(a["replay_ref"],b["replay_ref"])

    def test_unknown_domain_abstains_without_nearest_model(self):
        r = run(freeze(*training()),make("test",magnitude="0.41",values=("0.2",)))
        c = r["cohorts"][0]
        self.assertEqual(c["selection_status"],"NO_EXACT_STRATUM")
        self.assertIsNone(c["selected_model_ref"])
        self.assertIsNone(c["comparison"])
        self.assertEqual(c["observation_description"]["included_trial_count"],1)
        self.assertEqual(r["prediction_status_counts"],{"OUTSIDE_CATALOG_DOMAIN":1})
        self.assertEqual(r["uncompared_trial_count"],1)

    def test_foreign_revision_and_frame_are_reported(self):
        ctx = replace(CTX,body=BodyScope("fixture.body","fixture.rev2"),
                      slot=replace(CTX.slot,frame_ref="frame.b"))
        r = run(freeze(make("train")),make("test",ctx=ctx))
        self.assertEqual(r["cohorts"][0]["domain_differences"][0]["different_declared_fields"],
                         ["frame_ref","revision_ref"])
        self.assertEqual(r["compared_trial_count"],0)

    def test_every_declared_domain_field_is_guarded(self):
        m = freeze(make("train"))
        cases = (
            ({"ctx":replace(CTX,body=BodyScope("fixture.other","fixture.rev1"))},"subject_ref"),
            ({"ctx":replace(CTX,slot=replace(CTX.slot,joint_ref="joint.b"))},"joint_ref"),
            ({"ctx":replace(CTX,slot=replace(CTX.slot,coordinate_ref="coordinate.b"))},"coordinate_ref"),
            ({"ctx":replace(CTX,controller_profile_sha256_hex="b"*64)},"controller_profile_sha256_hex"),
            ({"ctx":replace(CTX,conditions_ref="fixture.other")},"conditions_ref"),
            ({"ctx":replace(CTX,method_ref="fixture.other")},"method_ref"),
            ({"ctx":replace(CTX,calibration_ref="fixture.other")},"calibration_ref"),
            ({"posture":"fixture.other"},"posture_ref"),
            ({"load":"fixture.other"},"load_ref"),
            ({"baseline":"1"},"baseline_rad"),
            ({"magnitude":"0.5"},"magnitude_rad"),
        )
        for changes,field in cases:
            with self.subTest(field=field):
                r = run(m,make("test",**changes))
                self.assertIn(field,r["cohorts"][0]["domain_differences"][0]["different_declared_fields"])
                self.assertIsNone(r["cohorts"][0]["selected_model_ref"])

    def test_exact_numeric_aliases_match(self):
        r = run(freeze(make("train")),make("test",magnitude="0.400",baseline="-0.00"))
        self.assertEqual(r["compared_trial_count"],2)

    def test_same_stratum_duplicate_catalog_rejected_even_numeric_alias(self):
        with self.assertRaises(ReviewError):
            freeze(make("a"),make("b",magnitude="0.400",baseline="-0.0"))

    def test_catalog_mixed_body_or_method_rejected(self):
        for ctx in (replace(CTX,body=BodyScope("fixture.body","fixture.rev2")),
                    replace(CTX,method_ref="fixture.other"),
                    replace(CTX,calibration_ref="fixture.other")):
            with self.subTest(ctx=ctx), self.assertRaises(ReviewError):
                freeze(make("a"),make("b",ctx=ctx))

    def test_catalog_conflicting_condition_label_rejected(self):
        with self.assertRaises(ReviewError):
            freeze(make("a"),make("b",load="fixture.other"))

    def test_catalog_group_shared_within_training_allowed(self):
        a,b = training()
        b = replace(b,origins=tuple(replace(o,group_ref=a.origins[0].group_ref) for o in b.origins))
        r = run(freeze(a,b),make("test"))
        self.assertEqual(r["training_declared_group_count"],1)
        self.assertEqual(r["training_trial_count"],4)
        self.assertFalse(r["independence_verified"])

    def test_shared_group_across_split_rejected(self):
        m = freeze(make("train"))
        with self.assertRaisesRegex(ReviewError,"group overlap"):
            run(m,make("test",group="fixture.group.train"))

    def test_source_reference_alias_across_split_rejected(self):
        a = make("train")
        t = alter_origin(make("test"),source_record_ref=a.origins[0].source_record_ref)
        with self.assertRaisesRegex(ReviewError,"source overlap"):
            run(freeze(a),t)

    def test_digest_alias_across_split_rejected_even_renamed_source(self):
        a = make("train")
        t = alter_origin(make("test"),declared_source_sha256_hex=a.origins[0].declared_source_sha256_hex)
        with self.assertRaisesRegex(ReviewError,"digest overlap"):
            run(freeze(a),t)

    def test_cross_model_leak_even_when_unmatched_or_other_model_selected(self):
        a,b = training()
        t = alter_origin(make("test",ctx=b.cohort.context,load=b.cohort.load_ref),
                         declared_source_sha256_hex=a.origins[0].declared_source_sha256_hex)
        with self.assertRaises(ReviewError):
            run(freeze(a,b),t)
        t = alter_origin(make("test",magnitude="0.8"),group_ref=a.origins[0].group_ref)
        with self.assertRaises(ReviewError):
            run(freeze(a,b),t)

    def test_excluded_training_and_replay_rows_still_checked(self):
        a = make("train",values=(None,"0.3"),outcomes=("FAILED","COMPLETE"))
        t = alter_origin(make("test",values=(None,),outcomes=("FAILED",)),
                         declared_source_sha256_hex=a.origins[0].declared_source_sha256_hex)
        with self.assertRaises(ReviewError):
            run(freeze(a),t)

    def test_reused_trial_ref_rejected_across_split(self):
        a = make("train")
        t = make("test")
        ref = a.cohort.trials[0].context.trial_ref
        row = replace(t.cohort.trials[0],context=replace(t.cohort.trials[0].context,trial_ref=ref))
        t = replace(alter_origin(t,trial_ref=ref),cohort=replace(t.cohort,trials=(row,t.cohort.trials[1])))
        with self.assertRaisesRegex(ReviewError,"trial overlap"):
            run(freeze(a),t)

    def test_reused_cohort_ref_rejected(self):
        a,t = make("train"),make("test")
        t = replace(t,cohort=replace(t.cohort,cohort_ref=a.cohort.cohort_ref))
        with self.assertRaisesRegex(ReviewError,"cohort overlap"):
            run(freeze(a),t)

    def test_duplicate_sources_within_training_rejected(self):
        a = make("train")
        for change in ({"source_record_ref":a.origins[1].source_record_ref},
                       {"declared_source_sha256_hex":a.origins[1].declared_source_sha256_hex}):
            with self.subTest(change=change), self.assertRaises(ReviewError):
                freeze(alter_origin(a,**change))

    def test_duplicate_digest_across_held_out_cohorts_rejected(self):
        a,b = make("test.a"),make("test.b")
        with self.assertRaises(ReviewError):
            run(freeze(make("train")),a,
                alter_origin(b,declared_source_sha256_hex=a.origins[0].declared_source_sha256_hex))

    def test_duplicate_trial_or_cohort_within_partition_rejected(self):
        a = make("test")
        with self.assertRaises(ReviewError):
            run(freeze(make("train")),a,a)
        b = replace(a,cohort=replace(a.cohort,cohort_ref="fixture.cohort.other"))
        with self.assertRaises(ReviewError):
            run(freeze(make("train")),a,b)

    def test_origin_join_must_be_exact_and_complete(self):
        a = make("train")
        for bad in (replace(a,origins=()),replace(a,origins=(a.origins[0],a.origins[0])),
                    alter_origin(a,trial_ref="fixture.foreign"),
                    replace(a,origins=list(a.origins))):
            with self.subTest(bad=bad), self.assertRaises(ReviewError):
                freeze(bad)

    def test_invalid_origin_labels_and_digest_rejected(self):
        a = make("train")
        for changes in ({"group_ref":"real.group"},{"source_record_ref":None},
                        {"declared_source_sha256_hex":"A"*64},{"declared_source_sha256_hex":"a"}):
            with self.subTest(changes=changes), self.assertRaises(ReviewError):
                freeze(alter_origin(a,**changes))

    def test_identical_numeric_responses_with_distinct_declared_origins_allowed(self):
        r = run(freeze(make("train")),make("test"))
        self.assertEqual(r["compared_trial_count"],2)
        self.assertFalse(r["independence_verified"])

    def test_repeated_held_out_domain_kept_separate(self):
        r = run(freeze(make("train")),make("test.a",values=("0.2",)),
                make("test.b",values=("0.3",),group="fixture.group.test.a"))
        self.assertEqual(r["matched_cohort_count"],2)
        self.assertEqual(r["held_out_declared_group_count"],1)
        self.assertEqual(len(r["cohorts"]),2)
        self.assertFalse(r["pooling_performed"])

    def test_insufficient_model_support_no_fallback(self):
        a,b = training()
        a = make("train.a",values=("0.2",))
        r = run(freeze(a,b),make("test"))
        self.assertEqual(r["cohorts"][0]["selection_status"],"MATCHED_EXACT_STRATUM")
        self.assertEqual(r["prediction_status_counts"],{"INSUFFICIENT_TRAINING_ROWS":2})
        self.assertEqual(r["compared_trial_count"],0)

    def test_missing_observation_no_residual_and_valid_prediction(self):
        r = run(freeze(make("train")),make("test",values=(None,)))
        row = r["cohorts"][0]["comparison"]["rows"][0]
        self.assertEqual(row["expected_delta_rad"],"1/5")
        self.assertIsNone(row["residual_rad"])
        self.assertEqual(r["uncompared_trial_count"],1)

    def test_invalid_observation_in_unmatched_domain_still_refused(self):
        with self.assertRaises(ReviewError):
            run(freeze(make("train")),make("test",magnitude="0.5",values=("NaN",)))

    def test_empty_replay_is_not_success_evidence(self):
        r = run(freeze(make("train")))
        self.assertEqual(r["held_out_trial_count"],0)
        self.assertEqual(r["cohorts"],[])
        self.assertFalse(r["prediction_qualified"])

    def test_partition_limits_and_assumption(self):
        with self.assertRaises(ReviewError):
            freeze()
        with self.assertRaises(ReviewError):
            freeze_predictive_catalog((make("train"),),reference_assumption="physical")
        with self.assertRaises(ReviewError):
            run(freeze(make("train")),*(make(str(i),values=()) for i in range(17)))
        with self.assertRaises(ReviewError):
            freeze(make("train",values=("0.1",)*65))
        with self.assertRaises(ReviewError):
            run(freeze(make("train")),*(make(str(i),values=("0.1",)*64) for i in range(5)))

    def test_catalog_commitment_and_replay_are_order_invariant(self):
        a,b = training()
        reverse = lambda x: replace(x,cohort=replace(x.cohort,trials=x.cohort.trials[::-1]),
                                   origins=x.origins[::-1])
        m = freeze(a,b)
        self.assertEqual(m,freeze(reverse(b),reverse(a)))
        x,y = make("test.a"),make("test.b")
        self.assertEqual(run(m,x,y),run(m,reverse(y),reverse(x)))

    def test_origin_changes_bind_catalog_and_replay_refs(self):
        a = make("train")
        m = freeze(a)
        n = freeze(alter_origin(a,group_ref="fixture.other"))
        self.assertEqual(m.entries[0].model.model_ref,n.entries[0].model.model_ref)
        self.assertNotEqual(m.catalog_ref,n.catalog_ref)
        t = make("test")
        self.assertNotEqual(run(m,t)["replay_ref"],
                            run(m,alter_origin(t,group_ref="fixture.other"))["replay_ref"])

    def test_forged_catalog_or_entry_refused(self):
        m = freeze(make("train"))
        e = m.entries[0]
        for bad in (replace(m,catalog_ref="0"*64),
                    replace(m,entries=(replace(e,model=replace(e.model,model_ref="0"*64)),)),
                    replace(m,entries=(replace(e,origins=()),))):
            with self.subTest(bad=bad), self.assertRaises(ReviewError):
                run(bad,make("test"))

    def test_repeat_replay_deterministic_not_persistent_dedup(self):
        m,t = freeze(make("train")),make("test")
        r = run(m,t)
        self.assertEqual(r,run(m,t))
        self.assertFalse(r["persistent_replay_detection"])
        r["models"].clear()
        self.assertEqual(len(run(m,t)["models"]),1)

    def test_flags_never_promote_source_independence_or_authority(self):
        r = run(freeze(make("train")),make("test"))
        self.assertEqual(r["physical_execution"],"HOLD")
        self.assertEqual(r["predictive_knowledge"],"UNKNOWN")
        self.assertTrue(r["declared_partition_overlap_absent"])
        for flag in ("source_digest_bytes_verified","source_group_membership_verified",
                     "prediction_preceded_observation_verified","prediction_qualified",
                     "independence_verified","time_qualified","uncertainty_qualified",
                     "grants_actuation","may_arm_runtime","grants_operation_authorization",
                     "model_selection_uses_observed_response","automatic_model_update_performed",
                     "interpolation_performed","extrapolation_performed"):
            self.assertIs(r[flag],False)


if __name__ == "__main__":
    unittest.main()

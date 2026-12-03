"""Isolated challenger lineage and metadata-only validation reservation tests."""
from dataclasses import replace
import unittest

from rgd_proprioception.body_state import ReviewError
from rgd_proprioception.expected_response import _commitment
from rgd_proprioception.model_revision import (
    FIT_METHOD, ReservedValidationCohort, RevisionBuildRequest,
    freeze_validation_reservation, build_isolated_revision, inspect_isolated_revision,
)
from test_candidate_lifecycle import Fixture
from test_counterevidence import active, contested, concordant, inspect, append
from test_predictive_replay import alter_origin, freeze, make, training


def entry(item):
    # A synthetic custodian makes the commitment; the builder receives only
    # this manifest, not the underlying observed values.
    from rgd_proprioception.expected_response import _ordered
    from rgd_proprioception.directional_response import REFERENCE_ASSUMPTION
    return ReservedValidationCohort(item.cohort.cohort_ref,
                                    _commitment(_ordered(item.cohort),REFERENCE_ASSUMPTION,"HELD_OUT"),
                                    item.origins)


def reserve(*items):
    return freeze_validation_reservation(tuple(entry(x) for x in items))


class Lab:
    def __init__(self, *, f=None, counter=None, history=None, dispositions=(), reservation=None):
        self.f=Fixture() if f is None else f
        self.counter=concordant() if counter is None else counter
        self.history=active(self.f) if history is None else history
        self.dispositions=dispositions
        self.reservation=reserve(make("validation",values=("0.31","0.29"))) if reservation is None else reservation
        self.dossier=inspect(self.f,self.counter,self.history,self.dispositions)
        self.request=RevisionBuildRequest(
            self.dossier["dossier_ref"],self.dossier["disposition_head_ref"],
            self.reservation.reservation_ref,"fixture.builder","fixture.reason",FIT_METHOD)

    def build(self,**changes):
        args=dict(policy=self.f.policy,candidate_ref=self.f.ref,history=self.history,
                  dispositions=self.dispositions,reservation=self.reservation,request=self.request)
        args.update(changes)
        return build_isolated_revision(self.f.catalog,self.f.held_out,self.counter,**args)

    def inspect(self,revision=None,**changes):
        args=dict(policy=self.f.policy,candidate_ref=self.f.ref,history=self.history,
                  dispositions=self.dispositions,revision=self.build() if revision is None else revision)
        args.update(changes)
        return inspect_isolated_revision(self.f.catalog,self.f.held_out,self.counter,**args)


class ModelRevisionTests(unittest.TestCase):
    def test_exact_median_target_challenger_original_unchanged(self):
        lab=Lab()
        original=lab.f.catalog.entries[0].model
        revision=lab.build()
        r=lab.inspect(revision)
        self.assertEqual(r["original_model_ref"],original.model_ref)
        self.assertEqual(r["original_estimates"][0]["expected_delta_rad"],"1/5")
        self.assertEqual(r["challenger_estimates"][0]["expected_delta_rad"],"9/20")
        self.assertEqual(r["target_expected_delta_change_rad"],"1/4")
        self.assertEqual(r["fit_declared_group_count"],2)
        self.assertEqual(r["challenger_status"],"UNVALIDATED_SYNTHETIC_CHALLENGER")
        self.assertEqual(original,lab.f.catalog.entries[0].model)
        self.assertNotEqual(original.model_ref,revision.challenger.model_ref)

    def test_complete_target_lane_no_subsampling(self):
        lab=Lab(counter=(make("c",values=("0.3","0.8","0.4")),
                         make("d",values=("0.5",))))
        r=lab.inspect()
        self.assertEqual(r["challenger_estimates"][0]["included_count"],4)
        self.assertEqual(r["challenger_estimates"][0]["expected_delta_rad"],"9/20")
        self.assertEqual(len(r["fit_episode_refs"]),4)
        self.assertEqual({o["trial_ref"] for o in r["fit_origins"]},
                         {o.trial_ref for x in lab.counter for o in x.origins})

    def test_other_models_and_directions_not_fitted(self):
        a,b=training()
        f=Fixture(catalog=freeze(a,b))
        lab=Lab(f=f,counter=concordant()+(make("e",ctx=b.cohort.context,
                    load=b.cohort.load_ref,values=("0.9",)),
                    make("g",values=("-0.4",),realized="-0.4")))
        r=lab.inspect()
        self.assertEqual(r["challenger_estimates"][0]["included_count"],2)
        self.assertEqual(r["challenger_estimates"][1]["included_count"],0)
        self.assertIsNone(r["challenger_estimates"][1]["expected_delta_rad"])
        self.assertEqual(r["non_target_directions"],"NOT_PROPOSED_USE_ORIGINAL_ONLY")
        self.assertEqual(len(r["fit_episode_refs"]),2)

    def test_other_direction_of_original_not_replaced(self):
        a=make("train",values=("0.1","0.3","-0.1","-0.3"))
        a=replace(a,cohort=replace(a.cohort,trials=tuple(
            replace(t,realized_input_delta_rad="-0.4") if i>=2 else t
            for i,t in enumerate(a.cohort.trials))))
        lab=Lab(f=Fixture(catalog=freeze(a)))
        r=lab.inspect()
        self.assertEqual(r["original_estimates"][1]["expected_delta_rad"],"-1/5")
        self.assertIsNone(r["challenger_estimates"][1]["expected_delta_rad"])

    def test_negative_residual_not_negative_direction(self):
        f=Fixture(held_out=(make("a",values=("0.01",)),make("b",values=("0",))))
        lab=Lab(f=f,counter=(make("c",values=("0",)),make("d",values=("0.05",))))
        r=lab.inspect()
        self.assertEqual(r["target_direction"],"POSITIVE")
        self.assertEqual(r["discrepancy_sign"],"NEGATIVE")
        self.assertEqual(r["challenger_estimates"][0]["expected_delta_rad"],"1/40")
        self.assertEqual(r["target_expected_delta_change_rad"],"-7/40")

    def test_negative_movement_direction_challenger(self):
        f=Fixture(catalog=freeze(make("train",values=("-0.1","-0.3"),realized="-0.4")),
                  held_out=(make("a",values=("-0.4",),realized="-0.4"),
                            make("b",values=("-0.5",),realized="-0.4")))
        lab=Lab(f=f,counter=(make("c",values=("-0.4",),realized="-0.4"),
                             make("d",values=("-0.5",),realized="-0.4")))
        r=lab.inspect()
        self.assertEqual(r["target_direction"],"NEGATIVE")
        self.assertIsNone(r["challenger_estimates"][0]["expected_delta_rad"])
        self.assertEqual(r["challenger_estimates"][1]["expected_delta_rad"],"-9/20")

    def test_exact_numeric_alias_matching(self):
        r=Lab(counter=(make("c",magnitude="0.400",baseline="-0.00",values=("0.4",)),
                       make("d",values=("0.5",)))).inspect()
        self.assertEqual(r["challenger_estimates"][0]["expected_delta_rad"],"9/20")

    def test_counter_fit_bound_refuses_truncation(self):
        lab=Lab(counter=(make("c",values=("0.4",)*64),make("d",values=("0.5",))))
        with self.assertRaisesRegex(ReviewError,"fit bound"):
            lab.build()

    def test_open_or_sustained_contest_blocks_construction(self):
        f=Fixture()
        h=contested(f)
        with self.assertRaisesRegex(ReviewError,"blockers"):
            Lab(f=f,history=h).build()
        with self.assertRaisesRegex(ReviewError,"blockers"):
            Lab(f=f,history=h,dispositions=append(f,concordant(),h)).build()

    def test_withdrawal_does_not_replace_explicit_build_request(self):
        f=Fixture()
        h=contested(f)
        d=append(f,concordant(),h,action="WITHDRAW_CONTEST")
        lab=Lab(f=f,history=h,dispositions=d)
        self.assertEqual(lab.dossier["documentary_review_blockers"],[])
        with self.assertRaises(ReviewError):
            lab.build(request=None)
        r=lab.inspect()
        self.assertFalse(r["epistemic_contests_resolved"])
        self.assertFalse(r["revision_approved"])

    def test_nonconcordant_counterevidence_blocks_construction(self):
        for counter in ((),(make("c",values=("0.4",)),),
                        concordant()+(make("e",values=("0",)),),
                        concordant()+(make("e",values=("0.2",)),),
                        concordant()+(make("e",values=(None,)),)):
            with self.subTest(counter=counter),self.assertRaisesRegex(ReviewError,"blockers"):
                Lab(counter=counter).build()

    def test_unassigned_target_direction_blocks_even_concordant_counter(self):
        a=make("e",values=("0.4",))
        a=replace(a,cohort=replace(a.cohort,trials=(
            replace(a.cohort.trials[0],realized_input_delta_rad=None),)))
        with self.assertRaisesRegex(ReviewError,"blockers"):
            Lab(counter=concordant()+(a,)).build()

    def test_archived_and_suspended_review_refused(self):
        f=Fixture()
        for h in (f.append(action="ARCHIVE"),f.append(active(f),"SUSPEND"),()):
            with self.subTest(h=h),self.assertRaises(ReviewError):
                Lab(f=f,history=h)

    def test_manifest_has_metadata_only_and_no_validation_endpoint_consumed(self):
        lab=Lab()
        r=lab.inspect()
        self.assertEqual(r["reserved_declared_row_count"],2)
        self.assertTrue(r["validation_manifest_committed"])
        self.assertTrue(r["declared_four_partition_overlap_absent"])
        self.assertFalse(r["validation_payload_consumed"])
        self.assertFalse(r["validation_performed"])
        self.assertEqual(set(r["validation_manifest"][0]),
                         {"cohort_ref","declared_cohort_content_sha256","origins"})
        self.assertFalse(r["validation_contents_verified"])

    def test_manifest_rejects_empty_or_numeric_payload(self):
        for bad in ((),(make("validation"),),[entry(make("validation"))],
                    (replace(entry(make("validation")),origins=()),)):
            with self.subTest(bad=bad),self.assertRaises(ReviewError):
                freeze_validation_reservation(bad)

    def test_manifest_labels_and_digests_strict(self):
        a=entry(make("validation"))
        for bad in (replace(a,cohort_ref="real.cohort"),
                    replace(a,declared_cohort_content_sha256="X"*64),
                    replace(a,origins=(replace(a.origins[0],group_ref="real.group"),)),
                    replace(a,origins=(replace(a.origins[0],declared_source_sha256_hex="bad"),))):
            with self.subTest(bad=bad),self.assertRaises(ReviewError):
                freeze_validation_reservation((bad,))

    def test_manifest_duplicate_cohort_commitment_and_origin_aliases(self):
        a,b=entry(make("validation.a")),entry(make("validation.b"))
        for bad in (replace(b,cohort_ref=a.cohort_ref),
                    replace(b,declared_cohort_content_sha256=a.declared_cohort_content_sha256),
                    replace(b,origins=(replace(b.origins[0],trial_ref=a.origins[0].trial_ref),)),
                    replace(b,origins=(replace(b.origins[0],source_record_ref=a.origins[0].source_record_ref),)),
                    replace(b,origins=(replace(b.origins[0],declared_source_sha256_hex=a.origins[0].declared_source_sha256_hex),))):
            with self.subTest(bad=bad),self.assertRaises(ReviewError):
                freeze_validation_reservation((a,bad))

    def test_manifest_group_can_repeat_within_reservation(self):
        a,b=make("validation.a"),make("validation.b",group="fixture.group.validation.a")
        self.assertEqual(Lab(reservation=reserve(a,b)).inspect()["reserved_declared_row_count"],4)

    def test_validation_manifest_bounds(self):
        for items in (tuple(make("v."+str(i),values=("0.3",)) for i in range(17)),
                      (make("v",values=("0.3",)*65),),
                      tuple(make("v."+str(i),values=("0.3",)*64) for i in range(5))):
            with self.subTest(n=len(items)),self.assertRaises(ReviewError):
                reserve(*items)

    def test_manifest_alias_against_every_prior_partition(self):
        lab=Lab()
        train=lab.f.catalog.entries[0]
        origins=(train.origins[0],lab.f.held_out[0].origins[0],lab.counter[0].origins[0])
        for o in origins:
            for field in ("trial_ref","group_ref","source_record_ref","declared_source_sha256_hex"):
                with self.subTest(origin=o.trial_ref,field=field):
                    a=entry(make("validation",values=("0.3",)))
                    a=replace(a,origins=(replace(a.origins[0],**{field:getattr(o,field)}),))
                    with self.assertRaisesRegex(ReviewError,"overlap"):
                        Lab(reservation=freeze_validation_reservation((a,))).build()

    def test_manifest_cohort_alias_against_all_prior_partitions(self):
        lab=Lab()
        refs=(lab.f.catalog.entries[0].model.training.cohort_ref,
              lab.f.held_out[0].cohort.cohort_ref,lab.counter[0].cohort.cohort_ref)
        for ref in refs:
            a=replace(entry(make("validation")),cohort_ref=ref)
            with self.subTest(ref=ref),self.assertRaisesRegex(ReviewError,"cohort overlap"):
                Lab(reservation=freeze_validation_reservation((a,))).build()

    def test_validation_reuse_of_unmatched_and_excluded_origins_blocked(self):
        f=Fixture(held_out=(make("a",values=("0.4",)),make("b",values=("0.5",)),
                            make("x",magnitude="0.5",values=(None,))))
        extra=make("y",magnitude="0.5",values=(None,))
        for o in (f.held_out[-1].origins[0],extra.origins[0]):
            a=entry(make("validation",values=("0.3",)))
            a=replace(a,origins=(replace(a.origins[0],
                                        declared_source_sha256_hex=o.declared_source_sha256_hex),))
            lab=Lab(f=f,counter=concordant()+(extra,),
                    reservation=freeze_validation_reservation((a,)))
            with self.assertRaisesRegex(ReviewError,"digest overlap"):
                lab.build()

    def test_generated_cohort_ref_cannot_alias_reserved_ref(self):
        lab=Lab()
        ref=lab.build().challenger.training.cohort_ref
        a=replace(entry(make("validation")),cohort_ref=ref)
        with self.assertRaisesRegex(ReviewError,"collision"):
            Lab(reservation=freeze_validation_reservation((a,))).build()

    def test_request_exact_dossier_head_reservation_and_method(self):
        lab=Lab()
        for changes in ({"dossier_ref":"0"*64},{"disposition_head_ref":"0"*64},
                        {"reservation_ref":"0"*64},{"fit_method":"OTHER"},
                        {"actor_ref":"real.actor"},{"reason_ref":None}):
            with self.subTest(changes=changes),self.assertRaises(ReviewError):
                lab.build(request=replace(lab.request,**changes))

    def test_forged_reservation_ref_refused(self):
        lab=Lab()
        with self.assertRaises(ReviewError):
            lab.build(reservation=replace(lab.reservation,reservation_ref="0"*64"))

    def test_manifest_order_and_replay_order_invariant(self):
        a,b=entry(make("validation.a")),entry(make("validation.b"))
        reversed_a=replace(a,origins=a.origins[::-1])
        x,y=freeze_validation_reservation((a,b)),freeze_validation_reservation((b,reversed_a))
        self.assertEqual(x,y)
        c,d=concordant()
        self.assertEqual(Lab(counter=(c,d),reservation=x).build(),
                         Lab(counter=(d,c),reservation=y).build())

    def test_reserved_content_changes_lineage_not_fit(self):
        lab=Lab()
        a=lab.build()
        other=Lab(reservation=reserve(make("validation",values=("0.8","0.9")))).build()
        self.assertNotEqual(a.revision_ref,other.revision_ref)
        self.assertNotEqual(a.reservation.reservation_ref,other.reservation.reservation_ref)
        self.assertEqual(a.challenger,other.challenger)

    def test_request_actor_reason_changes_lineage_not_fit(self):
        lab=Lab()
        a=lab.build()
        b=lab.build(request=replace(lab.request,actor_ref="fixture.other"))
        self.assertNotEqual(a.revision_ref,b.revision_ref)
        self.assertEqual(a.challenger,b.challenger)

    def test_changed_dossier_cannot_reuse_old_request(self):
        lab=Lab()
        b=Lab(counter=(make("c",values=("0.6",)),make("d",values=("0.5",))))
        with self.assertRaises(ReviewError):
            b.build(request=lab.request)

    def test_changed_disposition_head_cannot_reuse_request(self):
        f=Fixture()
        h=contested(f)
        d=append(f,concordant(),h,action="WITHDRAW_CONTEST")
        a=Lab(f=f,history=h,dispositions=d)
        b=Lab(f=f,history=h,dispositions=append(f,concordant(),h,
                     action="WITHDRAW_CONTEST",reason_ref="fixture.other"))
        with self.assertRaises(ReviewError):
            b.build(request=a.request)

    def test_forged_revision_refs_lineage_estimate_or_origin_rejected(self):
        lab=Lab()
        a=lab.build()
        forged=replace(a.challenger,estimates=(replace(a.challenger.estimates[0],
                                                       expected_delta_rad="99"),a.challenger.estimates[1]))
        for bad in (replace(a,revision_ref="0"*64),replace(a,original_model_ref="0"*64),
                    replace(a,fit_episode_refs=()),replace(a,fit_origins=()),
                    replace(a,challenger=forged),replace(a,direction="NEGATIVE")):
            with self.subTest(bad=bad),self.assertRaises(ReviewError):
                lab.inspect(bad)

    def test_report_detached_deterministic_and_no_promotion(self):
        lab=Lab()
        a=lab.build()
        r=lab.inspect(a)
        self.assertEqual(r,lab.inspect(a))
        self.assertEqual(r["physical_execution"],"HOLD")
        self.assertEqual(r["predictive_knowledge"],"UNKNOWN")
        self.assertEqual(r["approval_status"],"UNREVIEWED")
        for flag in ("validation_contents_verified","validation_untouched_verified",
                     "reservation_enforced_externally","validation_payload_consumed",
                     "validation_performed","source_digest_bytes_verified",
                     "source_group_membership_verified","chronological_order_verified",
                     "actor_identity_verified","actor_authorization_verified","global_head_verified",
                     "hypothesis_accepted","causal_attribution_verified","epistemic_contests_resolved",
                     "original_model_replaced","revision_approved","revision_applied",
                     "automatic_model_update_performed","grants_calibration","grants_safety_decision",
                     "grants_actuation","may_arm_runtime","grants_operation_authorization"):
            self.assertIs(r[flag],False)
        r["challenger_estimates"].clear()
        self.assertEqual(lab.inspect(a)["challenger_estimates"][0]["expected_delta_rad"],"9/20")


if __name__=="__main__":
    unittest.main()

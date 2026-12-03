"""Counterevidence, unresolved alternative questions and documentary dispositions."""
from dataclasses import asdict, replace
import unittest

from rgd_proprioception.body_state import ReviewError
from rgd_proprioception.counterevidence import (
    ContestDispositionEvent, QUESTION_CATALOG, _event_hash,
    append_contest_disposition, inspect_counterevidence_review,
)
from test_candidate_lifecycle import Fixture
from test_predictive_replay import alter_origin, freeze, make, training


def active(f):
    return f.append()


def contested(f):
    return f.append(active(f),"CONTEST")


def inspect(f, counter=(), history=None, dispositions=()):
    return inspect_counterevidence_review(
        f.catalog,f.held_out,counter,policy=f.policy,candidate_ref=f.ref,
        history=active(f) if history is None else history,dispositions=dispositions,
    )


def append(f, counter=(), history=None, dispositions=(), **changes):
    h=contested(f) if history is None else history
    s=inspect(f,counter,h,dispositions)
    args=dict(policy=f.policy,candidate_ref=f.ref,history=h,dispositions=dispositions,
              expected_head_ref=s["disposition_head_ref"],contest_event_ref=h[1].event_ref,
              action="SUSTAIN_CONTEST",actor_ref="fixture.reviewer",reason_ref="fixture.reason",
              hypothesis_refs=(s["hypotheses"][0]["hypothesis_ref"],))
    args.update(changes)
    return append_contest_disposition(f.catalog,f.held_out,counter,**args)


def concordant():
    return make("c",values=("0.4",)),make("d",values=("0.5",))


class CounterevidenceTests(unittest.TestCase):
    def test_exact_concordant_counter_replay_and_original_candidate_unchanged(self):
        f=Fixture()
        s=inspect(f,concordant())
        self.assertEqual(s["replication_status"],"SAME_SIGN_GROUP_SUPPORT")
        self.assertEqual(s["same_sign_supporting_declared_group_refs"],
                         ["fixture.group.c","fixture.group.d"])
        self.assertEqual(s["counter_episode_count"],2)
        self.assertEqual(s["relation_counts"],{"SAME_SIGN_EXCEEDANCE":2})
        self.assertEqual(s["original_lifecycle"]["candidate"],f.candidate)
        self.assertTrue(s["declared_three_partition_overlap_absent"])
        self.assertFalse(s["independence_verified"])

    def test_single_group_many_rows_not_enough(self):
        s=inspect(Fixture(),(make("c",values=("0.4",)*8),))
        self.assertEqual(s["replication_status"],"INSUFFICIENT_GROUP_SUPPORT")
        self.assertEqual(len(s["same_sign_supporting_declared_group_refs"]),1)

    def test_shared_group_across_cohorts_not_enough(self):
        s=inspect(Fixture(),(make("c",values=("0.4",)),
                             make("d",values=("0.5",),group="fixture.group.c")))
        self.assertEqual(s["replication_status"],"INSUFFICIENT_GROUP_SUPPORT")

    def test_opposite_even_in_incomplete_group_visible_and_vetoes_concordance(self):
        s=inspect(Fixture(),concordant()+(make("e",values=("0.01",None)),))
        self.assertEqual(s["replication_status"],"OPPOSITE_EXCEEDANCE_PRESENT")
        self.assertEqual(s["relation_counts"],{"OPPOSITE_SIGN_EXCEEDANCE":1,
                         "SAME_SIGN_EXCEEDANCE":2,"TARGET_NOT_COMPARABLE":1})
        self.assertEqual(s["target_groups"][-1]["group_status"],"INCOMPLETE_COMPARISONS")
        self.assertIn("COUNTER_REPLAY_NOT_CONCORDANT_BY_POLICY",s["documentary_review_blockers"])

    def test_within_band_not_causal_refutation(self):
        s=inspect(Fixture(),(make("c",values=("0.2","0.21")),))
        self.assertEqual(s["replication_status"],"WITHIN_BAND_OBSERVED")
        self.assertFalse(s["hypothesis_accepted"])
        self.assertEqual(s["counter_episodes"][0]["residual_rad"],"0")

    def test_neutral_and_same_sign_mixed(self):
        s=inspect(Fixture(),concordant()+(make("e",values=("0.2",)),))
        self.assertEqual(s["replication_status"],"MIXED_SAME_SIGN_AND_WITHIN_BAND")
        self.assertEqual(s["target_compared_row_count"],3)

    def test_incomplete_noncontradictory_group_still_incomplete_counter_replay(self):
        s=inspect(Fixture(),concordant()+(make("e",values=(None,)),))
        self.assertEqual(s["replication_status"],"INCOMPLETE_TARGET_COMPARISONS")

    def test_empty_and_no_comparable_target_distinct(self):
        f=Fixture()
        self.assertEqual(inspect(f)["replication_status"],"NO_TARGET_DIRECTION_ROWS")
        s=inspect(f,(make("c",values=(None,)),))
        self.assertEqual(s["replication_status"],"NO_COMPARABLE_TARGET_ROWS")
        self.assertIsNone(s["counter_episodes"][0]["residual_rad"])

    def test_outside_domain_retained_not_candidate_counterevidence(self):
        s=inspect(Fixture(),(make("c",magnitude="0.5",values=("9",)),))
        self.assertEqual(s["replication_status"],"NO_TARGET_DIRECTION_ROWS")
        self.assertEqual(s["relation_counts"],{"OUTSIDE_CATALOG_DOMAIN":1})
        self.assertEqual(s["counter_episodes"][0]["observed_delta_rad"],"9")
        self.assertIsNone(s["counter_episodes"][0]["residual_rad"])
        self.assertEqual(s["counter_cohort_diagnostics"][0]["selection_status"],"NO_EXACT_STRATUM")

    def test_other_model_direction_and_unknown_are_separate(self):
        a,b=training()
        f=Fixture(catalog=freeze(a,b))
        unknown=make("e",values=("0.4",))
        unknown=replace(unknown,cohort=replace(unknown.cohort,trials=(
            replace(unknown.cohort.trials[0],realized_input_delta_rad=None),)))
        s=inspect(f,(make("c",ctx=b.cohort.context,load=b.cohort.load_ref,values=("0.9",)),
                     make("d",values=("-0.4",),realized="-0.4"),unknown))
        self.assertEqual(s["relation_counts"],{"OTHER_DIRECTION":1,"OTHER_MODEL":1,
                         "TARGET_DIRECTION_UNASSIGNED":1})
        self.assertIn("UNASSIGNED_TARGET_DIRECTION_ROWS",s["documentary_review_blockers"])
        self.assertEqual(s["target_declared_row_count"],0)

    def test_negative_residual_candidate_sign_not_movement_direction(self):
        f=Fixture(held_out=(make("a",values=("0.01",)),make("b",values=("0",))))
        s=inspect(f,(make("c",values=("0",)),make("d",values=("0.05",))))
        self.assertEqual(s["discrepancy_sign"],"NEGATIVE")
        self.assertEqual(s["direction"],"POSITIVE")
        self.assertEqual(s["replication_status"],"SAME_SIGN_GROUP_SUPPORT")
        s=inspect(f,(make("c",values=("0.4",)),))
        self.assertEqual(s["replication_status"],"OPPOSITE_EXCEEDANCE_PRESENT")

    def test_original_partition_cohort_and_group_reuse_refused(self):
        f=Fixture()
        for bad in (f.held_out[0],make("c",group="fixture.group.a")):
            with self.subTest(bad=bad),self.assertRaises(ReviewError):
                inspect(f,(bad,))

    def test_original_partition_trial_alias_refused(self):
        f=Fixture()
        t=make("c",values=("0.4",))
        ref=f.held_out[0].cohort.trials[0].context.trial_ref
        row=replace(t.cohort.trials[0],context=replace(t.cohort.trials[0].context,trial_ref=ref))
        t=replace(alter_origin(t,trial_ref=ref),cohort=replace(t.cohort,trials=(row,)))
        with self.assertRaisesRegex(ReviewError,"Original/counterevidence trial overlap"):
            inspect(f,(t,))

    def test_original_source_and_digest_alias_even_with_new_ids(self):
        f=Fixture()
        o=f.held_out[0].origins[0]
        for field in ("source_record_ref","declared_source_sha256_hex"):
            with self.subTest(field=field),self.assertRaises(ReviewError):
                inspect(f,(alter_origin(make("c",values=("0.4",)),**{field:getattr(o,field)}),))

    def test_original_unmatched_and_excluded_rows_also_protected(self):
        f=Fixture(held_out=(make("a",values=("0.4",)),make("b",values=("0.5",)),
                            make("x",magnitude="0.5",values=(None,))))
        with self.assertRaises(ReviewError):
            inspect(f,(alter_origin(make("c",values=(None,)),
                                     declared_source_sha256_hex=f.held_out[-1].origins[0].declared_source_sha256_hex),))

    def test_training_partition_protected_by_actual_parent_replay(self):
        f=Fixture()
        o=f.catalog.entries[0].origins[0]
        with self.assertRaises(ReviewError):
            inspect(f,(alter_origin(make("c"),group_ref=o.group_ref),))

    def test_counter_partition_internal_duplicates_refused(self):
        f=Fixture()
        c=make("c")
        with self.assertRaises(ReviewError):
            inspect(f,(c,c))
        with self.assertRaises(ReviewError):
            inspect(f,(c,alter_origin(make("d"),declared_source_sha256_hex=c.origins[0].declared_source_sha256_hex)))

    def test_invalid_unmatched_observation_refused(self):
        with self.assertRaises(ReviewError):
            inspect(Fixture(),(make("c",magnitude="0.5",values=("NaN",)),))

    def test_active_history_required_no_suspended_archived_or_unreviewed(self):
        f=Fixture()
        for history in ((),f.append(active(f),"SUSPEND"),f.append(action="ARCHIVE")):
            with self.subTest(history=history),self.assertRaises(ReviewError):
                inspect(f,concordant(),history)

    def test_hypotheses_all_unresolved_and_discriminators_explicit(self):
        s=inspect(Fixture(),concordant())
        self.assertEqual(len(s["hypotheses"]),len(QUESTION_CATALOG))
        self.assertEqual(len({q["hypothesis_ref"] for q in s["hypotheses"]}),len(QUESTION_CATALOG))
        for q in s["hypotheses"]:
            self.assertEqual(q["status"],"UNRESOLVED")
            self.assertTrue(q["discriminating_evidence_required"])
            self.assertFalse(q["required_evidence_admitted"])
            self.assertFalse(q["causal_attribution_verified"])
        self.assertFalse(s["hypothesis_ranked"])

    def test_questions_stable_across_counter_batches_dossier_not(self):
        f=Fixture()
        a,b=inspect(f),inspect(f,concordant())
        self.assertEqual(a["hypotheses"],b["hypotheses"])
        self.assertNotEqual(a["dossier_ref"],b["dossier_ref"])

    def test_canonical_replay_and_dossier_refs(self):
        f=Fixture()
        a,b=make("c",values=("0.4","0.5")),make("d",values=("0.6",))
        reverse=replace(a,cohort=replace(a.cohort,trials=a.cohort.trials[::-1]),origins=a.origins[::-1])
        self.assertEqual(inspect(f,(a,b)),inspect(f,(b,reverse)))
        self.assertNotEqual(inspect(f,(a,b))["dossier_ref"],
                            inspect(f,(alter_origin(a,group_ref="fixture.other"),b))["dossier_ref"])

    def test_dossier_bound_to_exact_lifecycle_head(self):
        f=Fixture()
        h=active(f)
        a=inspect(f,concordant(),h)
        b=inspect(f,concordant(),f.append(h,"CONTEST"))
        self.assertNotEqual(a["dossier_ref"],b["dossier_ref"])

    def test_sustain_preserves_contest_and_blocker(self):
        f=Fixture()
        h=contested(f)
        d=append(f,concordant(),h)
        s=inspect(f,concordant(),h,d)
        self.assertEqual(s["contest_states"],[{"contest_event_ref":h[1].event_ref,
                                               "disposition_status":"SUSTAINED_DOCUMENTARY"}])
        self.assertIn("SUSTAINED_CONTESTS",s["documentary_review_blockers"])
        self.assertEqual(s["original_lifecycle"]["review_status"],"CONTESTED")
        self.assertEqual(s["original_lifecycle"]["unresolved_contest_event_refs"],[h[1].event_ref])
        self.assertFalse(s["epistemic_contests_resolved"])

    def test_withdraw_matching_declared_actor_not_approval(self):
        f=Fixture()
        h=contested(f)
        d=append(f,concordant(),h,action="WITHDRAW_CONTEST")
        s=inspect(f,concordant(),h,d)
        self.assertEqual(s["contest_states"][0]["disposition_status"],"WITHDRAWN_DOCUMENTARY")
        self.assertEqual(s["documentary_review_blockers"],[])
        self.assertFalse(s["actor_authorization_verified"])
        self.assertEqual(s["approval_status"],"UNREVIEWED")
        self.assertFalse(s["revision_approved"])

    def test_withdraw_other_actor_refused(self):
        f=Fixture()
        with self.assertRaisesRegex(ReviewError,"original declared contest actor"):
            append(f,action="WITHDRAW_CONTEST",actor_ref="fixture.other")

    def test_withdraw_does_not_hide_opposite_evidence(self):
        f=Fixture()
        h=contested(f)
        c=(make("c",values=("0",)),)
        d=append(f,c,h,action="WITHDRAW_CONTEST")
        s=inspect(f,c,h,d)
        self.assertEqual(s["replication_status"],"OPPOSITE_EXCEEDANCE_PRESENT")
        self.assertIn("COUNTER_REPLAY_NOT_CONCORDANT_BY_POLICY",s["documentary_review_blockers"])

    def test_multiple_contests_independently_disposed(self):
        f=Fixture()
        h=contested(f)
        h=f.append(h,"CONTEST",reason_ref="fixture.reason.second")
        d=append(f,concordant(),h,action="WITHDRAW_CONTEST")
        s=inspect(f,concordant(),h,d)
        self.assertIn("OPEN_CONTESTS",s["documentary_review_blockers"])
        d=append(f,concordant(),h,d,contest_event_ref=h[-1].event_ref)
        s=inspect(f,concordant(),h,d)
        self.assertEqual([x["disposition_status"] for x in s["contest_states"]],
                         ["WITHDRAWN_DOCUMENTARY","SUSTAINED_DOCUMENTARY"])
        self.assertNotIn("OPEN_CONTESTS",s["documentary_review_blockers"])

    def test_no_repeat_disposition_unknown_contest_or_approval_action(self):
        f=Fixture()
        d=append(f)
        with self.assertRaises(ReviewError):
            append(f,dispositions=d)
        for changes in ({"contest_event_ref":"0"*64},{"action":"APPROVE"},
                        {"action":"DISMISS_CONTEST"},{"action":"ACCEPT_HYPOTHESIS"}):
            with self.subTest(changes=changes),self.assertRaises(ReviewError):
                append(f,**changes)

    def test_hypothesis_citations_scoped_canonical_and_required(self):
        f=Fixture()
        h=contested(f)
        refs=tuple(q["hypothesis_ref"] for q in inspect(f,history=h)["hypotheses"])
        d=append(f,history=h,hypothesis_refs=refs[::-1])
        self.assertEqual(d[0].hypothesis_refs,tuple(sorted(refs)))
        self.assertEqual(d,append(f,history=h,hypothesis_refs=refs))
        for bad in ((),("0"*64,),(refs[0],refs[0]),[refs[0]]):
            with self.subTest(bad=bad),self.assertRaises(ReviewError):
                append(f,history=h,hypothesis_refs=bad)

    def test_stale_head_and_bad_actor_reason_refused(self):
        f=Fixture()
        for changes in ({"expected_head_ref":"0"*64},{"actor_ref":"real.actor"},
                        {"reason_ref":None}):
            with self.subTest(changes=changes),self.assertRaises(ReviewError):
                append(f,**changes)

    def test_event_tamper_and_rehashed_invalid_action_refused(self):
        f=Fixture()
        h=contested(f)
        d=append(f,history=h)
        for changes in ({"sequence":True},{"previous_ref":"0"*64},{"reason_ref":"fixture.changed"},
                        {"dossier_ref":"0"*64},{"candidate_ref":"0"*64}):
            with self.subTest(changes=changes),self.assertRaises(ReviewError):
                inspect(f,history=h,dispositions=(replace(d[0],**changes),))
        payload=asdict(d[0])
        payload.pop("event_ref")
        payload["action"]="APPROVE"
        event=ContestDispositionEvent(**payload,event_ref=_event_hash(payload))
        with self.assertRaises(ReviewError):
            inspect(f,history=h,dispositions=(event,))

    def test_overlay_cannot_transfer_to_changed_batch_or_history(self):
        f=Fixture()
        h=contested(f)
        d=append(f,concordant(),h)
        with self.assertRaises(ReviewError):
            inspect(f,(make("c",values=("0.7",)),make("d",values=("0.5",))),h,d)
        h2=f.append(h,"CONTEST",reason_ref="fixture.other")
        with self.assertRaises(ReviewError):
            inspect(f,concordant(),h2,d)

    def test_no_supplied_reports_and_no_global_history_claim(self):
        f=Fixture()
        h=contested(f)
        with self.assertRaises(ReviewError):
            inspect(f,{"counter_episodes":[]},h)
        d=append(f,history=h)
        s=inspect(f,history=h,dispositions=d)
        truncated=inspect(f,history=h)
        self.assertFalse(s["global_head_verified"])
        self.assertFalse(s["history_completeness_verified"])
        self.assertEqual(truncated["contest_states"][0]["disposition_status"],"OPEN")

    def test_repeat_call_deterministic_detached_and_frozen_model(self):
        f=Fixture()
        h=contested(f)
        before=f.catalog.entries[0].model.estimates
        d=append(f,concordant(),h)
        s=inspect(f,concordant(),h,d)
        self.assertEqual(s,inspect(f,concordant(),h,d))
        s["counter_episodes"].clear()
        s["hypotheses"].clear()
        self.assertEqual(inspect(f,concordant(),h,d)["counter_episode_count"],2)
        self.assertEqual(f.catalog.entries[0].model.estimates,before)

    def test_no_physical_causal_or_revision_promotion(self):
        f=Fixture()
        h=contested(f)
        s=inspect(f,concordant(),h,append(f,concordant(),h,action="WITHDRAW_CONTEST"))
        self.assertEqual(s["physical_execution"],"HOLD")
        self.assertEqual(s["predictive_knowledge"],"UNKNOWN")
        for flag in ("source_digest_bytes_verified","source_group_membership_verified",
                     "prediction_preceded_observation_verified","chronological_order_verified",
                     "actor_identity_verified","actor_authorization_verified","reason_ref_resolved",
                     "persistent_history","persistent_replay_detection","causal_attribution_verified",
                     "hypothesis_ranked","hypothesis_accepted","epistemic_contests_resolved",
                     "validation_partition_reserved","independence_verified","time_qualified",
                     "uncertainty_qualified","revision_approved","revision_applied",
                     "automatic_model_update_performed","grants_actuation","grants_calibration",
                     "grants_safety_decision","may_arm_runtime","grants_operation_authorization"):
            self.assertIs(s[flag],False)


if __name__=="__main__":
    unittest.main()

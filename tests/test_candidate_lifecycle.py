"""Documentary lifecycle tests on real synthetic residual-review candidates."""
from dataclasses import replace
import unittest

from rgd_proprioception.body_state import ReviewError
from rgd_proprioception.candidate_lifecycle import (
    CandidateReviewEvent, MAX_REVIEW_EVENTS, _event_hash,
    append_candidate_review_event, inspect_candidate_review,
)
from rgd_proprioception.residual_review import ResidualReviewPolicy, review_residual_evidence
from test_predictive_replay import alter_origin, freeze, make, training

POLICY = ResidualReviewPolicy("0.1",2)


class Fixture:
    def __init__(self, *, catalog=None, held_out=None, policy=POLICY):
        self.catalog=freeze(make("train")) if catalog is None else catalog
        self.held_out=(make("a",values=("0.4",)),make("b",values=("0.5",))) if held_out is None else held_out
        self.policy=policy
        self.report=review_residual_evidence(self.catalog,self.held_out,policy=self.policy)
        self.candidate=self.report["candidates"][0]
        self.ref=self.candidate["candidate_ref"]

    def inspect(self,history=(),**changes):
        args=dict(policy=self.policy,candidate_ref=self.ref,history=history)
        args.update(changes)
        return inspect_candidate_review(self.catalog,self.held_out,**args)

    def append(self,history=(),action="OPEN_REVIEW",**changes):
        args=dict(policy=self.policy,candidate_ref=self.ref,history=history,
                  expected_head_ref=self.inspect(history)["head_ref"],action=action,
                  actor_ref="fixture.reviewer",reason_ref="fixture.reason")
        args.update(changes)
        return append_candidate_review_event(self.catalog,self.held_out,**args)


class CandidateLifecycleTests(unittest.TestCase):
    def test_genesis_recomputed_from_exact_candidate(self):
        f=Fixture()
        s=f.inspect()
        self.assertEqual(s["candidate"],f.candidate)
        self.assertEqual(s["review_ref"],f.report["review_ref"])
        self.assertEqual(s["catalog_ref"],f.report["catalog_ref"])
        self.assertEqual(s["head_ref"],s["origin_ref"])
        self.assertEqual(s["review_status"],"UNREVIEWED")
        self.assertEqual(s["event_count"],0)

    def test_open_review_preserves_original_candidate(self):
        f=Fixture()
        h=f.append()
        s=f.inspect(h)
        self.assertEqual(s["review_status"],"IN_REVIEW")
        self.assertEqual(s["candidate"],f.candidate)
        self.assertEqual(s["approval_status"],"UNREVIEWED")
        self.assertEqual(h[0].previous_ref,s["origin_ref"])
        self.assertEqual(s["head_ref"],h[0].event_ref)
        self.assertEqual(h[0].sequence,1)

    def test_contest_then_suspend_resume_restores_contested(self):
        f=Fixture()
        h=f.append()
        h=f.append(h,"CONTEST",episode_refs=(f.candidate["all_lane_episode_refs"][0],))
        self.assertEqual(f.inspect(h)["review_status"],"CONTESTED")
        challenge=h[-1].event_ref
        h=f.append(h,"SUSPEND")
        s=f.inspect(h)
        self.assertEqual(s["review_status"],"SUSPENDED")
        self.assertEqual(s["suspended_from"],"CONTESTED")
        h=f.append(h,"RESUME")
        s=f.inspect(h)
        self.assertEqual(s["review_status"],"CONTESTED")
        self.assertEqual(s["unresolved_contest_event_refs"],[challenge])

    def test_suspend_resume_without_contest(self):
        f=Fixture()
        h=f.append()
        h=f.append(h,"SUSPEND")
        self.assertEqual(f.inspect(h)["suspended_from"],"IN_REVIEW")
        h=f.append(h,"RESUME")
        self.assertEqual(f.inspect(h)["review_status"],"IN_REVIEW")

    def test_repeat_contests_retained_as_distinct_events(self):
        f=Fixture()
        h=f.append()
        h=f.append(h,"CONTEST",reason_ref="fixture.reason.first")
        h=f.append(h,"CONTEST",reason_ref="fixture.reason.second")
        self.assertEqual(f.inspect(h)["unresolved_contest_event_refs"],
                         [h[1].event_ref,h[2].event_ref])

    def test_archive_preserves_history_and_unresolved_challenges(self):
        f=Fixture()
        h=f.append()
        h=f.append(h,"CONTEST")
        h=f.append(h,"ARCHIVE")
        s=f.inspect(h)
        self.assertEqual(s["review_status"],"ARCHIVED")
        self.assertEqual(s["event_count"],3)
        self.assertEqual(s["unresolved_contest_event_refs"],[h[1].event_ref])
        self.assertEqual(s["candidate"],f.candidate)

    def test_archive_from_unreviewed_or_suspended(self):
        f=Fixture()
        self.assertEqual(f.inspect(f.append(action="ARCHIVE"))["review_status"],"ARCHIVED")
        h=f.append()
        h=f.append(h,"SUSPEND")
        self.assertEqual(f.inspect(f.append(h,"ARCHIVE"))["review_status"],"ARCHIVED")

    def test_archive_terminal(self):
        f=Fixture()
        h=f.append(action="ARCHIVE")
        for action in ("OPEN_REVIEW","CONTEST","SUSPEND","RESUME","ARCHIVE"):
            with self.subTest(action=action),self.assertRaises(ReviewError):
                f.append(h,action)

    def test_no_open_again_or_contest_resolution(self):
        f=Fixture()
        h=f.append()
        h=f.append(h,"CONTEST")
        for action in ("OPEN_REVIEW","RESUME","RESOLVE_CONTEST","APPROVE","APPLY"):
            with self.subTest(action=action),self.assertRaises(ReviewError):
                f.append(h,action)

    def test_illegal_initial_transitions(self):
        f=Fixture()
        for action in ("CONTEST","SUSPEND","RESUME"):
            with self.subTest(action=action),self.assertRaises(ReviewError):
                f.append(action=action)

    def test_invalid_suspended_transitions(self):
        f=Fixture()
        h=f.append()
        h=f.append(h,"SUSPEND")
        for action in ("SUSPEND","CONTEST","OPEN_REVIEW"):
            with self.subTest(action=action),self.assertRaises(ReviewError):
                f.append(h,action)

    def test_unknown_candidate_digest_rejected(self):
        f=Fixture()
        for ref in ("0"*64,"bad",None):
            with self.subTest(ref=ref),self.assertRaises(ReviewError):
                f.inspect(candidate_ref=ref)

    def test_policy_change_invalidates_candidate(self):
        f=Fixture()
        with self.assertRaises(ReviewError):
            f.inspect(policy=ResidualReviewPolicy("0.15",2))

    def test_policy_alias_preserves_genesis(self):
        f=Fixture()
        self.assertEqual(f.inspect(),f.inspect(policy=ResidualReviewPolicy("0.100",2)))

    def test_changed_held_out_content_invalidates_old_candidate(self):
        f=Fixture()
        changed=(make("a",values=("0.6",)),f.held_out[1])
        with self.assertRaises(ReviewError):
            inspect_candidate_review(f.catalog,changed,policy=f.policy,candidate_ref=f.ref)

    def test_origin_alias_guard_retained(self):
        f=Fixture()
        overlap=alter_origin(f.held_out[0],group_ref="fixture.group.train")
        with self.assertRaises(ReviewError):
            inspect_candidate_review(f.catalog,(overlap,f.held_out[1]),
                                     policy=f.policy,candidate_ref=f.ref)

    def test_supplied_report_is_not_accepted(self):
        f=Fixture()
        with self.assertRaises(ReviewError):
            inspect_candidate_review(f.catalog,f.report,policy=f.policy,candidate_ref=f.ref)

    def test_stale_head_ref_rejected(self):
        f=Fixture()
        h=f.append()
        with self.assertRaisesRegex(ReviewError,"Expected review head mismatch"):
            f.append(h,"CONTEST",expected_head_ref=f.inspect()["head_ref"])

    def test_unrelated_head_rejected_at_genesis(self):
        f=Fixture()
        with self.assertRaises(ReviewError):
            f.append(expected_head_ref="0"*64)

    def test_history_append_is_immutable_and_deterministic(self):
        f=Fixture()
        h=f.append()
        a=f.append(h,"CONTEST")
        b=f.append(h,"CONTEST")
        self.assertEqual(a,b)
        self.assertEqual(len(h),1)
        self.assertEqual(a[:1],h)

    def test_forks_not_misrepresented_as_global_history(self):
        f=Fixture()
        h=f.append()
        a=f.append(h,"CONTEST")
        b=f.append(h,"SUSPEND")
        self.assertNotEqual(a[-1].event_ref,b[-1].event_ref)
        for history in (a,b,h):
            s=f.inspect(history)
            self.assertFalse(s["global_head_verified"])
            self.assertFalse(s["history_completeness_verified"])

    def test_truncation_not_detected_without_external_anchor(self):
        f=Fixture()
        h=f.append()
        h=f.append(h,"CONTEST")
        s=f.inspect(h[:1])
        self.assertEqual(s["review_status"],"IN_REVIEW")
        self.assertFalse(s["external_history_anchor_verified"])

    def test_tampered_content_refused(self):
        f=Fixture()
        h=f.append()
        for changes in ({"actor_ref":"fixture.other"},{"reason_ref":"fixture.other"},
                        {"event_ref":"0"*64},{"action":"ARCHIVE"}):
            with self.subTest(changes=changes),self.assertRaises(ReviewError):
                f.inspect((replace(h[0],**changes),))

    def test_bad_predecessor_sequence_origin_and_candidate(self):
        f=Fixture()
        h=f.append()
        for changes in ({"previous_ref":"0"*64},{"origin_ref":"0"*64},
                        {"candidate_ref":"0"*64},{"sequence":2},{"sequence":True}):
            with self.subTest(changes=changes),self.assertRaises(ReviewError):
                f.inspect((replace(h[0],**changes),))

    def test_reorder_duplicate_or_remove_middle_event_refused(self):
        f=Fixture()
        h=f.append()
        h=f.append(h,"CONTEST")
        h=f.append(h,"SUSPEND")
        for bad in ((h[1],h[0],h[2]),(h[0],h[0]),(h[0],h[2])):
            with self.subTest(bad=bad),self.assertRaises(ReviewError):
                f.inspect(bad)

    def test_rehashed_illegal_transition_refused(self):
        from dataclasses import asdict
        f=Fixture()
        h=f.append()
        value=asdict(h[0])
        value.pop("event_ref")
        value["action"]="RESUME"
        fake=CandidateReviewEvent(**value,event_ref=_event_hash(value))
        with self.assertRaises(ReviewError):
            f.inspect((fake,))

    def test_foreign_candidate_chain_cannot_be_transplanted(self):
        a,b=training()
        x=(make("a",values=("0.5",)),make("b",values=("0.6",)),
           make("c",ctx=b.cohort.context,load=b.cohort.load_ref,values=("0.8",)),
           make("d",ctx=b.cohort.context,load=b.cohort.load_ref,values=("0.9",)))
        f=Fixture(catalog=freeze(a,b),held_out=x)
        h=f.append()
        second=f.report["candidates"][1]["candidate_ref"]
        with self.assertRaises(ReviewError):
            f.inspect(h,candidate_ref=second)

    def test_citations_canonical_and_only_existing_candidate_lane(self):
        f=Fixture()
        refs=tuple(f.candidate["all_lane_episode_refs"])
        h=f.append(episode_refs=refs[::-1])
        self.assertEqual(h[0].episode_refs,refs)
        self.assertEqual(h,f.append(episode_refs=refs))
        for bad in ((refs[0],refs[0]),("0"*64,),[refs[0]],("bad",)):
            with self.subTest(bad=bad),self.assertRaises(ReviewError):
                f.append(episode_refs=bad)

    def test_unmatched_episode_not_a_candidate_lane_citation(self):
        f=Fixture(held_out=(make("a",values=("0.4",)),make("b",values=("0.5",)),
                            make("c",magnitude="0.5",values=("0.9",))))
        ref=f.report["unmatched_episode_refs"][0]
        with self.assertRaises(ReviewError):
            f.append(episode_refs=(ref,))

    def test_existing_neutral_episode_can_be_cited(self):
        f=Fixture(held_out=(make("a",values=("0.4",)),make("b",values=("0.5",)),
                            make("c",values=("0.2",))))
        ref=next(e["episode_ref"] for e in f.report["episodes"]
                 if e["residual_class"]=="WITHIN_POLICY_BAND")
        h=f.append()
        h=f.append(h,"CONTEST",episode_refs=(ref,))
        self.assertEqual(f.inspect(h)["review_status"],"CONTESTED")

    def test_actor_and_reason_must_be_fixture_labels(self):
        f=Fixture()
        for changes in ({"actor_ref":"real.reviewer"},{"reason_ref":None},
                        {"reason_ref":"fixture."+"x"*128},{"actor_ref":True}):
            with self.subTest(changes=changes),self.assertRaises(ReviewError):
                f.append(**changes)

    def test_invalid_history_types_and_bounds(self):
        f=Fixture()
        h=f.append()
        for bad in ([h[0]],({},),h*(MAX_REVIEW_EVENTS+1)):
            with self.subTest(bad=bad),self.assertRaises(ReviewError):
                f.inspect(bad)

    def test_full_history_cannot_be_appended(self):
        f=Fixture()
        h=f.append()
        # Generate the chain with a single real append followed by exact
        # hash-linked fixture events, then exercise the public full reducer.
        from dataclasses import asdict
        while len(h)<MAX_REVIEW_EVENTS:
            value=asdict(h[-1])
            value.pop("event_ref")
            value.update(previous_ref=h[-1].event_ref,sequence=len(h)+1,action="CONTEST")
            h=h+(CandidateReviewEvent(**value,event_ref=_event_hash(value)),)
        self.assertEqual(f.inspect(h)["event_count"],MAX_REVIEW_EVENTS)
        with self.assertRaisesRegex(ReviewError,"bound reached"):
            f.append(h,"ARCHIVE")

    def test_reports_detached_original_model_unchanged(self):
        f=Fixture()
        before=f.catalog.entries[0].model.estimates
        h=f.append()
        s=f.inspect(h)
        s["events"].clear()
        s["candidate"]["all_lane_episode_refs"].clear()
        self.assertEqual(f.inspect(h)["event_count"],1)
        self.assertEqual(f.catalog.entries[0].model.estimates,before)

    def test_flags_never_promote_authority_or_approval(self):
        f=Fixture()
        h=f.append()
        h=f.append(h,"CONTEST")
        s=f.inspect(h)
        self.assertEqual(s["physical_execution"],"HOLD")
        self.assertEqual(s["predictive_knowledge"],"UNKNOWN")
        self.assertEqual(s["approval_status"],"UNREVIEWED")
        self.assertEqual(s["counterevidence_admission"],"NOT_IMPLEMENTED")
        for flag in ("actor_identity_verified","actor_authorization_verified","reason_ref_resolved",
                     "history_completeness_verified","chronological_order_verified",
                     "persistent_history","persistent_replay_detection","contests_resolved",
                     "independence_verified","time_qualified","uncertainty_qualified",
                     "revision_approved","revision_applied","automatic_model_update_performed",
                     "grants_actuation","may_arm_runtime","grants_operation_authorization",
                     "grants_calibration","grants_safety_decision"):
            self.assertIs(s[flag],False)


if __name__=="__main__":
    unittest.main()

"""PROP-0.1D.5.2A: actual owner-produced records, no physical admission.

The already-pinned RI producer and verifier operate on a disposable synthetic
store owned by these tests. PROPRIO receives only supplied reference bytes and
legacy CAL fixture claims, never the store, payload reader, or an access grant.
"""
from dataclasses import replace
import hashlib
from pathlib import Path
import tempfile
import unittest

from reality_ingress.consumer_ref import unverified_ref_from_envelope, verified_ref_from_store
from reality_ingress.evidence import EvidenceStore, IntegrityError
from reality_ingress.generic import SAMPLE_SCHEMA, canonical_json, record_sample

from rgd_proprioception.body_state import BodyScope, FixtureReviewer, ReviewError
from rgd_proprioception.conditional_response import ConditionCohort
from rgd_proprioception.directional_response import (
    REFERENCE_ASSUMPTION, SyntheticTrial, analyze_directional_fixture,
)
from rgd_proprioception.expected_response import fit_expected_response, evaluate_expected_response
from rgd_proprioception.knowledge_coverage import KnowledgeCoverageReviewer
from rgd_proprioception.predictive_replay import (
    ProvenancedCohort, TrialOrigin, freeze_predictive_catalog,
)
from rgd_proprioception.response_evidence import ResponseEvidenceReviewer
from test_body_state import CAL_SCHEMA, RI_SCHEMA, SLOT, SCOPE, cal, encoded, link
from test_response_evidence import CONTEXT, alter, full, observation, stage


def sample(sequence, tick, value, *, modality="joint_state"):
    # Synthetic source sample; joint_state is a label, NOT a native joint ABI.
    return {
        "schema_ref_str": SAMPLE_SCHEMA,
        "producer_str": "fixture.prop.evidence.boundary",
        "source": {"source_id_str": "fixture.source", "modality_str": modality,
                   "reference_frame_id_str": SLOT.frame_ref, "sample_sequence_uint": sequence},
        "temporal_binding": {
            "received_monotonic_ns": tick, "received_unix_estimate_ns": 0,
            "host_wall_pair_span_ns": 0,
            "clock_domain_ref": {"clock_kind_enum_str": "MONOTONIC",
                                 "clock_domain_id_str": "fixture.receipt",
                                 "boot_id_str": "fixture.boot"},
            "source_time": None, "source_time_status_str": "UNKNOWN_NOT_EXPOSED_BY_SOURCE",
        },
        "payload": {"fixture": True, "joint_ref": SLOT.joint_ref, "position_rad": value},
    }


class EvidenceBoundaryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.store = EvidenceStore(Path(temp.name) / "ri-fixture")
        self.fixture = FixtureReviewer(cal_schema_bytes=CAL_SCHEMA, ri_schema_bytes=RI_SCHEMA)
        self.response = ResponseEvidenceReviewer(cal_schema_bytes=CAL_SCHEMA, ri_schema_bytes=RI_SCHEMA)
        self.coverage = KnowledgeCoverageReviewer(cal_schema_bytes=CAL_SCHEMA, ri_schema_bytes=RI_SCHEMA)

    def put(self, value=0.125, sequence=2**53+1, tick=2**64-2, **changes):
        row = sample(sequence, tick, value, **changes)
        env, created = record_sample(self.store, row)
        self.assertTrue(created)
        self.assertEqual(env["evidence"]["payload_sha256_hex_str"],
                         hashlib.sha256(canonical_json(row)).hexdigest())
        return env

    def verified(self, env):
        ref = verified_ref_from_store(self.store, env["observation_id_str"])
        self.assertEqual(ref["integrity_status"], "verified_local_hash")
        self.assertEqual(ref["origin_status"], "unknown")
        for key in ("source_verified", "robot_binding_verified", "history_committed", "actuation_enabled"):
            self.assertIs(ref[key], False)
        self.assertIsNone(ref["time"]["source_measurement_time"])
        self.assertIsNone(ref["time"]["chronograf_anchor_ref"])
        return ref

    def assert_no_authority(self, report):
        self.assertEqual(report["freshness"], "UNKNOWN")
        for key in ("physical_identity_verified", "source_access_verified", "time_qualified",
                    "body_binding_verified", "grants_actuation", "grants_operation_authorization",
                    "may_arm_runtime"):
            self.assertIs(report[key], False)

    def view(self, ref, cal_raw=None):
        report = self.fixture.review(SCOPE, (SLOT,), (
            link(cal_position_bytes=cal_raw, ri_reference_bytes=encoded(ref)),))
        self.assert_no_authority(report)
        row = report["rows"][0]
        self.assertEqual(row["evidence_status"], "SUPPLIED_UNQUALIFIED_FIXTURE")
        self.assertEqual(row["current_knowledge"], "UNKNOWN")
        self.assertEqual(row["cross_record_association"], "UNRESOLVED")
        self.assertIsNone(row["current_position"])
        self.assertEqual(row["ri_reference_metadata"]["qualification"], "UNBOUND_REFERENCE_METADATA")
        return row

    def pair(self, first, second, *, with_cal=True):
        claims = full()
        for i, (role, ref) in enumerate(zip(("OBSERVATION_BEFORE", "OBSERVATION_AFTER"),
                                           (first, second))):
            raw = (cal(position_rad=0 if i==0 else 0.125,
                       boot_id=ref["time"]["boot_id"],
                       observed_at_monotonic_ns=ref["time"]["received_monotonic_ns"],
                       reference_kind="absolute_encoder",
                       evidence_ids=[ref["observation_id"]]) if with_cal else None)
            claims = alter(claims, role, observation(role, cal_position_bytes=raw,
                                                     ri_reference_bytes=encoded(ref)))
        return claims

    def check_pair(self, claims):
        report = self.response.review(CONTEXT, claims)
        self.assert_no_authority(report)
        self.assertEqual(report["physical_execution"], "HOLD")
        self.assertEqual(report["behavioral_knowledge"], "UNKNOWN")
        self.assertIs(report["response_analysis_qualified"], False)
        self.assertIs(report["realized_action_verified"], False)
        for key in ("independence_verified", "causal_association_verified", "qualified_temporal_relation"):
            self.assertIs(report["observation_pair"][key], False)
        return report

    def distinct_pair(self):
        a = self.put(value=0, sequence=2**53+1, tick=2**64-2)
        b = self.put(value=0.125, sequence=2**53+2, tick=2**64-1)
        return self.verified(a), self.verified(b)

    def snapshot_files(self):
        return {str(p.relative_to(self.store.root)): p.read_bytes()
                for p in self.store.root.rglob("*") if p.is_file()}

    def test_real_generic_store_hash_verified_metadata_not_native_joint_measurement(self):
        env = self.put()
        ref = self.verified(env)
        row = self.view(ref)
        meta = row["ri_reference_metadata"]
        self.assertEqual(meta["observation_id"], env["observation_id_str"])
        self.assertEqual(meta["integrity_status"], "verified_local_hash")
        self.assertEqual(meta["modality"], "joint_state")
        self.assertEqual(meta["sample_sequence_decimal"], str(2**53+1))
        self.assertEqual(meta["received_monotonic_ns_decimal"], str(2**64-2))
        self.assertIsNone(meta["source_measurement_time"])
        self.assertIsNone(row["historical_position_claim"])

    def test_store_payload_position_never_fills_null_cal_claim(self):
        ref = self.verified(self.put(value=0.125))
        row = self.view(ref, cal(position_rad=None, evidence_ids=[ref["observation_id"]]))
        self.assertIsNone(row["historical_position_claim"]["position_rad_decimal"])
        self.assertIs(row["historical_position_claim"]["evidence_ids_resolved"], False)

    def test_actual_reference_and_cal_claim_matching_labels_not_binding(self):
        ref = self.verified(self.put())
        row = self.view(ref, cal(position_rad=0.125, evidence_ids=[ref["observation_id"]],
                                 boot_id=ref["time"]["boot_id"],
                                 observed_at_monotonic_ns=ref["time"]["received_monotonic_ns"]))
        self.assertEqual(row["historical_position_claim"]["position_rad_decimal"], "0.125")
        self.assertEqual(row["historical_position_claim"]["reference_kind"], "absolute_encoder")
        self.assertIs(row["historical_position_claim"]["evidence_ids_resolved"], False)

    def test_distinct_actual_verified_pair_and_complete_stage_shape_not_qualified(self):
        first, second = self.distinct_pair()
        r = self.check_pair(self.pair(first, second))
        self.assertEqual(r["review_status"], "DECLARED_TRIAL_METADATA_COMPLETE_NOT_QUALIFIED")
        pair = r["observation_pair"]
        self.assertEqual(pair["declared_tick_relation"], "INCREASING_TICKS_SAME_BOOT_LABEL")
        self.assertEqual(pair["position_claim_pair"], "TWO_VALUE_CLAIMS_NOT_QUALIFIED")
        self.assertFalse(pair["ri_observation_id_reused"])
        self.assertFalse(pair["ri_payload_digest_reused"])
        self.assertFalse(pair["cal_evidence_id_overlap"])
        self.assertEqual(r["stages"]["REALIZED_ACTION"]["inspection_status"], "OPAQUE_DECLARATION_ONLY")

    def test_distinct_verified_metadata_only_pair_not_position_pair(self):
        first, second = self.distinct_pair()
        r = self.check_pair(self.pair(first, second, with_cal=False))
        self.assertEqual(r["review_status"], "INCOMPLETE_OR_INCOMPARABLE_DECLARATIONS")
        self.assertEqual(r["observation_pair"]["position_claim_pair"], "NOT_ESTABLISHED")

    def test_actual_idempotent_ingestion_not_second_experience(self):
        env = self.put()
        replay, created = record_sample(self.store, sample(2**53+1, 2**64-2, 0.125))
        self.assertFalse(created)
        self.assertEqual(replay, env)
        a = self.verified(env)
        b = self.verified(replay)
        r = self.check_pair(self.pair(a,b,with_cal=False))
        self.assertEqual(r["review_status"], "REVIEW_DECLARATION_CONFLICT_OR_REUSE")
        for key in ("ri_observation_id_reused","ri_payload_digest_reused","ri_reference_digest_reused"):
            self.assertTrue(r["observation_pair"][key])

    def test_actual_unverified_to_verified_reference_variant_not_independent(self):
        env = self.put()
        before = unverified_ref_from_envelope(env)
        after = self.verified(env)
        self.assertEqual(before["integrity_status"], "not_verified")
        r = self.check_pair(self.pair(before,after,with_cal=False))
        self.assertTrue(r["observation_pair"]["ri_observation_id_reused"])
        self.assertTrue(r["observation_pair"]["ri_payload_digest_reused"])
        self.assertFalse(r["observation_pair"]["ri_reference_digest_reused"])
        self.assertEqual(r["review_status"], "REVIEW_DECLARATION_CONFLICT_OR_REUSE")

    def test_actual_payload_digest_cannot_also_support_opaque_realized_action(self):
        first, second = self.distinct_pair()
        claims = self.pair(first,second)
        claims = alter(claims,"REALIZED_ACTION",stage("REALIZED_ACTION",
                       declared_raw_sha256_hex=first["payload_sha256_hex"]))
        r = self.check_pair(claims)
        self.assertTrue(r["declared_stage_digest_matches_observation_digest"])
        self.assertEqual(r["review_status"], "REVIEW_DECLARATION_CONFLICT_OR_REUSE")

    def test_owner_verifier_refuses_corrupt_payload_cached_metadata_stays_unqualified(self):
        env = self.put()
        ref = self.verified(env)
        payload = self.store.root / env["evidence"]["payload_ref_str"]
        payload.write_bytes(b"fixture-corrupted")
        with self.assertRaises(IntegrityError):
            verified_ref_from_store(self.store, env["observation_id_str"])
        # Characterize the existing detached consumer, not a permitted
        # operational fallback: it has no resolver or freshness authority.
        row = self.view(ref)
        self.assertEqual(row["ri_reference_metadata"]["integrity_status"], "verified_local_hash")
        self.assertIsNone(row["current_position"])

    def test_owner_whole_store_verification_failure_not_selected_snapshot_admission(self):
        good = self.put()
        bad = self.put(value=0, sequence=9, tick=9)
        (self.store.root / bad["evidence"]["payload_ref_str"]).write_bytes(b"bad")
        with self.assertRaises(IntegrityError):
            verified_ref_from_store(self.store, good["observation_id_str"])
        self.assertEqual(unverified_ref_from_envelope(good)["integrity_status"], "not_verified")

    def test_owner_generic_envelope_tamper_refused_before_projection(self):
        env = self.put()
        path = self.store.observations / (env["observation_id_str"]+".json")
        edited = dict(env)
        edited["source"] = dict(env["source"], reference_frame_id_str="fixture.other")
        path.write_bytes(encoded(edited))
        with self.assertRaises(IntegrityError):
            verified_ref_from_store(self.store, env["observation_id_str"])

    def test_consumer_review_does_not_change_owner_store_or_owner_reference(self):
        env = self.put()
        ref = self.verified(env)
        before = self.snapshot_files()
        original = encoded(ref)
        row = self.view(ref, cal())
        row["ri_reference_metadata"]["source_id"] = "fixture.changed"
        self.assertEqual(encoded(ref), original)
        self.assertEqual(self.snapshot_files(), before)
        self.assertEqual(self.verified(env), ref)

    def test_actual_reference_positive_authority_or_native_cal_extension_refused(self):
        ref = self.verified(self.put())
        for field in ("source_verified", "robot_binding_verified", "history_committed", "actuation_enabled"):
            with self.subTest(field=field), self.assertRaises(ReviewError):
                self.fixture.review(SCOPE,(SLOT,),(link(ri_reference_bytes=encoded(dict(ref,**{field:True}))),))
        physical = dict(ref, origin_status="source_claimed_physical")
        with self.assertRaises(ReviewError):
            self.fixture.review(SCOPE,(SLOT,),(link(ri_reference_bytes=encoded(physical)),))
        with self.assertRaises(ReviewError):
            self.fixture.review(SCOPE,(SLOT,),(link(cal_position_bytes=cal(native_encoder_count=42),
                                                     ri_reference_bytes=encoded(ref)),))

    def test_real_body_labels_are_not_admitted_by_existing_fixture_consumer(self):
        ref = self.verified(self.put())
        foreign = BodyScope("robot.example","revision.example")
        with self.assertRaises(ReviewError):
            self.fixture.review(foreign,(SLOT,),(link(scope=foreign,ri_reference_bytes=encoded(ref)),))

    def test_coverage_hash_verified_reference_remains_unknown_across_dimensions(self):
        ref = self.verified(self.put())
        report = self.coverage.review(SCOPE,(SLOT,),(link(ri_reference_bytes=encoded(ref)),))
        self.assert_no_authority(report)
        dims = report["rows"][0]["dimensions"]
        for d in ("structural","observational","behavioral","predictive"):
            self.assertEqual(dims[d]["knowledge_status"],"UNKNOWN")
        self.assertEqual(dims["observational"]["ri_reference_lane"],"UNBOUND_METADATA")
        self.assertEqual(dims["predictive"]["evidence_status"],"METHOD_NOT_IMPLEMENTED")

    def test_actual_owner_records_and_response_reports_refused_at_numeric_entry_points(self):
        first, second = self.distinct_pair()
        claims = self.pair(first,second)
        report = self.check_pair(claims)
        view = self.view(first, cal())
        for item in (first, encoded(first), view, claims[-1], report):
            with self.subTest(input_type=type(item).__name__), self.assertRaises(ReviewError):
                analyze_directional_fixture(CONTEXT,(item,),reference_assumption=REFERENCE_ASSUMPTION,
                                            magnitude_rad="0.4",baseline_rad="0")
        cohort = ConditionCohort("fixture.cohort.rejected",CONTEXT,"fixture.pose","fixture.load",
                                 "0.4","0",(report,))
        with self.assertRaises(ReviewError):
            fit_expected_response(cohort,reference_assumption=REFERENCE_ASSUMPTION)
        origin = TrialOrigin(CONTEXT.trial_ref,"fixture.group","fixture.source",
                             first["payload_sha256_hex"])
        with self.assertRaises(ReviewError):
            freeze_predictive_catalog((ProvenancedCohort(cohort,(origin,)),),
                                      reference_assumption=REFERENCE_ASSUMPTION)

    def test_explicit_synthetic_numeric_authoring_still_does_not_prove_admission(self):
        # The local Python fixture boundary cannot authenticate the origin
        # of arbitrary values that a caller deliberately retypes.
        first, second = self.distinct_pair()
        report = self.check_pair(self.pair(first,second))
        self.assertFalse(report["response_analysis_qualified"])
        rows = tuple(SyntheticTrial(replace(CONTEXT,trial_ref="fixture.numeric."+str(i)),
                                    "0.4","0.4","0","0.125","COMPLETE") for i in range(2))
        cohort = ConditionCohort("fixture.cohort.synthetic",CONTEXT,"fixture.pose",
                                 "fixture.load","0.4","0",rows)
        model = fit_expected_response(cohort,reference_assumption=REFERENCE_ASSUMPTION)
        held = replace(cohort,cohort_ref="fixture.cohort.held",
                       trials=(replace(rows[0],context=replace(CONTEXT,trial_ref="fixture.numeric.held")),))
        r = evaluate_expected_response(model,held)
        self.assertEqual(r["compared_trial_count"],1)
        self.assertEqual(r["rows"][0]["residual_rad"],"0")
        self.assertEqual(r["physical_execution"],"HOLD")
        self.assertEqual(r["predictive_knowledge"],"UNKNOWN")
        self.assertIs(r["prediction_qualified"],False)
        self.assertIs(r["source_access_verified"],False)


if __name__ == "__main__":
    unittest.main()

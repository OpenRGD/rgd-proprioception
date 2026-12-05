"""Local scientific questions over fixture coverage, never physical procedures."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib

from .body_state import BodyScope, JointSlot, FixtureLink, ReviewError, _parse
from .knowledge_coverage import KnowledgeCoverageReviewer

PROTOCOL_ID = "PROP_RESEARCH_QUESTIONS_V0_1_CANDIDATE"
LEGACY_PROTOCOL_ID = "OPENRGD_PROPRIOCEPTIVE_COMMISSIONING_V0.7"
CAL_REGISTRY_COMMIT = "466a3e1fb24648a6d75d91435a0e439883af0ce0"
CAL_REGISTRY_BLOB = "33a591df474f4eece7bf0b1b1ee4c43c337973f7"
CAL_REGISTRY_PATH = "docs/compatibility/cal-guided-procedures.v0.1-candidate.json"
MAX_REGISTRY_BYTES = 65536


@dataclass(frozen=True)
class Requirement:
    role_id: str
    owners: tuple[str, ...]
    evidence_needed: str


@dataclass(frozen=True)
class Question:
    phase_id: str
    legacy_name: str
    question: str
    scope_kind: str
    dimensions: tuple[str, ...]
    requirements: tuple[Requirement, ...]
    cal_referrals: tuple[str, ...]
    interpretation_limit: str
    legacy_optional: bool = False


BODY = Requirement("BODY_REVISION_AND_COORDINATE", ("Core/Foundation", "EVOL"),
                   "Exact applicable body revision, component, joint, coordinate and frame references.")
SOURCE = Requirement("ADMITTED_BODY_OBSERVATION", ("Body Adapter", "PERIPH", "RI"),
                     "Authorized original and normalized observation, source binding, quality and native reference semantics.")
CONTROLLER = Requirement("CONTROLLER_CONTEXT", ("Body Adapter", "Operation", "CAL"),
                         "Controller profile commitment applicable to the action and body revision; distinguish current, other and unknown.")
TIME = Requirement("QUALIFIED_TEMPORAL_RELATION", ("Chronograf", "RI"),
                   "Source and receipt domains, boot/session, uncertainty and qualified relation to action and observation.")
ACTION = Requirement("REALIZED_ACTION_OUTCOME", ("Operation", "Somatic", "Motion"),
                     "Distinct requested, accepted and actually realized action and outcome references, including incomplete or aborted outcomes.")
CONDITIONS = Requirement("CONDITION_CONTEXT", ("Operation", "CAL", "PROPRIO"),
                         "Explicit method, whole-body posture, load, direction, controller and observation conditions.")
METHOD = Requirement("REVIEWED_ANALYSIS_METHOD", ("PROPRIO", "CAL"),
                     "Versioned analysis method, supported domain, comparability and uncertainty treatment.")
REFERENCE = Requirement("METROLOGICAL_REFERENCE", ("CAL",),
                        "Applicable CAL record and, for an identified physical parameter claim, the corresponding independent reference review.")
RESPONSE = (BODY, SOURCE, CONTROLLER, TIME, ACTION, CONDITIONS, METHOD)

# Local research requirement labels are not CAL evidence roles or Core contracts.
# The historical phase names preserve lineage; the questions are deliberately
# rewritten as requests for evidence, not runnable experimental steps.
QUESTIONS = (
    Question("P0", "Body identity and semantic geometry",
             "Which body structure, coordinates, references and present state can be evidenced?",
             "DECLARED_JOINT_SLOTS", ("structural", "observational"),
             (BODY, SOURCE, REFERENCE, TIME),
             ("CAL-PROC-INSPECT-01", "CAL-PROC-ENCODER-01", "CAL-PROC-DATUM-01",
              "CAL-PROC-SAVED-01", "CAL-PROC-TRANSMISSION-01"),
             "A declared slot or saved reference is not verified physical identity or current pose."),
    Question("P1", "Controller provenance",
             "Which controller context actually produced each body-response record?",
             "DECLARED_JOINT_SLOTS", ("structural", "behavioral"),
             (BODY, CONTROLLER, SOURCE, TIME, ACTION),
             (),
             "Do not borrow evidence across controller commitments or retroactively fill unknown provenance."),
    Question("P2", "Static holding",
             "What static holding drift was observed under the documented conditions?",
             "DECLARED_JOINT_SLOTS", ("observational", "behavioral"),
             RESPONSE + (Requirement("HOLD_INTERVAL_RECORD", ("Operation", "Somatic", "RI"),
                                      "Recorded holding state, interval, target and non-target feedback, and outcome; distinguish torque state from motion."),),
             (),
             "A holding record is not a safe resting pose, a stiffness coefficient or permission to enable torque."),
    Question("P3", "Small-signal amplitude map",
             "How does small-signal response vary with direction, amplitude, repetitions and return outcome?",
             "DECLARED_JOINT_SLOTS", ("observational", "behavioral"),
             RESPONSE + (Requirement("DIRECTIONAL_RESPONSE_RECORDS", ("Operation", "RI", "PROPRIO"),
                                      "Matched directional response and return observations with realized inputs and repeatability evidence."),),
             ("CAL-PROC-HYSTERESIS-01", "CAL-PROC-ENCODER-01"),
             "No inherited amplitudes or settling thresholds; observed spacing is not native resolution and response hypotheses are not calibrated parameters."),
    Question("P4", "Progressive operational-range discovery",
             "Which coordinate interval was actually observed, under which conditions and with what unresolved boundaries?",
             "DECLARED_JOINT_SLOTS", ("observational", "behavioral"),
             (BODY, SOURCE, CONTROLLER, TIME, CONDITIONS, METHOD, REFERENCE,
              Requirement("RANGE_CONTEXT_AND_OUTCOME", ("Operation", "Somatic", "RI"),
                          "Existing bounded observation and outcome records; distinguish observed endpoints, unobserved gaps and independently owned commissioned constraints.")),
             ("CAL-PROC-RANGE-01",),
             "Observed extrema do not establish connected corridors, mechanical stops, safe envelopes or permission to explore."),
    Question("P5", "Temporal response",
             "Which time-resolved response, onset and settling claims are supported by the recorded action and observations?",
             "DECLARED_JOINT_SLOTS", ("observational", "behavioral"),
             RESPONSE + (Requirement("TIME_RESOLVED_TRACE", ("Somatic", "Motion", "RI", "Chronograf"),
                                      "Original trace and qualified action/observation relation; preserve missing onset, incomplete settling and software latency separately."),),
             (),
             "No time inferred from receipt alone, no latest-by-list-order and no watchdog or default onset threshold."),
    Question("P6", "Pose and load sensitivity",
             "How does response differ across comparable documented posture and load contexts?",
             "DECLARED_JOINT_SLOTS", ("behavioral", "predictive"),
             RESPONSE + (Requirement("MATCHED_POSE_LOAD_CONTEXTS", ("EVOL", "Operation", "RI", "PROPRIO"),
                                      "Distinct documented whole-body pose/load contexts and comparable realized-action observations; preserve confounders."),),
             ("CAL-PROC-FRICTION-01", "CAL-PROC-COMPLIANCE-01", "CAL-PROC-EFFICIENCY-01"),
             "No causal or transferable coefficient inferred from mixed conditions; CAL referrals need a separate metrological method."),
    Question("P7", "Cross-joint and simultaneous-actuation coupling",
             "How do solo, ordered sequential and simultaneous responses differ for a reviewed coupling scope?",
             "OWNER_SCOPED_PAIR_SET", ("structural", "behavioral", "predictive"),
             RESPONSE + (Requirement("TOPOLOGY_AND_PAIR_SCOPE", ("Core/Foundation", "EVOL", "Motion"),
                                      "Reviewed body topology and selected interaction scope, not adjacent list entries."),
                         Requirement("MATCHED_COUPLING_RECORDS", ("Operation", "Somatic", "RI", "PROPRIO"),
                                     "Comparable solo, both sequential orders, co-directional and counter-directional records; non-target drift and recovery outcome separate.")),
             (),
             "No pair selection from slot order, no zero coupling from missing evidence and no automatic causal diagnosis."),
    Question("P8", "Controller characterization",
             "Which response differences are supported between explicitly separated controller profiles?",
             "DECLARED_JOINT_SLOTS", ("structural", "behavioral", "predictive"),
             RESPONSE + (Requirement("MATCHED_CONTROLLER_COMPARISON", ("Body Adapter", "Operation", "PROPRIO"),
                                      "Documented distinct controller profiles with comparable body and condition context and separate response evidence."),),
             (),
             "No gain tuning or controller changes; do not merge profiles into a mechanical conclusion.",
             legacy_optional=True),
    Question("P9", "Semantic grounding and task proprioception",
             "Which multimodal and task-linked evidence supports a context-bound body-state or response interpretation?",
             "OWNER_SCOPED_TASK_CONTEXT", ("structural", "observational", "behavioral", "predictive"),
             RESPONSE + (Requirement("MULTIMODAL_ASSOCIATION", ("RI", "Perception", "CAL", "Chronograf"),
                                      "Reviewed frame, time, calibration and source relations for joint, inertial, visual, contact or other task evidence."),
                         Requirement("TASK_CONTEXT_AND_MODEL_REVIEW", ("COG", "PROPRIO", "MEMORY"),
                                     "Scoped task interpretation and, for prediction, model/version/domain, uncertainty and independent validation evidence.")),
             (),
             "No SELF binding, learned skill, task success or prediction inferred from co-attached metadata."),
)


class _CalCatalog:
    """Read only one exact owner catalog; not a CAL session reviewer."""
    def __init__(self, raw: bytes):
        if type(raw) is not bytes or not 0 < len(raw) <= MAX_REGISTRY_BYTES:
            raise ReviewError("Invalid CAL registry byte bound")
        blob_header = ("blob " + str(len(raw))).encode("ascii") + bytes([0])
        if hashlib.sha1(blob_header + raw, usedforsecurity=False).hexdigest() != CAL_REGISTRY_BLOB:
            raise ReviewError("CAL registry pin mismatch")
        doc = _parse(raw, MAX_REGISTRY_BYTES)
        if (doc.get("schema_version") != "cal.guided-procedure-registry.v0.1-candidate"
                or doc.get("status") != "non_normative"
                or doc.get("physical_execution") != "HOLD"
                or any(value is not False for value in doc["authority"].values())):
            raise ReviewError("Unexpected CAL registry disposition")
        self.raw_sha256 = hashlib.sha256(raw).hexdigest()
        self._procedures = {item["procedure_id"]: item for item in doc["procedures"]}

    def referral(self, procedure_id: str) -> dict:
        item = self._procedures[procedure_id]
        if item["physical_execution"] != "HOLD" or item["grants_authority"] is not False:
            raise ReviewError("Unexpected CAL procedure authority")
        return {
            "procedure_ref": {"ref": "cal-procedure:" + procedure_id, "raw_sha256": self.raw_sha256},
            "procedure_version": item["version"],
            "output_families": list(item["output_families"]),
            "required_context": list(item["required_context"]),
            "required_estimation_roles": list(item["required_estimation_roles"]),
            "required_validation_method": item["required_validation_method"],
            "required_validation_roles": list(item["required_validation_roles"]),
            "acquisition_class": item["acquisition_class"],
            "relation": "POTENTIALLY_RELEVANT_OWNER_REVIEW_ONLY",
            "selection_status": "NOT_SELECTED_OR_EVALUATED",
            "physical_execution": "HOLD",
            "grants_authority": False,
        }


def _target(question, row):
    applicability = row["declared_applicability"]
    excluded = applicability == "NOT_APPLICABLE"
    return {
        "joint_ref": row["joint_ref"],
        "coordinate_ref": row["coordinate_ref"],
        "frame_ref": row["frame_ref"],
        "declared_slot_applicability": applicability,
        "question_applicability": "OUTSIDE_DECLARED_SLOT" if excluded else "UNKNOWN",
        "answer_status": "OUTSIDE_DECLARED_SLOT" if excluded else "UNRESOLVED",
        "dimension_context": {
            name: row["dimensions"][name]["evidence_status"] for name in question.dimensions
        },
    }


class ResearchProtocolReviewer:
    """Describe unresolved questions and evidence needs from the actual coverage.

    No caller-supplied coverage report, evidence-role assignment, CAL session,
    goal admission, executable recipe, priority, or physical action.
    """
    def __init__(self, *, cal_schema_bytes: bytes, ri_schema_bytes: bytes,
                 cal_registry_bytes: bytes):
        self._catalog = _CalCatalog(cal_registry_bytes)
        self._coverage = KnowledgeCoverageReviewer(cal_schema_bytes=cal_schema_bytes,
                                                   ri_schema_bytes=ri_schema_bytes)

    def review(self, scope: BodyScope, slots: tuple[JointSlot, ...],
               links: tuple[FixtureLink, ...]) -> dict:
        coverage = self._coverage.review(scope, slots, links)
        questions = []
        for question in QUESTIONS:
            per_slot = question.scope_kind == "DECLARED_JOINT_SLOTS"
            questions.append({
                "phase_id": question.phase_id,
                "legacy_name": question.legacy_name,
                "question": question.question,
                "scope_kind": question.scope_kind,
                "scope_status": ("DECLARED_SLOTS_ONLY" if per_slot else
                                 "UNRESOLVED_PAIR_SELECTION" if question.scope_kind == "OWNER_SCOPED_PAIR_SET"
                                 else "UNRESOLVED_TASK_SCOPE"),
                "dimensions": list(question.dimensions),
                "legacy_optional": question.legacy_optional,
                "answer_status": "UNRESOLVED",
                "targets": [_target(question, row) for row in coverage["rows"]] if per_slot else None,
                "evidence_requirements": [
                    {"local_role_id": req.role_id, "owners": list(req.owners),
                     "evidence_needed": req.evidence_needed, "status": "NOT_ESTABLISHED_BY_FIXTURE"}
                    for req in question.requirements
                ],
                "cal_referrals": [self._catalog.referral(pid) for pid in question.cal_referrals],
                "interpretation_limit": question.interpretation_limit,
                "physical_execution": "HOLD",
            })
        return {
            **{key: value for key, value in coverage.items()
               if key not in ("rows", "assessment_kind")},
            "assessment_kind": "LOCAL_RESEARCH_REQUIREMENTS_FIXTURE",
            "protocol_id": PROTOCOL_ID,
            "legacy_protocol_id": LEGACY_PROTOCOL_ID,
            "cal_registry": {
                "commit": CAL_REGISTRY_COMMIT, "git_blob": CAL_REGISTRY_BLOB,
                "raw_sha256": self._catalog.raw_sha256,
                "path": CAL_REGISTRY_PATH, "use": "REFERENCE_ONLY",
            },
            "questions": questions,
            "physical_execution": "HOLD",
            "question_dispatch_enabled": False,
            "calibration_procedure_execution_enabled": False,
        }

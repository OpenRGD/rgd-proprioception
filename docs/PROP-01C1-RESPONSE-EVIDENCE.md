# PROP-0.1C.1 — Empirical Response Evidence Model

**Synthetic fixture-only / local Python review / non-actuating.** Parent [PROP #6](https://github.com/OpenRGD/rgd-proprioception/pull/6) exact 197c69add6dd538536907f6147a7c27840277550. All real-source adoption, actual association, metrology and operation gates HOLD.

## Recovered research and owner boundaries

Reviewed the actual private Fedora source export (learning._joint_samples, _joint_metrics, runtime.characterize_temporal, actuation timing selection), original single/multi-joint motion reports, historical Motion 0.1.13 and Somatic dev.3 archives. Original reports and source remain private. Field semantics, not raw records or experimental defaults, are recovered here. The private audit records file SHA-256 separately.

- Requested delta/target and effective planned target are not the same as accepted action. Historic Motion DispatchRecord / MotionDispatchReceipt provide commanded position and backend dispatch metadata; ObservationRecord / ObservedJointState provide separate read result and timestamp domain. Reported COMPLETE does not establish physical application, accurate tracking, task success or recovery.
- Host dispatch/read intervals and sample index associations are not sensor-event time, clock qualification or causality. A missing adapter observation tick stays missing. The legacy PRE_SEND_ACTION_MONOTONIC convention is a reported host timing basis, not a Chronograf proof.
- Historical multi-joint sent_positions and observed_positions remain distinct; no assumed synchronized sampling or topology. Legacy gain and confidence calculations use requested delta and heuristic thresholds; do not port them as realized-input estimators.
- Historical Somatic dev.3 CandidateMotionFrame, MotorCommandFrame, RobotStateFrame, SomaticTraceFrame and TickOutcome are synthetic candidates. normal_dispatched, decision, command/sensor sequence and safe-state confirmation are distinct. No current owner-admitted physical exchange found in reviewed material. Do not copy or modify Rust here.

Reviewed actual [Core Somatic translation contract](https://github.com/OpenRGD/openrgd/blob/55a034ceb1cdaab8bed6848fcdde85c9436bc9e0/contracts/agent/v0.1.0/contracts/02_SOMATIC_TRANSLATION_CONTRACT.md), CapabilityPlan and DecisionTrace schemas at that pin, and [Core-B #11](https://github.com/OpenRGD/openrgd/pull/11) EffectRequest/EffectGateDecision. Plan, decision and admission are not an execution receipt. Core/Operation/Somatic requested owner response on prior handoff remains unresolved. [CAL #30](https://github.com/OpenRGD/rgd-calibration/pull/30) and [RI #20](https://github.com/OpenRGD/rgd-reality-ingress/pull/20) are supplied/passive and synthetic lease candidates, not native joint admission. Existing CAL/RI schema and CI pins remain unchanged. No new canonical schema, resolver, acquisition, time engine, authority or CAL procedure validator.

## Local trial model

`TrialContext` declares one fixture body/revision, one existing JointSlot (joint/coordinate/frame), trial reference, controller digest, conditions/method/calibration references. These are opaque context declarations, not verified scope. Missing context is explicit. No arbitrary grouping across trials or controllers. Only one joint per review; no pair selection, force/effort analysis or multimodal fusion.

`StageClaim` declares a role, availability and (only when SUPPLIED) a fixture artifact reference and a claimed raw SHA-256. No owner payload is accepted for these lanes; the digest is NOT independently verified. An outcome label is allowed only on ACTION_OUTCOME and RECOVERY_OUTCOME. The local labels distinguish stages; they are not normative owner statuses or an executable state machine. `ObservationClaim` uses the actual existing FixtureLink, validated by the actual FixtureReviewer on each selected endpoint (plus one empty-link scope validation). No caller-created review dict, replacement validator or new observation wire format.

| Lane | Meaning (declared only) |
| --- | --- |
| REQUESTED_ACTION | Requested intent/target reference |
| ACCEPTED_ACTION | Independent accepted action record reference, not inferred from requested |
| DISPATCH_RECEIPT | Backend delivery/dispatch reference, not evidence of physical realization |
| REALIZED_ACTION | Separate owner record claim for realized input; no real verifier exists here |
| ACTION_OUTCOME | COMPLETE / INCOMPLETE / ABORTED / FAILED / REJECTED / UNKNOWN |
| TEMPORAL_RELATION | Separate owner relation claim, no clock qualification |
| RECOVERY_OUTCOME | Independent optional recovery claim; NOT_REQUESTED may be explicitly claimed; missing never inferred |
| OBSERVATION_BEFORE / AFTER | Separate supplied legacy CAL position claims and/or unbound RI reference metadata |

All roles except recovery are required **for the local completed-trial metadata shape**, not for all research questions. A blocked or incomplete action remains meaningful historical evidence. Missing downstream role does not prove no action, failed response or zero. Recovery is never implied by completion and cannot authorize a recovery movement. A rejected outcome with accepted/dispatched/realized downstream declarations is flagged for review, not rewritten to a successful action.

Whole-trial preflight verifies exact declared scope/slot/context, bounded 32 declarations, existing record-size bound, role type and availability before inspecting any content. Excluded/unknown-applicability slots cannot carry claims. Any explicit WITHHELD/REDACTED/ERASED declaration holds the entire trial without parsing observations; missing/unknown distinct. Unavailable entries cannot carry payload or stage metadata. Multiple declarations for one role or reused stage reference/declared digest block inspection; do not pick latest or deduplicate. These are conservative local fixture policies, not global access/alias/erasure determinations. No partial values or stage IDs/digests in output.

Observation endpoint comparison is **metadata only**: null distinct from zero, RI metadata never a position, same/different reference-kind label, same/different boot label, integer tick order only for matching boot label. Unknown/placeholder boot labels cannot establish even a declared ordered pair. No time-domain inference or duration calculation; u64 ticks retained exactly through existing reviewer. Same reference label (including relative_only) is not a verified common origin. CAL record digest/evidence-ID overlap and RI ID/payload/reference digest equality flagged separately. Declared raw stage digest equality to inspected CAL-record, RI-reference or RI-payload digest is flagged separately; the stage claim is still unverified. Reuse is a diagnostic, not tamper or non-independence proof; distinct bytes are not proof of independence. No cross-record association, requested-to-realized correspondence or causal inference. No numerical response values, delta, gain, timing metrics, uncertainty, learning, coverage promotion or prediction.

Output uses stable role order, explicit gaps, claim dispositions and detached metadata. COMPLETE_DECLARATIONS is represented only by DECLARED_TRIAL_METADATA_COMPLETE_NOT_QUALIFIED when all required lanes supplied, context fields present, outcome claimed complete, two non-null CAL claims with nonempty (unresolved) evidence-ID lists, same known reference-kind label and increasing same-boot-label ticks, no detected reuse or ambiguity. This is intentionally a narrow synthetic shape; no actual qualified trial can be produced. Noncomplete/held/ambiguous/incomparable statuses distinct. All authority/physical verification flags false, freshness and behavioral knowledge UNKNOWN, physical_execution HOLD. This is not a safety gate. No dispatch, commands, thresholds, policy changes or recovery API.

## Acceptance and future work

Run inherited CI over new tests and all 72 prior methods, Python 3.10/3.12 normal/-O, actual pinned CAL/RI schemas and RI generic producer. Negative cases preserve role and context mismatch, unavailable/ambiguous content holds, reuse, false-authority/schema refusal, zero/null, missing and contradictory outcome claims, recovery independence, exact ticks, no values/IDs leaked, and deterministic detached output. No full legacy replay, native encoder, joint admission or independent owner conformance claimed.

Next: PROP-0.1C.2 — Directional Response & Repeatability. First agree owner-admitted realized-input and response record/time/condition contract. If unavailable, restrict work to clearly isolated synthetic arithmetic with explicit method assumptions, not positive knowledge or physical evidence. Do not treat this local declaration shape as qualified numerical input. CAL retains metrology/uncertainty and parameter acceptance; Operation/Somatic retains all execution and recovery authority.

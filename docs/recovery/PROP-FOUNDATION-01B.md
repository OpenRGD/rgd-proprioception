# PROP-FOUNDATION-01B — Legacy Recovery & Cross-Owner Migration

**Draft / partial recovery review / non-actuating.** Stacked on 01A #1 exact `776e8e707375779ab8f42e19b6351ffefef53bac`. No source migration, dependency adoption, registry update or physical permission.

## Recovered baseline

An archived legacy 0.9.3.dev0 source ZIP, readiness ZIP and eight ordered patches through PREARM 0.1B.4 were reconstructed in a private working directory. All ten input SHA-256 commitments and all 23 Python source commitments matched the prior functional inventory. The inventory includes 244 explicit function/method definitions (11 KEEP, 77 SPLIT, 104 MOVE, 52 LEGACY), 24 classes, 30 test files and 151 explicit test definitions. The previously reported host pytest regression was 165 passed (parametrization makes AST count different). Current host tree not yet verified.

Nine pure historical cases replayed against the reconstructed original sources: eight cases from test_proprioception.py (excluded the MemoryStore-dependent case and unrelated imports in a temporary test copy), plus the original test_actuation_profile.py. All nine passed; no physical access, no full suite rerun, no new implementation conformance. The historical tests are retained, including assertions for semantics that must change. Three additional synthetic counterexamples reproduced the defects below; reproducing a defect is not a safety pass.

A private source-only comparison exporter was independently exercised against the reconstruction: 55 expected files match (23 Python sources, command descriptor, 30 test files, pyproject). It must still be run on the actual Fedora tree. It does not import the legacy package or access a robot. Raw source, tests and reports are deliberately not committed here. Neither authority.py nor handoff.py was present in the recovered baseline; recover or explicitly record absence before complete inventory acceptance.

## Selective recovery (candidate; no copied code)

| Recovery unit | Legacy symbols | Keep / reconcile |
| --- | --- | --- |
| Coverage | proprioception.amplitude_coverage, build_proprioception_assessment | Keep per-body knowledge coverage and separate known/current/other/unknown controller evidence; remove safety readiness implications |
| Research protocol | PROTOCOL_PHASES, protocol_manifest, build_commissioning_plan | Preserve P0–P9 questions and checkpoint semantics, not executable command strings or active probes |
| Response statistics | learning._metrics, _joint_metrics, _mad, _joint_condition_profiles | Reuse reviewed pure statistical behavior after supplied-data extraction, exact context and uncertainty review; no memory writes |
| Response source extraction | learning._extract_pairs, _joint_samples, analyze_joint_episode, inspect_joint_memory | Replace store dependency with owner-authorized supplied records and explicit requested/accepted/realized associations |
| Timing and spacing | actuation._matching_temporal_event, _directional_temporal, _position_quantum_candidate | CAL/Chronograf/RI review before reuse; retain absent onset and observed-spacing distinction, no invented resolution or thresholds |
| Experimental interpretation | runtime characterize/compare methods | Extract only reviewed pure comparisons from mixed IO, commands, safety, timeline and persistence; no active experiment dispatch |
| Range / commissioned profile | runtime.reconsolidate_range, actuation.build_commissioned_actuation_profile | Preserve observed coverage versus declared/commissioned policy; Operation owns admissible corridors, CAL owns metrology, adapter owns transport facts |
| Gripper learning | learning.compile_gripper_skills and memory consolidation | Separate response knowledge from skill compilation/COG/Motion and Memory stores; percent is not joint angle |
| Non-PROPRIO | somatic, safety, grounded_*, somatic_projection, prearm*, contracts, profile, timeline, plugins, planners, runtime execution | Transfer requests to respective owners, not imports or wholesale source copies |

Detailed test disposition: [legacy test map](LEGACY_TEST_MAP.md). A candidate owner is not a migration approval.

## Negative acceptance requirements discovered in actual source

1. **Coverage is not validated evidence.** amplitude_coverage accepts step/settle/controller profile rows even with no supporting samples or bidirectional results. A synthetic row set with only those fields produced CURRENT_CONTROLLER_BASELINE. Preserve legacy coverage as historical claim, require exact evidence/condition/scope and explicit direction coverage for new assessments.
2. **Range coverage is not safety.** build_proprioception_assessment assigns SAFE_KINEMATIC_ENVELOPE_COMPLETE from amplitude, hold and range membership, without a connected operational corridor or independent operation admission. Synthetic inputs reproduced that label. Retire this label in new PROPRIO output; report knowledge coverage only. No replacement safety gate here.
3. **No arbitrary temporal selection.** _matching_temporal_event returns the final matching item in supplied order; a missing controller profile pin permits any controller. Synthetic inputs reproduced selection of another controller. Require explicit applicability, owner time/selection semantics and ambiguity handling. No latest inference from iteration order. _directional_temporal also defaults an onset threshold; do not port default as a physical or watchdog threshold.
4. **Read-only plan construction does not make its contents safe.** build_commissioning_plan generates executable legacy CLI strings, including execute flags. Preserve research question/checkpoint data, not runnable commands. No dispatch in PROPRIO.
5. **No metrological promotion.** The minimum distinct sampled position spacing is a candidate, not native encoder resolution. Threshold-based deadband/hysteresis hypotheses and legacy heuristic confidence are not calibrated parameters or probabilistic uncertainty.
6. **No mixed-condition aggregation.** _joint_condition_profiles groups step, settling, protocol and controller; future body/revision/coordinate/frame/pose/load/time bindings must be explicit or unresolved. Grouping by name is not physical binding. Coupling pair selection must use actual topology and reviewed scope, not arbitrary list adjacency.
7. **No historical authority.** Legacy PREARM tests must continue to establish non-authoritative candidate comparisons, never attested current readiness or ARM. Actual transport and protective stop belong outside PROPRIO.

## Gates for 01B closure

- Actual private host source export compared against the recovered 55-file baseline; inventory all differences and missing authority/handoff material.
- Review licensing/attribution, secret/private data and source provenance before any copy.
- Owner responses to [migration review requests](../handoffs/PROP-FOUNDATION-01B.md), with exact revisions and applicable contract maturity. Existing implementations preferred over new interfaces.
- Each proposed port gets a narrow pure supplied-data interface, preserved regression/justified changed semantics, adversarial fixtures and independent owner conformance. No dependency or publication solely from 01A/01B docs.
- Freeze legacy runtime unchanged until explicit migration acceptance and retirement decision.

Next candidate: PROP-0.1A supplied body-state/reference projection only after the relevant binding gates. Do not start a parallel acquisition, calibration, admission or history engine to bypass an unresolved owner.

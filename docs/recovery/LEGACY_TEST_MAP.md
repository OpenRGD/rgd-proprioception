# Legacy regression disposition — review register

30 files, 151 explicit test definitions in the reconstructed baseline. Operator-reported 165 collected cases passed previously; counts are not interchangeable. Every row is HOLD pending owner acceptance. A row is a proposed handoff of behavior or a negative fixture, not a request to copy the file or a claim that the owner lacks the function.

| Legacy test file (tests/) | Definitions | Proposed primary review | Acceptance boundary |
| --- | ---: | --- | --- |
| test_actuation_profile.py | 1 | PROPRIO / CAL / Motion | Observed spacing and directionality, adapter claims separate; scope and timing review |
| test_body_hold.py | 2 | PROPRIO / Operation | Retain static response analysis; actual test execution outside PROPRIO |
| test_command_plugin_descriptor.py | 1 | Module Manager | Use actual extension registry/ABI, no implicit install |
| test_contracts.py | 3 | Core / Somatic | Reuse owner agent contracts and trace commitments |
| test_controller_provenance.py | 3 | CAL / PROPRIO / Adapter | Separate controller groups and unknown provenance; exact binding not just digest |
| test_env.py | 1 | Host / Module Manager | Historical configuration compatibility; no secret/environment loader in PROPRIO |
| test_frontier_discovery.py | 4 | Operation / Somatic | Preserve connected-corridor negative cases; no range exploration in PROPRIO |
| test_grounded_safety.py | 8 | Operation / Somatic | Reference vs commissioned evidence, no unsafe transport claims |
| test_grounded_validation.py | 8 | Operation / Somatic | Preserve directional evidence without invented watchdog or authority |
| test_joint_amplitude_sweep.py | 2 | Operation / PROPRIO | Separate bounded experiment execution from coverage analysis |
| test_joint_condition_profiles.py | 1 | PROPRIO / CAL | Missing context stays unknown |
| test_joint_coupling.py | 7 | PROPRIO / Motion / Operation | Matched comparison, incomplete does not mean no effect; no recenter command in PROPRIO |
| test_joint_learning.py | 1 | PROPRIO / CAL | Directional response and hypotheses, supplied evidence |
| test_memory_chronon_evidence.py | 1 | MEMORY / History | Preserve typed references; no competing store |
| test_memory_learning.py | 2 | MEMORY / PROPRIO / COG | Preserve older evidence without claiming current applicability, separate skills |
| test_prearm.py | 11 | Operation / Somatic | Classification only, protective action independent |
| test_prearm_live.py | 23 | Operation / Somatic / RI | Non-authoritative comparisons and lifecycle, no hardware import in PROPRIO |
| test_prearm_readonly.py | 14 | Operation / Somatic | Synthetic fixture cannot establish real physical admission |
| test_proprioception.py | 9 | PROPRIO | Coverage/protocol behavior; explicitly replace unsafe maturity labels and command strings |
| test_proprioception_status.py | 1 | PROPRIO / Operation / RI | Historical fact not safe corridor; supplied data, no store or device reader |
| test_range_discovery.py | 10 | Operation / Somatic / CAL | Envelope/corridor guards and separate physical admission |
| test_safety.py | 6 | Operation / Somatic | Independent runtime safety/authorization; no second gate in PROPRIO |
| test_scientist_joint.py | 1 | PROPRIO / COG / Operation | Research design only; no intent dispatch |
| test_scientist_planner.py | 1 | PROPRIO / COG / Operation | Research design only; no intent dispatch |
| test_somatic_joint.py | 1 | Core / Somatic | Capability schema enforcement |
| test_somatic_projection.py | 15 | Core / Operation / Somatic | Reuse canonical loader and retain non-ready/nominal vs physical boundaries |
| test_somatic_projection_compile.py | 10 | Operation / Somatic / Core | Explicit joint order and commitment, tamper rejection, no authority |
| test_temporal_response.py | 1 | PROPRIO / Chronograf / Adapter | Dispatch/observed distinction; independent timing semantics |
| test_timeline.py | 1 | History / Physics | Legacy migration evidence; no new timeline writer |
| test_timeline_causality.py | 2 | History / Chronograf / Physics | Causal/anchor namespace semantics under actual owners |

**Total: 151.** Nine historical pure cases were executed locally as described in the [recovery review](PROP-FOUNDATION-01B.md). No owner tests, current Fedora full suite or deployed system validated by this register. Store test identities and source commitments in the private inventory; do not upload private fixtures by default.

## Port rules

Keep the original baseline frozen and independently rerunnable. New tests should demonstrate both preservation of correct behavior and deliberate rejection of unsafe or ambiguous legacy semantics. A changed assertion must name the reviewed owner contract, explain why the change is necessary, and show negative coverage. Require current host comparison and actual owner conformance before changing dependency pins or retiring a legacy path.

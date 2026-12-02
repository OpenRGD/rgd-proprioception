# Proprioception development roadmap

All milestones are proposed, with separate review, source merge, release and host acceptance decisions.

| Milestone | Objective | Gate |
| --- | --- | --- |
| PROP-FOUNDATION-01A | Scientific scope and owner review | Documentation candidate; no runtime |
| PROP-FOUNDATION-01B | Exact legacy source inventory and owner dispositions | Verify host baseline, rights, test provenance and handoffs |
| PROP-0.1A | Body state and observation references | Reuse owner-provided RI/Core/CAL/EVOL/time contracts; synthetic only; unknown stays unknown |
| PROP-0.1B | Coverage and evidence quality | Explicit missing/unbound/incompatible data, no authority or independent freshness assertion |
| PROP-0.1C | Empirical response analysis | Actual realized-command references, compatible evidence, CAL parameter boundary |
| PROP-0.1D | Expected vs observed response | Independent replay, conditional predictions and residuals with uncertainty |
| PROP-0.2 | Multimodal proprioception | Reviewed frame/time/calibration binding and fusion uncertainty |
| PROP-0.3 | Conditional predictive body models | Held-out evidence, domain shift, abstention and model versioning |
| PROP-0.4 | Consumer integration | COG/Somatic/Console conformance, packaging and separately reviewed host lab |

### Current holds

- No implementation or packaging/release authorization from a documentation merge.
- No automatic migration or adoption of owner draft contracts.
- No active commissioning, safe-stop, ARM, torque-enable or motion in PROPRIO.
- No reinterpretation of archived samples as present observations or enlargement of operational limits.
- No competing motor planning module; Core and Somatic own the separate allocation review.
- No changes to the previous Fedora runtime, robot configuration or other owner repositories in 01A.

The first executable increment must remain a small pure supplied-evidence consumer. A missing owner interface is a recorded blocker, not a reason to synthesize authority or duplicate an owner.

# RGD-PROPRIOCEPTION

Evidence-grounded body awareness, empirical response modeling and multimodal proprioceptive intelligence for OpenRGD.

**PROP-FOUNDATION-01A — documentation-only foundation proposal.** Not a released module, physical certification, runtime dependency or authority to actuate.

## Mission

Enable an embodied agent to acquire, understand and refine knowledge of its own body, distinguishing what it observes, estimates, predicts and does not know.

Proprioception derives context-bound body-state and response assessments from owner-supplied evidence. It does not open devices, calibrate motors, write the canonical model, authorize movement or execute plans.

## Scope

- Body state and coverage, including explicit uncertainty, unavailable components and reference-frame ambiguity.
- Empirical command/response relationships, including directional, load, posture and coupling dependence.
- Context-bound expectations, residuals and evidence for revising a body-response model.
- Multimodal proprioception using authorized joint, inertial, contact and other observations.
- A non-actuating research protocol for evaluating body knowledge.

The historical embodied-runtime work is a research baseline, not a package dependency or an automatic migration. Preserve its evidence, safety restrictions, regression cases and attribution; recover only independently reviewed pieces.

## Architecture and development

- [Scientific scope and owner boundaries](docs/ARCHITECTURE.md)
- [Selective legacy recovery and acceptance](docs/MIGRATION.md)
- [Development roadmap and gates](docs/ROADMAP.md)
- [Cross-owner review requests](docs/handoffs/PROP-FOUNDATION-01A.md)

Proposed future module identifier: `org.openrgd.proprioception`. No Registry entry, module manifest, executable service, dependency lock, API or version release is introduced by this increment.

Licensed under MIT; original and third-party material retains applicable attribution and licensing. Private physical observations are not included.

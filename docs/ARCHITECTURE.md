# PROP-FOUNDATION-01A — scientific scope and ownership

Status: PROPOSED / non-actuating / documentation only. No owner acceptance, normative contract or physical runtime implied.

## Scientific objective

Proprioception answers: what is known about the body's present state and response, under which conditions, with what quality and uncertainty? The computational interpretation includes joint state, relative segment orientation, response to realized commands and multimodal state estimation. A body-response estimate is not a medical/neuroanatomical equivalence, a world model or a safety certificate.

Four distinct classes must remain distinguishable:

| Class | Meaning |
| --- | --- |
| Observed | A reference to an actual source observation, with its native semantics and quality preserved |
| Estimated | A derived state with an identified algorithm, input evidence, frame, scope, conditions and uncertainty |
| Predicted | A conditional response expectation, with a model/version, stated horizon and supported domain |
| Unknown | Missing, unavailable, stale, unbound, incompatible or otherwise insufficient evidence; never a fabricated zero |

A derived residual compares compatible predictions and subsequent observations only. A discrepancy is not automatically a fault, calibration correction, fatigue diagnosis, new operating limit or reason to issue a command.

## Owner boundaries

| Owner | Owns | PROPRIO boundary |
| --- | --- | --- |
| Core / Foundation / Operation | Canonical vocabulary, model, capabilities, cross-domain contracts and operational policy | Consume exact reviewed references; never edit or replace the canonical model or policy |
| Reality Ingress (RI) | Original and normalized observation provenance, retention and scoped access | Consume supplied evidence references/authorized views; no second acquisition or evidence store |
| PERIPH / Body Adapter | Device ownership, lifecycle, hardware-specific transport and native semantics | No device handles, direct read/write, independent polling, ownership grants or bus commands |
| RGD-CAL | Parameter metrology, calibration records, uncertainty, applicable corrections | Consume accepted or explicitly candidate calibration references; no parallel metrology engine or hidden conversions |
| EVOL / Foundation | Body revisions, AsBuilt, continuity and applicability of body-specific claims | Bind assessments to the exact supplied revision/instance scope; no identity enrollment or mutation |
| Chronograf / Physics / History | Qualified time and causal/history semantics | Preserve clock domains and owner references; no restamping, clock equivalence or canonical writer |
| RGD-MEMORY | Derived history/memory projections and retrieval | Provide bounded derived assessments when authorized; no competing memory or history database |
| RGD-COG | Cognitive proposals, attention, goal and Work admission | Consume assessments as evidence, not direct commands or cognitive admission |
| Operation / Somatic / Motion | Intent translation, capability plans, independent operational admission, trajectories, execution, feedback and veto (exact allocation pending owner review) | Supply body evidence and uncertainty; no plan admission, execution authority, watchdog thresholds or protective actions |
| Console | Operator display and diagnostics | Render provenance, coverage, uncertainty and unavailable states; no additional writable calibration or readiness authority |
| Module Manager | Module discovery, integrity and lifecycle | Later consume approved packaging; no parallel plugin manager |

This is a proposed allocation, not an assertion that all owners have released these interfaces. In particular, the motor-intent translation and control-plane allocation is a separate Core/Somatic decision; PROPRIO must not absorb it.

## Data flow (logical, not a deployed transport)

    owner-supplied observation references + applicable body/calibration context
                    + qualified timing/quality metadata
                                  |
                                  v
                        PROPRIO derived assessment
                     observed / estimated / predicted / unknown
                                  |
                                  v
                 scoped consumer view (COG / Somatic / Console)

For response studies, a separately authorized operation may supply references to the *actual* realized command, outcome and subsequent observations. Requested versus accepted versus realized command and observation times must not be conflated. The module defines questions and analyzes data; it does not dispatch experiments to physical hardware. Consumers may independently reject any assessment.

Keep offline research and asynchronous assessment outside the deterministic execution loop. Any future loop consumer requires explicit bounded interface, timing and independent safety review. No hard-real-time performance claim.

## Invariants for future implementation

- No implied hardware identity from a configured label, matching motor IDs or a digest.
- No acceptance of evidence solely because a caller declares it verified; owner authority, current scope and applicability remain separate.
- No implicit conversion between degrees, radians, normalized gripper percent, native counts, coordinate frames or absolute/relative references.
- No interpolation, time synchronization, turn unwrapping, current pose or freshness invented from missing metadata.
- No global response model from one joint, direction, load, posture, firmware version or one robot. Preserve counterexamples and supported conditions.
- No widening a commissioned corridor, deriving mechanical limits from observed extrema, treating controller gains as calibration, or authorizing motion from an observed-consistent finding.
- Never grant operation authorization, torque enable, ARM, a command session or safe-stop authority.
- No private recordings, serial identifiers, credentials, machine paths or raw physical traces in public fixtures. Use synthetic evidence for public conformance until disclosure and rights are reviewed.

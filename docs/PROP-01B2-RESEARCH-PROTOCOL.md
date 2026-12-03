# PROP-0.1B.2 — Proprioceptive Research Protocol & Evidence Requirements

**Draft / synthetic fixture only / non-actuating.** Parent [PROP #5](https://github.com/OpenRGD/rgd-proprioception/pull/5) at 9ebcb3dd4f99077aee4561acd799b87caa57c1b2. The protocol is a local catalog of scientific questions and unresolved evidence requirements, not a CAL registry, experimental procedure, goal/Work scheduler, or operation admission.

## Legacy recovery and reinterpretation

Reopened the actual private Fedora source export verified in [01B.2](recovery/PROP-FOUNDATION-01B2.md), including proprioception.py, PROTOCOL_PHASES, protocol_manifest, build_commissioning_plan and the original tests. Preserve the ten phase IDs and names of OPENRGD_PROPRIOCEPTIVE_COMMISSIONING_V0.7, not its execution/status semantics. Historical C1–C8 mapped below for provenance. No legacy executable source, host configuration, raw evidence, numeric stimulus defaults, settling durations, range expansion, CLI commands or recenter instructions copied. Legacy source remains private and frozen. The new questions/roles are explicit design proposals.

| Phase | Question focus | Legacy checkpoint lineage | Epistemic dimensions |
| --- | --- | --- | --- |
| P0 Body identity and semantic geometry | Body, geometry, coordinates and state claims | Inventory; C8 consolidation | Structural, observational |
| P1 Controller provenance | Exact profile and evidence applicability | Context across C1–C7 | Structural, behavioral |
| P2 Static holding | Documented holding drift | C1 | Observational, behavioral |
| P3 Small-signal amplitude map | Directional and amplitude response, return and repeatability | C2 | Observational, behavioral |
| P4 Progressive operational-range discovery | Already observed interval and gaps; no discovery dispatch | C3 | Observational, behavioral |
| P5 Temporal response | Action association, onset, settling, uncertainty | C4 | Observational, behavioral |
| P6 Pose and load sensitivity | Matched posture/load and confounders | C6 | Behavioral, predictive |
| P7 Cross-joint and simultaneous-actuation coupling | Reviewed topology scope and matched comparisons | C5 | Structural, behavioral, predictive |
| P8 Controller characterization | Separately scoped controller comparison (historically optional) | C7 | Structural, behavioral, predictive |
| P9 Semantic grounding and task proprioception | Task-linked multimodal evidence and conditional interpretation | C8 consolidation plus future multimodal research | All four |

The historical C8 was an evidence-linked body-schema consolidation, not a motor action. No phase is a prerequisite for movement; P8 optional is historical metadata, not permission to skip an operational requirement. P9 being future in the historical encoder-only baseline is not a non-applicability decision for a new body.

## CAL reuse without a parallel procedure engine

Read the actual CAL [procedure registry](https://github.com/OpenRGD/rgd-calibration/blob/466a3e1fb24648a6d75d91435a0e439883af0ce0/docs/compatibility/cal-guided-procedures.v0.1-candidate.json) at the already checked-out #30 pin, exact Git blob 33a591df474f4eece7bf0b1b1ee4c43c337973f7, identical to the #29 owner-return registry at 640616c40a7f8a1b8c93310ee6f9212feeb83e8e. Reviewed [owner design](https://github.com/OpenRGD/rgd-calibration/blob/640616c40a7f8a1b8c93310ee6f9212feeb83e8e/docs/CAL_SCHEMA_01E3A_PROCEDURES.md), actual Registry.reference() implementation and [PROP-CAL-01B return](https://github.com/OpenRGD/rgd-calibration/blob/640616c40a7f8a1b8c93310ee6f9212feeb83e8e/docs/handoffs/PROP-CAL-01B-RESPONSE.md). CAL retains procedure selection, typed session review, role assignment, evidence alias/availability, metrological qualification, approval and correction ownership.

| PROPRIO | Potential CAL referral (not automatically selected or required) |
| --- | --- |
| P0 | INSPECT, ENCODER, DATUM, SAVED, TRANSMISSION, depending on actual question |
| P3 | HYSTERESIS for an appropriate distinct method; ENCODER only if native observation and independent reference exist |
| P4 | RANGE observed coordinate interval only |
| P6 | FRICTION, COMPLIANCE, EFFICIENCY only if a separate discriminating metrological method supports that parameter |
| Other phases | No direct CAL procedure selected. In particular P7 is not assumed to be an independent single-axis transmission and P8 is not calibration/tuning. |

These referrals are not an exhaustive CAL catalog or an obligation to calibrate every parameter. Fetch no URLs at runtime. Exact immutable catalog bytes supplied by the fixture caller, bounded to 65536 bytes and checked against the Git blob; reuse the existing bounded JSON parser. Reference output uses CAL's actual reference form (cal-procedure:ID + raw registry SHA-256), exact version and descriptive context/role/method metadata. No registry copied, no CAL reviewer invoked, no CAL session assembled, no role coverage evaluated. Catalog identity is not authentication. Local question role IDs are separate from CAL role labels and never assigned to evidence. P3 preserves the owner's distinction between observed spacing and native encoder resolution, and between response hypotheses and hysteresis/backlash estimation. P4 observed range is not connected corridor, mechanical limit or safe envelope.

## Local review interface

ResearchProtocolReviewer(cal_schema_bytes=..., ri_schema_bytes=..., cal_registry_bytes=...).review(scope, slots, links) calls the actual KnowledgeCoverageReviewer once, retaining the existing validation/refusal chain and scope counts, dimension counts, availability distinctions and all authority flags. No externally supplied coverage result, additional record resolver, time service, device IO or owner dependency repin. Report is a detached local Python view, not a wire schema or canonical identity. It intentionally returns no raw observations, numeric positions, evidence IDs, source IDs or observation digests. The CAL registry hash is a catalog commitment, not an observation hash.

All ten questions remain UNRESOLVED. Each has explicit locally defined evidence needs and owner responsibilities, all NOT_ESTABLISHED_BY_FIXTURE. The existence of a declared slot or supplied unqualified claim is not a satisfied role. Evidence-status context comes from the actual coverage result, not inferred physical applicability. For eight per-slot phases, every declared slot remains visible in declared order, including unresolved applicability and explicit exclusions. Slot applicability is not applicability of a research question: even declared APPLICABLE slots yield question_applicability UNKNOWN. An excluded slot is OUTSIDE_DECLARED_SLOT only; it cannot establish a global phase as complete or not applicable. Pair (P7) and task (P9) scopes remain unresolved with null targets, even for one or zero declared applicable slots. No list adjacency, combinatorial pair generation, inferred SELF/task relation, auto-priority, queue, next step or goal.

Realized-action evidence, controller provenance, time qualification, matching conditions, observed range, response comparability and independent model validation are described as future requirements, not as satisfied inputs. No assumptions of currentness, sample independence, causality or operational safety from evidence labels or counts. No numerical estimator or predictive model introduced. All physical execution HOLD; question dispatch and CAL procedure execution disabled.

## Owner review and acceptance

Prior CAL #30 and RI #19/#20 (55fb244afa419436321582b0da5d56b3c5400e2c) reviewed as supplied-reference and synthetic lease candidates, not owner-admitted native joint sources. COG #21/#22 preserve independent Work admission and bounded evidence review; this catalog emits no COG goal/proposal or admission receipt. Console receives a future read-only question/evidence view, not a duplicate Calibration Studio. Existing owner gates remain HOLD.

The inherited CI checks unchanged CAL/RI source and schema pins, and runs all tests in Python 3.10/3.12 normal and -O. Added research tests use actual CAL registry bytes from the existing checkout and the original coverage/RI fixture helpers. Negative tests include wrong registry pin, native/response role substitution boundary, no procedure auto-selection, held/ambiguous links, null/zero/metadata lanes, unknown applicability, no pair inference, no fabricated task or answer, no commands/defaults/authority, parent refusal and detached results. No historical full-suite replay or actual hardware evidence.

Next: PROP-0.1C.1 — Empirical Response Evidence Model (offline). Review exact realized-action and response references with Operation/Somatic, CAL, RI and Chronograf before accepting response records or deriving conditional statistics. If those contracts remain unresolved, preserve HOLD and restrict subsequent work to independent synthetic analysis methods, not a new source or authority engine.

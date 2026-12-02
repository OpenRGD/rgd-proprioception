# PROP-0.1B.1 — Body Knowledge Coverage & Epistemic Assessment

**Candidate / synthetic fixture only / non-actuating.** Parent [PROP #4](https://github.com/OpenRGD/rgd-proprioception/pull/4) exact a2c381e0a5156e23bf1b9d75b4403430ada7c69d. This is a first pure knowledge-coverage projection, not a physical state estimator, calibrated parameter, live readiness or adoption of a new owner contract.

## Research lineage and ownership

Recover the *questions* of the historical P0–P9 protocol, not the original CLI or coverage-derived safety labels. [01B recovery review](recovery/PROP-FOUNDATION-01B.md) and [actual host addendum](recovery/PROP-FOUNDATION-01B2.md) document the preserved research and legacy negative cases. [01A.1](PROP-01A1-BODY-STATE.md) provides the actual bounded supplied-record reviewer. Use it once, without an externally supplied review result, second parser, new wire contract, owner store or resolver. No earlier module/test/workflow/pin is changed.

| Dimension | Research question | Implemented now | Still unresolved |
| --- | --- | --- | --- |
| Structural | Which body components, coordinates and relations are known? (P0/P1) | Declared joint-slot surface and applicability, all unverified | Actual Foundation/EVOL topology, AsBuilt, identity, controller and coordinate binding |
| Observational | Which body-state observations are available and qualified? (P0/P9) | Evidence and attachment classification, legacy CAL position claims and RI reference metadata distinguished | Authorized original/normalized source admission, reference semantics, qualified time, currentness, multimodal association |
| Behavioral | How does the body actually respond under specified conditions? (P2–P8) | Explicitly not evaluated | Realized-command association, repeatability, direction, load, posture, coupling and controller scope; CAL parameter boundary |
| Predictive | What conditional response can be expected and independently tested? (future extension of P2–P9) | Explicitly not evaluated | Model/version/domain/horizon, uncertainty and held-out verification; no learned model yet |

These are separate questions, not maturity levels. A value may be present while knowledge is UNKNOWN; evidence from one dimension is never a substitute for another. No controller, range, response or safety assertion is inferred from historical position or metadata. No percent, global score, confidence probability, threshold, motor experiment, readiness or safety label.

## Local API and semantics

`KnowledgeCoverageReviewer(cal_schema_bytes=..., ri_schema_bytes=...).review(scope, slots, links)` constructs and calls the original FixtureReviewer. Same immutable owner schema bytes, slot order, bounded collection and record policy, exact scope and refusal semantics. No revalidation of a caller-constructed result as evidence, no identity enrollment, timestamps, access lookup or numeric calculations.

Each slot has four dimension records: knowledge_status, evidence_status, basis. All applicable or unresolved slots have UNKNOWN knowledge in this increment. NOT_APPLICABLE reflects an explicit fixture declaration, not a verified fact about a physical body. Structural evidence is a declared slot, not a proven physical component, complete model or topology. Behavioral and predictive evidence is METHOD_NOT_IMPLEMENTED for applicable slots, not a zero response or evidence that a real capability is absent.

Observational evidence_status preserves the actual 01A.1 result and supplied availability claims. For a single inspected link, legacy_position_lane distinguishes VALUE_CLAIM (including zero), NULL_CLAIM and NO_CLAIM_IN_LINK; legacy_reference_kind_claim remains an unqualified label. RI is UNBOUND_METADATA or NO_REFERENCE_IN_LINK. Otherwise both lanes are NOT_INSPECTED. Withheld/redacted/erased/unknown/missing and ambiguity stay distinct; do not select content from ambiguous groups or treat availability as verified. Co-attachment never creates a CAL/RI association. No numeric positions, evidence IDs, source IDs, receipt ticks, payload or record digests are returned by the coverage projection.

Within inspected RI metadata, equality of original observation ID, payload digest and reference-record digest is reported separately per slot. Same ID with different reference-record bytes is a diagnostic flag, including potentially different serialization, not proof of tamper, source identity or chronology. Neither equality nor inequality proves independence. Ambiguous/unavailable groups are not inspected, there is no global alias/access/retention inference or authorization. Counts measure declared attachments per slot, not distinct samples, physical joints or independently observable sources.

scope_counts partitions the declared slot list into declared applicable, explicitly not applicable and unknown applicability. Per-dimension knowledge_counts and evidence_counts each partition the same complete declared list (including unknown and excluded slots). Observational lane counts also partition it; reference-kind counts count only inspected legacy claims. Count maps list present categories (absent category = zero for this exact fixture, not a physical absence). No denominator derived from the robot model, no ratio or vacuous completeness. The original reviewer authority and freshness flags are preserved, all false/UNKNOWN.

Example (illustrative, not robot data):

| Slot | Structural evidence | Observational evidence | Behavioral | Predictive |
| --- | --- | --- | --- | --- |
| fixture A | Declared applicable | Legacy value claim only | Not implemented | Not implemented |
| fixture B | Declared applicable | Unbound RI metadata only | Not implemented | Not implemented |
| fixture C | Declared applicable | Withheld | Not implemented | Not implemented |
| fixture D | Applicability unknown | Applicability unknown | Applicability unknown | Applicability unknown |
| fixture E | Declared excluded | Not applicable | Not applicable | Not applicable |

Knowledge counts per dimension: UNKNOWN 4, NOT_APPLICABLE 1. This is not a score of the whole body.

## Acceptance and gates

24 additional unittest methods exercise the actual original FixtureReviewer and pinned CAL and RI schemas/RI generic producer via retained fixture helpers. Inherited CI discovers both test files on Python 3.10/3.12 normal and -O, retains all 23 parent methods and exact schema/source pin checks. Negative cases include null/zero/relative claims, repeated/variant RI reference metadata, co-attachment, held and ambiguous links, explicit non-applicability versus unknown, cardinality partitions, refusal propagation, no values/identifiers in coverage, no safety aggregation and deterministic detached output. Source comparison to parent is additive only. CI result must be verified at the new head; no legacy full-suite rerun or actual owner acceptance implied.

CAL #30 E.3B.1 and RI #19 remain candidate, and their native joint admission/access/time gates remain HOLD. Structural owner applicability is not yet resolved. This slice deliberately stays independent of PROP-0.1A.2. Next: review the P0–P9 research question and evidence requirements (no runnable steps), then consider a bounded fixture-only empirical-response analysis with actual owner-defined realized-action association. Positive behavioral/predictive knowledge and physical source use remain HOLD pending the corresponding owner contracts and independent conformance.

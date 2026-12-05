# PROP-FOUNDATION-01B.2 — owner reconciliation return register

Review snapshot: 2026-12-02. This records received statements and reviewed source revisions, not independent owner adoption or dependency installation.

## CAL — candidate disposition received

[Direct formal return](https://github.com/OpenRGD/rgd-proprioception/pull/2#issuecomment-7349104061), [exact CAL response document](https://github.com/OpenRGD/rgd-calibration/blob/640616c40a7f8a1b8c93310ee6f9212feeb83e8e/docs/handoffs/PROP-CAL-01B-RESPONSE.md), [CAL #29](https://github.com/OpenRGD/rgd-calibration/pull/29) merged at 86a2eab17cd7529e965e2971358425994d062b61; CAL #28 merged at 096021b01dc29e1234973aca88b50f4cc96e10e3. These merges do not promote physical acceptance or the Registry pin.

| Slice | CAL disposition | PROPRIO consequence |
| --- | --- | --- |
| Observed lower/upper range | ACCEPT candidate knowledge | Reuse joint.observed_range_lower/upper and exact 01E.1/2B conditions, scope and paired-order rules; no safe envelope or commissioned corridor |
| Sample spacing | CHANGE | Retain observed-spacing statistic with method and source; never infer encoder resolution, native count or scale |
| Directional response, repeatability, deadband/hysteresis hypotheses | ACCEPT scoped research; HOLD calibrated value | Keep statistics and unresolved hypotheses; no equivalence between deadband/backlash/hysteresis, invented probability/uncertainty or unbound controller grouping |
| Physical parameter transfer and runtime use | HOLD | No calibration correction, accepted current body or motion authority |

Use actual versioned CAL model/session/estimate references and owner validation; no copy of CAL estimator or procedure engine. Preserve wrong-family/frame, digest-alias, replay/independence and per-estimate evidence-role negative cases. [Owner conformance return](https://github.com/OpenRGD/rgd-proprioception/pull/2#issuecomment-7349136315) reports 223 distinct methods and 20 green workflows on #29. This is CAL synthetic conformance, not private PROPRIO migration.

### Passive evidence follow-up

[CAL #30](https://github.com/OpenRGD/rgd-calibration/pull/30) is an open supplied-record candidate at 466a3e1fb24648a6d75d91435a0e439883af0ce0. [Owner handoff](https://github.com/OpenRGD/rgd-calibration/blob/466a3e1fb24648a6d75d91435a0e439883af0ce0/docs/handoffs/CAL-SCHEMA-01E3B1-TO-OWNERS.md) reviewed. [Exact run](https://github.com/OpenRGD/rgd-calibration/actions/runs/46921310947) completed SUCCESS at that head; [owner return](https://github.com/OpenRGD/rgd-proprioception/pull/2#issuecomment-7351415973) reports 254 distinct methods.

No accepted native joint/encoder source was identified by CAL; the older angular PositionObservation and Console physical observation are not proof of admission. Native count/resolution, independence of physical reference, qualified time, current applicability and actual access all remain unresolved. Keep boot/tick/reference-kind and unavailable/relative/unknown semantics; do not fabricate an RI-issued reference or restamp historical samples.

## Remaining owner review

| Owner | State | Next boundary |
| --- | --- | --- |
| Console | HOLD formal return | CAL's [comment on #24](https://github.com/OpenRGD/rgd-console/pull/24#issuecomment-7349110882) aligns coverage/admission and catalog display, not a Console owner acceptance of PROPRIO |
| RI/PERIPH/Adapter | HOLD joint/encoder admission | CAL's [comment on RI #17](https://github.com/OpenRGD/rgd-reality-ingress/pull/17#issuecomment-7349109892) and #30 identify missing original/normalized native record and source binding; no second reader or transport |
| Core/Operation/Somatic | HOLD | [Original request](https://github.com/OpenRGD/openrgd/pull/11#issuecomment-7343289796); recovered OperationGrant/Handoff add negative acceptance requirements, no accepted issuer/consumption/trajectory binding or motor allocation yet |
| EVOL / Foundation | HOLD | Exact instance, source, revision/AsBuilt and joint/component scope |
| Chronograf / Physics / History | HOLD | Qualified time, freshness, association and replay/availability |
| COG / MEMORY | HOLD | Scoped read-only derived consumer and history/memory ownership |
| Module Manager | HOLD | Packaging and lifecycle only after implementation review |

No inference of owner approval from an unrelated comment, source merge or CI. Explicit owner acceptance and source pin required before adopting interface dependencies. Physical acquisition, operation admission and actual live state remain HOLD.

The recovered [host delta](../recovery/PROP-FOUNDATION-01B2.md) makes a new public implementation unnecessary for this increment. A narrowly scoped synthetic reference/coverage fixture can be considered independently of native source acquisition, provided unavailable/unknown and non-authority semantics are explicit and unresolved owner contracts remain unresolved. 

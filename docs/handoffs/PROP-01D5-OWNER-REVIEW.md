# PROP-0.1D.5 — Owner review register and requested returns

Source baseline [PROPRIO #16](https://github.com/OpenRGD/rgd-proprioception/pull/16)
09324585680fa7a5e4dd5738f6e06e7805391f29. [Consolidation review](../PROP-01D5-CONSOLIDATION.md).
Historical request snapshot 2026-12-05 (Europe/Rome). See the
[2026-12-06 owner return closure and current dispositions](../PROP-01D5-2A1-OWNER-CLOSURE.md)
for O01/O02 scope-limited responses and the outstanding gates.
Original requests below are preserved; no assumed owner
acceptance, repin, new endpoint, transport, shared contract or authority.

The current candidate is a synthetic-only evidence consumer and
directional prediction/review/comparison laboratory. It cannot grant
actuation, calibration, safe limits, History writes, current authority,
or knowledge promotion. Scope and actual owner responsibilities retain
the original [architecture](../ARCHITECTURE.md).

## P0: prerequisite owner boundaries

| ID | Owner and reviewed exact evidence | Disposition and requested return |
| --- | --- | --- |
| O01 | CAL: merged #29 [formal response](https://github.com/OpenRGD/rgd-calibration/blob/640616c40a7f8a1b8c93310ee6f9212feeb83e8e/docs/handoffs/PROP-CAL-01B-RESPONSE.md); open #30 [passive handoff](https://github.com/OpenRGD/rgd-calibration/blob/466a3e1fb24648a6d75d91435a0e439883af0ce0/docs/handoffs/CAL-SCHEMA-01E3B1-TO-OWNERS.md) | ACCEPT scoped research, CHANGE spacing not native resolution, HOLD calibration/physical use (existing formal return). Request exact admitted method/uncertainty/reference/parameter compatibility for D.1–D.4. Distinguish local residual/comparator margins from metrology. No observed range -> safe corridor, no parallel estimator. |
| O02 | RI: actual pinned [#4 schema](https://github.com/OpenRGD/rgd-reality-ingress/blob/5372f758df79c93fc887f3858d878635447f4a4d/contracts/consumer-observation-ref.v0.1-candidate.schema.json); [#18 paired IMU candidate](https://github.com/OpenRGD/rgd-reality-ingress/blob/fa5a48b5bad41041ccb110a55b990ea9a46d9650/docs/RI-LIVE-M21B2A-PAIRING.md); [#20 release/lease candidate](https://github.com/OpenRGD/rgd-reality-ingress/blob/55fb244afa419436321582b0da5d56b3c5400e2c/docs/RI-LIVE-M21B2C-LEASE.md) | HOLD native joint/encoder original/normalized observation and access. Identify exact owner-admitted record/resolver, scoped retention/availability, source and payload commitments, authenticated association to actual input/outcome and time. IMU fixtures not a joint producer. Preserve metadata vs payload consent and no stale fallback. |
| O03 | PERIPH: [#10 parity characterization](https://github.com/OpenRGD/rgd-periph/blob/1dfb9aee11aaacf57a5f397896b1cf61c56b54e1/docs/INDEPENDENT-IO-PARITY.md); [#7 owner reconciliation](https://github.com/OpenRGD/rgd-periph/pull/7); PULSE [#16](https://github.com/OpenRGD/rgd-pulse/pull/16) b8ea976281c17519e05bb2e2b5bf4cbbc91063ac physical transport regression only | HOLD owner-admitted native data and actual device/slot/firmware/reference semantics, sole-reader binding and scoped authorization/revocation. PASS transport continuity is not axis/metrology/pose qualification; green parity characterization includes differences, not leaf acceptance. No PROPRIO device reader, bus access or I/O extraction. |
| O04 | Core / Operation / Somatic: [Core-B #11 STATUS](https://github.com/OpenRGD/openrgd/blob/55a034ceb1cdaab8bed6848fcdde85c9436bc9e0/contracts/kernel/v0.1.0/STATUS.json); existing [PROP action evidence handoff](https://github.com/OpenRGD/openrgd/pull/11#issuecomment-7379062213); [Core #60 STATUS](https://github.com/OpenRGD/openrgd/blob/1128bbf6b3b6c0b6a3959ee70b2b7a1af96f0289/contracts/identity/witness-retained-statements/v0.1.0/STATUS.json) | HOLD actual applied-reference/outcome, independent recovery, qualified association and issuer/holder/current authority. Retained signed head not current permission; proposal/admission/effect separate. Identify existing actual owner trace and safety/stop allocation, not second grant issuer or motor planner. |
| O05 | EVOL / Foundation: [#53 bitemporal owner handoff](https://github.com/OpenRGD/openrgd/blob/74256e7b4e675f437d79a011a5ea04fd441aec01/contracts/evolution/v0.2.0/EVOL_E3_OWNER_HANDOFF.md); [Core #24](https://github.com/OpenRGD/openrgd/pull/24) 06fd57f37b7dd810734873608e694e105258e0e0 | HOLD exact body-instance/Life, AsBuilt/revision, slot/frame and applicable historical/current source binding; explicit exclusions and changed body scope. Need same-subject read and supersession evidence; do not alias controller labels or mutate canonical model. |
| O06 | Chronograf: [CHR-0.3A #1 interoperability](https://github.com/RobotChronograf/chronograf-spec/blob/21a262f6688f89db571fac42a1071995e57ba85f/docs/rfc/CHR-0.3A/INTEROPERABILITY.md) and [candidate STATUS](https://github.com/RobotChronograf/chronograf-spec/blob/21a262f6688f89db571fac42a1071995e57ba85f/docs/rfc/CHR-0.3A/STATUS.json) | HOLD qualified event/capture/receipt/availability/commit relation, clock-domain/boot/anchor and uncertainty, explicit missing/ambiguous relations, independent pre-observation issuance. RGC-16 and opaque anchors retained; no numerical order inferred from anchor or logical sequence. |
| O07 | Physics / History / Core-D: [Core-D #14 handoff](https://github.com/OpenRGD/openrgd/blob/7b15fda5c825f9359ce0045377ec38364de19efb/contracts/temporal-memory/v0.1.0/COG_HISTORY_HANDOFF.md), [STATUS](https://github.com/OpenRGD/openrgd/blob/7b15fda5c825f9359ce0045377ec38364de19efb/contracts/temporal-memory/v0.1.0/STATUS.json); historical [ChrononProtocol](https://github.com/RGD-Physics/kernel/blob/265d79839fc3f86b4290f65597be38d40e86d97d/src/rgd_physics/chronon/interfaces.py) and [codec](https://github.com/RGD-Physics/kernel/blob/265d79839fc3f86b4290f65597be38d40e86d97d/src/rgd_physics/chronon/codec.py) | HOLD durable canonical writer/receipt, authenticated scoped snapshot/current head, retention and proof of chronology. Historical packed anchor/codec is not proof of actual time or writer authority. Reuse Core-D MemoryAnnotation/OneiricReview/HistoryCommitRequest/Receipt as owner-qualified candidates; no competing Chronon, Aion codec, history store or backdating. |

Only O01 has a previously received explicit PROPRIO formal return within
the inspected records (scope-limited CAL #29/#30). Other entries record
reviewed owner designs, prior outbound requests and remaining HOLDs, not
new dispositions received from those owners. Core-B/D, Core-C retained
statements, CHR-0.3A and EVOL candidate maturity remains separate from
source integration. Operation/Somatic and native adapter allocation not
resolved by inspecting Core documents. Physics review limited to cited
historical protocol/codec and Core-D/Chronograf handoff, not a full audit
of Physics, History, Chronograf runtime or installed services.

## P1: downstream consumers after source/evidence gates

| ID | Owner and reviewed reference | Requested boundary |
| --- | --- | --- |
| O08 | Memory: [MEM #18 compact representation](https://github.com/OpenRGD/rgd-memory/blob/1359105719b996652d196a5e316f3c52cbed99a8/docs/research/MEM_CHR_01D5B4C4A_COMPACT_REPRESENTATION.md) | HOLD actual authorized derived annotation/retrieval, retention and source access. MC1 is a specific synthetic lossless state codec, not general persistence or authentication. Preserve residual, hypothesis, candidate, counterevidence and validation result identities; reuse L2/L3/L4 boundaries, no second memory database or automatic consolidation. |
| O09 | COG: [#7 Core-D projection](https://github.com/OpenRGD/rgd-cognition/blob/3b78e835ca963ea80ee20885d3552e5f200c2b99/docs/COG-CORE-D.md); [#21 Work fencing](https://github.com/OpenRGD/rgd-cognition/pull/21) 3e745b3c66698d55f0de0914ad6dfe314e90e4b3 | HOLD exact scoped read-only derived consumer and Work admission; preserve unresolved/refuted, unknown/abstention, no fabricated physical SUPPORTED. Oneiric review can propose knowledge revision, not activate a challenger or grant an effect. |
| O10 | Console: [#24 versioned consumer locks](https://github.com/OpenRGD/rgd-console/blob/50c664d20b069777967ceec183b612bad9b54f54/docs/CONSOLE-027C3-CONSUMER-CONTRACTS.md) and [existing PROPRIO coverage request](https://github.com/OpenRGD/rgd-console/pull/24#issuecomment-7358482942) | HOLD exact projection schema and scope; reuse Body Viewport/Calibration/Readiness and consumer-lock pattern only after approved contract. Distinguish evidence coverage, prediction/review status, non-authority and readiness. No parallel dashboard/device reader or deployment. |
| O11 | Module Manager / Registry: [Manager #5 service](https://github.com/OpenRGD/rgd-module-manager/blob/acd89eb774e0223ce82df487902918bf9f06294b/docs/SERVICE.md) | HOLD package manifest, full dependency/build lock, Registry review, actual lifecycle/activation and host acceptance. No new Manager, installer, endpoint, Registry entry or source-to-runtime promotion. |

## Required return format

For each O-ID, return ACCEPT / CHANGE / HOLD (by exact owner and scope),
exact repository + commit + file/contract/version/role, actual verifier
or negative conformance evidence link, remaining unresolved conditions
and whether this is only synthetic, source-level, passive observation,
or independently approved physical use. No owner may attest another
owner's missing source, qualified time or operational authority.
A HOLD with precise next prerequisite is acceptable. Keep old source
pins and all historical PROPRIO PRs unchanged. Only a separate reviewed
increment may consume a new contract.

Prioritize O02/O03/O05 native scope and O01/O06 measurement qualification
in parallel; O04 action association only for a separately admitted
operation; O07 custody/history before durable knowledge claims. O08–O11
can review consumer requirements without blocking a purely offline
supplied-evidence prototype. Never issue a physical experiment from this
handoff. Existing owner PR threads should receive bounded delta requests,
not duplicate implementations or issues.

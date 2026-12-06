# PROP-0.1D.5.2A — Admitted Evidence Boundary & Negative Conformance

**Synthetic source conformance only / positive admitted-evidence bridge HOLD.**
Review snapshot: 2026-12-06 (Europe/Rome). Exact parent
`5d8be69fa357302cb357d6dfaee6ea087493e0dd` is the [integrated #17 merge](https://github.com/OpenRGD/rgd-proprioception/pull/17#issuecomment-7442557254).
All 16 historical PR heads remain in main ancestry; no new historical stack.

## Decision and scope

Rechecked all seven P0 request anchors from the [D.5 owner register](handoffs/PROP-01D5-OWNER-REVIEW.md).
All were present; no subsequent direct response was found in the seven
threads. Reviewed the recent CAL, RI, PERIPH, Core/EVOL, Chronograf,
Physics, IMU and PULSE PR lists. No new admitted native joint/encoder
interface was identified in the inspected records. The scoped CAL
response and indirect [Chronograf D03 design proposal](https://github.com/OpenRGD/rgd-reality-ingress/pull/15#issuecomment-7437633592)
retain the limits recorded in [D.5.1](PROP-01D5-1-SOURCE-ACCEPTANCE.md).
This is a bounded repository review, not proof no private interface
exists, or an assertion that an owner has accepted this increment.

Split D.5.2 into A (negative source conformance, this PR) and B (positive
admitted supplied-evidence bridge, HOLD). No production bridge class,
new wire type, automatic conversion to SyntheticTrial, owner grant,
authority boolean, resolver, store, reader, transport or metrology
implementation. In particular no new synthetic predictive feature.
Only a test module and documentation are changed. All existing source,
test definitions, workflow, owner pins and dependency requirements
remain identical. Do not copy CAL or RI algorithms.

## Actual independent owner source used in CI

| Owner artifact | Exact source | Use in this increment |
| --- | --- | --- |
| CAL PositionObservation | [CAL #30](https://github.com/OpenRGD/rgd-calibration/blob/466a3e1fb24648a6d75d91435a0e439883af0ce0/contracts/position-observation.v0.1.schema.json), blob 36c8ced9a6c940d56212174803b7c01e2d8c959d | Existing FixtureReviewer validates supplied legacy angular claims using actual pinned schema. No CAL native acquisition or metrological method. |
| RI ConsumerObservationRef | [RI #4](https://github.com/OpenRGD/rgd-reality-ingress/blob/5372f758df79c93fc887f3858d878635447f4a4d/contracts/consumer-observation-ref.v0.1-candidate.schema.json), blob 3d92e074e71593bf6db0a735394c628ea131668d | Exact existing fixture schema, no repin. |
| RI generic producer | [generic.py](https://github.com/OpenRGD/rgd-reality-ingress/blob/5372f758df79c93fc887f3858d878635447f4a4d/src/reality_ingress/generic.py), blob ce37925610314302b6332cff5dd342dc6ac36df0 | Actual record_sample into test-owned disposable store; real canonical payload/envelope and idempotent replay. Generic canonical source JSON is not raw transport or owner-admitted native joint data. |
| RI local store | [evidence.py](https://github.com/OpenRGD/rgd-reality-ingress/blob/5372f758df79c93fc887f3858d878635447f4a4d/src/reality_ingress/evidence.py), blob b8d91cb52c8aadbedd23b2380d8d10e127eda7ce | Actual EvidenceStore.put_payload / verify in test setup; only synthetic files, no real vault, not PROPRIO store ownership. |
| RI reference producer | [consumer_ref.py](https://github.com/OpenRGD/rgd-reality-ingress/blob/5372f758df79c93fc887f3858d878635447f4a4d/src/reality_ingress/consumer_ref.py) | Actual unverified and verified_ref_from_store projections; corruption/missing qualification retained. No actual access grant or freshness. |

All use the inherited exact owner checkout workflow; no new external
checkouts or packages. The older RI verifier is a store-wide offline
test seam, **not** an approved access path for the future bridge.
The test owns the temporary RI store; PROPRIO receives only supplied
reference bytes (and fixture CAL records), never its handle or resolver.
We deliberately do not introduce filesystem traversal or payload parsing
in PROPRIO. Source identity, source measurement time and association
remain unverified, even for genuinely hash-checked synthetic files.

## Source mapping for the held positive bridge

| Future prerequisite | Existing owner surface reviewed | Admission gap |
| --- | --- | --- |
| O01 native semantics, method, independent reference and uncertainty | [CAL #30 passive reviewer](https://github.com/OpenRGD/rgd-calibration/blob/466a3e1fb24648a6d75d91435a0e439883af0ce0/tools/joint_model/passive_reference.py), blob 7d7d103ecfd675d17a950ce2cab21cbae5685cf2; [result schema](https://github.com/OpenRGD/rgd-calibration/blob/466a3e1fb24648a6d75d91435a0e439883af0ce0/tools/joint_model/schemas/passive-reference-review-result.v0.1-candidate.schema.json), blob c70db3cda13c500ee2e8bbcb7ff501c8a81277c2 | Already-admitted supplied bytes only; native encoder lane unresolved; legacy position / Console design / reference transcription separate; all authority false. Actual reviewer not executed in this PR: its owner dependency chain is not PROPRIO's current runtime/test dependency. |
| O02 scoped read/availability and original + normalized pairing | [RI-A04 #11](https://github.com/OpenRGD/rgd-reality-ingress/blob/3b9a9c2e6d7f69aae3dde1e690fc3c90562a1f43/docs/RI-A04-EVIDENCE-ACCESS.md), blob fbcb1a5801db4f88d434a9a028d4a36680c9259a; [RI #20](https://github.com/OpenRGD/rgd-reality-ingress/blob/55fb244afa419436321582b0da5d56b3c5400e2c/docs/RI-LIVE-M21B2C-LEASE.md) | A04 is scoped local candidate; metadata vs payload consent and selected snapshot distinct. Payload profiles IMU only, not arbitrary joint_state. No new native joint release/resolver, real authorization or operational adoption. Do not use the historical whole-store check as access fallback. |
| O03 sole-reader and binding | [PERIPH #4](https://github.com/OpenRGD/rgd-periph/pull/4) exact f0ab5bb7edfb28c463879af02eeade53e5ba9baa; [#10 parity characterization](https://github.com/OpenRGD/rgd-periph/blob/1dfb9aee11aaacf57a5f397896b1cf61c56b54e1/docs/INDEPENDENT-IO-PARITY.md) | Local synthetic denial/revocation conformance and I/O characterization do not identify admitted joint/encoder data or live access. Existing owner sole-reader/adapter must provide exact source/slot/firmware/reference and access binding. |
| O04 applied reference, action, outcome and recovery | [Core-B #11](https://github.com/OpenRGD/openrgd/pull/11) exact 55a034ceb1cdaab8bed6848fcdde85c9436bc9e0; [existing handoff](https://github.com/OpenRGD/openrgd/pull/11#issuecomment-7427599351) | No accepted actual applied quantity/outcome trace or independent association. Do not infer input from measured output, request or ACK; separate recovery and stop authority. |
| O05 instance/revision/coordinate/frame | [EVOL #53](https://github.com/OpenRGD/openrgd/blob/74256e7b4e675f437d79a011a5ea04fd441aec01/contracts/evolution/v0.2.0/EVOL_E3_OWNER_HANDOFF.md) | Local declared matches are not verified Life/AsBuilt/body applicability or ownership. |
| O06 qualified temporal relation | [Chronograf D03](https://github.com/OpenRGD/rgd-reality-ingress/pull/15#issuecomment-7437633592); [CHR-0.3A](https://github.com/RobotChronograf/chronograf-spec/blob/21a262f6688f89db571fac42a1071995e57ba85f/docs/rfc/CHR-0.3A/INTEROPERABILITY.md) | Distinguish event/capture/receipt/arrival/import/commit/knowledge; preserve native ticks and unknown measurement time. No clock conversion, time qualification or new freshness rule. |
| O07 trusted custody / independent validation | [Core-D #14](https://github.com/OpenRGD/openrgd/blob/7b15fda5c825f9359ce0045377ec38364de19efb/contracts/temporal-memory/v0.1.0/COG_HISTORY_HANDOFF.md) | Local hashes and fixed logical sequence do not establish canonical history, actor authentication, trusted issuance/reservation or physically independent groups. |

These later surfaces are reviewed design/source references, not adopted
dependencies or conformance claims on their executables.

## Negative acceptance

The new tests use actual RI generic record_sample, verified_ref_from_store
and unverified_ref_from_envelope, then the existing BodyState,
KnowledgeCoverage, ResponseEvidence and numerical/predictive entry points.
No stubs replace the owner producer or verifier.

- Local hash verification preserves exact observation identity, digest and
  u64 receipt/sequence; payload position is not imported as a native
  measurement, does not fill a null CAL claim, and matching IDs/labels
  do not prove association.
- Real distinct reference pairs and complete stage declarations remain
  unqualified. Real idempotent replay and integrity-status variants of
  the same observation are not new independent experiences. A payload
  digest cannot independently substantiate an opaque realized-action role.
- Corrupt payload, unrelated corrupt record and tampered generic envelope
  fail the actual old RI store-wide verification. Cached detached
  metadata can still be inspected as a local fixture; this is a
  **characterized limitation**, not permitted operational fallback.
  PROPRIO cannot establish current access, erase or revoke data and
  does not alter source files.
- Actual generated reference with fabricated positive authority or
  physical-origin claim is rejected by the existing fixture boundary;
  unknown/nonfixture body scope and unsupported native CAL fields are
  refused. Coverage and response remain UNKNOWN/HOLD.
- Direct owner records, bytes, observation declarations, local body and
  response reports cannot become numeric trials or predictive catalog
  entries through existing typed entry points. A caller can deliberately
  retype arbitrary data as a SyntheticTrial; that local interface is
  not a security sandbox or an admission service. Such explicitly
  synthetic calculations remain unqualified; no positive evidence
  promotion occurs. Do not solve this by trusting a caller-set flag.

No actual data is read from the robot, no physical test, no private
payload or trace. Source/test review, not an exhaustive security audit.
The new tests complement (rather than replace) the 411 retained methods
and their existing declared-metadata fixtures. Run inherited CI in
Python 3.10/3.12 normal and -O. No post-merge CI on main claimed from
this PR. The positive bridge remains HOLD even if every test passes.

## Exit criteria for D.5.2B

Obtain explicit scoped owner returns with exact contract/implementation
pins, independent authorization/access and applicability verifiers,
qualified coordinate/native representation/time/method/uncertainty
and independently evidenced action/response relation when required.
First construct only a passive supplied-evidence review on that accepted
surface. Preserve rejection, withheld/redacted/erasure-reported, unknown,
unresolved and unbound states; do not zero-fill, cast claims to
SyntheticTrial, relabel physical data as fixture, restamp, or bypass
owner access. Define a distinct admitted record and qualification
boundary with the owners before exposing any numeric physical input.
Do not implement an alternative reader or new owner schema here.
G1/G2 and all later physical/operational gates remain HOLD.

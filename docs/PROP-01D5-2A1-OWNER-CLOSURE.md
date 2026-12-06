# PROP-0.1D.5.2A.1 — Owner Return Closure & Source Merge

**2026-12-06 · source-only acceptance · positive admitted evidence HOLD.**
Integrated review within [PROP #18](https://github.com/OpenRGD/rgd-proprioception/pull/18).
Original reviewed test head `5b827230c4f2b10c6a614d9c1967206a42d1ca7c`; parent main `5d8be69fa357302cb357d6dfaee6ea087493e0dd`.
This record supersedes the pending-response snapshot in the D.5.2A
document, not its tests, source commitments or physical admission gates.

## 1. Owner returns received and reconciled

All seven original P0 request anchors were rechecked. Two new direct
formal returns (CAL O01 and RI O02) are present both in the original
owner threads and in PROP #18. The other five direct dispositions
remain pending, with indirect cross-owner contributions distinguished
below. No response is fabricated from another owner's comment, CI or
merge. No global/joint approval or acceptance of a physical interface.

| Owner | Disposition at this snapshot | Exact evidence |
| --- | --- | --- |
| O01 CAL | ACCEPT scoped research and negative conformance; CHANGE future qualified same-quantity/context and uncertainty requirements; HOLD physical/metrology/parameter acceptance | [Direct response](https://github.com/OpenRGD/rgd-proprioception/pull/18#issuecomment-7456933696); [CAL #31 O01 record](https://github.com/OpenRGD/rgd-calibration/blob/863b840b9988523840ce7ac76beefdc3d4306dc2/docs/handoffs/PROP-01D5-O01-CAL-RETURN.md), blob e12362971d53b6bb14628cc247ed0cc7d2788a8b; [final owner CI](https://github.com/OpenRGD/rgd-proprioception/pull/18#issuecomment-7456944732) |
| O02 RI | ACCEPT scoped references and negative conformance; CHANGE native original/actual normalized pair and stable admitted supplied view A04B; HOLD positive admission | [Direct response](https://github.com/OpenRGD/rgd-proprioception/pull/18#issuecomment-7456958345); [RI #21 decision](https://github.com/OpenRGD/rgd-reality-ingress/blob/a4f2a5a83af6d9a63731b0de3db34ef80f93ac2e/docs/RI-PROP-CAL-01-NATIVE-EVIDENCE-BOUNDARY.md), blob 6b15582492a180e76bc45a9de5a87625cce00f57 |
| O03 PERIPH | Direct return pending; native producer/sole-reader/access HOLD | [RI-to-PERIPH reconciliation](https://github.com/OpenRGD/rgd-periph/pull/7#issuecomment-7456959270), not a PERIPH acceptance |
| O04 Core / Operation / Somatic | Direct return pending; actual applied input/outcome/association HOLD | [Original request](https://github.com/OpenRGD/openrgd/pull/11#issuecomment-7427599351) |
| O05 EVOL | Direct return pending; subject/AsBuilt/slot applicability HOLD | [CAL-to-EVOL reconciliation](https://github.com/OpenRGD/openrgd/pull/53#issuecomment-7456936557), not an EVOL acceptance |
| O06 Chronograf | Direct return pending; indirect design and synthetic applicability accepted as research; qualified temporal relation HOLD | [D03](https://github.com/OpenRGD/rgd-reality-ingress/pull/15#issuecomment-7437633592); [B.1 checkpoint](https://github.com/OpenRGD/rgd-reality-ingress/pull/15#issuecomment-7456922240) |
| O07 Physics / History / Core-D | Direct return pending; authenticated custody/reservation/history HOLD | [Original request](https://github.com/OpenRGD/openrgd/pull/14#issuecomment-7427601296) |

O08–O11 downstream reviews remain unchanged. The earlier CAL scoped
response and D.5.1 indirect Chronograf design decision remain valid within
their original scope. Do not resend or duplicate owner requests.

## 2. Scope-limited acceptance evidence

- Original PROP #18 head `5b827230c4f2b10c6a614d9c1967206a42d1ca7c`:
  [CI 47631823217](https://github.com/OpenRGD/rgd-proprioception/actions/runs/47631823217)
  SUCCESS, 428 distinct methods (17 new +411 retained), Python 3.10/3.12
  normal/-O, 1712 executions. The final D.5.2A.1 documentation successor
  must pass the same complete suite on its exact head before merge.
- CAL #30 merged at `609fac5a833e17df52e5fbe9a7fad39143f8d956`.
  [CAL #31](https://github.com/OpenRGD/rgd-calibration/pull/31) exact
  `863b840b9988523840ce7ac76beefdc3d4306dc2`: dedicated
  [CI 47645930654](https://github.com/OpenRGD/rgd-calibration/actions/runs/47645930654)
  SUCCESS; all nine returned PR workflows independently checked SUCCESS.
  CAL's own broader acceptance reports 17 triggered workflows and
  305 distinct methods / 818 executions; do not aggregate those with
  PROP tests as independent evidence. Existing CAL reviewer plus actual
  RI #16 A04 negative exchange, not admitted joint data.
- [RI #21](https://github.com/OpenRGD/rgd-reality-ingress/pull/21) exact
  `a4f2a5a83af6d9a63731b0de3db34ef80f93ac2e`: two independently
  rechecked SUCCESS workflows, [Foundation](https://github.com/OpenRGD/rgd-reality-ingress/actions/runs/47646241085)
  and [Recovery](https://github.com/OpenRGD/rgd-reality-ingress/actions/runs/47646241112).
  Documentation review only; its CI is not a new native-source test.
- CAL #31 and RI #21 are reviewed owner sources, not newly adopted
  dependencies. No merge or source modification in those repositories
  follows from this PROP decision. No copied/repeated owner test suite.

The current PROP suite remains exactly pinned to CAL #30
`466a3e1fb24648a6d75d91435a0e439883af0ce0` and RI #4
`5372f758df79c93fc887f3858d878635447f4a4d`. All 428 tests, executable
sources, dependency requirements, workflows and license are unchanged
from the reviewed #18 head. This successor changes documentation only.

## 3. Owner changes translated into future acceptance conditions

**Passive native observation lane (G1/G2):**

- O03/PERIPH and actual source/adapter owner must identify and review
  the exact supported producer/firmware and native profile, sole-reader
  ownership/lifecycle, source/channel/component/slot, host/boot/session,
  native sequence and quality. Reuse existing owner discovery; align
  with [PERIPH-HW-01](https://github.com/OpenRGD/rgd-periph/issues/2#issuecomment-7456978290).
  Inventory, device discovery, mapping declarations and transport tests
  alone do not admit an observation. No new reader in PROP.
- O02/RI must provide original encoding/bytes/digest/length and actual
  owner-normalized representation/version/digest and typed association.
  Exact immutable evidence references and availability, distinct
  reference/envelope/payload/time domains, independently current scoped
  release with metadata/payload consent and conservative hold/alias
  propagation. Stable supplied view A04B is the intended future seam;
  existing IMU/RGB profiles do not admit joint/encoder data. No generic
  store-wide verification fallback, relabelled IMU, stale-cache reuse,
  reconstructed native bytes or implicit reindex/restamp.
- O05/EVOL and O01/CAL must establish exact subject/instance/AsBuilt/
  body revision, slot/coordinate/frame, firmware/calibration applicability,
  native quantity/unit/reference kind and conversion semantics. Keep
  native count/turn/wrap, rotor/actuator, joint output, commanded input
  and independent reference separate. No inferred resolution, ratio,
  sign or zero, no mapping from names or mere matching fixture labels.
- O06/Chronograf must qualify the relevant event/capture/receipt time
  and its clock-domain/boot relation and uncertainty; later arrival,
  import, commit and review do not replace original time. D03/B.1 are
  design/synthetic evidence, not actual owner-pair qualification.
- O01/CAL E.3B.2B/E.3C: require admitted reference/measurement,
  qualified common quantity/context/method, independent reference and
  uncertainty evidence appropriate to the claim. Existing CAL 01C
  residual diagnostic is reusable only for its supported same-scope
  semantics with an independently supplied residual error bound and
  explicit tolerance. No automatic uncertainty propagation; standard
  uncertainty and positive-semidefinite covariance are not themselves
  a coverage/error bound. No inferred independence from separate bytes.

**Separate later response/prediction and consolidation lanes:**

- G3: actual owner-admitted applied reference, action/outcome/recovery
  and independently qualified observation relation, not request/ACK or
  measured output reused as applied input. Independent safety/stop
  allocation stays with Operation/Somatic. Do not require motion merely
  to perform a properly admitted passive observation review.
- G4/G5: physical method, reference, conditions, uncertainty and
  sampling review; precommit comparator/material margins and reserved
  validation, retain missingness/shared inputs/group correlations and
  contrary outcomes. Difference variance depends on covariance
  (Var(Y-X)=Var(Y)+Var(X)-2Cov(X,Y)); distinct artifacts are not proof
  of independent samples. Existing median/MAD, local thresholds and
  synthetic challenger preference are not physical metrology.
- O07/G6: trusted reservation/decision history, scoped access and
  custody, canonical History/Memory integration and independently
  approved operational consumption. No promotion of local hashes or
  recommendations to a verified Chronon, calibrated/effective model,
  accepted parameter, current body state or authority.

The first D.5.2B target is a passive owner-admitted supplied observation,
not action-response prediction or a motor command. The broader G1–G6
gates remain held; these are prerequisites, not new schemas or
implementations. Do not feed real records into SyntheticTrial or
bypass admission by renaming scope, retyping values or setting flags.

## 4. Decision and closure procedure

D.5.2A negative conformance and scope review: PASS. O01/O02 responses
reconciled and closed **for the negative review scope only**.
No new code or tests are required to satisfy those scoped returns.
D.5.2A.1: operator-authorized source merge of the existing #18, after
exact successor CI and merge checks. Use an ordinary ancestry-preserving
merge commit; no force push, squash/rebase, bypass, repin or owner merge.
Record final head, merge SHA, tree parity and PR state in the final
conversation comment (this document cannot predict a future SHA).

D.5.2B positive admission: HOLD. O03–O07 direct returns and the actual
admitted interfaces remain outstanding. Prioritize producer discovery
and RI A04B in their existing owner tracks; do not open a parallel
PROPRIO implementation. No physical data accessed, no private records,
calibration, Registry publication, tag, packaging, robot installation,
deployment or model activation. This is source/test acceptance, not
security certification, physical validation or a release.

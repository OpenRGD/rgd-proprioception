# PROP-0.1D.5.1 — Owner Response Reconciliation & Source Acceptance

**Review snapshot: 2026-12-05, Europe/Rome.** Synthetic source acceptance
recommendation only. No owner contract adoption, physical admission, merge,
release or activation. This is a successor documentary increment on the
existing integrated [PR #17](https://github.com/OpenRGD/rgd-proprioception/pull/17), parent
`ce65a2098f61c9a7433273c5a98bbcaa69d1d500`. No new stack or duplicated lab implementation.

## 1. Owner return reconciliation

Rechecked each original P0 request and the subsequent discussion timeline,
and reviewed recent relevant owner PRs available through the repository
connection. All seven original request anchors were found; no subsequent
direct reply was present in any of these seven threads at this snapshot.
The seven requested owner heads remain exactly as reviewed in D.5.
No new formal PROP-specific acceptance is inferred from silence, source
merge, CI or a response to a different owner. The scoped CAL formal
return from #29/#30 remains historical and applicable only to its
stated scope. Existing owner requests remain open; do not resend them
merely because they have not received a direct reply.

| ID | Exact request / unchanged reviewed head | Current disposition |
| --- | --- | --- |
| O01 CAL | [#30 request](https://github.com/OpenRGD/rgd-calibration/pull/30#issuecomment-7427597331), `466a3e1fb24648a6d75d91435a0e439883af0ce0` | Previous scoped ACCEPT research / CHANGE spacing / HOLD physical and calibration retained; new uncertainty/method return pending. #30 open, non-draft, not merged; no new native admission. |
| O02 RI | [#20 request](https://github.com/OpenRGD/rgd-reality-ingress/pull/20#issuecomment-7427598031), `55fb244afa419436321582b0da5d56b3c5400e2c` | Direct return pending. Indirect Chronograf D03 design proposal below informs source/receipt qualification. Native joint evidence, authorization and actual release remain HOLD. |
| O03 PERIPH | [#7 request](https://github.com/OpenRGD/rgd-periph/pull/7#issuecomment-7427598627), `fbc8b2f70b006e9a75f0742b6a64c6e49dc43e2c` | Pending. Actual owner-admitted native data/sole-reader binding and scoped access HOLD. No duplicate transport or reader. |
| O04 Core / Operation / Somatic | [#11 request](https://github.com/OpenRGD/openrgd/pull/11#issuecomment-7427599351), `55a034ceb1cdaab8bed6848fcdde85c9436bc9e0` | Pending. Existing Core-RI #44 design disposition clarifies admission/time/authority, not accepted applied input/outcome/stop ownership or real grant. |
| O05 EVOL / Foundation | [#53 request](https://github.com/OpenRGD/openrgd/pull/53#issuecomment-7427600050), `74256e7b4e675f437d79a011a5ea04fd441aec01` | Pending. Body instance/Life/AsBuilt/source/slot applicability and historical/current binding HOLD. |
| O06 Chronograf | [#1 request](https://github.com/RobotChronograf/chronograf-spec/pull/1#issuecomment-7427600714), `21a262f6688f89db571fac42a1071995e57ba85f` | Direct return pending. New indirect CHR-0.3B.0 D03 proposed return: ACCEPT with CHANGE design, HOLD operational qualification. No normative schema adoption. |
| O07 Physics / History / Core-D | [#14 request](https://github.com/OpenRGD/openrgd/pull/14#issuecomment-7427601296), `7b15fda5c825f9359ce0045377ec38364de19efb` | Pending. Trusted reservation/decision history, scoped snapshot and canonical writer/receipt HOLD. No conversion of local hashes to Chronon. |

O08–O11 remain downstream reviews in the existing [owner register](handoffs/PROP-01D5-OWNER-REVIEW.md).
The scope of this snapshot is the accessible PR discussions and cited
sources, not every private owner conversation, installed service, or
an independent scientific audit. A new exact owner response must be
reconciled before adopting that interface.

## 2. New cross-owner evidence: CHR-0.3B.0 / D03

The [2026-12-05 12:02:29 UTC proposed Chronograf return](https://github.com/OpenRGD/rgd-reality-ingress/pull/15#issuecomment-7437633592)
is in RI's existing #15 joint decision register, not the direct O06
thread. Its stated disposition is ACCEPT with CHANGE for design,
HOLD operational qualification. This is a proposed owner design return
for RI/Cognition and not a new qualified temporal interface.

Reviewed exact referenced source:

- [Console merged source](https://github.com/OpenRGD/rgd-console/blob/b331dd32415eeda0d107676920a6dea91170cc4f/services/api/src/imu.rs#L88-L114),
  blob `667875c7e5e9596fba8220030d8f0096052dbbab`: observe copies
  original host_monotonic_ns and creates console_received_at using UTC
  wall time, with time_quality host_receive_only_not_chronograph,
  reference frame unverified, decision_eligible false, calibration null.
  Neither field establishes a qualified receiver monotonic receipt or
  physical source-measurement time.
- [COG #21 actual session lab](https://github.com/OpenRGD/rgd-cognition/blob/3e745b3c66698d55f0de0914ad6dfe314e90e4b3/src/rgd_cognition/attention_session_lab.py#L230-L252),
  blob `dd214bc0319c31f73ca1973f99afffa454300c90`: historical fixture
  compares original_receipt_ns with sample host_monotonic_ns and passes
  original_receipt_ns separately to host.ingest(received_ns=...). Not a
  qualified cross-domain clock mapping.
- [Core-RI #44 design disposition](https://github.com/OpenRGD/openrgd/blob/b1b52a0989060b1c6d3ef6f8f7445f5cc4f308bf/docs/reconciliation/ri/CORE_RI_02.md),
  blob `08d8a0afb190f2093acada4dbbc9faa4dba13a2f`: separates
  source/receiver/arrival time and independently verified access,
  admission and effect authority. No restamp, operational adoption
  or implied grant.

Local PROPRIO reconciliation: ACCEPT the separation of timestamp
roles as design direction; CHANGE future evidence requirements to
preserve original native values and their clock-domain/boot/source
scope, uncertainty and exact relation. Do not equate capture, host
receipt, Console normalization/receipt, consumer arrival, import,
commit or later knowledge/review time. A logical event sequence is
not a clock; a frozen digest is not trusted preregistration.

The proposed D03 conservative interval rule for the live C1 consumer
uses floor(L) as the candidate receipt projection, preserves ceil(U)
for full possible-window lease coverage, and distinguishes that coverage
from a conservative use deadline. This is not PROPRIO's time policy,
a validated metrological rule, a universal TTL, or authority to
translate owner clocks. Do not implement or copy it locally before
Chronograf/RI/COG/Core review. The live C1 proposed mapping is not
evidence of ordering or synchronized joint-response endpoints, and
its existing 3000 ms fixture age is not a physical freshness bound.
For PROPRIO, a future independently qualified temporal relation must
cover action realization and response comparison window (including
separate recovery), preserve unknown/ambiguous state, and establish
pre-observation issuance when claimed. No physical time qualification
or native joint admission follows from this proposal.

No repin of RI #4 or CAL #30; no timestamp conversion code, owner
schema, port, shared ledger or new policy engine is introduced.

## 3. Source acceptance decision, separate from owner admission

At the reviewed parent of this increment, `main` is unchanged at
`29658b7917554241c44b48614b80e0093180f706`; integrated #17 is open, draft, mergeable,
21 commits ahead / zero behind, 57 changed paths vs main. All 20
historical implementation/repair/documentation commits are ancestors.
D.5 changed only four documentation paths relative to #16. Its exact
[CI](https://github.com/OpenRGD/rgd-proprioception/actions/runs/47450032785)
is SUCCESS, 411 retained distinct methods in Python 3.10/3.12
normal/-O, 1644 passing executions. Both GitHub check runs report success.
The old commit status API has zero legacy status contexts (pending
there does not contradict the Actions check runs).

Decision: **GO for source-only acceptance review; recommend an
ancestry-preserving merge of #17 after explicit operator approval and
final-head regression/check/policy verification.** The lack of direct
owner responses is not a reason to block a deliberately isolated
synthetic source baseline, but does block adoption of new physical or
owner interfaces. This is not an approval on behalf of owners.

This increment adds this report and updates only the two documentation
entry points. Rerun the same retained full CI on its final head;
do not infer the final result from the prior run. No executable source,
test, owner source pin, CI definition, license or dependency change.
No source merge or historical PR closure performed.

Repository reports merge-commit support; repository-level rulesets query
returned an empty list. Branch-protection read returned HTTP 403 under
the current integration; effective branch requirements, including
possible organization-level policy, cannot be certified. Recheck
GitHub's actual review/merge requirements before any later merge; no
bypass, forced push, squash or rebase. Keep draft until explicit source
decision. After an approved merge, verify all sixteen historical head
SHAs are ancestors of main before reconciling historical PR states;
do not delete branches merely because an integrated PR exists.

## 4. Decision matrix and next gate

| Decision | Disposition |
| --- | --- |
| D.1–D.4 synthetic source and D.5 documentation | Reviewed, GO source-only recommendation subject to final-head checks and operator merge decision |
| Direct P0 owner response reconciliation | Partial / 0 of 7 new direct returns; scoped prior CAL return retained, indirect D03 design recorded |
| G0 source merge | Pending explicit approval; no merge performed |
| G1 native source admission and G2 qualified measurements | HOLD; obtain exact owner returns, including qualified time |
| G3 action-response association | HOLD; actual Operation/Somatic trace and independent safety |
| G4–G6 physical pilot, release and operational consumption | HOLD |
| D.5.2 admitted supplied-evidence bridge | HOLD; prepare only exact source mapping after owner prerequisites, not parallel acquisition or synthetic authority |
| PROP-0.2 | Planning only; no automatic multimodal fusion or runtime activation |

Next: reconcile exact owner responses as they arrive, without reopening
previous implementation work. An explicitly approved source merge may
proceed independently of these admission gates; no new stable release,
Registry entry, host service, device access, calibration, canonical
History/Memory write or automatic knowledge promotion.

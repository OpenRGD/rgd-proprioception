# PROP-0.1D.5 — Predictive Cycle Consolidation & Owner Handoff Review

**Source integration candidate / synthetic only / physical execution HOLD.**
Review snapshot: 2026-12-05 (Europe/Rome). No operational admission.

## 1. Exact integration baseline

Main: 29658b7917554241c44b48614b80e0093180f706. Frozen stack tip [#16](https://github.com/OpenRGD/rgd-proprioception/pull/16):
09324585680fa7a5e4dd5738f6e06e7805391f29. All 16 historical PRs individually checked: open, draft, unmerged,
mergeable against their own base; each base SHA exactly the previous head
(#1 targets main). Git compare: 20 commits ahead, 0 behind, 55 changed paths,
9,150 additions / 2 deletions. The initial MIT LICENSE blob
c5cff687189013aea79319aca2dd91197c04c1cc is identical. No private source
reread or physical trace imported.

| Historical PR | Increment | Exact frozen head | Final-head CI / distinct methods |
| --- | --- | --- | --- |
| [#1](https://github.com/OpenRGD/rgd-proprioception/pull/1) | FOUNDATION-01A | [`776e8e707375779ab8f42e19b6351ffefef53bac`](https://github.com/OpenRGD/rgd-proprioception/commit/776e8e707375779ab8f42e19b6351ffefef53bac) | Documentation / historical review; not executable CI |
| [#2](https://github.com/OpenRGD/rgd-proprioception/pull/2) | FOUNDATION-01B | [`1649caac6c9f263cd7f9a89934f9b2302f3aa33b`](https://github.com/OpenRGD/rgd-proprioception/commit/1649caac6c9f263cd7f9a89934f9b2302f3aa33b) | Documentation / historical review; not executable CI |
| [#3](https://github.com/OpenRGD/rgd-proprioception/pull/3) | FOUNDATION-01B.2 | [`a166701bd5ef520600e5e805e6c66f7f6819b436`](https://github.com/OpenRGD/rgd-proprioception/commit/a166701bd5ef520600e5e805e6c66f7f6819b436) | Documentation / historical review; not executable CI |
| [#4](https://github.com/OpenRGD/rgd-proprioception/pull/4) | 0.1A.1 | [`a2c381e0a5156e23bf1b9d75b4403430ada7c69d`](https://github.com/OpenRGD/rgd-proprioception/commit/a2c381e0a5156e23bf1b9d75b4403430ada7c69d) | [SUCCESS](https://github.com/OpenRGD/rgd-proprioception/actions/runs/46965423531) / 23 |
| [#5](https://github.com/OpenRGD/rgd-proprioception/pull/5) | 0.1B.1 | [`9ebcb3dd4f99077aee4561acd799b87caa57c1b2`](https://github.com/OpenRGD/rgd-proprioception/commit/9ebcb3dd4f99077aee4561acd799b87caa57c1b2) | [SUCCESS](https://github.com/OpenRGD/rgd-proprioception/actions/runs/46968181157) / 47 |
| [#6](https://github.com/OpenRGD/rgd-proprioception/pull/6) | 0.1B.2 | [`197c69add6dd538536907f6147a7c27840277550`](https://github.com/OpenRGD/rgd-proprioception/commit/197c69add6dd538536907f6147a7c27840277550) | [SUCCESS](https://github.com/OpenRGD/rgd-proprioception/actions/runs/47070387847) / 72 |
| [#7](https://github.com/OpenRGD/rgd-proprioception/pull/7) | 0.1C.1 | [`2e2c064965a98aeb16624f43cb41370ed1973f9c`](https://github.com/OpenRGD/rgd-proprioception/commit/2e2c064965a98aeb16624f43cb41370ed1973f9c) | [SUCCESS](https://github.com/OpenRGD/rgd-proprioception/actions/runs/47077000115) / 107 |
| [#8](https://github.com/OpenRGD/rgd-proprioception/pull/8) | 0.1C.2 | [`e684094463e78d6f5c49e802e442edae8ec3942c`](https://github.com/OpenRGD/rgd-proprioception/commit/e684094463e78d6f5c49e802e442edae8ec3942c) | [SUCCESS](https://github.com/OpenRGD/rgd-proprioception/actions/runs/47103319945) / 140 |
| [#9](https://github.com/OpenRGD/rgd-proprioception/pull/9) | 0.1C.3 | [`9ed5d23cbe3f5bdc7a5f6a02cf4f13aa5590e7b9`](https://github.com/OpenRGD/rgd-proprioception/commit/9ed5d23cbe3f5bdc7a5f6a02cf4f13aa5590e7b9) | [SUCCESS](https://github.com/OpenRGD/rgd-proprioception/actions/runs/47110310646) / 175 |
| [#10](https://github.com/OpenRGD/rgd-proprioception/pull/10) | 0.1D.1 | [`598d13f4d8c6e02e49f12142b022435bf77dc3f1`](https://github.com/OpenRGD/rgd-proprioception/commit/598d13f4d8c6e02e49f12142b022435bf77dc3f1) | [SUCCESS](https://github.com/OpenRGD/rgd-proprioception/actions/runs/47122386611) / 206 |
| [#11](https://github.com/OpenRGD/rgd-proprioception/pull/11) | 0.1D.2 | [`5f0265117231ed32a53576d4a9ac9e61a6f553ea`](https://github.com/OpenRGD/rgd-proprioception/commit/5f0265117231ed32a53576d4a9ac9e61a6f553ea) | [SUCCESS](https://github.com/OpenRGD/rgd-proprioception/actions/runs/47123925752) / 240 |
| [#12](https://github.com/OpenRGD/rgd-proprioception/pull/12) | 0.1D.3 | [`ee453228461d93c5864662eac0c82daa251a5187`](https://github.com/OpenRGD/rgd-proprioception/commit/ee453228461d93c5864662eac0c82daa251a5187) | [SUCCESS](https://github.com/OpenRGD/rgd-proprioception/actions/runs/47127986884) / 277 |
| [#13](https://github.com/OpenRGD/rgd-proprioception/pull/13) | 0.1D.4A | [`61258d7c6b175da15d79132496e689e6f51710df`](https://github.com/OpenRGD/rgd-proprioception/commit/61258d7c6b175da15d79132496e689e6f51710df) | [SUCCESS](https://github.com/OpenRGD/rgd-proprioception/actions/runs/47156168353) / 312 |
| [#14](https://github.com/OpenRGD/rgd-proprioception/pull/14) | 0.1D.4B | [`cb807675b887a5f6a352bfd7ead45dfff2602c9b`](https://github.com/OpenRGD/rgd-proprioception/commit/cb807675b887a5f6a352bfd7ead45dfff2602c9b) | [SUCCESS](https://github.com/OpenRGD/rgd-proprioception/actions/runs/47164227062) / 348 |
| [#15](https://github.com/OpenRGD/rgd-proprioception/pull/15) | 0.1D.4C | [`ab8e2ec9c0bd1203fd1e9acc35235ad1f2a83f63`](https://github.com/OpenRGD/rgd-proprioception/commit/ab8e2ec9c0bd1203fd1e9acc35235ad1f2a83f63) | [SUCCESS](https://github.com/OpenRGD/rgd-proprioception/actions/runs/47231544011) / 380 |
| [#16](https://github.com/OpenRGD/rgd-proprioception/pull/16) | 0.1D.4D | [`09324585680fa7a5e4dd5738f6e06e7805391f29`](https://github.com/OpenRGD/rgd-proprioception/commit/09324585680fa7a5e4dd5738f6e06e7805391f29) | [SUCCESS](https://github.com/OpenRGD/rgd-proprioception/actions/runs/47350082295) / 411 |

All 13 executable historical PR heads have a completed SUCCESS workflow
(as independently checked during this review). Counts are the distinct
methods reported by previous final-head acceptance, not independent
experiences. Latest D.4D CI: 411 distinct methods, Python 3.10/3.12
normal/-O, 1,644 passing executions. Historical failed attempts remain
in GitHub Actions, including #15 syntax-only repair. #1–#3 have
documentary/legacy reconciliation scope, not the later executable suite.

Integrate by branching **from the exact #16 head and opening one source
review PR against main**, retaining all 20 original commits. D.5 changes
only README, roadmap and two review/handoff documents. No new runtime
or duplicate conformance tests; rerun the existing full suite against
the integration candidate. Keep all 16 original PRs/heads/history open
and unchanged until a separate reviewed source-merge decision. Do not
squash or rebase the historical stack, force-push, or merge 16 PRs one
by one. If approved later, prefer an ancestry-preserving merge of the
integrated source candidate and reconcile historical PR status against
actual ancestry before any closures. Merge is source acceptance only,
not module publication or host activation.

## 2. Source dependency and duplication audit

Inspected all 14 implementation modules under src/rgd_proprioception
at the exact stack tip (plus empty package initializer). Static
relative-import graph: 53 edges, acyclic, no missing local imports.
This is source inspection, not a general security scan. Only third-party
direct Python import identified is jsonschema (Draft202012Validator
in body_state); remaining top-level imports are standard library. No
hardware, socket, network, database or process transport dependency
identified in this import graph. Existing CI uses requirements-test.txt
(jsonschema==4.23.0), exact CAL and RI owner checkouts, Python 3.10/3.12.
The test requirements pin is not a complete transitive/release lock;
runner ubuntu-latest and Actions major tags also are not immutable
environment pins. No pyproject, stable package, release manifest,
Registry entry or installed runtime is supplied by this stack.

| Layer | Reused implementation | Deliberate limit |
| --- | --- | --- |
| A.1/B.1/B.2 | body_state.FixtureReviewer -> KnowledgeCoverageReviewer -> ResearchProtocolReviewer; read exact CAL procedure metadata | CAL/RI claims remain unbound; coverage does not score readiness |
| C.1 | ResponseEvidenceReviewer composes FixtureReviewer at both endpoints | Requested/accepted/dispatch/realized/outcome/time/recovery declarations are not numerical evidence |
| C.2/C.3 | directional_response exact parser, trial inclusion, statistics; conditional_response calls directional reviewer; coupling shares parser/stats, has separate two-axis semantics | Common unwrapped radian fixture only; no physical gain, uncertainty or topology inference |
| D.1/D.2 | fit/evaluate_expected_response and predictive_replay catalog, original directional statistics, partition guard | Exact domain and direction; declared origin separation, no dynamic model or independence |
| D.3/D.4A/D.4B | actual replay -> residual episodes -> recomputed candidate -> separate documentary dossier | Original history and counterevidence preserved; no automatic causal classification or authority |
| D.4C/D.4D | original median fitter; original catalog replay and challenger evaluator on full reserved reveal | Isolated directional challenger, explicit comparator and UNREVIEWED recommendation only |

Findings and dispositions (D.5 does not silently refactor these):

- **F01 — coverage composition gap (CHANGE before consumer ABI):**
  [knowledge_coverage.py](https://github.com/OpenRGD/rgd-proprioception/blob/09324585680fa7a5e4dd5738f6e06e7805391f29/src/rgd_proprioception/knowledge_coverage.py#L85-L105)
  still marks behavioral/predictive methods NOT_IMPLEMENTED in its own
  projection. D.1–D.4 synthetic predictive facilities now exist but are
  not connected to that coverage projection. This is intentionally not
  upgraded to physical knowledge. Future coverage projection must keep
  local experimental availability separate from owner-admitted knowledge.
- **F02 — evidence/numeric boundary (HOLD physical):** C.1 opaque
  StageClaim/ObservationClaim cannot enter C.2 SyntheticTrial as admitted
  quantities. Keep this separation; missing bridge belongs to reviewed
  owner evidence admission and method qualification, not a shortcut cast.
- **F03 — local helper overlap (DEFER small internal refactor):** the two
  _counts helpers in knowledge_coverage/directional_response are minor
  duplication. expected_response._commitment and predictive_replay._hash
  both serialize deterministic JSON but bind different version/lane content.
  Lifecycle and dossier reducers share hash-chain mechanics, not the
  same transition semantics. Shared flags are composed in D.1+; earlier
  layers have separate non-authority reports. Do not create a shared
  Core/History library or change committed identities for cosmetic reuse.
  Consider only byte-/behavior-parity-tested internal utilities if needed.
- **F04 — partition validation (KEEP separate representation):** D.2
  _partition consumes supplied trials and origins; D.4C _manifest accepts
  metadata only. Some label/digest/bounds/inventory checks overlap by
  necessity. Do not create fictitious trials from a reservation or
  expose validation endpoints to the builder. Future shared inventory
  helper must preserve separate type, content and access boundaries.
- **F05 — repeated computation (MEASURE before optimization):** D.4D
  rederives D.4C, which rederives D.4B/D.4A/D.3 and D.2; catalog and model
  verification refit from committed data, and final original/challenger
  evaluation reuses D.1. This is real repeated verification work, not
  additional experiences. Profile bounded batches before introducing a
  context-local immutable verification cache; no persistent/caller-supplied
  proof cache, weakened checks or new security provider. No benchmark or
  latency target established here.
- **F06 — protocol/runtime dependency (HOLD package):** pin complete
  dependency resolution, build/release manifest and CI provenance before
  installation. Current test checkout pins are not normative contracts.
  Stable module identifier, Registry and Manager activation remain separate.
- **F07 — scientific method (HOLD physical):** median is row-weighted in
  D.1 and D.4C; D.4D comparator weights declared groups equally and has
  a symmetric material-regression veto. No statistical significance,
  uncertainty, sampling adequacy or validated physical margin. Review
  sensitivity to group size, domain, and measurement error with CAL before
  physical evaluation. C.3 coupling is descriptive, not predicted fusion.
- **F08 — custody/review (HOLD durable use):** content digests and supplied
  head checks detect mismatch, not externally anchored complete history,
  forks/truncation, actor authenticity, prior access, or trusted
  preregistration. Reuse Core identity/current-authority, RI access,
  Chronograf time and Core-D/History/Memory interfaces when accepted.
  No parallel evidence vault, canonical ledger, consent service or
  Chronon writer. All seven alternative hypotheses remain unresolved.
- **F09 — documentation drift (CHANGE in D.5):** README presented the
  initial documentation-only milestone and roadmap did not describe
  the completed synthetic D.1–D.4 cycle. Update current entry points;
  preserve historical milestone docs and source evidence.

## 3. Exact current owner dependencies versus reviewed references

The only external source checkouts in the inherited PROPRIO CI are:

| Role | Repository / exact commit | Exact artifact |
| --- | --- | --- |
| CAL legacy angular claim | [CAL #30](https://github.com/OpenRGD/rgd-calibration/pull/30), 466a3e1fb24648a6d75d91435a0e439883af0ce0 | [PositionObservation](https://github.com/OpenRGD/rgd-calibration/blob/466a3e1fb24648a6d75d91435a0e439883af0ce0/contracts/position-observation.v0.1.schema.json) blob 36c8ced9a6c940d56212174803b7c01e2d8c959d |
| CAL read-only procedure referral | Same exact #30 | [Procedure catalog](https://github.com/OpenRGD/rgd-calibration/blob/466a3e1fb24648a6d75d91435a0e439883af0ce0/docs/compatibility/cal-guided-procedures.v0.1-candidate.json) blob 33a591df474f4eece7bf0b1b1ee4c43c337973f7 |
| RI consumer reference | [RI #4](https://github.com/OpenRGD/rgd-reality-ingress/pull/4), 5372f758df79c93fc887f3858d878635447f4a4d | [ConsumerObservationRef](https://github.com/OpenRGD/rgd-reality-ingress/blob/5372f758df79c93fc887f3858d878635447f4a4d/contracts/consumer-observation-ref.v0.1-candidate.schema.json) blob 3d92e074e71593bf6db0a735394c628ea131668d; actual pinned generic producer in tests |

CAL position carries an angular claim and boot-scoped monotonic tick, not
verified native encoder counts or independent metrology. RI reference
requires source_verified, robot_binding_verified, history_committed and
actuation_enabled false; source measurement time and Chronograf anchor
null. Neither shape supplies a physical action/output relationship.
No pin upgrade or new owner dependency is introduced. Later reviewed
owner work is a boundary input, not a dependency, ABI adoption or an
owner acceptance of PROPRIO. See the [single owner review register and
requested returns](handoffs/PROP-01D5-OWNER-REVIEW.md).

## 4. Physical pilot gate order

| Gate | Exit evidence required | State |
| --- | --- | --- |
| G0 source consolidation | Exact ancestry, unchanged previous source/tests/pins, full integration CI, separate review and explicit merge decision | Source candidate; merge HOLD |
| G1 owner admission | Native original/normalized joint or sensor record, binding to actual body revision/slot/source, scoped resolver/availability and sole reader, exact source pins and owner negative conformance | HOLD |
| G2 qualified measurements | Coordinate/reference kind, native encoder semantics, units/method, independent reference, uncertainty, time/boot/frame relation, explicit applicability and no silent conversion | HOLD |
| G3 action-response association | Independently authorized Operation/Somatic applied-reference/outcome and observation association; no inference from request/ACK; separate recovery and independent safety control | HOLD |
| G4 offline evidence pilot | Read-only owner-supplied historical records, approved access/custody, no device access or command; full provenance/alias/hold review and independent replay with calibrated uncertainty | HOLD |
| G5 prospective physical lab | Explicit owner-approved plan and scope, separately reviewed risk/safety and stop authority, controlled observation plan, independent custodian and precommitted comparator, no PROPRIO-issued movement | HOLD |
| G6 operational consumption | Qualified read-only consumer contract, approved Memory/History and COG integration, Console display without readiness promotion; package/Registry/Manager review, host acceptance and separate governance decision | HOLD |

Do not equate any source merge or transport regression with physical
qualification. A first physical study should be scoped to passive
owner-provided observations; a later independently authorized active
experiment is a distinct gate. No automatic movement, calibration,
live source activation or physical safety certification in D.5.
No host acceptance, legacy full-suite replay, source authentication,
trusted history, physical independence or uncertainty verified here.

## 5. Next increments (proposed)

- D.5.1 — owner response reconciliation and exact source candidate
  acceptance. Obtain explicit ACCEPT/CHANGE/HOLD and evidence references
  from P0 owners; do not assume responses or merge.
- D.5.2 — admitted supplied-evidence bridge design & negative conformance.
  Reuse actual owner interfaces; begin offline and only after G1/G2
  gates with explicit owner dispositions. Profile F05 and qualify F07
  before any physical predictive claim.
- PROP-0.2 — Multimodal Proprioception: inventory admitted modalities,
  common scope, frame/time/calibration and uncertainty; first multimodal
  evidence projection is read-only. No second acquisition or fusion
  engine without method review. Physical pilot and release stay separate.

The present source audit is intentionally bounded to the reviewed commits
and contract documents; no exhaustive security audit, private source
audit, physical test or independent scientific validation claimed.

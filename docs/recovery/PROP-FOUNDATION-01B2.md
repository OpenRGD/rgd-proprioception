# PROP-FOUNDATION-01B.2 — Host & Owner Reconciliation

**Draft / source-only review / non-actuating.** Addendum to [01B](PROP-FOUNDATION-01B.md) at 1649caac6c9f263cd7f9a89934f9b2302f3aa33b. The historical review remains unchanged; this addendum supersedes its provisional host inventory and missing-file statements. No release, installed dependency attestation, physical acceptance or migration of executable code.

## Host baseline

A private source-only export was received and inspected on 2026-12-02. Archive SHA-256 matched the operator report, ZIP integrity passed, and all 59 source/test/metadata member hashes matched the export manifest. Comparison was independently recomputed from actual bytes against the original 55 expected hashes: 53 identical, 2 changed, 0 missing and 4 additional. This is coverage of the export allowlist, not proof of completeness of the entire host filesystem or dependency tree.

| Source inventory | Reconstructed 01A | Host export |
| --- | ---: | ---: |
| Python source files | 23 | 25 |
| Source function/method definitions | 244 | 260 |
| Classes | 24 | 26 |
| Test files | 30 | 32 |
| Explicit test definitions | 151 | 165 |

The private function inventory preserves prior decisions for unchanged symbols and records the 16 added definitions (15 MOVE, 1 SPLIT). Current proposed totals: KEEP 11, SPLIT 78, MOVE 119, LEGACY 52. This is a review register, not migration approval. Private archive, source, full symbol inventory, raw evidence, local paths and machine identifiers are intentionally excluded from this public repository.

## Exact delta and intended disposition

| Path | Host difference | Review destination |
| --- | --- | --- |
| src/rgd_embodied/actuation.py | Reject unknown/mismatched controller when selecting temporal evidence; new controller-scoped corridor filter | PROPRIO / CAL / Operation / Motion, separate empirical evidence and admissible constraint |
| tests/test_actuation_profile.py | Two new negative tests for unknown controller and mismatched corridor | Preserve both; do not restore reconstructed permissive semantics |
| src/rgd_embodied/authority.py | Recovered local OperationGrant record/helper (8 definitions) | Core / Operation authority |
| src/rgd_embodied/handoff.py | Recovered SomaticRuntimeHandoff candidate (7 definitions) | Core / Operation / Somatic |
| tests/test_operation_grant.py | Six recovered tests | Core / Operation |
| tests/test_somatic_runtime_handoff.py | Six recovered tests | Core / Operation / Somatic |

The old test map remains historical. Current actuation test count is 3 rather than 1; the two recovered files add 12 more, giving 165 explicit test definitions overall. Definition counts are not collected test counts and do not establish a new full-suite result.

## Targeted historical replay

Fifteen cases in the three changed/recovered test files passed against the actual exported sources in an isolated temporary source tree. No legacy runtime, hardware adapter, service, network or device was started. This is not an all-host regression or independent owner implementation conformance. The previous nine-case reconstructed replay remains distinct.

The former unknown-controller temporal borrowing counterexample is addressed by the host delta. Same-controller multiple matches still select the last supplied item; reversing the same synthetic evidence order changes the selected record. Require owner-qualified applicability and explicit selection or an unresolved/ambiguous result, not a local latest inference.

The other 01B concerns remain: a coverage claim without supporting samples, and unsafe maturity derived from coverage. Do not copy executable commissioning strings, implicit unit/reference semantics, onset defaults or unsafe readiness labels into PROPRIO.

## Recovered authority boundary

The legacy OperationGrant commits a plan, DecisionTrace, normalized parameters, execution context, body subject and basis references. It explicitly declares that it is not a bearer token or direct actuation authority. The handoff checks matching plan/trace/grant commitments, subject and context and declares independent runtime validation and single-use consumption requirements. Both are local candidate records, not Core standards or an integrated command path.

Review of the actual recovered code and synthetic record-only checks identified missing qualified validity-window enforcement, non-finite lifetime rejection, authenticated issuer/current scope, independently enforced revocation and atomic single-use consumption. Repeated construction of records is not proof of replay prevention. Exact trajectory/projection/adapter binding and canonical commitment profile must be independently reviewed. Do not repair these by introducing a second grant issuer in PROPRIO; retain original tests as owner review evidence, then require owner conformance and new negative tests. No operational grants, handoffs or private fixtures published.

## Gate dispositions

- Host source comparison: PASS for the export scope; preserve both baselines privately and use actual host bytes for subsequent recovery.
- Owner reconciliation: partial; see [owner return register](../handoffs/PROP-FOUNDATION-01B2.md).
- Public implementation migration, license/attribution review of selected source, full current-host regression, actual owner conformance, installation and physical readiness: HOLD.
- No changes to legacy runtime, Somatic Runtime, robot configuration or runtime authority. No ARM, movement or hardware IO.

Next: define a small synthetic-only, supplied-reference Body State review slice after the relevant owners confirm the binding contract. No native encoder inference, fresh state, direct reader, standalone identity/clock authority or second metrology engine while those dependencies remain unresolved.

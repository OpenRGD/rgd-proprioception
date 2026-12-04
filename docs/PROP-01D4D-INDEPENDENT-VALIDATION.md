# PROP-0.1D.4D — Independent Validation & Knowledge Revision

Synthetic-only comparator and review-only recommendation, stacked on
[PROP #15](https://github.com/OpenRGD/rgd-proprioception/pull/15) exact
ab8e2ec9c0bd1203fd1e9acc35235ad1f2a83f63. No original-model replacement,
owner changes, physical evidence, calibration, authority or deployment.

## Protocol commitment and full reveal

freeze_validation_protocol rederives the exact D.4C revision from actual
original and counter partitions, history and dispositions. It receives
no reserved validation values. Explicit ComparatorPolicy requires 2..256
declared groups and a strictly positive bounded exact decimal error
difference margin (radians), no defaults. Commit the exact policy
spelling, comparison method, original/challenger/revision/reservation,
target direction and opaque declared actor/reason. Evaluation requires
this frozen protocol and an independently supplied expected protocol
reference, rederives it, rejects tampering or mismatch before reveal.
This is a local content guard, not proof of pre-observation issuance,
trusted preregistration, external custody or prevention of repeated
protocol creation and retrospective choice.

Reconcile the full canonical validation partition via actual D.2
inventory and D.4C reservation constructor. Each cohort's exact
canonical D.1 HELD_OUT commitment and all origin declarations must
equal the reservation, with no missing, extra or substituted records.
Even lexical numeric aliases change the content commitment. Order of
cohorts/trials/origins is canonical. D.4C rechecks disjointness against
all three previous partitions including excluded and unmatched rows.
Exact content reconciliation is not original source-byte authentication
or proof of real physical independence. Invalid numeric records are
still rejected by inherited reviewer after reveal reconciliation.

## Paired comparator

Use actual D.2 catalog replay for the revealed batch, and actual D.1
evaluation for the isolated challenger on each exactly matched target
model cohort. Align by trial reference, verify the same observed
displacement/status/outcome/recovery for each scored target row.
Do not use the challenger for any other direction or model. Retain all
declared rows and domain diagnostics, but no paired score for unmatched
domain, other model, non-target direction or invalid comparison.
Unknown/zero input on the target model is unassigned and blocks the
comparison; a target-direction row not comparable by either model is
incomplete and also blocks a preference. Recovery stays separate from
the main response. No fit or threshold change based on validation.

For each paired row, use actual absolute residuals and exact rational
arithmetic: improvement = |observed - original| - |observed - challenger|.
Positive means smaller challenger error. Within each declared provenance
group calculate the mean paired improvement only if all its target
rows are comparable. Aggregate descriptive mean of group means with
equal group weights only for a complete target partition. Never let a
large group outweigh another in the decision. Group count is descriptive,
not independently verified sample size. A preference requires at least
the declared minimum groups, all target rows comparable and:
- challenger: every group mean >= margin and no row <= -margin;
- original: every group mean <= -margin and no row >= margin.
These are symmetric conservative laboratory rules. If every paired
row is strictly inside the margin, report WITHIN_POLICY_MARGIN, not
statistical equivalence. Mixed/weak evidence is inconclusive; missing
target rows, incomplete target evidence and insufficient groups are
distinct outcomes. No causal explanation, confidence interval,
statistical significance, uncertainty qualification or safety threshold.

## Knowledge revision boundary

Commit the full validation result including protocol, revision,
reservation, replay, all rows, groups, diagnostics and disposition.
Only CHALLENGER_PREFERRED_SYNTHETIC creates a deterministic, UNREVIEWED
recommendation bound to that result and exact model/direction. It
requests a separate review of a possible knowledge revision, not an
approval or active-model change. Original preference or any inconclusive
outcome retains the original reference. No mutation of model or catalog,
no promotion of the other directions, no Memory/Chronon export or
persistent selection. Repeating the same inputs is reproducible and
not new evidence. No global anchor, authentication, trusted chronology,
source verification or persistent prevention of repeated validation.

## Acceptance

Inherited 380 tests and exact owner pins unchanged. New tests cover
symmetric preferences, exact margins, group balance, regression veto,
incomplete rows, unmatched domains, manifest and protocol tampering,
reconstruction, reproducibility and unchanged authority. Python 3.10/3.12
normal/-O inherited CI. Physical knowledge UNKNOWN and execution HOLD.

This closes the proposed first local synthetic D.1-D.4 comparison cycle,
not physical model admission or the operational learning lifecycle.
Next recommended: PROP-0.1D.5 — Predictive Cycle Consolidation & Owner
Handoff Review, reconcile all stacked PRs and existing owner interfaces,
record remaining evidence/uncertainty/identity/custody gates before
any separate physical integration or promotion decision.

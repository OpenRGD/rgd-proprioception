"""Isolated synthetic direction-specific challenger and blind manifest reservation.

A local experiment construction, not approval of any causal hypothesis or
replacement of the original model. No validation endpoint is accepted here.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .body_state import ReviewError
from .conditional_response import MAX_COHORTS, MAX_TOTAL_TRIALS
from .counterevidence import inspect_counterevidence_review
from .directional_response import MAX_TRIALS
from .expected_response import (
    ExpectedResponseModel, _flags, fit_expected_response,
)
from .predictive_replay import TrialOrigin, _domain, _hash, _partition, _verified
from .response_evidence import _digest, _fixture_label

REVISION_VERSION = "PROP-0.1D.4C/isolated-direction-challenger/v1"
FIT_METHOD = "COUNTER_PARTITION_ALL_TARGET_ROWS_MEDIAN"


@dataclass(frozen=True)
class ReservedValidationCohort:
    """Custodian-declared metadata only; no trial values or outcomes.

    Content digest refers to the canonical D.1 HELD_OUT cohort commitment.
    Actual matching of revealed records belongs to D.4D.
    """
    cohort_ref: str
    declared_cohort_content_sha256: str
    origins: tuple[TrialOrigin, ...]


@dataclass(frozen=True)
class ValidationReservation:
    cohorts: tuple[ReservedValidationCohort, ...]
    reservation_ref: str


@dataclass(frozen=True)
class RevisionBuildRequest:
    dossier_ref: str
    disposition_head_ref: str
    reservation_ref: str
    actor_ref: str
    reason_ref: str
    fit_method: str


@dataclass(frozen=True)
class IsolatedRevisionCandidate:
    revision_ref: str
    catalog_ref: str
    candidate_ref: str
    original_model_ref: str
    direction: str
    discrepancy_sign: str
    request: RevisionBuildRequest
    reservation: ValidationReservation
    challenger: ExpectedResponseModel
    fit_episode_refs: tuple[str, ...]
    fit_origins: tuple[TrialOrigin, ...]


def _manifest(items):
    # No fabricated numeric trials to invoke _partition: metadata-only
    # manifest validation uses the same labels, digest and collection bounds.
    if type(items) is not tuple or not 1 <= len(items) <= MAX_COHORTS:
        raise ReviewError("Invalid validation manifest cohort bound")
    inventory = {key: set() for key in ("cohort", "trial", "group", "source", "digest")}
    commitments = set()
    normalized = []
    total = 0
    for item in items:
        if type(item) is not ReservedValidationCohort:
            raise ReviewError("Expected metadata-only validation manifest entry")
        _fixture_label(item.cohort_ref)
        _digest(item.declared_cohort_content_sha256)
        if item.cohort_ref in inventory["cohort"] or item.declared_cohort_content_sha256 in commitments:
            raise ReviewError("Duplicate validation cohort reference or commitment")
        inventory["cohort"].add(item.cohort_ref)
        commitments.add(item.declared_cohort_content_sha256)
        if type(item.origins) is not tuple or not 1 <= len(item.origins) <= MAX_TRIALS:
            raise ReviewError("Invalid reserved cohort origin bound")
        total += len(item.origins)
        if total > MAX_TOTAL_TRIALS:
            raise ReviewError("Total validation manifest row bound exceeded")
        for origin in item.origins:
            if type(origin) is not TrialOrigin:
                raise ReviewError("Expected reserved declared trial origin")
            for label in (origin.trial_ref, origin.group_ref, origin.source_record_ref):
                _fixture_label(label)
            _digest(origin.declared_source_sha256_hex)
            for key, value in (("trial", origin.trial_ref), ("source", origin.source_record_ref),
                               ("digest", origin.declared_source_sha256_hex)):
                if value in inventory[key]:
                    raise ReviewError("Validation manifest " + key + " alias")
                inventory[key].add(value)
            inventory["group"].add(origin.group_ref)
        normalized.append(replace(item, origins=tuple(sorted(item.origins,
                                                              key=lambda o: o.trial_ref))))
    return tuple(sorted(normalized, key=lambda x: x.cohort_ref)), inventory


def freeze_validation_reservation(cohorts: tuple[ReservedValidationCohort, ...]) -> ValidationReservation:
    """Commit a supplied nonempty manifest without receiving observed endpoints."""
    items, _ = _manifest(cohorts)
    ref = _hash({"version": REVISION_VERSION, "validation_manifest": [asdict(x) for x in items]})
    return ValidationReservation(items, ref)


def _reservation(reservation):
    if type(reservation) is not ValidationReservation:
        raise ReviewError("Expected frozen validation reservation")
    derived = freeze_validation_reservation(reservation.cohorts)
    if derived != reservation:
        raise ReviewError("Validation reservation content mismatch")
    _, inventory = _manifest(derived.cohorts)
    return derived, inventory


def _check_reservation(catalog, original, counterevidence, reservation):
    _, training_inventory = _verified(catalog)
    _, original_inventory = _partition(original, catalog.reference_assumption, training=False)
    _, counter_inventory = _partition(counterevidence, catalog.reference_assumption, training=False)
    reservation, reserved = _reservation(reservation)
    for lane, inventory in (("training", training_inventory), ("original", original_inventory),
                            ("counterevidence", counter_inventory)):
        for key in reserved:
            if reserved[key] & inventory[key]:
                raise ReviewError("Validation/" + lane + " " + key + " overlap")
    return reservation, reserved, (training_inventory, original_inventory, counter_inventory)


def _request(request, dossier, reservation):
    if type(request) is not RevisionBuildRequest:
        raise ReviewError("Explicit local revision build request required")
    for ref in (request.dossier_ref, request.disposition_head_ref, request.reservation_ref):
        _digest(ref)
    _fixture_label(request.actor_ref)
    _fixture_label(request.reason_ref)
    if (request.dossier_ref != dossier["dossier_ref"]
            or request.disposition_head_ref != dossier["disposition_head_ref"]
            or request.reservation_ref != reservation.reservation_ref):
        raise ReviewError("Build request does not bind exact supplied dossier/head/reservation")
    if type(request.fit_method) is not str or request.fit_method != FIT_METHOD:
        raise ReviewError("Unsupported isolated challenger method")


def _fit(catalog, counterevidence, dossier, inventories, reserved):
    # Fit only the specified model/direction. The D.4B gate requires every
    # assigned target row to be comparable and concordant, so this is not
    # a filter that silently selects the favorable subset of target rows.
    base = next(e.model for e in catalog.entries if e.model.model_ref == dossier["model_ref"])
    target = [e for e in dossier["counter_episodes"]
              if e["model_ref"] == base.model_ref and e["direction"] == dossier["direction"]]
    if (not target or len(target) != dossier["target_declared_row_count"]
            or len(target) != dossier["target_compared_row_count"]
            or any(e["candidate_relation"] != "SAME_SIGN_EXCEEDANCE" for e in target)):
        raise ReviewError("Target direction is not entirely comparable and concordant")
    refs = {e["origin"]["trial_ref"] for e in target}
    trials, origins = [], []
    for item in counterevidence:
        rows = [t for t in item.cohort.trials if t.context.trial_ref in refs]
        if rows and _domain(item.cohort) != _domain(base.training):
            raise ReviewError("Challenger source domain mismatch")
        trials.extend(rows)
        origins.extend(o for o in item.origins if o.trial_ref in refs)
    if (len(trials) != len(refs) or len(origins) != len(refs)
            or len(trials) > MAX_TRIALS):
        # Do not silently truncate or take a subset when the inherited
        # single-model 64-row bound cannot fit the complete target lane.
        raise ReviewError("Complete target direction exceeds fit bound or is incomplete")
    cohort_ref = "fixture.revision." + _hash({
        "version": REVISION_VERSION, "dossier_ref": dossier["dossier_ref"],
        "model_ref": base.model_ref, "direction": dossier["direction"],
        "fit_method": FIT_METHOD,
    })
    if any(cohort_ref in inv["cohort"] for inv in (*inventories, reserved)):
        raise ReviewError("Generated challenger cohort reference collision")
    fit_cohort = replace(base.training, cohort_ref=cohort_ref, trials=tuple(trials))
    challenger = fit_expected_response(fit_cohort, reference_assumption=catalog.reference_assumption)
    if _domain(challenger.training) != _domain(base.training):
        raise ReviewError("Challenger domain changed")
    old = next(e for e in base.estimates if e.direction == dossier["direction"])
    new = next(e for e in challenger.estimates if e.direction == dossier["direction"])
    if old.expected_delta_rad is None or new.expected_delta_rad is None or new.included_count != len(refs):
        raise ReviewError("Complete target direction fit not established")
    if any(e.expected_delta_rad is not None or e.included_count != 0
           for e in challenger.estimates if e.direction != dossier["direction"]):
        raise ReviewError("Challenger changes non-target direction")
    delta = Fraction(new.expected_delta_rad) - Fraction(old.expected_delta_rad)
    if not delta or (delta > 0) != (dossier["discrepancy_sign"] == "POSITIVE"):
        raise ReviewError("Challenger shift inconsistent with declared discrepancy")
    return challenger, tuple(sorted(e["episode_ref"] for e in target)), tuple(sorted(
        origins, key=lambda o: o.trial_ref))


def build_isolated_revision(catalog, original: tuple, counterevidence: tuple, *,
                            policy, candidate_ref: str, history: tuple, dispositions: tuple,
                            reservation: ValidationReservation, request: RevisionBuildRequest
                            ) -> IsolatedRevisionCandidate:
    """Create one immutable local challenger from a complete reviewed target lane.

    No validation payload, score, parameter search or automatically approved
    knowledge change. The source partition has already been used for review.
    """
    dossier = inspect_counterevidence_review(catalog, original, counterevidence, policy=policy,
                                              candidate_ref=candidate_ref, history=history,
                                              dispositions=dispositions)
    if dossier["documentary_review_blockers"]:
        raise ReviewError("Documentary or counter-replay blockers remain")
    reservation, reserved, inventories = _check_reservation(catalog, original, counterevidence, reservation)
    _request(request, dossier, reservation)
    challenger, refs, origins = _fit(catalog, counterevidence, dossier, inventories, reserved)
    payload = {
        "catalog_ref": dossier["catalog_ref"],
        "candidate_ref": candidate_ref,
        "original_model_ref": dossier["model_ref"],
        "direction": dossier["direction"],
        "discrepancy_sign": dossier["discrepancy_sign"],
        "request": request,
        "reservation": reservation,
        "challenger": challenger,
        "fit_episode_refs": refs,
        "fit_origins": origins,
    }
    # Bind the complete local derivation and reserved manifest. No signature.
    revision_ref = _hash({"version": REVISION_VERSION,
                          "revision": {"catalog_ref": payload["catalog_ref"],
                                       "candidate_ref": candidate_ref,
                                       "original_model_ref": payload["original_model_ref"],
                                       "direction": payload["direction"],
                                       "discrepancy_sign": payload["discrepancy_sign"],
                                       "request": asdict(request),
                                       "reservation_ref": reservation.reservation_ref,
                                       "challenger_model_ref": challenger.model_ref,
                                       "fit_episode_refs": refs,
                                       "fit_origins": [asdict(o) for o in origins]}})
    return IsolatedRevisionCandidate(revision_ref=revision_ref, **payload)


def inspect_isolated_revision(catalog, original: tuple, counterevidence: tuple, *,
                              policy, candidate_ref: str, history: tuple, dispositions: tuple,
                              revision: IsolatedRevisionCandidate) -> dict:
    """Reconstruct exact lineage rather than accept caller-provided estimates."""
    if type(revision) is not IsolatedRevisionCandidate:
        raise ReviewError("Expected isolated local revision candidate")
    derived = build_isolated_revision(
        catalog, original, counterevidence, policy=policy, candidate_ref=candidate_ref,
        history=history, dispositions=dispositions, reservation=revision.reservation,
        request=revision.request,
    )
    if derived != revision:
        raise ReviewError("Isolated revision content mismatch")
    base = next(e.model for e in catalog.entries if e.model.model_ref == derived.original_model_ref)
    old = next(e for e in base.estimates if e.direction == derived.direction)
    new = next(e for e in derived.challenger.estimates if e.direction == derived.direction)
    return {
        **_flags(),
        "assessment_kind": "LOCAL_ISOLATED_MODEL_REVISION_CANDIDATE",
        "revision_version": REVISION_VERSION,
        "revision_ref": derived.revision_ref,
        "catalog_ref": derived.catalog_ref,
        "candidate_ref": derived.candidate_ref,
        "dossier_ref": derived.request.dossier_ref,
        "disposition_head_ref": derived.request.disposition_head_ref,
        "original_model_ref": derived.original_model_ref,
        "challenger_model_ref": derived.challenger.model_ref,
        "target_direction": derived.direction,
        "discrepancy_sign": derived.discrepancy_sign,
        "declared_domain": _domain(base.training),
        "fit_method": FIT_METHOD,
        "fit_episode_refs": list(derived.fit_episode_refs),
        "fit_origins": [asdict(o) for o in derived.fit_origins],
        "fit_declared_group_count": len({o.group_ref for o in derived.fit_origins}),
        "original_estimates": [asdict(e) for e in base.estimates],
        "challenger_estimates": [asdict(e) for e in derived.challenger.estimates],
        "target_expected_delta_change_rad": str(Fraction(new.expected_delta_rad) -
                                                Fraction(old.expected_delta_rad)),
        "build_request": asdict(derived.request),
        "reservation_ref": derived.reservation.reservation_ref,
        "validation_manifest": [asdict(c) for c in derived.reservation.cohorts],
        "reserved_declared_row_count": sum(len(c.origins) for c in derived.reservation.cohorts),
        "validation_manifest_committed": True,
        "declared_four_partition_overlap_absent": True,
        "validation_partition_reserved": True,
        "reservation_semantics": "LOCAL_DECLARED_METADATA_ONLY",
        "validation_contents_verified": False,
        "validation_untouched_verified": False,
        "reservation_enforced_externally": False,
        "validation_payload_consumed": False,
        "validation_performed": False,
        "source_digest_bytes_verified": False,
        "source_group_membership_verified": False,
        "chronological_order_verified": False,
        "actor_identity_verified": False,
        "actor_authorization_verified": False,
        "reason_ref_resolved": False,
        "global_head_verified": False,
        "history_completeness_verified": False,
        "persistent_history": False,
        "hypothesis_accepted": False,
        "causal_attribution_verified": False,
        "epistemic_contests_resolved": False,
        "non_target_directions": "NOT_PROPOSED_USE_ORIGINAL_ONLY",
        "original_model_replaced": False,
        "challenger_status": "UNVALIDATED_SYNTHETIC_CHALLENGER",
        "approval_status": "UNREVIEWED",
        "revision_approved": False,
        "revision_applied": False,
        "automatic_model_update_performed": False,
        "grants_calibration": False,
        "grants_safety_decision": False,
    }

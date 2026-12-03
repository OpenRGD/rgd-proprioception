"""Exact-stratum catalog and declared-provenance replay for synthetic fixtures.

The supplied origin metadata is not authenticated source evidence. No physical
independence, prediction qualification, persistence or authority is granted.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
import json

from .body_state import ReviewError
from .response_evidence import _digest, _fixture_label
from .conditional_response import ConditionCohort, MAX_COHORTS, MAX_TOTAL_TRIALS, _stratum
from .directional_response import MAX_TRIALS, REFERENCE_ASSUMPTION, SyntheticTrial, _condition, _counts
from .expected_response import (
    ExpectedResponseModel, _commitment, _description, _flags, _ordered,
    evaluate_expected_response, fit_expected_response,
)

REPLAY_VERSION = "PROP-0.1D.2/exact-catalog-replay/v1"


@dataclass(frozen=True)
class TrialOrigin:
    trial_ref: str
    group_ref: str
    source_record_ref: str
    declared_source_sha256_hex: str


@dataclass(frozen=True)
class ProvenancedCohort:
    cohort: ConditionCohort
    origins: tuple[TrialOrigin, ...]


@dataclass(frozen=True)
class CatalogEntry:
    model: ExpectedResponseModel
    origins: tuple[TrialOrigin, ...]


@dataclass(frozen=True)
class PredictiveCatalog:
    reference_assumption: str
    entries: tuple[CatalogEntry, ...]
    catalog_ref: str


def _hash(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode("ascii")).hexdigest()


def _domain(cohort):
    stratum = _stratum(cohort)
    context = cohort.context
    return {
        "subject_ref": context.body.subject_ref,
        "revision_ref": context.body.revision_ref,
        "joint_ref": context.slot.joint_ref,
        "coordinate_ref": context.slot.coordinate_ref,
        "frame_ref": context.slot.frame_ref,
        "applicability": context.slot.applicability,
        "method_ref": context.method_ref,
        "calibration_ref": context.calibration_ref,
        **stratum,
    }


def _partition(items, assumption, *, training):
    if type(assumption) is not str or assumption != REFERENCE_ASSUMPTION:
        raise ReviewError("Explicit synthetic common-coordinate assumption required")
    if type(items) is not tuple or len(items) > MAX_COHORTS or (training and not items):
        raise ReviewError("Invalid provenance partition bound")
    inventory = {key: set() for key in ("cohort", "trial", "group", "source", "digest")}
    canonical = []
    total = 0
    for item in items:
        if type(item) is not ProvenancedCohort:
            raise ReviewError("Expected provenance cohort")
        cohort = item.cohort
        _stratum(cohort)
        if (len(cohort.trials) > MAX_TRIALS or type(item.origins) is not tuple
                or len(item.origins) != len(cohort.trials)):
            raise ReviewError("Origin and trial collection mismatch or bound")
        total += len(cohort.trials)
        if total > MAX_TOTAL_TRIALS:
            raise ReviewError("Total partition trial bound exceeded")
        if cohort.cohort_ref in inventory["cohort"]:
            raise ReviewError("Duplicate cohort reference in partition")
        inventory["cohort"].add(cohort.cohort_ref)
        refs = set()
        for trial in cohort.trials:
            if type(trial) is not SyntheticTrial:
                raise ReviewError("Expected synthetic trial")
            _condition(trial.context)
            ref = trial.context.trial_ref
            if ref in inventory["trial"]:
                raise ReviewError("Duplicate trial reference in partition")
            refs.add(ref)
            inventory["trial"].add(ref)
        origins = {}
        for origin in item.origins:
            if type(origin) is not TrialOrigin:
                raise ReviewError("Expected declared trial origin")
            for label in (origin.trial_ref, origin.group_ref, origin.source_record_ref):
                _fixture_label(label)
            _digest(origin.declared_source_sha256_hex)
            if origin.trial_ref in origins or origin.trial_ref not in refs:
                raise ReviewError("Duplicate or foreign trial origin")
            if origin.source_record_ref in inventory["source"]:
                raise ReviewError("Source record reference reused in partition")
            if origin.declared_source_sha256_hex in inventory["digest"]:
                raise ReviewError("Declared source digest reused in partition")
            origins[origin.trial_ref] = origin
            inventory["source"].add(origin.source_record_ref)
            inventory["digest"].add(origin.declared_source_sha256_hex)
            inventory["group"].add(origin.group_ref)
        if set(origins) != refs:
            raise ReviewError("Incomplete origin coverage")
        canonical.append(ProvenancedCohort(_ordered(cohort),
                                         tuple(origins[k] for k in sorted(origins))))
    return tuple(sorted(canonical, key=lambda x: x.cohort.cohort_ref)), inventory


def _split(training, held_out):
    # All rows count here, even those excluded from numerical comparisons.
    for key in ("cohort", "trial", "group", "source", "digest"):
        if training[key] & held_out[key]:
            raise ReviewError("Training/held-out " + key + " overlap")


def _catalog(items, assumption):
    entries, domains, labels = [], set(), {}
    anchor = None
    for item in items:
        cohort = item.cohort
        ctx = cohort.context
        scope = (ctx.body, ctx.slot, ctx.method_ref, ctx.calibration_ref)
        if anchor is None:
            anchor = scope
        elif scope != anchor:
            raise ReviewError("Mixed catalog body/coordinate/method/calibration scope")
        condition = (cohort.posture_ref, cohort.load_ref)
        if ctx.conditions_ref in labels and labels[ctx.conditions_ref] != condition:
            raise ReviewError("Inconsistent catalog condition label")
        labels[ctx.conditions_ref] = condition
        domain = tuple(_domain(cohort).items())
        if domain in domains:
            raise ReviewError("Ambiguous duplicate exact catalog stratum")
        domains.add(domain)
        entries.append(CatalogEntry(fit_expected_response(cohort, reference_assumption=assumption),
                                    item.origins))
    ref = _hash({"version": REPLAY_VERSION, "reference_assumption": assumption,
                 "entries": [{"model_ref": e.model.model_ref,
                              "origins": [asdict(o) for o in e.origins]} for e in entries]})
    return PredictiveCatalog(assumption, tuple(entries), ref)


def freeze_predictive_catalog(training: tuple[ProvenancedCohort, ...], *,
                              reference_assumption: str) -> PredictiveCatalog:
    """One frozen model per exact domain, with complete declared origins."""
    items, _ = _partition(training, reference_assumption, training=True)
    return _catalog(items, reference_assumption)


def _verified(catalog):
    if (type(catalog) is not PredictiveCatalog or type(catalog.entries) is not tuple
            or not 1 <= len(catalog.entries) <= MAX_COHORTS):
        raise ReviewError("Expected bounded local predictive catalog")
    items = []
    for entry in catalog.entries:
        if type(entry) is not CatalogEntry or type(entry.model) is not ExpectedResponseModel:
            raise ReviewError("Expected local frozen catalog entry")
        items.append(ProvenancedCohort(entry.model.training, entry.origins))
    items, inventory = _partition(tuple(items), catalog.reference_assumption, training=True)
    derived = _catalog(items, catalog.reference_assumption)
    if derived != catalog:
        raise ReviewError("Catalog content mismatch")
    return derived, inventory


def replay_predictive_catalog(catalog: PredictiveCatalog,
                              held_out: tuple[ProvenancedCohort, ...]) -> dict:
    """Review a separate batch; select by exact declared domain, not outcomes.

    Replay is deterministic over supplied fixtures. Source refs, digests and
    groups are declarations, not proof of distinct physical experiences.
    """
    catalog, training_inventory = _verified(catalog)
    items, replay_inventory = _partition(held_out, catalog.reference_assumption, training=False)
    _split(training_inventory, replay_inventory)
    # Validate every held-out numerical row, including unmatched domains,
    # before any comparison. Never fit a model from held-out values.
    descriptions = [_description(item.cohort, catalog.reference_assumption) for item in items]
    domains = [(entry, _domain(entry.model.training)) for entry in catalog.entries]
    reviews, statuses, replay_commitments = [], [], []
    for item, observed in zip(items, descriptions):
        cohort = item.cohort
        domain = _domain(cohort)
        differences, matches = [], []
        for entry, model_domain in domains:
            fields = sorted(k for k in domain if domain[k] != model_domain[k])
            differences.append({"model_ref": entry.model.model_ref,
                                "different_declared_fields": fields})
            if not fields:
                matches.append(entry)
        if len(matches) > 1:
            raise ReviewError("Ambiguous exact catalog match")
        digest = _commitment(cohort, catalog.reference_assumption, "HELD_OUT")
        replay_commitments.append({"cohort_sha256": digest,
                                   "origins": [asdict(o) for o in item.origins]})
        if matches:
            model = matches[0].model
            comparison = evaluate_expected_response(model, cohort)
            selection = "MATCHED_EXACT_STRATUM"
            model_ref = model.model_ref
            count = comparison["compared_trial_count"]
            statuses.extend(r["prediction_status"] for r in comparison["rows"])
        else:
            selection, model_ref, comparison, count = "NO_EXACT_STRATUM", None, None, 0
            statuses.extend(["OUTSIDE_CATALOG_DOMAIN"] * len(cohort.trials))
        reviews.append({
            "cohort_ref": cohort.cohort_ref,
            "held_out_content_sha256": digest,
            "declared_domain": domain,
            "selection_status": selection,
            "selected_model_ref": model_ref,
            "domain_differences": differences,
            "held_out_trial_count": len(cohort.trials),
            "declared_group_count": len({o.group_ref for o in item.origins}),
            "compared_trial_count": count,
            "uncompared_trial_count": len(cohort.trials) - count,
            "observation_description": observed,
            "comparison": comparison,
        })
    replay_ref = _hash({"version": REPLAY_VERSION, "catalog_ref": catalog.catalog_ref,
                        "held_out": replay_commitments})
    return {
        **_flags(),
        "assessment_kind": "LOCAL_DECLARED_PROVENANCE_CATALOG_REPLAY",
        "replay_version": REPLAY_VERSION,
        "catalog_ref": catalog.catalog_ref,
        "replay_ref": replay_ref,
        "reference_assumption": catalog.reference_assumption,
        "split_semantics": "DISJOINT_DECLARED_GROUP_TRIAL_SOURCE_AND_DIGEST",
        "declared_origin_coverage_complete": True,
        "declared_partition_overlap_absent": True,
        "source_digest_bytes_verified": False,
        "source_group_membership_verified": False,
        "prediction_preceded_observation_verified": False,
        "persistent_replay_detection": False,
        "model_selection_uses_observed_response": False,
        "pooling_performed": False,
        "automatic_model_update_performed": False,
        "model_count": len(catalog.entries),
        "training_trial_count": len(training_inventory["trial"]),
        "training_declared_group_count": len(training_inventory["group"]),
        "held_out_trial_count": len(replay_inventory["trial"]),
        "held_out_declared_group_count": len(replay_inventory["group"]),
        "matched_cohort_count": sum(r["selected_model_ref"] is not None for r in reviews),
        "unmatched_cohort_count": sum(r["selected_model_ref"] is None for r in reviews),
        "compared_trial_count": sum(r["compared_trial_count"] for r in reviews),
        "uncompared_trial_count": sum(r["uncompared_trial_count"] for r in reviews),
        "prediction_status_counts": _counts(statuses),
        "models": [{"model_ref": entry.model.model_ref,
                    "declared_domain": domain,
                    "declared_group_count": len({o.group_ref for o in entry.origins}),
                    "estimates": [asdict(e) for e in entry.model.estimates]}
                   for entry, domain in domains],
        "cohorts": reviews,
    }

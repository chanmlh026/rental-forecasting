"""Temporal/vintage selection and approved additive geography reconstruction."""
from __future__ import annotations

from collections import defaultdict
import json
from dataclasses import replace
from datetime import date

from processing.contracts import (ADDITIVE, ContractError, digest,
                                  cutoff_timestamp, effective_cutoff_date)


def resolve_equivalent_representations(observations):
    """Resolve equal population geography-sheet representations, retaining audit.

    This selects a native locator for identical values, not a statistical
    transformation. Different values, aliases or missingness remain errors.
    """
    groups = defaultdict(list)
    for o in observations:
        groups[(o.dataset, o.measure, o.la_code, o.bedroom, o.period_key, o.edition_id)].append(o)
    candidates, resolutions = [], []
    for values in groups.values():
        if len(values) == 1:
            candidates.append(values[0])
            continue
        metadata = {o.observation_id: json.loads(o.metadata_json) for o in values}
        equal = len({(o.source_code, o.value, o.unit, o.period_start, o.period_end,
                      o.published_on, o.definition, o.missing_reason) for o in values}) == 1
        vintages = {m.get("source_geography_vintage") for m in metadata.values()}
        sheets = {m.get("source_sheet") for m in metadata.values()}
        if values[0].dataset != "population" or not equal or len(vintages) < 2 or len(sheets) < 2:
            raise ContractError("Conflicting or duplicate native/alias candidates")
        primary = max(values, key=lambda o: (
            str(metadata[o.observation_id].get("source_geography_vintage")),
            str(metadata[o.observation_id].get("source_sheet")), o.observation_id))
        candidates.append(primary)
        for other in values:
            if other.observation_id != primary.observation_id:
                resolutions.append(dict(canonical_observation_id=primary.observation_id,
                                        equivalent_observation_id=other.observation_id,
                                        measure=primary.measure, la_code=primary.la_code,
                                        period_key=primary.period_key, edition_id=primary.edition_id,
                                        value=primary.value,
                                        reason="Identical same-edition compatible-code geography-sheet representations; no arithmetic",
                                        canonical_geography_vintage=str(metadata[primary.observation_id]["source_geography_vintage"]),
                                        equivalent_geography_vintage=str(metadata[other.observation_id]["source_geography_vintage"])))
    return candidates, resolutions


def reconstruct(observations, rosters, cohort):
    """Sum only complete/disjoint same-edition predecessor observations.

    Direct compatible official observations take priority. No rate, median,
    migration-flow or density aggregation is performed.
    """
    lookup = defaultdict(dict)
    for o in observations:
        if o.measure in ADDITIVE:
            key = (o.measure, o.period_key, o.edition_id)
            if o.la_code in lookup[key]:
                raise ContractError("Duplicate/alias coexistence in additive source edition")
            lookup[key][o.la_code] = o
    generated = []
    for (measure, period, edition), members in sorted(lookup.items()):
        for roster in rosters:
            target = roster["code"]
            if target not in cohort or (target in members and members[target].value is not None):
                continue
            codes = roster["predecessors"]
            if roster.get("before_2019") and period < "2019-04-01":
                codes = roster["before_2019"]
            if len(set(codes)) != len(codes) or target in codes:
                raise ContractError("Overlapping/repeated predecessor membership")
            # Never count both an intermediate Somerset successor and its children.
            if "E07000246" in codes and ({"E07000190", "E07000191"} & set(codes)):
                raise ContractError("Intermediate and predecessor overlap")
            inputs = [members[c] for c in codes if c in members]
            if len(inputs) != len(codes) or any(o.value is None for o in inputs):
                continue
            if len({(o.period_start, o.period_end, o.unit, o.definition) for o in inputs}) != 1:
                raise ContractError("Incompatible predecessor period/definition")
            # Same source-family/vintage is required for population; it cannot
            # be reconstructed from arbitrary geographic levels or gross flows.
            if measure == "population" and not all("mid_year:" in o.definition for o in inputs):
                continue
            geography_vintages = {json.loads(o.metadata_json).get("source_geography_vintage") for o in inputs}
            if measure == "population" and len(geography_vintages - {None}) > 1:
                continue
            pub = max(o.published_on for o in inputs) if all(o.published_on for o in inputs) else None
            floors = [o.period_available_from for o in inputs if o.period_available_from]
            generated.append(replace(
                inputs[0], observation_id=digest(["sum", target, [o.observation_id for o in inputs]]),
                source_code="+".join(codes), la_code=target,
                value=sum(o.value for o in inputs), published_on=pub,
                original_certified=all(o.original_certified for o in inputs),
                first_release=all(o.first_release for o in inputs), missing_reason="none",
                geography_method="predecessor_sum", input_ids=tuple(o.observation_id for o in inputs),
                period_available_from=max(floors) if floors else None))
    # Replace only a missing direct count in the same edition, never double join.
    replacements = {(o.measure, o.la_code, o.period_key, o.edition_id) for o in generated}
    return [o for o in observations if not (o.value is None and
            (o.measure, o.la_code, o.period_key, o.edition_id) in replacements)] + generated


def rank(o):
    return (0 if o.first_release else 1, o.vintage_order or "9999", o.edition_id)


class Selector:
    def __init__(self, observations):
        self.index = defaultdict(lambda: defaultdict(list))
        for o in observations:
            self.index[(o.measure, o.la_code, o.bedroom)][o.period_key].append(o)
        self.periods = {}
        for scope, periods in self.index.items():
            self.periods[scope] = sorted(periods)
            for period, values in periods.items():
                ids = [(o.edition_id, o.period_key) for o in values]
                if len(set(ids)) != len(ids):
                    raise ContractError(f"Duplicate current/alias/source mapping: {scope}/{period}")
                values.sort(key=rank)

    def select(self, measure, code, bedroom, run, *, period=None, edition=None, label=False):
        scope = (measure, code, bedroom)
        periods = self.index.get(scope, {})
        keys = [period] if period else reversed(self.periods.get(scope, []))
        for key in keys:
            candidates = periods.get(key, [])
            if edition:
                candidates = [o for o in candidates if o.edition_id == edition]
            if not candidates:
                continue
            if label:
                return candidates[0], "label"
            floors = [o.period_available_from for o in candidates if o.period_available_from]
            if floors and max(floors) >= run["cutoff_upper_exclusive"]:
                # Known original-period release evidence constrains even a
                # retrospective numerical proxy. It is not an edition date.
                continue
            original = candidates[0]
            if (original.first_release and original.published_on and
                    original.published_on >= run["cutoff_upper_exclusive"]):
                # An evidenced original release after execution is not an
                # unknown-vintage backcast exception.
                continue
            # Distinct source observation period and edition publication. No
            # fabricated historical release date is assigned to a later edition.
            actual_cutoff = cutoff_timestamp(run.get("cutoff_at"))
            eligible_before = (effective_cutoff_date(run) if run["schedule_verified"] or actual_cutoff
                               else run["cutoff_upper_exclusive"])
            available = [o for o in candidates if o.published_on and
                         o.published_on < eligible_before and
                         o.period_end < run["cutoff_upper_exclusive"] and
                         (measure != "bank_rate" or o.period_end <= effective_cutoff_date(run))]
            # IUMZID4's earliest-recorded policy must not silently change to a
            # later revision to make eligibility appear exact.
            if measure == "btl_rate":
                available = [o for o in available if o is candidates[0]]
            if (original.first_release and not original.published_on and
                    original.period_end < run["execution_month"] and run["allow_retrospective"]):
                return original, "retrospective_proxy"
            if available:
                return available[0], "eligible"
            if run["allow_retrospective"]:
                # This is an explicitly uncertain period-only approximation,
                # not an assumed publication lag/date or exact historical cutoff.
                proxy_bound = (run["cutoff_upper_exclusive"] if measure == "bank_rate"
                               else run["execution_month"])
                prior = [o for o in candidates if o.period_end < proxy_bound]
                if measure == "bank_rate" and (actual_cutoff or run["schedule_verified"]):
                    prior = [o for o in prior if o.period_end <= effective_cutoff_date(run) and
                             (not o.published_on or o.published_on < eligible_before)]
                if measure in {"house_price_gbp", "hpi_index"}:
                    # Only the unresolved approximation branch uses the normal
                    # two-month HPI expectation. Verified actual releases above
                    # always take priority, including earlier/later exceptions.
                    from processing.contracts import shift_month
                    latest_expected = shift_month(date.fromisoformat(run["execution_month"]), -2)
                    prior = [o for o in prior if o.period_key <= latest_expected.isoformat()]
                if prior:
                    return prior[0], "retrospective_proxy"
            if period:
                break
        return None, "missing"


def make_ledger(months, observations, explicit=None, mode="historical"):
    """Build interval-valued historical runs without inventing timestamps.

    Unknown schedules have NULL cutoff_at. Month bounds are interval bounds,
    never asserted execution instants; all dependent values stay approximate.
    """
    from processing.contracts import shift_month
    result = []
    explicit = explicit or {}
    publications = defaultdict(set)
    for observation in observations:
        if observation.published_on:
            publications[observation.published_on[:7]].add(observation.published_on)
    for month in months:
        lower = month.isoformat()
        upper = shift_month(month, 1).isoformat()
        entry = explicit.get(lower[:7])
        if mode == "production" and not entry:
            raise ContractError("Production requires an explicit evidenced execution ledger")
        known_dates = sorted(publications.get(lower[:7], []))
        row = dict(cutoff_id=lower[:7], execution_month=lower,
                   cutoff_at=None, cutoff_lower=max(known_dates) if known_dates else lower,
                   cutoff_upper_exclusive=upper,
                   schedule_verified=False, timing_precision="month_window_unresolved",
                   allow_retrospective=mode == "historical", evidence_refs=[],
                   source_publication_dates=known_dates,
                   limitations="MPC/all relevant release schedule not established; no execution day asserted")
        if entry:
            lo, hi = entry["cutoff_lower"], entry["cutoff_upper_exclusive"]
            if not (lower <= lo < hi <= upper) or not entry.get("evidence_refs"):
                raise ContractError("Explicit cutoff interval outside month or without evidence")
            row.update(entry)
            instant = cutoff_timestamp(entry.get("cutoff_at"))
            if instant:
                if not (lo <= instant.isoformat() < hi):
                    raise ContractError("Cutoff timestamp outside its date bounds")
                row["cutoff_at"] = instant.isoformat()
            row["timing_precision"] = entry.get("timing_precision", "evidenced_date_interval")
            row["execution_month"], row["cutoff_id"] = lower, lower[:7]
            # Certified means explicit schedule evidence and a sufficiently
            # resolved window, never inferred from an effective-date history.
            row["allow_retrospective"] = entry.get("allow_retrospective", mode == "historical")
            if mode == "production":
                if not entry.get("schedule_verified"):
                    raise ContractError("Production relevant releases/MPC must be verified")
                if entry.get("rental_release_status") not in {"on_time", "delayed"}:
                    raise ContractError("Production rental-release status must be explicit")
                if entry["rental_release_status"] == "delayed" and not entry.get("older_rent_authorisation"):
                    raise ContractError("Delayed rental fallback requires explicit owner authorisation")
                if entry.get("exceptional_predictor_delay") and not entry.get("proceed_authorisation"):
                    raise ContractError("Exceptional predictor delay requires owner proceed/wait decision")
                row["allow_retrospective"] = False
        # Evidence/interval ordering must be after all declared relevant releases.
        if any(d > effective_cutoff_date(row) for d in row.get("relevant_release_dates", [])):
            raise ContractError("Cutoff precedes a declared relevant release/MPC")
        result.append(row)
    return result

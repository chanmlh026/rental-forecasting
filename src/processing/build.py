"""Integrated modelling assembly, validation and immutable publication."""
from __future__ import annotations

import json
import math
from datetime import date
from pathlib import Path

import pandas as pd
import pyarrow as pa

from features.modelling import FeatureBuilder
from ingestion.boe import publish
from ingestion.ons_pipr import load_geography_reference
from processing.adapters import load_sources
from processing.contracts import (ADDITIVE, DERIVED, MIGRATION_RATES, FEATURE_UNITS, VERSION, ContractError,
                                  canonical, checksum, digest, shift_month, cutoff_timestamp,
                                  effective_cutoff_date)
from processing.selection import Selector, make_ledger, reconstruct, resolve_equivalent_representations

NATIONAL = {"cpi_inflation", "cpih_inflation", "cpi_index", "cpih_index", "bank_rate", "btl_rate"}
MONTHLY = {"current_rent_gbp", "hpi_index", "house_price_gbp"} | NATIONAL
ROW_KEYS = ["la_code", "bedroom_category", "forecast_execution_month"]


def execution_months(observations, start=None, end=None):
    rents = [o for o in observations if o.measure == "current_rent_gbp"]
    if not rents:
        raise ContractError("Cannot establish a rent forecasting execution range without PIPR inputs")
    # First *candidate* historical execution is after the first complete rent
    # observation period. Without original release evidence it is approximate,
    # not an asserted historical publication/forecast date. No growth gate.
    first = shift_month(date.fromisoformat(min(o.period_key for o in rents)), 1)
    # The last rental release is not a shortest-source end-date filter. Later
    # evidenced editions of other approved sources support later historical
    # runs, carrying the latest eligible rent without changing Option B.
    evidenced = [o.published_on for o in observations if o.published_on]
    latest = max(evidenced) if evidenced else max(
        shift_month(date.fromisoformat(o.period_key), 1).isoformat() for o in rents)
    last = date.fromisoformat(latest[:7] + "-01")
    first = date.fromisoformat(start + "-01") if start else first
    last = date.fromisoformat(end + "-01") if end else last
    if first > last:
        raise ContractError("Empty/reversed execution window")
    return [p.date() for p in pd.date_range(first, last, freq="MS")]


def assemble(observations, cohort, rosters=(), start=None, end=None, ledger=None, mode="historical"):
    months = execution_months(observations, start, end)
    native_candidates, equivalent = resolve_equivalent_representations(observations)
    candidates = reconstruct(native_candidates, rosters, cohort)
    selector = Selector(candidates)
    runs = make_ledger(months, candidates, ledger, mode)
    builder = FeatureBuilder(selector)
    rows, lineage = [], []
    derived_cache = {}
    for run in runs:
        month = run["execution_month"]
        target = shift_month(date.fromisoformat(month), 12).isoformat()
        for code in sorted(cohort):
            for bedroom in (1, 2, 3):
                row = dict(la_code=code, la_name=cohort[code], bedroom_category=bedroom,
                           forecast_execution_month=month, cutoff_id=run["cutoff_id"], target_month=target)
                statuses = []
                for feature in FEATURE_UNITS:
                    scope = "national" if feature in NATIONAL else code
                    bed = bedroom if feature.startswith("rent_growth") or feature == "current_rent_gbp" else 0
                    if feature in DERIVED or feature in MIGRATION_RATES or feature in {"completion_rate", "net_additions_rate"}:
                        key = (feature, scope, bed, run["cutoff_id"])
                        if key not in derived_cache:
                            derived_cache[key] = builder.derived(feature, scope, bed, run)
                        value, sid = derived_cache[key]
                    else:
                        value, sid, obs = builder.base(feature, scope, bed, run)
                        if feature == "current_rent_gbp":
                            row["latest_rent_month"] = obs.period_key if obs and value is not None else None
                    row[feature] = value
                    statuses.append(builder.selections[sid]["pit_status"])
                    lineage.append((code, bedroom, month, feature, sid))
                label, lid, _ = builder.base("current_rent_gbp", code, bedroom, run, target, label=True)
                row["future_rent_gbp"] = label
                row["label_selection_id"] = lid if label is not None else None
                row["predictor_pit_status"] = ("exact" if set(statuses) == {"exact"} else
                                                "approximate" if "approximate" in statuses else "unresolved")
                row["row_status"] = "constructed_not_training_eligibility"
                lineage.append((code, bedroom, month, "future_rent_gbp", lid))
                rows.append(row)
    frame = pd.DataFrame(rows)
    for col in [*FEATURE_UNITS, "future_rent_gbp"]:
        frame[col] = pd.array(frame[col], dtype="Float64")
    frame["bedroom_category"] = frame.bedroom_category.astype("int8")
    for col in ["forecast_execution_month", "target_month", "latest_rent_month"]:
        frame[col] = pd.array(pd.to_datetime(frame[col]).dt.date, dtype=pd.ArrowDtype(pa.date32()))
    for col in ["la_code", "la_name", "cutoff_id", "label_selection_id", "predictor_pit_status", "row_status"]:
        frame[col] = frame[col].astype("string")
    line = pd.DataFrame(lineage, columns=[*ROW_KEYS, "field_name", "selection_id"])
    line["forecast_execution_month"] = pd.to_datetime(line.forecast_execution_month).dt.date
    run_frame = pd.DataFrame(runs)
    run_frame["cutoff_at"] = pd.to_datetime(run_frame.cutoff_at, utc=True)
    natives = {o.observation_id: o for o in observations}
    generated = [o for o in candidates if o.input_ids]
    candidate_columns = ["candidate_id", "record_kind", "dataset", "measure", "edition_id",
                         "source_code", "la_code", "bedroom", "period_key", "period_start",
                         "period_end", "value", "unit", "definition", "method",
                         "expected_contributor_count", "published_on", "original_certified",
                         "first_release", "period_available_from"]
    candidate_rows = []
    for o in generated:
        record = o.record()
        record.update(candidate_id=o.observation_id, record_kind="reconstructed",
                      method=o.geography_method, expected_contributor_count=len(o.input_ids))
        candidate_rows.append({k: record[k] for k in candidate_columns})
    mappings = []
    for o in candidates:
        if o.la_code not in cohort:
            continue
        for order, oid in enumerate(o.input_ids or (o.observation_id,)):
            original = natives[oid]
            mappings.append(dict(mapping_id=digest(["mapping", o.observation_id, oid]),
                                 observation_id=oid,
                                 candidate_id=o.observation_id if o.input_ids else None,
                                 record_kind="reconstructed" if o.input_ids else "native",
                                 original_code=original.source_code, la_code=o.la_code,
                                 method=o.geography_method, measure=o.measure, unit=o.unit,
                                 period_key=o.period_key, edition_id=o.edition_id,
                                 contributor_order=order))
    tables = {
        "modelling_rows": frame, "run_ledger": run_frame,
        "observations": pd.DataFrame([o.record() for o in observations]),
        "value_selections": pd.DataFrame(builder.selections.values()),
        "selection_inputs": pd.DataFrame(builder.inputs, columns=["selection_id", "observation_id", "role"]),
        "row_lineage": line,
        "geography_mappings": pd.DataFrame(mappings, columns=[
            "mapping_id", "observation_id", "candidate_id", "record_kind", "original_code",
            "la_code", "method", "measure", "unit", "period_key", "edition_id", "contributor_order"]),
        "reconstructed_candidates": pd.DataFrame(candidate_rows, columns=candidate_columns),
        "equivalent_representations": pd.DataFrame(equivalent, columns=[
            "canonical_observation_id", "equivalent_observation_id", "measure", "la_code",
            "period_key", "edition_id", "value", "reason", "canonical_geography_vintage",
            "equivalent_geography_vintage"]),
    }
    report = validate(tables, cohort, rosters)
    report["source_observation_coverage"] = {
        measure: {"first": min(o.period_key for o in observations if o.measure == measure),
                  "last": max(o.period_key for o in observations if o.measure == measure)}
        for measure in sorted({o.measure for o in observations})}
    return tables, report


def validate_geography(tables, rosters):
    """Independently validate every generated candidate's native contributor set."""
    observations = tables["observations"]
    native = observations.set_index("observation_id")
    mappings = tables["geography_mappings"]
    candidates = tables["reconstructed_candidates"]
    if (not native.index.is_unique or mappings.mapping_id.duplicated().any() or
            mappings.duplicated(["candidate_id", "observation_id"]).any()):
        raise ContractError("Duplicate geography contributor relationship")
    if not set(mappings.observation_id) <= set(native.index):
        raise ContractError("Orphan native geography contributor")
    if (candidates.candidate_id.duplicated().any() or
            set(candidates.candidate_id) & set(native.index)):
        raise ContractError("Reconstructed candidate identity conflicts with native records")
    links = mappings[mappings.candidate_id.notna()]
    if set(links.candidate_id) != set(candidates.candidate_id):
        raise ContractError("Orphan reconstructed geography candidate/relationship")
    direct = mappings[mappings.candidate_id.isna()]
    originals = native.loc[direct.observation_id]
    for column, native_column in [("original_code", "source_code"), ("la_code", "la_code"),
                                   ("measure", "measure"), ("unit", "unit"),
                                   ("period_key", "period_key"), ("edition_id", "edition_id"),
                                   ("method", "geography_method")]:
        if direct[column].tolist() != originals[native_column].tolist():
            raise ContractError("Incorrect direct/alias geography identity")
    if not direct.record_kind.eq("native").all():
        raise ContractError("Direct geography record misclassified")
    by_candidate = {cid: group for cid, group in links.groupby("candidate_id")}
    roster_index = {r["code"]: r for r in rosters}
    contributor_sets = {}
    for c in candidates.itertuples():
        group = by_candidate[c.candidate_id]
        inputs = native.loc[group.observation_id]
        roster = roster_index.get(c.la_code)
        if roster is None:
            raise ContractError("Reconstructed candidate lacks an approved roster")
        expected = roster.get("before_2019", roster["predecessors"]) if c.period_key < "2019-04-01" else roster["predecessors"]
        if (len(expected) != len(set(expected)) or c.la_code in expected or
                set(inputs.la_code) != set(expected) or len(group) != len(expected) or
                c.expected_contributor_count != len(expected) or
                set(group.contributor_order) != set(range(len(expected)))):
            raise ContractError("Incomplete/duplicate predecessor contributor set")
        if (c.measure not in ADDITIVE or c.record_kind != "reconstructed" or c.method != "predecessor_sum" or
                not group.record_kind.eq("reconstructed").all() or
                not group.method.eq(c.method).all()):
            raise ContractError("Reconstructed geography record misclassified")
        for column in ["measure", "unit", "period_key", "edition_id"]:
            if not group[column].eq(getattr(c, column)).all():
                raise ContractError("Candidate mapping contract mismatch")
        if not group.la_code.eq(c.la_code).all() or group.original_code.tolist() != inputs.source_code.tolist():
            raise ContractError("Incorrect predecessor contributor identity")
        for column in ["measure", "unit", "period_key", "period_start", "period_end", "edition_id", "definition"]:
            if not inputs[column].eq(getattr(c, column)).all():
                raise ContractError("Incompatible native predecessor contract")
        if inputs.value.isna().any() or not math.isclose(sum(inputs.value), c.value, rel_tol=1e-12, abs_tol=1e-9):
            raise ContractError("Incorrect reconstructed candidate arithmetic")
        contributor_sets[(c.measure, c.la_code, c.period_key, c.edition_id)] = set(group.observation_id)
    # A selected sum must reference the same complete set as its published candidate.
    selected = tables["value_selections"]
    selected = selected[selected.transformation_method == "predecessor_sum"]
    inputs = tables["selection_inputs"]
    selected_inputs = {sid: set(g.observation_id) for sid, g in
                       inputs[inputs.selection_id.isin(selected.selection_id)].groupby("selection_id")}
    for selection in selected.itertuples():
        editions = list(selection.edition_ids)
        key = (selection.measure, selection.la_code, selection.period_key,
               editions[0] if len(editions) == 1 else None)
        if key not in contributor_sets or selected_inputs.get(selection.selection_id) != contributor_sets[key]:
            raise ContractError("Selected sum differs from reconstructed candidate lineage")


def validate(tables, cohort, rosters=()):
    f = tables["modelling_rows"]
    if f.empty or f.duplicated(ROW_KEYS).any():
        raise ContractError("Empty or duplicated modelling rows")
    expected = {(c, b) for c in cohort for b in (1, 2, 3)}
    for _, group in f.groupby("forecast_execution_month"):
        if set(zip(group.la_code, group.bedroom_category)) != expected or len(group) != len(expected):
            raise ContractError("Cohort/bedroom mismatch")
    if any(shift_month(m, 12) != t for m, t in zip(f.forecast_execution_month, f.target_month)):
        raise ContractError("Option B mismatch")
    selections = tables["value_selections"]
    if selections.selection_id.duplicated().any():
        raise ContractError("Duplicate selection IDs")
    ids = set(selections.selection_id)
    lineage = tables["row_lineage"]
    if not set(lineage.selection_id) <= ids or lineage.duplicated(ROW_KEYS + ["field_name"]).any():
        raise ContractError("Missing/duplicate field lineage")
    if len(lineage) != len(f) * (len(FEATURE_UNITS) + 1):
        raise ContractError("Every numerical field must have lineage")
    native_ids = {o for o in tables["observations"].observation_id}
    if tables["selection_inputs"].duplicated(["selection_id", "observation_id", "role"]).any():
        raise ContractError("Duplicate native provenance reference")
    if not set(tables["selection_inputs"].observation_id) <= native_ids:
        raise ContractError("Selection references non-native/unknown observation")
    validate_geography(tables, rosters)
    if selections.transformation_method.isin(["predecessor_mean", "regional_mean"]).any():
        raise ContractError("Unauthorised initial non-additive imputation")
    for deps in selections.input_selection_ids:
        if not set(deps) <= ids:
            raise ContractError("Orphan derived lineage")
    observations = tables["observations"].set_index("observation_id")
    runs = tables["run_ledger"].set_index("cutoff_id")
    bank = selections[selections.measure == "bank_rate"].set_index("selection_id")
    bank_links = tables["selection_inputs"]
    bank_links = bank_links[bank_links.selection_id.isin(bank.index)]
    for link in bank_links.itertuples():
        run = runs.loc[bank.loc[link.selection_id, "cutoff_id"]]
        if run.schedule_verified or cutoff_timestamp(run.cutoff_at):
            original = observations.loc[link.observation_id]
            boundary = effective_cutoff_date(run)
            if (original.period_end > boundary or
                    (pd.notna(original.published_on) and original.published_on >= boundary)):
                raise ContractError("Future-effective/unannounced Bank Rate at recorded cutoff")
    for selection in selections[selections.pit_status == "exact"].itertuples():
        run = runs.loc[selection.cutoff_id]
        if not run.schedule_verified or selection.vintage_tier == "retrospective_proxy":
            raise ContractError("False exact-PIT classification")
        links = tables["selection_inputs"]
        for oid in links.loc[links.selection_id == selection.selection_id, "observation_id"]:
            original = observations.loc[oid]
            if (not original.original_certified or not original.published_on or
                    original.published_on >= effective_cutoff_date(run) or
                    original.period_end >= run.cutoff_upper_exclusive or
                    (original.measure == "bank_rate" and original.period_end > effective_cutoff_date(run))):
                raise ContractError("Future/unverified observation in exact selection")
    coverage = {}
    for name, unit in {**FEATURE_UNITS, "future_rent_gbp": "GBP/month"}.items():
        if not all(math.isfinite(v) for v in f[name].dropna()):
            raise ContractError("Non-finite model-ready value")
        present = f.loc[f[name].notna(), "forecast_execution_month"]
        coverage[name] = dict(unit=unit, non_null=int(f[name].notna().sum()),
                              missing=int(f[name].isna().sum()),
                              first_non_null=str(present.min()) if len(present) else None,
                              last_non_null=str(present.max()) if len(present) else None,
                              missing_by_year={str(y): int(g[name].isna().sum()) for y, g in
                                  f.groupby(f.forecast_execution_month.map(lambda d: d.year))})
    return dict(rows=len(f), months=int(f.forecast_execution_month.nunique()),
                first_execution_month=str(f.forecast_execution_month.min()),
                last_execution_month=str(f.forecast_execution_month.max()),
                authorities=len(cohort), bedrooms=[1, 2, 3], feature_coverage=coverage,
                pit_classifications=selections.pit_status.value_counts().to_dict(),
                vintage_classifications=selections.vintage_tier.value_counts().to_dict(),
                missingness_classifications=selections.missing_reason.value_counts().to_dict(),
                geography_methods=tables["geography_mappings"].method.value_counts().to_dict(),
                selected_transformation_counts=selections.transformation_method.value_counts().to_dict(),
                equivalent_native_representations=len(tables["equivalent_representations"]),
                reconstructed_candidates=len(tables["reconstructed_candidates"]),
                reconstructed_contributor_relationships=int(tables["geography_mappings"].candidate_id.notna().sum()),
                validation="PASS", training_eligibility="Not selected; model-development responsibility",
                temporal_limitations="Unresolved monthly schedules are interval-valued, never exact forecasts. "
                    "Period-only retrospective proxies do not certify historical publication eligibility.")


def build(root, inventory_path, reference_path, roster_path, *, start=None, end=None,
          ledger_path=None, mode="historical", require_complete=False):
    cohort = load_geography_reference(reference_path).eligible_names
    if len(cohort) != 294:
        raise ContractError("Pinned cohort must contain exactly 294 LAs")
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    obs, editions, rejected, missing, before = load_sources(root, inventory, cohort)
    if require_complete and missing:
        raise ContractError("Required source inputs unavailable: " + canonical(missing))
    roster = json.loads(roster_path.read_text(encoding="utf-8"))["authorities"]
    ledger = json.loads(ledger_path.read_text(encoding="utf-8")) if ledger_path else None
    tables, report = assemble(obs, cohort, roster, start, end, ledger, mode)
    tables["editions"] = pd.DataFrame(editions)
    tables["rejected_observations"] = pd.DataFrame(
        rejected, columns=["bundle_id", "native_row", "reason", "original_code"])
    report.update(status="PASS WITH CONDITIONS" if missing or
                  report["pit_classifications"].get("approximate", 0) else "PASS",
                  missing_inputs=missing, rejected_observations=rejected,
                  complete_all_source_dataset=not missing)
    source_root = Path(__file__).resolve().parents[1]
    pins = {p.relative_to(source_root).as_posix(): checksum(p) for package in
            ("processing", "features", "pipelines") for p in sorted((source_root / package).glob("*.py"))}
    identity = dict(schema_version=VERSION, input_hashes=before, source_code_hashes=pins,
                    inventory_sha256=checksum(inventory_path), reference_sha256=checksum(reference_path),
                    roster_sha256=checksum(roster_path), mode=mode, start=start, end=end,
                    ledger_sha256=checksum(ledger_path) if ledger_path else None,
                    dependency_lock_sha256=checksum(source_root.parent / "uv.lock"))
    build_id = digest(identity)
    destination = root / "processed" / "modelling" / ("build=" + build_id)
    files = {name + ".parquet": frame.to_parquet(index=False) for name, frame in tables.items()}
    files["validation.json"] = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
    # Recheck all pinned input bytes after the entire calculation, before publishing.
    if any(checksum(root / name) != sha for name, sha in before.items()):
        raise ContractError("Source input mutated during preprocessing")
    publish(destination, files, dict(identity=identity, build_id=build_id,
                                   feature_units=FEATURE_UNITS,
                                   row_schema={c: str(t) for c, t in tables["modelling_rows"].dtypes.items()},
                                   report=report))
    return destination, report

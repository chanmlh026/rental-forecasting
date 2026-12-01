"""Read-only native-source and Decimal reconciliation, separate from pipeline code.

No independent human/external review is claimed. Uses no production calculations.
"""
import argparse
import json
import math
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

KEYS = ["la_code", "bedroom_category", "forecast_execution_month"]
SOURCE_COLUMNS = {
    "current_rent_gbp": "average_monthly_rent_gbp", "cpi_inflation": "value",
    "cpih_inflation": "value", "cpi_index": "value", "cpih_index": "value",
    "bank_rate": "rate_percent", "btl_rate": "rate_percent", "house_price_gbp": "average_price_gbp",
    "hpi_index": "house_price_index", "earnings_gbp": "annual_gross_median_gbp",
    "unemployment_rate": "value", "population": "value", "population_density": "value",
    "land_area": "value", "net_internal_migration": "value", "net_international_migration": "value",
    "dwelling_stock": "value", "new_build_completions": "value", "net_additions": "value"}


def reconcile(build_path, storage, rosters_path):
    rows = pd.read_parquet(build_path / "modelling_rows.parquet")
    selections = pd.read_parquet(build_path / "value_selections.parquet").set_index("selection_id")
    lineage = pd.read_parquet(build_path / "row_lineage.parquet")
    inputs = pd.read_parquet(build_path / "selection_inputs.parquet")
    runs = pd.read_parquet(build_path / "run_ledger.parquet").set_index("cutoff_id")
    report = json.loads((build_path / "validation.json").read_text())
    manifest = json.loads((build_path / "manifest.json").read_text())
    rosters = {r["code"]: r for r in json.loads(rosters_path.read_text())["authorities"]}
    # First/last and first available example of each year for every candidate.
    cases, seen = [], set()
    for feature in report["feature_coverage"]:
        present = rows[rows[feature].notna()]
        if present.empty:
            continue
        chosen = pd.concat([present.iloc[[0, -1]], present.groupby(
            present.forecast_execution_month.map(lambda d: d.year)).head(1)])
        for _, row in chosen.iterrows():
            identity = tuple(row[k] for k in KEYS) + (feature,)
            if identity in seen:
                continue
            seen.add(identity)
            cases.append({**{k: row[k] for k in KEYS}, "field_name": feature,
                          "actual_value": float(row[feature])})
    cases = pd.DataFrame(cases).merge(lineage, on=KEYS + ["field_name"], validate="one_to_one")
    additive = selections[selections.transformation_method == "predecessor_sum"]
    ratios = selections[(selections.transformation_method == "supply_ratio") & selections.value.notna()]
    needed = set(additive.index)
    for sid in [*cases.selection_id, *ratios.index]:
        deps = list(selections.loc[sid, "input_selection_ids"])
        needed.update(deps or [sid])
    relevant = inputs[inputs.selection_id.isin(needed)]
    ids_by_sid = relevant.groupby("selection_id", sort=False).observation_id.agg(list).to_dict()
    wanted = relevant.observation_id.unique().tolist()
    native = pd.read_parquet(build_path / "observations.parquet",
                             filters=[("observation_id", "in", wanted)]).set_index("observation_id")
    raw_cache, info_cache, primitive_cache, umb_period_cache = {}, {}, {}, {}

    def native_info(oid, measure):
        if oid in info_cache:
            return info_cache[oid]
        original = native.loc[oid]
        meta = json.loads(original.metadata_json)
        table = "rent_observations.parquet" if original.dataset == "pipr" else (
            "selected.parquet" if original.dataset == "iumzid4" else
            "events.parquet" if original.dataset == "bank_rate" else "observations.parquet")
        path = storage / meta["bundle_id"] / table
        column = SOURCE_COLUMNS[measure]
        cache_key = (str(path), column)
        if cache_key not in raw_cache:
            names = pq.read_schema(path).names
            columns = [c for c in [column, "source_code", "period_start", "period_end", "reference_date",
                                   "source_geography_vintage", "edition_id", "unit", "gss_code", "local_authority_code",
                                   "area_code", "reference_period_start", "reference_period_end", "period_code",
                                   "observation_month", "observation_year", "effective_date"] if c in names]
            raw_cache[cache_key] = pd.read_parquet(path, columns=list(dict.fromkeys(columns)))
        raw = raw_cache[cache_key].iloc[meta["native_row"]].to_dict()
        value = raw[column]
        assert pd.notna(value) and float(value) == original.value
        for code_field in ["source_code", "gss_code", "local_authority_code", "area_code"]:
            if code_field in raw:
                assert raw[code_field] == original.source_code
        if "observation_month" in raw:
            assert str(raw["observation_month"])[:7] == original.period_key[:7]
        if "reference_period_end" in raw:
            assert raw["reference_period_end"] == original.period_end
            assert raw["reference_period_start"] == original.period_start
        if original.dataset == "umb":
            if str(path) not in umb_period_cache:
                umb_period_cache[str(path)] = pd.read_parquet(path.parent / "periods.parquet").set_index("period_code")
            released = umb_period_cache[str(path)].loc[raw["period_code"], "source_revision_released_raw"]
            if pd.notna(released) and str(released).strip():
                assert original.published_on == str(released)[:10]
            else:
                assert pd.isna(original.published_on) or original.published_on in (None, "")
            assert not original.original_certified
        info = dict(value=Decimal(str(value)), original=original, raw=raw)
        info_cache[oid] = info
        return info

    def primitive(sid):
        selection = selections.loc[sid]
        ids = ids_by_sid[sid]
        signature = (selection.measure, tuple(sorted(ids)))
        if signature not in primitive_cache:
            values = [native_info(oid, selection.measure)["value"] for oid in ids]
            primitive_cache[signature] = sum(values, Decimal(0))
        expected = primitive_cache[signature]
        assert math.isclose(float(expected), float(selection.value), rel_tol=1e-12, abs_tol=1e-12)
        return expected

    def derived(sid):
        selection = selections.loc[sid]
        deps = list(selection.input_selection_ids)
        a, b = [primitive(d) for d in deps]
        assert b > 0
        if selection.transformation_method == "growth_rate":
            current, previous = [selections.loc[d] for d in deps]
            months = 3 if selection.measure == "rent_growth_3m" else 12
            expected_period = (pd.Timestamp(current.period_key) - pd.DateOffset(months=months)).date().isoformat()
            assert previous.period_key == expected_period
            assert current.la_code == previous.la_code and current.bedroom == previous.bedroom
            expected = (a - b) * Decimal(100) / b
        elif selection.transformation_method == "supply_ratio":
            assert manifest["feature_units"][selection.measure] == "%"
            flow = native_info(ids_by_sid[deps[0]][0], selections.loc[deps[0], "measure"])["raw"]
            stock = native_info(ids_by_sid[deps[1]][0], "dwelling_stock")["raw"]
            beginning = date.fromisoformat(flow["period_start"]) - timedelta(days=1)
            assert stock["reference_date"] == beginning.isoformat()
            assert beginning.month == 3 and beginning.day == 31
            flow_end = date.fromisoformat(flow["period_end"])
            assert flow_end.month == 3 and flow_end.day == 31 and flow_end.year == beginning.year + 1
            expected = a * Decimal(100) / b
        else:
            expected = a / b
        assert math.isclose(float(expected), float(selection.value), rel_tol=1e-12, abs_tol=1e-12)
        return expected

    samples, feature_counts = [], {}
    for row in cases.itertuples(index=False):
        selection = selections.loc[row.selection_id]
        expected = derived(row.selection_id) if len(selection.input_selection_ids) else primitive(row.selection_id)
        assert math.isclose(float(expected), row.actual_value, rel_tol=1e-12, abs_tol=1e-12)
        feature_counts[row.field_name] = feature_counts.get(row.field_name, 0) + 1
        if feature_counts[row.field_name] <= 2:
            samples.append(dict(feature=row.field_name, execution_month=str(row.forecast_execution_month),
                                expected=str(expected), actual=row.actual_value,
                                raw_source_endpoints_verified=True, status="PASS"))
    # Every executed additive selection, with complete non-overlapping native roster.
    signatures, additive_samples = set(), []
    for sid, selection in additive.iterrows():
        ids = ids_by_sid[sid]
        signature = (selection.measure, selection.la_code, tuple(sorted(ids)))
        expected = primitive(sid)
        if signature in signatures:
            continue
        signatures.add(signature)
        roster = rosters[selection.la_code]
        expected_codes = roster.get("before_2019") if roster.get("before_2019") and selection.period_key < "2019-04-01" else roster["predecessors"]
        originals = [native_info(oid, selection.measure) for oid in ids]
        codes = [o["raw"]["source_code"] for o in originals]
        assert len(codes) == len(set(codes)) and set(codes) == set(expected_codes)
        assert len({(o["original"].period_start, o["original"].period_end, o["original"].unit) for o in originals}) == 1
        if len(additive_samples) < 12:
            additive_samples.append(dict(measure=selection.measure, la_code=selection.la_code,
                                         period=selection.period_key, predecessor_codes=codes,
                                         values=[str(o["value"]) for o in originals], expected=str(expected), status="PASS"))
    ratio_signatures = set()
    for sid, selection in ratios.iterrows():
        deps = list(selection.input_selection_ids)
        signature = (selection.measure, tuple(tuple(sorted(ids_by_sid[d])) for d in deps))
        derived(sid)  # validates every selected ratio; repeated inputs use source cache
        ratio_signatures.add(signature)
    # All equal-representation resolutions preserve both native values and identities.
    equivalent = pd.read_parquet(build_path / "equivalent_representations.parquet")
    if len(equivalent):
        all_ids = list(set(equivalent.canonical_observation_id) | set(equivalent.equivalent_observation_id))
        records = pd.read_parquet(build_path / "observations.parquet", filters=[("observation_id", "in", all_ids)],
                                  columns=["observation_id", "value", "source_code", "period_key", "edition_id"]).set_index("observation_id")
        for pair in equivalent.itertuples(index=False):
            a, b = records.loc[pair.canonical_observation_id], records.loc[pair.equivalent_observation_id]
            assert (pd.isna(a.value) and pd.isna(b.value)) or a.value == b.value
            assert (a.source_code, a.period_key, a.edition_id) == (b.source_code, b.period_key, b.edition_id)
    # Known period-release floors constrain every predictor dependency, including proxies.
    floors = pd.read_parquet(build_path / "observations.parquet", columns=["observation_id", "period_available_from"])
    floors = floors[floors.period_available_from.notna()]
    links = inputs[inputs.observation_id.isin(floors.observation_id)].merge(floors, on="observation_id")
    links = links.merge(selections[["cutoff_id", "transformation_method"]], left_on="selection_id", right_index=True)
    links = links[links.transformation_method != "label"]
    upper = links.cutoff_id.map(runs.cutoff_upper_exclusive)
    assert (links.period_available_from < upper).all()
    assert rows.groupby("forecast_execution_month").size().eq(882).all()
    assert not rows.duplicated(KEYS).any()
    assert ((pd.to_datetime(rows.forecast_execution_month) + pd.DateOffset(months=12)).dt.date == rows.target_month).all()
    assert not selections.transformation_method.isin(["predecessor_mean", "regional_mean"]).any()
    assert not selections.loc[selections.vintage_tier == "retrospective_proxy", "pit_status"].eq("exact").any()
    assert not inputs.duplicated(["selection_id", "observation_id", "role"]).any()
    return dict(status="PASS", structural_rows=len(rows), samples=samples, per_feature_checks=feature_counts,
                additive_reconstruction=dict(selected_checks=len(additive), unique_input_groups=len(signatures), samples=additive_samples),
                housing_percentages=dict(selected_checks=len(ratios), unique_input_pairs=len(ratio_signatures),
                                         formula="100 * flow / compatible beginning-FY stock", status="PASS"),
                equivalent_representations_checked=len(equivalent), period_release_floor_dependency_checks=len(links),
                scope="Separate persisted native-source and Decimal checks; not independent external review")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--storage", type=Path, required=True)
    parser.add_argument("--rosters", type=Path, default=Path("reports/data_audits/014.3/predecessors.json"))
    args = parser.parse_args()
    print(json.dumps(reconcile(args.build, args.storage, args.rosters), indent=2))

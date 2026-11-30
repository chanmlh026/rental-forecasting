"""Read-only persisted-output reconciliation, independent of production formulas.

Run: uv run python reports/data_audits/016/reconcile.py --build PATH --storage PATH
No claim of an independent human or external data-integrity review is made.
"""
import argparse
import json
import math
from decimal import Decimal
from pathlib import Path

import pandas as pd


def reconcile(build_path, storage):
    rows = pd.read_parquet(build_path / "modelling_rows.parquet")
    selections = pd.read_parquet(build_path / "value_selections.parquet").set_index("selection_id")
    lineage = pd.read_parquet(build_path / "row_lineage.parquet")
    inputs = pd.read_parquet(build_path / "selection_inputs.parquet")
    report = json.loads((build_path / "validation.json").read_text())
    samples = []
    source_columns = {"current_rent_gbp": "average_monthly_rent_gbp", "cpi_inflation": "value",
                      "cpih_inflation": "value", "cpi_index": "value", "cpih_index": "value",
                      "bank_rate": "rate_percent", "btl_rate": "rate_percent",
                      "house_price_gbp": "average_price_gbp", "hpi_index": "house_price_index",
                      "earnings_gbp": "annual_gross_median_gbp", "unemployment_rate": "value",
                      "population": "value", "population_density": "value", "land_area": "value",
                      "net_internal_migration": "value", "net_international_migration": "value",
                      "dwelling_stock": "value", "new_build_completions": "value", "net_additions": "value"}
    primitive_cache = {}

    def primitive(sid):
        if sid in primitive_cache:
            return primitive_cache[sid]
        measure = selections.loc[sid, "measure"]
        native = inputs[inputs.selection_id == sid].observation_id.tolist()
        originals = pd.read_parquet(build_path / "observations.parquet",
                                    filters=[("observation_id", "in", native)],
                                    columns=["metadata_json", "value", "dataset"])
        assert len(originals)
        total = Decimal(0)
        for _, original in originals.iterrows():
            meta = json.loads(original.metadata_json)
            directory = storage / meta["bundle_id"]
            table = "rent_observations.parquet" if original.dataset == "pipr" else (
                "selected.parquet" if original.dataset == "iumzid4" else
                "events.parquet" if original.dataset == "bank_rate" else "observations.parquet")
            column = source_columns[measure]
            raw = pd.read_parquet(directory / table, columns=[column]).iloc[meta["native_row"]][column]
            assert float(raw) == original.value
            total += Decimal(str(raw))
        assert math.isclose(float(total), float(selections.loc[sid, "value"]), rel_tol=1e-12, abs_tol=1e-12)
        primitive_cache[sid] = total
        return total

    for feature in report["feature_coverage"]:
        present = rows[rows[feature].notna()]
        if present.empty:
            samples.append(dict(feature=feature, status="No available non-null local result; fixture-tested"))
            continue
        row = present.iloc[0]
        link = lineage[(lineage.la_code == row.la_code) &
                       (lineage.bedroom_category == row.bedroom_category) &
                       (lineage.forecast_execution_month == row.forecast_execution_month) &
                       (lineage.field_name == feature)].iloc[0]
        selection = selections.loc[link.selection_id]
        deps = list(selection.input_selection_ids)
        if deps:
            values = [primitive(d) for d in deps]
            if selection.transformation_method == "growth_rate":
                expected = (values[0] - values[1]) * Decimal(100) / values[1]
            elif selection.transformation_method == "supply_ratio":
                expected = values[0] * Decimal(100) / values[1]
            else:
                expected = values[0] / values[1]
            assert math.isclose(float(expected), float(row[feature]), rel_tol=1e-12, abs_tol=1e-12)
            samples.append(dict(feature=feature, inputs=[str(v) for v in values],
                                expected=str(expected), actual=float(row[feature]),
                                raw_source_endpoints_verified=True, status="PASS"))
        else:
            total = primitive(link.selection_id)
            assert math.isclose(float(total), float(row[feature]), rel_tol=1e-12, abs_tol=1e-12)
            samples.append(dict(feature=feature, raw_source_endpoints_verified=True,
                                expected=str(total), actual=float(row[feature]), status="PASS"))
    assert rows.groupby("forecast_execution_month").size().eq(882).all()
    assert not rows.duplicated(["la_code", "bedroom_category", "forecast_execution_month"]).any()
    expected_targets = pd.to_datetime(rows.forecast_execution_month) + pd.DateOffset(months=12)
    assert (expected_targets.dt.date == rows.target_month).all()
    return dict(status="PASS", samples=samples, structural_rows=len(rows),
                scope="Separate persisted source/lineage and Decimal arithmetic checks; not external independent review")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--storage", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(reconcile(args.build, args.storage), indent=2))

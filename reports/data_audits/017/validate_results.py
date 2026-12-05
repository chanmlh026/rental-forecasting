"""Independently check Task 017 report arithmetic, complete cell accounting and pins.

Does not call the expectation oracle or change original inputs. Run after analyse.py.
"""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

from ingestion.source_io import storage_root


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/storage.toml"))
    parser.add_argument("--storage", type=Path)
    args = parser.parse_args()
    root = (args.storage or storage_root(args.config)).resolve()
    report_dir = Path(__file__).resolve().parent
    result = json.loads((report_dir / "results.json").read_text())
    build = root / "processed/modelling" / ("build=" + result["build_id"])
    manifest = json.loads((build / "manifest.json").read_text())
    features = list(manifest["feature_units"])
    frame = pd.read_parquet(build / "modelling_rows.parquet")
    keys = ["la_code", "bedroom_category", "forecast_execution_month"]
    frame.forecast_execution_month = frame.forecast_execution_month.astype(str)
    indexed = frame.set_index(keys)
    assert indexed.index.is_unique and len(features) == 27
    evidence_path = root / result["observation_reconciliation_path"]
    assert sha(evidence_path) == result["observation_reconciliation_sha256"]
    evidence = pd.read_parquet(evidence_path)
    assert len(evidence) == len(frame) * 28 and not evidence.duplicated(keys + ["field_name"]).any()
    categories = ["expected_available_actually_available", "expected_missing_actually_missing",
                  "unexpected_missing", "unexpected_availability", "expectation_unknown"]
    expected = evidence.expected_available.astype("boolean")
    present = evidence.actual_available.to_numpy(dtype=bool)
    truth = expected.fillna(False).to_numpy(dtype=bool)
    independently_classified = np.where(expected.isna(), categories[4],
        np.where(truth, np.where(present, categories[0], categories[2]),
                 np.where(present, categories[3], categories[1])))
    assert np.array_equal(independently_classified, evidence.category.to_numpy())
    for field, group in evidence.groupby("field_name"):
        assert len(group) == len(frame)
        index = pd.MultiIndex.from_frame(group[keys])
        actual = indexed[field].reindex(index).notna().to_numpy()
        assert np.array_equal(actual, group.actual_available.to_numpy())
        counts = group.category.value_counts().reindex(categories, fill_value=0).astype(int).to_dict()
        assert counts == result["reconciliation"][field]
    totals = evidence.category.value_counts().reindex(categories, fill_value=0).astype(int).to_dict()
    assert totals == result["reconciliation_totals"]
    for stats in result["summary_statistics"]:
        field = stats["feature"]
        values = frame[field].dropna().to_numpy(dtype=float)
        assert stats["total"] == len(frame) and stats["non_missing"] == len(values)
        assert stats["missing"] == len(frame) - len(values)
        assert stats["distinct_non_missing"] == len(np.unique(values))
        assert stats["zero_count"] == int(np.count_nonzero(values == 0))
        for name, fresh in [("minimum", np.min(values)), ("median", np.percentile(values, 50)),
                            ("maximum", np.max(values)), ("missing_pct", 100 * (len(frame) - len(values)) / len(frame)),
                            ("zero_pct", 100 * np.count_nonzero(values == 0) / len(frame))]:
            assert math.isclose(stats[name], fresh, rel_tol=1e-12, abs_tol=1e-12), (field, name)
    for pattern in result["missingness_patterns"]:
        field = pattern["feature"]
        absent = frame[frame[field].isna()]
        assert set(absent.la_code) == {x["la_code"] for x in pattern["la_details"]}
        assert sum(x["missing"] for x in pattern["la_details"]) == len(absent)
        for la in pattern["la_details"]:
            group = absent[absent.la_code == la["la_code"]]
            assert len(group) == la["missing"]
            assert set(group.forecast_execution_month) == set(pattern["execution_calendars"][la["missing_execution_calendar"]])
        matrix = frame.assign(missing=frame[field].isna()).pivot(index=["la_code", "forecast_execution_month"], columns="bedroom_category", values="missing")
        assert int(matrix.nunique(axis=1).gt(1).sum()) == pattern["bedroom_specific_la_months"]
    labelled = frame.future_rent_gbp.notna()
    complete = frame[features].notna().all(axis=1)
    training = result["training_availability"]
    assert training["available_targets"] == int(labelled.sum())
    assert training["missing_targets"] == int((~labelled).sum())
    assert training["labelled_complete_predictors"] == int((labelled & complete).sum())
    assert training["labelled_incomplete_predictors"] == int((labelled & ~complete).sum())
    assert training["missing_predictor_cells"] == int(frame[features].isna().sum().sum())
    native = set(pd.read_parquet(build / "observations.parquet", columns=["observation_id"]).observation_id)
    reconstructed = set(pd.read_parquet(build / "reconstructed_candidates.parquet", columns=["candidate_id"]).candidate_id)
    ids = native | reconstructed
    for value in evidence.source_evidence_ids.dropna().unique():
        assert not value or set(value.split(";")) <= ids
    assert sha(report_dir / "analyse.py") == result["analysis_code_sha256"]
    assert all(sha(build / name) == pin for name, pin in result["original_build_hashes"].items())
    prior = json.loads((report_dir.parent / "016.2/validation-receipt.json").read_text())
    assert all(sha(root / name) == pin for name, pin in prior["source_file_hashes"].items())
    old_quality = json.loads((report_dir.parent / "016/data-quality.json").read_text())
    for stats in result["summary_statistics"]:
        if stats["feature"] in old_quality["feature_coverage"]:
            assert stats["missing"] == old_quality["feature_coverage"][stats["feature"]]["missing"]
    for target in re.findall(r"\]\(([^)]+)\)", (report_dir / "README.md").read_text(encoding="utf-8")):
        if not target.startswith(("https:", "http:", "#")):
            assert (report_dir / target.split("#")[0]).exists(), target
    verdict = dict(status="PASS", validation_code_sha256=sha(Path(__file__)),
        analysis_code_sha256=result["analysis_code_sha256"], build_id=result["build_id"],
        independently_recomputed_summary_rows=27, independently_checked_cells=len(evidence),
        categories_and_actual_masks_match=True, la_calendars_and_bedroom_patterns_match=True,
        source_evidence_ids_resolve=True, training_counts_match=True, prior_coverage_counts_match=True,
        original_build_files_unchanged=len(result["original_build_hashes"]),
        retained_source_files_unchanged=len(prior["source_file_hashes"]),
        limitations="Validates approved retained-input reconstruction accounting; does not independently certify original historical PIT availability")
    (report_dir / "validation-evidence.json").write_text(json.dumps(verdict, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(verdict, indent=2))


if __name__ == "__main__":
    main()

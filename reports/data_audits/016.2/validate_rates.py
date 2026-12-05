"""Full-source rebuild and independent native-observation rate reconciliation.

Run from repository root: uv run python reports/data_audits/016.2/validate_rates.py
    --storage PATH --baseline PATH
No production rate function is used for the independent Decimal arithmetic.
"""
import argparse
import hashlib
import json
import math
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

import pandas as pd

from processing.build import build


NAMES = ["net_internal_migration_per_1000", "net_international_migration_per_1000"]


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def hashes(paths):
    return {str(p): sha(p) for p in paths if p.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--storage", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--existing", type=Path,
                        help="Verify and rebuild an existing build once before reconciliation")
    parser.add_argument("--verified-build", type=Path,
                        help="Resume reconciliation from a recorded repeat/source verification receipt")
    args = parser.parse_args()
    if args.verified_build and not args.existing:
        parser.error("--verified-build requires --existing")
    root = args.storage.resolve()
    source_paths = [p for layer in ["raw", "validated", "processed"]
                    for folder in (root / layer).iterdir() if folder.name != "modelling"
                    for p in folder.rglob("*") if p.is_file()]
    before = hashes(source_paths)
    print(f"Hashed {len(before)} retained source files", flush=True)
    params = (root, Path("configs/preprocessing_sources.json"),
              Path("configs/ons_lad_apr2025_v2.csv"), Path("reports/data_audits/014.3/predecessors.json"))
    if args.existing:
        path = args.existing.resolve()
        report = json.loads((path / "validation.json").read_text())
    else:
        path, report = build(*params, require_complete=True)
    print(f"Built {path.name}", flush=True)
    first = hashes(path.iterdir())
    if args.verified_build:
        verified = json.loads(args.verified_build.read_text())
        assert verified["build_id"] == path.name.removeprefix("build=")
        assert verified["deterministic_repeated_build"] is True
        assert verified["output_sha256"] == {Path(k).name: v for k, v in first.items()}
        assert verified["source_sha256"] == {str(Path(k).relative_to(root)): v for k, v in before.items()}
    else:
        repeat, _ = build(*params, require_complete=True)
        assert path == repeat and first == hashes(repeat.iterdir())
    assert before == hashes(source_paths)
    build_checks = dict(build_id=path.name.removeprefix("build="),
                        deterministic_repeated_build=True,
                        evidence=verified.get("evidence") if args.verified_build else
                            "Full repeated build and all-source before/after hash assertions in this audit invocation",
                        output_sha256={Path(k).name: v for k, v in first.items()},
                        source_sha256={str(Path(k).relative_to(root)): v for k, v in before.items()})
    Path("reports/data_audits/016.2/build-verification.json").write_text(
        json.dumps(build_checks, indent=2) + "\n", encoding="utf-8")
    print("Repeat build and source integrity pass", flush=True)
    rows = pd.read_parquet(path / "modelling_rows.parquet")
    baseline = pd.read_parquet(args.baseline / "modelling_rows.parquet")
    pd.testing.assert_frame_equal(baseline, rows[baseline.columns], check_exact=True)
    assert len(rows.columns.difference(baseline.columns)) == 2
    assert report["authorities"] == 294 and report["bedrooms"] == [1, 2, 3]
    assert rows.groupby("forecast_execution_month").size().eq(882).all()
    selections = pd.read_parquet(path / "value_selections.parquet").set_index("selection_id")
    lineage = pd.read_parquet(path / "row_lineage.parquet")
    links = pd.read_parquet(path / "selection_inputs.parquet").groupby("selection_id").observation_id.agg(list).to_dict()
    native = pd.read_parquet(path / "observations.parquet").set_index("observation_id")
    original = pd.read_parquet(root / "processed/ons_population/snapshot=2026-11-22-task010/observations.parquet")
    runs = pd.read_parquet(path / "run_ledger.parquet").set_index("cutoff_id")
    cases, summaries = [], {}

    @lru_cache(maxsize=None)
    def source_value(sid):
        s = selections.loc[sid]
        values, records = [], []
        for oid in links[sid]:
            n = native.loc[oid]
            meta = json.loads(n.metadata_json)
            r = original.iloc[meta["native_row"]]
            assert float(r.value) == n.value
            assert r.source_code == n.source_code
            assert r.edition_id == meta["edition_id"]
            assert int(r.reference_year) == int(n.period_key[:4])
            values.append(Decimal(str(r.value)))
            records.append(dict(observation_id=oid, edition_id=r.edition_id,
                                source_code=r.source_code, source_sheet=r.source_sheet,
                                source_cell=r.source_cell, source_sha256=r.source_sha256,
                                source_url=r.source_url, reference_year=int(r.reference_year),
                                period_start=r.period_start, period_end=r.period_end,
                                source_geography_vintage=r.source_geography_vintage,
                                value=float(r.value), published_on=n.published_on,
                                period_available_from=n.period_available_from if pd.notna(n.period_available_from) else None))
        assert float(sum(values)) == s.value
        return sum(values), records

    for name in NAMES:
        chosen = selections[selections.measure == name]
        fields = lineage[lineage.field_name == name].merge(
            selections[["value", "missing_reason"]], left_on="selection_id", right_index=True,
            validate="many_to_one")
        fields = rows[["la_code", "bedroom_category", "forecast_execution_month", name]].merge(
            fields, on=["la_code", "bedroom_category", "forecast_execution_month"], validate="one_to_one")
        pd.testing.assert_series_equal(fields[name].astype("Float64"),
                                       fields.value.astype("Float64"), check_names=False)
        checked = 0
        examples = {}
        for s in chosen[chosen.value.notna()].itertuples():
            aid, bid = s.input_selection_ids
            numerator, denominator = selections.loc[aid], selections.loc[bid]
            a, a_records = source_value(aid)
            b, b_records = source_value(bid)
            year = int(numerator.period_key[:4])
            assert denominator.period_key == f"{year - 1}-06-30" and b > 0
            for record in a_records:
                assert record["period_start"] == f"{year - 1}-07-01" and record["period_end"] == f"{year}-06-30"
            expected = Decimal(1000) * a / b
            assert math.isclose(float(expected), s.value, rel_tol=1e-12, abs_tol=1e-12)
            run = runs.loc[s.cutoff_id]
            for dep, records in [(numerator, a_records), (denominator, b_records)]:
                for record in records:
                    floor = record["period_available_from"]
                    assert not floor or floor < run.cutoff_upper_exclusive
                    if dep.vintage_tier != "retrospective_proxy":
                        assert record["published_on"] < run.cutoff_upper_exclusive
                if dep.vintage_tier == "retrospective_proxy":
                    assert s.vintage_tier == "retrospective_proxy" and s.pit_status != "exact"
            assert s.pit_status != "exact" or all(x.pit_status == "exact" for x in [numerator, denominator])
            checked += 1
            kind = ("negative" if a < 0 else "positive" if a > 0 else "zero")
            key = (kind, year)
            if key not in examples:
                examples[key] = dict(feature=name, execution_month=run.execution_month,
                    la_code=s.la_code, numerator_records=a_records, denominator_records=b_records,
                    independently_calculated_rate=str(expected), actual_rate=s.value,
                    pit_status=s.pit_status, vintage_tier=s.vintage_tier)
        cases.extend(examples.values())
        summaries[name] = dict(**report["feature_coverage"][name],
            checked_non_null_selections=checked,
            missing_reasons_by_selection=chosen[chosen.value.isna()].missing_reason.value_counts().to_dict(),
            missing_reasons_by_row=fields[fields.value.isna()].missing_reason.value_counts().to_dict(),
            pit_classifications=chosen.pit_status.value_counts().to_dict(),
            vintage_classifications=chosen.vintage_tier.value_counts().to_dict())
    receipt = dict(status="PASS WITH CONDITIONS", build_id=path.name.removeprefix("build="),
        baseline_build=args.baseline.name, rows=len(rows), months=report["months"],
        authorities=294, bedrooms=[1, 2, 3], rows_per_month=882, candidate_columns=27,
        all_25_candidates_keys_targets_and_existing_columns_exactly_unchanged=True,
        complete_all_source_dataset=report["complete_all_source_dataset"],
        deterministic_repeated_build=True, unchanged_source_files=len(before),
        source_file_hashes=before, build_file_hashes=first, features=summaries,
        representative_source_calculations=cases,
        limitations="Existing retrospective-proxy and historical cutoff/geography limitations retained. "
                     "Programmatic independent arithmetic by Codex; no external reviewer claimed.")
    assert before == hashes(source_paths) and first == hashes(path.iterdir())
    # Store portable data-root-relative paths only.
    receipt["source_file_hashes"] = {str(Path(k).relative_to(root)): v for k, v in before.items()}
    receipt["build_file_hashes"] = {Path(k).name: v for k, v in first.items()}
    output = Path("reports/data_audits/016.2/validation-receipt.json")
    output.write_text(json.dumps(receipt, indent=2, default=str) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in receipt.items() if k not in {
        "source_file_hashes", "build_file_hashes", "representative_source_calculations"}}, indent=2), flush=True)


if __name__ == "__main__":
    main()

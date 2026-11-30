"""Build comprehensive candidates offline: uv run python -m pipelines.preprocess."""
import argparse
import json
from pathlib import Path

from ingestion.source_io import storage_root
from processing.build import build


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", type=Path, default=Path("configs/storage.toml"))
    p.add_argument("--inputs", type=Path, default=Path("configs/preprocessing_sources.json"))
    p.add_argument("--geography-reference", type=Path, default=Path("configs/ons_lad_apr2025_v2.csv"))
    p.add_argument("--rosters", type=Path, default=Path("reports/data_audits/014.3/predecessors.json"))
    p.add_argument("--start", help="Optional execution YYYY-MM; default retains all supportable rent history")
    p.add_argument("--end", help="Optional execution YYYY-MM; default derives from retained rent release scope")
    p.add_argument("--ledger", type=Path, help="Explicit evidenced monthly cutoff ledger JSON")
    p.add_argument("--mode", choices=["historical", "production"], default="historical")
    p.add_argument("--require-complete", action="store_true", help="Fail before publication when any pinned input is missing")
    args = p.parse_args()
    path, report = build(storage_root(args.config), args.inputs, args.geography_reference,
                         args.rosters, start=args.start, end=args.end,
                         ledger_path=args.ledger, mode=args.mode, require_complete=args.require_complete)
    print(json.dumps(dict(dataset_path=str(path), **report), indent=2))


if __name__ == "__main__":
    main()

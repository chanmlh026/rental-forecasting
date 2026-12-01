"""Offline adapters for the implemented ingestion schemas, not source acquisition."""
from __future__ import annotations

import calendar
import hashlib
import io
import json
from datetime import date
from pathlib import Path, PureWindowsPath

import pandas as pd

from processing.contracts import (ALIASES, UNITS, ContractError, Observation,
                                  canonical, checksum, digest)

SOURCES = {"pipr", "inflation", "bank_rate", "iumzid4", "hpi", "ashe", "umb",
           "population", "housing"}
REQUIRED = {
    "pipr": {"observation_month", "local_authority_code", "bedroom_count",
             "average_monthly_rent_gbp", "source_release_date", "source_vintage_id"},
    "inflation": {"series_id", "source_version_id", "observation_month", "value",
                  "source_release_date", "index_base_year"},
    "hpi": {"area_code", "observation_month", "average_price_gbp", "house_price_index",
            "index_base_month", "source_release_date"},
    "bank_rate": {"effective_date", "rate_percent"},
    "iumzid4": {"observation_month", "rate_percent", "source_updated_at", "event_order"},
    "ashe": {"source_code", "source_row", "observation_year", "annual_gross_median_gbp",
             "source_edition_id", "source_release_date", "source_edition_status"},
    "umb": {"gss_code", "period_code", "reference_period_start", "reference_period_end",
            "item", "measure", "value", "value_kind"},
    "population": {"source_code", "edition_id", "measure", "reference_year", "value",
                   "unit", "value_kind", "source_geography_vintage"},
    "housing": {"source_code", "edition_id", "table_id", "measure", "value", "unit",
                "reference_date", "period_start", "period_end", "value_kind"},
}


def clean(v):
    if isinstance(v, dict):
        return {str(k): clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [clean(x) for x in v]
    if v is None or (not isinstance(v, (dict, list)) and pd.isna(v)):
        return None
    if hasattr(v, "isoformat"):
        return v.isoformat()
    if hasattr(v, "item"):
        return v.item()
    return v


def day(v):
    return str(v)[:10] if v else None


def month_bounds(v):
    y, m = map(int, str(v)[:7].split("-"))
    return f"{y:04}-{m:02}-01", f"{y:04}-{m:02}-{calendar.monthrange(y, m)[1]:02}"


def adapt(dataset, frame, bundle_id, manifest, cohort):
    """Return canonical native observations, editions and rejected-row evidence.

    Every retained row has its entire native metadata and a pinned Parquet row
    locator. Only approved source columns supply numerical measures.
    """
    if dataset not in SOURCES or not REQUIRED[dataset] <= set(frame.columns):
        raise ContractError(f"{dataset}: schema missing {REQUIRED.get(dataset, set()) - set(frame.columns)}")
    records, editions, rejected = [], {}, []
    for number, native in enumerate(frame.to_dict("records")):
        r = clean(native)
        code = str(r.get("local_authority_code") or r.get("area_code") or
                   r.get("gss_code") or r.get("source_code") or "national")
        target = ALIASES.get(code, code)
        bedroom = int(r.get("bedroom_count") or 0)
        edition = str(r.get("source_edition_id") or r.get("source_version_id") or
                      r.get("source_vintage_id") or r.get("edition_id") or "snapshot")
        pub = day(r.get("source_release_date"))
        # Native annual cover evidence is supplied via a pinned, explicit
        # edition-date map, never inferred from retrieval or observation year.
        pub = pub or manifest.get("edition_publications", {}).get(edition)
        if dataset == "umb" and r.get("source_revision_released_raw"):
            # The retained period-version release is not certified as the
            # original first publication. Keep its actual date separately.
            pub = day(r["source_revision_released_raw"])
            edition = "period=" + r["period_code"] + ";revision=" + r["source_revision_released_raw"]
        eid = digest([dataset, bundle_id, edition])
        editions[eid] = dict(edition_id=eid, dataset=dataset, bundle_id=bundle_id,
                            native_edition=edition, published_on=pub,
                            timing_precision="date" if pub else "unknown",
                            manifest_reference=bundle_id + "/manifest.json")
        status = str(r.get("source_edition_status") or "")
        first = status == "provisional"
        measures = []
        definition = ""
        incompatible = False
        if dataset == "pipr":
            start, end = month_bounds(r["observation_month"])
            measures = [("current_rent_gbp", r["average_monthly_rent_gbp"])]
            if bedroom not in (1, 2, 3):
                raise ContractError("Unexpected PIPR bedroom")
        elif dataset == "inflation":
            start, end = month_bounds(r["observation_month"])
            names = {"D7G7": "cpi_inflation", "L55O": "cpih_inflation",
                     "D7BT": "cpi_index", "L522": "cpih_index"}
            if r["series_id"] not in names:
                raise ContractError("Unapproved inflation series")
            measures = [(names[r["series_id"]], r["value"])]
            definition = str(r["index_base_year"])
        elif dataset == "hpi":
            start, end = month_bounds(r["observation_month"])
            measures = [("house_price_gbp", r["average_price_gbp"]),
                        ("hpi_index", r["house_price_index"])]
            definition = "all_property:" + str(r["index_base_month"])
        elif dataset == "bank_rate":
            start = end = day(r["effective_date"])
            pub = day(r.get("announced_on"))  # effective date alone is not announcement proof
            editions[eid]["published_on"] = None
            measures = [("bank_rate", r["rate_percent"])]
        elif dataset == "iumzid4":
            if r["event_order"] != 1:
                raise ContractError("IUMZID4 adapter requires earliest-recorded selected table")
            start, end = month_bounds(r["observation_month"])
            pub = None  # LAST_UPDATED has unverified public-availability semantics
            measures = [("btl_rate", r["rate_percent"])]
        elif dataset == "ashe":
            y = int(r["observation_year"])
            start, end = f"{y-1}-04-06", f"{y}-04-05"
            measures = [("earnings_gbp", r["annual_gross_median_gbp"])]
            definition = "residence_8.7a_All_D_tax_year"
            if code == "E06000059" and 2015 <= y <= 2017:
                rejected.append(dict(bundle_id=bundle_id, native_row=number,
                                     reason="known_incompatible_Dorset_ASHE", original_code=code))
                incompatible = True
        elif dataset == "umb":
            if str(r["item"]) != "2" or str(r["measure"]) not in {"20100", "20701"}:
                raise ContractError("UMB definition differs from ITEM2/20100/20701")
            if str(r["measure"]) == "20701":
                continue  # paired margins remain in pinned native input, not predictors
            start, end = r["reference_period_start"], r["reference_period_end"]
            if (date.fromisoformat(end) - date.fromisoformat(start)).days not in (364, 365):
                raise ContractError("UMB must retain overlapping annual windows")
            measures = [("unemployment_rate", r["value"])]
            definition = "NM_127_1_ITEM2_20100_16plus_rolling_year"
        elif dataset == "population":
            names = {"population": "population", "published_density": "population_density",
                     "internal_net": "net_internal_migration",
                     "international_net": "net_international_migration", "land_area": "land_area"}
            if r["measure"] not in names:
                continue  # source components preserved in input, not gross-flow aggregation
            if r["reference_year"] is None:
                rejected.append(dict(bundle_id=bundle_id, native_row=number,
                                     reason="area_reference_period_unresolved", original_code=code))
                continue
            y = int(r["reference_year"])
            end = f"{y}-06-30"
            start = f"{y-1}-07-01" if "_net" in r["measure"] else end
            measures = [(names[r["measure"]], r["value"])]
            # Geography vintage stays in native metadata. It is not a change
            # of the population concept for approved compatible modern codes.
            definition = "mid_year:usual_residents"
        else:
            names = {"dwelling_stock_unrounded": "dwelling_stock",
                     "new_build_completions": "new_build_completions", "net_additional_dwellings": "net_additions"}
            if r["measure"] not in names or str(r["table_id"]) not in {"123", "125"}:
                continue
            start = r["period_start"] or r["reference_date"]
            end = r["period_end"] or r["reference_date"]
            measures = [(names[r["measure"]], r["value"])]
            definition = "all_dwellings" if str(r["table_id"]) == "125" else "Table123_FY"
        for measure, value in measures:
            national = dataset in {"inflation", "bank_rate", "iumzid4"}
            if national:
                code = target = "national"
            # Keep predecessor GSS observations even when not in current cohort;
            # legacy non-GSS identities remain in the immutable input but cannot
            # be mapped by names or colliding bare numeric identifiers.
            if not national and not (len(code) == 9 and code.startswith("E")):
                continue
            if dataset in {"population", "housing"}:
                expected = UNITS[measure]
                unit = str(r["unit"]).replace("²", "2").replace(" ", "").lower()
                aliases = {"persons/km2": {"personsperkm2", "persons/km2", "peopleperkm2", "persons_per_square_kilometre"},
                           "km2": {"km2", "squarekilometres", "square_kilometres"}}
                if unit not in aliases.get(expected, {expected.lower()}):
                    raise ContractError(f"Native unit mismatch: {r['unit']}/{expected}")
            reason = "none" if value is not None else (
                "suppressed" if str(r.get("value_kind") or r.get("pay_state")) in
                {"suppressed", "suppression", "unavailable", "x"} else "non_numeric")
            if str(r.get("pay_marker", "")).lower() == "x":
                reason = "suppressed"
            if incompatible:
                # Retain the native value in metadata for audit, but never
                # expose this known incompatible candidate as usable earnings.
                value, reason = None, "invalid_geography"
            key = start if dataset in {"pipr", "inflation", "hpi", "iumzid4"} else end
            oid = digest([bundle_id, number, measure])
            meta = {**r, "native_row": number, "bundle_id": bundle_id}
            records.append(Observation(
                oid, eid, dataset, measure, code, target, bedroom, key, start, end,
                float(value) if value is not None else None, UNITS[measure], pub,
                original_certified=bool(r.get("original_value_certified", False)),
                first_release=first or bool(r.get("original_value_certified", False)),
                vintage_order=str(r.get("source_updated_at") or pub or edition),
                definition=definition, missing_reason=reason,
                geography_method="approved_code_alias" if target != code else "direct",
                metadata_json=canonical(meta),
                period_available_from=manifest.get("period_release_dates", {}).get(measure + ":" + key)))
    return records, list(editions.values()), rejected


def bundle_artifact(directory, name):
    """Only registered basenames resolving inside this exact bundle are valid."""
    if (not isinstance(name, str) or not name or name in {".", ".."} or
            Path(name).name != name or PureWindowsPath(name).drive or
            any(c in name for c in ("/", "\\", ":"))):
        raise ContractError("Source artifact must be a safe registered basename")
    path = directory / name
    if path.resolve().parent != directory.resolve():
        raise ContractError("Source artifact resolves outside its intended bundle")
    return path


def load_sources(root: Path, inventory: dict, cohort: dict):
    """Read only explicitly pinned source directories; report missing inputs."""
    if set(inventory["sources"]) != SOURCES:
        raise ContractError("Inventory must explicitly account for all nine source contracts")
    observations, editions, rejected, missing, hashes = [], [], [], [], {}
    for dataset, entries in sorted(inventory["sources"].items()):
        if not entries:
            raise ContractError(f"{dataset}: at least one explicit input entry is required")
        for entry in entries:
            relative = Path(entry["path"])
            if relative.is_absolute() or ".." in relative.parts:
                raise ContractError("Source paths must remain under configured storage root")
            directory = root / relative
            if not directory.resolve().is_relative_to(root.resolve()):
                raise ContractError("Source bundle resolves outside configured storage root")
            file = bundle_artifact(directory, entry.get("table", "observations.parquet"))
            manifest_path = bundle_artifact(directory, "manifest.json")
            if not file.exists() or not manifest_path.exists():
                missing.append(dict(dataset=dataset, table=file.relative_to(root).as_posix(),
                                    manifest=manifest_path.relative_to(root).as_posix()))
                continue
            manifest_bytes = manifest_path.read_bytes()
            manifest = json.loads(manifest_bytes.decode("utf-8"))
            checksums = manifest.get("checksums", {})
            if dataset == "pipr":
                checksums = {file.name: manifest["processed_parquet_sha256"]}
            if file.name not in checksums:
                raise ContractError(f"Unregistered input artifact {file}")
            consumed = {}
            for name, expected in checksums.items():
                path = bundle_artifact(directory, name)
                if name == file.name or (dataset == "umb" and name == "periods.parquet"):
                    # Hash the same immutable byte buffer passed to the parser;
                    # no second path resolution or unchecked read supplies data.
                    consumed[name] = path.read_bytes()
                    actual = hashlib.sha256(consumed[name]).hexdigest()
                else:
                    actual = checksum(path)
                if actual != expected:
                    raise ContractError(f"Immutable bundle checksum mismatch: {directory}/{name}")
                hashes[path.relative_to(root).as_posix()] = expected
            hashes[manifest_path.relative_to(root).as_posix()] = hashlib.sha256(manifest_bytes).hexdigest()
            # Date-map entries must carry an explicit evidence reference.
            if (entry.get("edition_publications") or entry.get("period_release_dates")) and not entry.get("publication_evidence"):
                raise ContractError("Edition publication overrides require evidence reference")
            manifest = {**manifest, "edition_publications": entry.get("edition_publications", {}),
                        "period_release_dates": entry.get("period_release_dates", {})}
            frame = pd.read_parquet(io.BytesIO(consumed[file.name]))
            if dataset == "umb" and "periods.parquet" in checksums:
                periods = pd.read_parquet(io.BytesIO(consumed["periods.parquet"]))
                frame = frame.merge(periods[["period_code", "source_revision_released_raw", "source_annotations_json"]],
                                    on="period_code", how="left", validate="many_to_one", sort=False)
            obs, ed, bad = adapt(dataset, frame, relative.as_posix(), manifest, cohort)
            observations.extend(obs)
            editions.extend(ed)
            rejected.extend(bad)
    return observations, editions, rejected, missing, hashes

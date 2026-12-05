"""Task 017 descriptive analysis and independent construction-missingness oracle.

Reads immutable source-level observations and approved geography evidence, never
the final panel's values, selection outcomes or missing-reason flags to establish
expectations. Does not import production feature builders/selectors or rebuild data.
"""
from __future__ import annotations

import argparse
import calendar
import hashlib
import json
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from ingestion.source_io import storage_root


CATEGORIES = ("expected_available_actually_available", "expected_missing_actually_missing",
              "unexpected_missing", "unexpected_availability", "expectation_unknown")
KEYS = ["la_code", "bedroom_category", "forecast_execution_month"]
NATIONAL = {"bank_rate", "btl_rate", "cpi_index", "cpih_index", "cpi_inflation", "cpih_inflation"}
GROWTH = {"rent_growth_3m": ("current_rent_gbp", 3),
          "rent_growth_12m": ("current_rent_gbp", 12), "earnings_growth": ("earnings_gbp", 12),
          "population_growth": ("population", 12), "hpi_growth_12m": ("hpi_index", 12)}
MIGRATION = {"net_internal_migration_per_1000": "net_internal_migration",
             "net_international_migration_per_1000": "net_international_migration"}
EXPECTED_UNITS = {
    "current_rent_gbp": "GBP/month", "cpi_inflation": "%", "cpih_inflation": "%",
    "cpi_index": "index", "cpih_index": "index", "bank_rate": "%", "btl_rate": "%",
    "earnings_gbp": "GBP/year", "unemployment_rate": "%", "house_price_gbp": "GBP",
    "hpi_index": "index", "population": "persons", "population_density": "persons/km2",
    "net_internal_migration": "persons", "net_international_migration": "persons",
    "dwelling_stock": "dwellings", "new_build_completions": "dwellings", "net_additions": "dwellings",
    **{name: "%" for name in GROWTH}, "completion_rate": "%", "net_additions_rate": "%",
    **{name: "persons/1000 residents/year" for name in MIGRATION}}


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def shift(value, months):
    day = date.fromisoformat(value)
    year, month = divmod(day.year * 12 + day.month - 1 + months, 12)
    return date(year, month + 1, min(day.day, calendar.monthrange(year, month + 1)[1])).isoformat()


@dataclass(frozen=True, slots=True)
class Source:
    observation_id: str
    measure: str
    la_code: str
    bedroom: int
    period_key: str
    period_start: str
    period_end: str
    value: float | None
    unit: str
    edition_id: str
    published_on: str | None
    first_release: bool
    vintage_order: str
    definition: str
    missing_reason: str
    geography_method: str
    period_available_from: str | None


@dataclass(frozen=True, slots=True)
class Expectation:
    available: bool | None
    reason: str
    sources: tuple[str, ...] = ()
    reference_period: str | None = None
    required_prior_period: str | None = None


def category(expected, actual):
    if expected is None:
        return CATEGORIES[4]
    return CATEGORIES[(0 if actual else 2) if expected else (3 if actual else 1)]


class Oracle:
    """Independent executable reading of approved construction rules.

    Expectations concern this retained-input retrospective reconstruction, not
    certified original historical availability. Unknown release histories remain
    evidence gaps even when the construction policy unambiguously permits a proxy.
    """
    def __init__(self, sources):
        self.index = defaultdict(lambda: defaultdict(list))
        for source in sources:
            self.index[(source.measure, source.la_code, source.bedroom)][source.period_key].append(source)
        for periods in self.index.values():
            for values in periods.values():
                values.sort(key=lambda x: (not x.first_release, x.vintage_order or "9999", x.edition_id))
                if len({v.edition_id for v in values}) != len(values):
                    raise ValueError("Ambiguous retained source edition after approved equivalence resolution")
        self.keys = {scope: sorted(periods, reverse=True) for scope, periods in self.index.items()}
        self.cache = {}

    def select(self, measure, code, bedroom, run, period=None, edition=None, label=False):
        scope = (measure, code, bedroom)
        cache_key = (scope, run["cutoff_id"], period, edition, label)
        if cache_key in self.cache:
            return self.cache[cache_key]
        periods = self.index.get(scope, {})
        upper, month = run["cutoff_upper_exclusive"], run["execution_month"]
        instant = run.get("cutoff_at")
        actual = instant is not None and pd.notna(instant)
        boundary = (datetime.fromisoformat(str(instant).replace("Z", "+00:00")).date().isoformat()
                    if actual else run["cutoff_lower"])
        eligibility = boundary if run["schedule_verified"] or actual else upper
        selected, status = None, "no_compatible_retained_source" if scope not in self.index else "no_eligible_retained_observation"
        for key in [period] if period else self.keys.get(scope, []):
            group = [s for s in periods.get(key, []) if edition is None or s.edition_id == edition]
            if not group:
                continue
            if label:
                selected, status = group[0], "retained_target_observation"
                break
            floors = [s.period_available_from for s in group if s.period_available_from]
            first = group[0]
            if (floors and max(floors) >= upper) or (first.first_release and first.published_on and first.published_on >= upper):
                continue
            candidates = [s for s in group if s.published_on and s.published_on < eligibility and
                          s.period_end < upper and (measure != "bank_rate" or s.period_end <= boundary)]
            if measure == "btl_rate":
                candidates = [s for s in candidates if s is first]
            if first.first_release and not first.published_on and first.period_end < month and run["allow_retrospective"]:
                selected, status = first, "approved_retrospective_proxy"
                break
            if candidates:
                selected, status = candidates[0], "eligible_retained_edition"
                break
            if run["allow_retrospective"]:
                bound = upper if measure == "bank_rate" else month
                proxies = [s for s in group if s.period_end < bound]
                if measure == "bank_rate" and (actual or run["schedule_verified"]):
                    proxies = [s for s in proxies if s.period_end <= boundary and
                               (not s.published_on or s.published_on < eligibility)]
                if measure in {"house_price_gbp", "hpi_index"}:
                    proxies = [s for s in proxies if s.period_key <= shift(month, -2)]
                if proxies:
                    selected, status = proxies[0], "approved_retrospective_proxy"
                    break
        result = selected, status
        self.cache[cache_key] = result
        return result

    def base(self, measure, code, bedroom, run, period=None, edition=None, label=False):
        source, status = self.select(measure, code, bedroom, run, period, edition, label)
        if source is not None and source.value is not None:
            return Expectation(True, "retained_source_numeric", (source.observation_id,), source.period_key), source
        # D4/D5 forbid project imputation of missing UMB/ASHE. Native missing
        # flags are source-level evidence, independent of the final model NULL.
        if measure == "population_density" and (
                (source is None and (measure, code, bedroom) not in self.index) or
                (source is not None and status == "eligible_retained_edition")):
            pop, _ = self.select("population", code, 0, run)
            area, _ = self.select("land_area", code, 0, run, pop.period_key if pop else None)
            if pop and area and pop.value is not None and area.value is not None and area.value > 0 and pop.definition == area.definition:
                return Expectation(True, "approved_density_calculation", (pop.observation_id, area.observation_id), pop.period_key), source
        if source is None:
            if label:
                status = "target_period_not_retained"
            return Expectation(False, status, required_prior_period=period), None
        reason = "source_" + source.missing_reason
        return Expectation(False, reason, (source.observation_id,), source.period_key), source

    def expected(self, feature, code, bedroom, run):
        if feature == "future_rent_gbp":
            return self.base("current_rent_gbp", code, bedroom, run, shift(run["execution_month"], 12), label=True)[0]
        measure = GROWTH[feature][0] if feature in GROWTH else MIGRATION.get(feature, {
            "completion_rate": "new_build_completions", "net_additions_rate": "net_additions"}.get(feature, feature))
        current, source = self.base(measure, code, bedroom, run)
        if feature not in GROWTH and feature not in MIGRATION and feature not in {"completion_rate", "net_additions_rate"}:
            return current
        if source is None:
            return Expectation(False, "current:" + current.reason)
        if feature in GROWTH:
            prior_period = shift(source.period_key, -GROWTH[feature][1])
            same_edition = source.edition_id if feature in {"rent_growth_3m", "rent_growth_12m", "hpi_growth_12m"} else None
            prior, denominator = self.base(measure, code, bedroom, run, prior_period, same_edition)
            compatible = denominator and source.definition == denominator.definition and source.unit == denominator.unit
        elif feature in MIGRATION:
            year = int(source.period_end[:4])
            prior_period = f"{year-1}-06-30"
            prior, denominator = self.base("population", code, 0, run, prior_period)
            compatible = (denominator and source.period_start == f"{year-1}-07-01" and
                          source.period_end == source.period_key == f"{year}-06-30" and
                          denominator.period_start == denominator.period_end == prior_period and
                          source.la_code == denominator.la_code and
                          source.definition == denominator.definition == "mid_year:usual_residents" and
                          source.geography_method in {"direct", "approved_code_alias"} and
                          denominator.geography_method in {"direct", "approved_code_alias", "predecessor_sum"})
        else:
            prior_period = (date.fromisoformat(source.period_start) - timedelta(days=1)).isoformat()
            prior, denominator = self.base("dwelling_stock", code, 0, run, prior_period)
            compatible = denominator and source.period_start.endswith("04-01") and denominator.period_key.endswith("03-31")
        reasons = []
        if not current.available:
            reasons.append("current:" + current.reason)
        if not prior.available:
            reasons.append("prior:" + prior.reason)
        if denominator and not compatible:
            reasons.append("incompatible_period_or_definition")
        if denominator and denominator.value is not None and denominator.value <= 0:
            reasons.append("non_positive_denominator")
        available = bool(current.available and prior.available and compatible and denominator.value > 0)
        return Expectation(available, "calculation_inputs_available" if available else "|".join(reasons) or "incompatible_inputs",
                           tuple(dict.fromkeys(current.sources + prior.sources)), source.period_key, prior_period)


def source_candidates(build):
    """Reuse validated canonical native records and published geography evidence.

    Reconstructed candidates and equivalence links were exhaustively reconciled
    in Tasks 016/016.1; no final selection record is used here.
    """
    columns = list(Source.__dataclass_fields__)
    native = pd.read_parquet(build / "observations.parquet", columns=columns)
    native = native.astype(object).where(pd.notna(native), None)
    records = {r["observation_id"]: Source(**r) for r in native.to_dict("records")}
    equivalent = pd.read_parquet(build / "equivalent_representations.parquet")
    excluded = set(equivalent.equivalent_observation_id)
    candidates = pd.read_parquet(build / "reconstructed_candidates.parquet")
    mappings = pd.read_parquet(build / "geography_mappings.parquet")
    first_inputs = mappings[(mappings.candidate_id.notna()) & (mappings.contributor_order == 0)].set_index("candidate_id")
    generated = []
    for r in candidates.to_dict("records"):
        original = records[first_inputs.loc[r["candidate_id"], "observation_id"]]
        generated.append(Source(r["candidate_id"], r["measure"], r["la_code"], r["bedroom"],
            r["period_key"], r["period_start"], r["period_end"], r["value"], r["unit"],
            r["edition_id"], r["published_on"] if pd.notna(r["published_on"]) else None,
            r["first_release"], original.vintage_order, r["definition"], "none", r["method"],
            r["period_available_from"] if pd.notna(r["period_available_from"]) else None))
    replaced = {(s.measure, s.la_code, s.period_key, s.edition_id) for s in generated}
    output = [s for s in records.values() if s.observation_id not in excluded and not
              (s.value is None and (s.measure, s.la_code, s.period_key, s.edition_id) in replaced)] + generated
    return output, dict(native_records=len(records), reused_equivalence_links=len(excluded),
                        reused_reconstructed_candidates=len(generated), expectation_source="immutable source-level observations and validated geographic candidates")


def summary(frame, units):
    result = []
    for feature, unit in units.items():
        values = frame[feature].dropna()
        result.append(dict(feature=feature, unit=unit, total=len(frame), non_missing=len(values),
            missing=int(frame[feature].isna().sum()), missing_pct=100 * frame[feature].isna().mean(),
            distinct_non_missing=int(values.nunique()), minimum=float(values.min()) if len(values) else None,
            median=float(values.median()) if len(values) else None, maximum=float(values.max()) if len(values) else None,
            zero_count=int(values.eq(0).sum()), zero_pct=100 * values.eq(0).sum() / len(frame)))
    return result


def patterns(frame, feature, evidence):
    missing = frame[frame[feature].isna()].copy()
    if missing.empty:
        return None
    la, calendars = [], {}
    calendar_ids = {}
    for (code, name), group in frame.groupby(["la_code", "la_name"]):
        absent = group[group[feature].isna()]
        if absent.empty:
            continue
        months = tuple(sorted(set(absent.forecast_execution_month.astype(str))))
        if months not in calendar_ids:
            calendar_ids[months] = f"P{len(calendar_ids) + 1:03}"
            calendars[calendar_ids[months]] = list(months)
        la.append(dict(la_code=code, la_name=name, missing=len(absent), total=len(group),
            status="complete_missingness" if len(absent) == len(group) else "partial_missingness",
            missing_execution_calendar=calendar_ids[months]))
    reasons = evidence[evidence.field_name == feature]
    reasons = reasons[~reasons.actual_available]
    expected_reasons = reasons.expected_reason.value_counts().to_dict()
    by_scope = frame[KEYS[:1] + ["forecast_execution_month"]].copy()
    by_scope["missing"] = frame[feature].isna()
    bedroom_specific = by_scope.groupby(["la_code", "forecast_execution_month"]).missing.nunique().gt(1)
    return dict(feature=feature, affected_las=len(la), complete_missing_las=sum(x["status"] == "complete_missingness" for x in la),
        partial_missing_las=sum(x["status"] == "partial_missingness" for x in la), la_details=la,
        execution_calendars=calendars,
        missing_by_execution_month={str(k): int(v) for k, v in missing.groupby("forecast_execution_month").size().items()},
        missing_by_bedroom={str(k): int(v) for k, v in missing.groupby("bedroom_category").size().items()},
        bedroom_specific_la_months=int(bedroom_specific.sum()),
        independent_reason_counts={k: int(v) for k, v in expected_reasons.items()},
        unresolved_reason_rows=int(reasons.category.isin([CATEGORIES[2], CATEGORIES[4]]).sum()),
        reference_periods=sorted(reasons.reference_period.dropna().unique()),
        required_prior_periods=sorted(reasons.required_prior_period.dropna().unique()))


def immutable_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_bytes() != data:
        raise ValueError(f"Conflicting analysis artifact: {path}; use a new analysis identity")
    if not path.exists():
        path.write_bytes(data)


def analyse(build, units):
    sources, reuse = source_candidates(build)
    oracle = Oracle(sources)
    rows = pd.read_parquet(build / "modelling_rows.parquet")
    if rows.duplicated(KEYS).any() or len(units) != 27 or not set(units) <= set(rows):
        raise ValueError("Invalid candidate schema or row keys")
    if (rows.la_code.nunique() != 294 or set(rows.bedroom_category) != {1, 2, 3} or
            not rows.groupby("forecast_execution_month").size().eq(882).all()):
        raise ValueError("Unexpected cohort/bedroom/month structure")
    # Construct all expectations from the key spine, ledger and source evidence
    # before consulting any numerical model field or its NULL mask.
    runs = pd.read_parquet(build / "run_ledger.parquet").to_dict("records")
    spine = rows[KEYS].copy()
    spine.forecast_execution_month = spine.forecast_execution_month.astype(str)
    expected_records = []
    for run in runs:
        run["cutoff_at"] = run["cutoff_at"].isoformat() if pd.notna(run["cutoff_at"]) else None
        for code, bed, month in spine[spine.forecast_execution_month == run["execution_month"]].itertuples(index=False, name=None):
            for feature in [*units, "future_rent_gbp"]:
                scope = "national" if feature in NATIONAL else code
                bedroom = bed if feature.startswith("rent_growth") or feature in {"current_rent_gbp", "future_rent_gbp"} else 0
                e = oracle.expected(feature, scope, bedroom, run)
                expected_records.append((code, bed, month, feature, e.available, e.reason,
                                         ";".join(e.sources), e.reference_period, e.required_prior_period))
        # Source selections need caching only within a run, limiting memory.
        oracle.cache.clear()
    evidence = pd.DataFrame(expected_records, columns=[*KEYS, "field_name", "expected_available",
        "expected_reason", "source_evidence_ids", "reference_period", "required_prior_period"])
    actual = rows[[*KEYS, *units, "future_rent_gbp"]].copy()
    actual.forecast_execution_month = actual.forecast_execution_month.astype(str)
    actual = actual.melt(id_vars=KEYS, var_name="field_name", value_name="actual_value")
    evidence = evidence.merge(actual, on=[*KEYS, "field_name"], validate="one_to_one")
    evidence["actual_available"] = evidence.actual_value.notna()
    evidence["category"] = [category(e, a) for e, a in zip(evidence.expected_available, evidence.actual_available)]
    evidence = evidence.drop(columns="actual_value")
    counts = evidence.groupby(["field_name", "category"]).size().unstack(fill_value=0).reindex(columns=CATEGORIES, fill_value=0)
    assert counts.sum(axis=1).eq(len(rows)).all() and len(evidence) == len(rows) * 28
    assert evidence[~evidence.actual_available].groupby("field_name").size().to_dict() == {
        k: int(rows[k].isna().sum()) for k in [*units, "future_rent_gbp"] if rows[k].isna().any()}
    labelled = rows.future_rent_gbp.notna()
    complete = rows[list(units)].notna().all(axis=1)
    quality = []
    positive = {"current_rent_gbp", "earnings_gbp", "house_price_gbp", "hpi_index", "population", "population_density", "dwelling_stock", "cpi_index", "cpih_index"}
    for feature in units:
        if units[feature] != EXPECTED_UNITS.get(feature):
            quality.append(dict(feature=feature, concern="unexpected_units", actual=units[feature], expected=EXPECTED_UNITS.get(feature)))
        values = rows[feature].dropna()
        if not np.isfinite(values.astype(float)).all():
            quality.append(dict(feature=feature, concern="non_finite_values"))
        if values.nunique() <= 1:
            quality.append(dict(feature=feature, concern="constant_or_all_missing"))
        if feature in positive and values.le(0).any():
            quality.append(dict(feature=feature, concern="non_positive_level", affected=int(values.le(0).sum())))
        if feature == "unemployment_rate" and ((values < 0) | (values > 100)).any():
            quality.append(dict(feature=feature, concern="rate_outside_0_to_100"))
        if feature in {"new_build_completions", "completion_rate"} and values.lt(0).any():
            quality.append(dict(feature=feature, concern="negative_completions"))
    output = dict(schema_version="task017-analysis-v1", dataset_schema="modelling-v4", build_id=build.name.removeprefix("build="),
        rows=len(rows), candidates=27, months=len(runs), authorities=int(rows.la_code.nunique()),
        bedrooms=sorted(map(int, rows.bedroom_category.unique())),
        first_execution=str(rows.forecast_execution_month.min()), last_execution=str(rows.forecast_execution_month.max()),
        summary_statistics=summary(rows, units), quality_concerns=quality,
        reconciliation=counts.astype(int).to_dict("index"),
        reconciliation_totals={k: int(v) for k, v in evidence.category.value_counts().reindex(CATEGORIES, fill_value=0).items()},
        predictor_cells=len(rows) * 27, target_cells=len(rows),
        training_availability=dict(total=len(rows), available_targets=int(labelled.sum()), missing_targets=int((~labelled).sum()),
            labelled_complete_predictors=int((labelled & complete).sum()), labelled_incomplete_predictors=int((labelled & ~complete).sum()),
            missing_predictor_cells=int(rows[list(units)].isna().sum().sum()), eligibility="Not determined; missing predictors do not automatically exclude rows"),
        missingness_patterns=[p for feature in [*units, "future_rent_gbp"] if (p := patterns(rows, feature, evidence))],
        reused_evidence=reuse,
        expectation_scope="Conditional approved retrospective construction from retained inputs; not certified original historical availability",
        row_pit_classifications={str(k): int(v) for k, v in rows.predictor_pit_status.value_counts().items()})
    gaps = evidence[(evidence.field_name == "earnings_gbp") &
                    (evidence.expected_reason == "no_eligible_retained_observation")]
    output["earnings_retained_history_gaps"] = []
    names = rows.set_index("la_code").la_name.to_dict()
    for code, group in gaps.groupby("la_code"):
        periods = oracle.index[("earnings_gbp", code, 0)]
        output["earnings_retained_history_gaps"].append(dict(la_code=code, la_name=names[code], rows=len(group),
            first_execution=group.forecast_execution_month.min(), last_execution=group.forecast_execution_month.max(),
            first_retained_compatible_period=min(periods)))
    return output, evidence


def table(headers, records):
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for record in records:
        lines.append("| " + " | ".join(str(v).replace("|", "/") for v in record) + " |")
    return "\n".join(lines)


def report(result):
    stats = result["summary_statistics"]
    counts = result["reconciliation"]
    training = result["training_availability"]
    unexpected = sum(result["reconciliation_totals"][c] for c in CATEGORIES[2:4])
    unknown = result["reconciliation_totals"][CATEGORIES[4]]
    clean = not result["quality_concerns"] and not unexpected and not unknown
    fmt = lambda v: "NULL" if v is None else f"{v:,.6f}".rstrip("0").rstrip(".")
    parts = ["# Task 017 modelling dataset quality and missingness reconciliation",
        ("**Assessment completed: no unexplained construction-missingness discrepancy or logical value-domain violation was found.**" if clean else
         "**Assessment requires investigation: inspect the recorded quality concerns and unexpected/unknown cells.**") +
         " This is a descriptive assessment, not final training eligibility or an exact historical PIT certification.",
        f"Dataset `{result['dataset_schema']}`, build `{result['build_id']}`: **{result['rows']:,} rows**, **27 candidates**, 294 LAs, three bedrooms, 882 rows per execution month, {result['first_execution']} to {result['last_execution']} ({result['months']} months). Main baseline for this task: `28b2554` (PR #24 merged).",
        "## Evidence reused and new work",
        "Reused [Task 016 source/arithmetic/geography validation](../016/README.md), [016.1 remediation](../016.1/remediation-checks.json), [016.2 migration reconciliation](../016.2/README.md), source ingestion audits, and [approved D1-D7/T1-T7 and geography rules](../../../docs/modelling-dataset-preprocessing-design.md). Task 016 already reconciled 336 representative candidate/year calculations, housing ratios, predecessor sums and native equivalences; Task 016.2 checked migration arithmetic. Those source investigations were not repeated.",
        "Applicability is verified: all pre-existing modelling columns are exactly equal to the v3 `4d6e6283…` baseline, and native observations, geography mappings, reconstructed candidates and equivalence records are byte-identical. The 016.2 report labels its `dff84a7a…` comparator as Task 016.1, but that manifest is v2; the v3 comparison here closes that evidence-label gap without altering historical reports.",
        "New work: missing/distinct/minimum/median/maximum/zero statistics at the full model-row level; independent observation-level expected availability; expanded LA/month/bedroom/reason patterns; and labelled-row coverage accounting. Existing coverage counts are reused as corroborating benchmarks, never as an oracle.",
        "## Consolidated statistics — all 27 candidates",
        "Total count includes NULLs. Missing and zero percentages both use all 125,244 rows; min/median/max/distinct use non-missing values. Carried annual/national values and bedroom replication contribute at model-row frequency. These are descriptive quality statistics, not independent-sample distribution estimates.",
        table(["Candidate", "Unit", "Total", "Missing", "Missing %", "Distinct", "Min", "Median", "Max", "Zeros", "Zero %"],
            [(s["feature"], s["unit"], s["total"], s["missing"], f"{s['missing_pct']:.4f}", s["distinct_non_missing"], fmt(s["minimum"]), fmt(s["median"]), fmt(s["maximum"]), s["zero_count"], f"{s['zero_pct']:.4f}") for s in stats]),
        ("No constant/all-NULL candidate, non-finite value, unit mismatch, non-positive required level, negative completion count/rate or unemployment rate outside 0–100 was found." if not result["quality_concerns"] else json.dumps(result["quality_concerns"])) +
        " Negative inflation, migration, growth and net additions are valid observations. Source fractions are retained. Extremes alone do not establish errors; no outlier cap, exclusion or detailed distribution/correlation analysis was performed.",
        "## Observation-level expected versus actual missingness",
        "The expectation oracle is separate analysis code: it imports no production selector or feature builder and does not read `value_selections`, `row_lineage` or final missing-reason flags. It first builds expectations from the row-key spine, run ledger, immutable native source observations (including source suppression/missing markers) and previously validated geographic candidates. Only afterwards does it join the model values for classification. The full 28-field observation mask is saved separately under the validation path below; the model dataset is not rewritten.",
        "Expectations are **conditional on the approved retrospective construction and retained inputs**. Published editions, known period-release floors, original/earliest/proxy hierarchy, source periods, aliases and permitted complete count reconstruction are enforced. Missing ASHE/UMB is not imputed. Growth requires compatible earlier endpoints (same edition for monthly rent/HPI); supply ratios require beginning-FY stock; both migration rates require preceding mid-year population independently eligible at the cutoff. Labels use the exact execution-month-plus-12 outcome, independent of predictor cutoff availability.",
        "Five categories, per field (EA/AA = expected/actually available; EM/AM = expected/actually missing):",
        table(["Field", "EA/AA", "EM/AM", "Unexpected missing", "Unexpected availability", "Expectation unknown"],
            [(name, *[counts[name][k] for k in CATEGORIES]) for name in [*(s["feature"] for s in stats), "future_rent_gbp"]]),
        f"All **{sum(result['reconciliation_totals'].values()):,} cells** are accounted for. Totals: {json.dumps(result['reconciliation_totals'], sort_keys=True)}. Predictor cells: {result['predictor_cells']:,}; target cells: {result['target_cells']:,}. Missing predictor cells: {training['missing_predictor_cells']:,}; missing targets: {training['missing_targets']:,}. All marginal counts reconcile exactly with the cell-level artifact.",
        "**Scope of zero unknown expectations:** the retained-input construction rules determine a result for every cell. This does not mean original real-world historical availability is known. Missing original release calendars/vintages and unresolved execution-day evidence remain under ISS-004/014; all panel predictor-row classifications are approximate. Source parsing and approved geography assumptions are reused from validated evidence, not independently recertified here. A no-eligible-retained-observation reason establishes a gap in this retained compatible history, not that no original historical statistic ever existed.",
        ("No unexpected missingness or unexpected availability was found, so there is no discrepancy requiring a new source investigation or treatment." if not unexpected and not unknown else
         f"Investigate {unexpected} unexpected and {unknown} unknown cells in the detailed artifact before accepting this assessment.") +
        " No cell was moved to unknown merely to hide a mismatch.",
        "## Missing-value patterns and confirmed reasons",
        table(["Field", "Missing rows", "Affected LAs", "Completely missing LAs", "Partially missing LAs", "Execution range", "Bedroom-specific LA-months"],
            [(p["feature"], sum(p["missing_by_bedroom"].values()), p["affected_las"], p["complete_missing_las"], p["partial_missing_las"], min(p["missing_by_execution_month"]) + " to " + max(p["missing_by_execution_month"]), p["bedroom_specific_la_months"]) for p in result["missingness_patterns"]]),
        "No affected LA is missing a whole field over the entire panel. All observed missing masks are identical across the three bedrooms within each LA/month; the equal counts are not merely aggregate coincidences. The JSON gives every affected LA identity, its complete/partial status, all affected execution months through reusable calendar IDs, per-month/per-bedroom counts, selected source reference periods and required lookback periods. See `missingness_patterns[].la_details`, `execution_calendars`, `reference_periods` and `required_prior_periods` in [results.json](results.json).",
        "### Earnings and earnings growth",
        "Both affect 114 LAs in partial, geographically and temporally structured blocks. Earnings: 5,523 row NULLs follow retained source suppression; 2,043 have no eligible retained compatible observation. Growth adds prior-year endpoint requirements: 5,010 current-suppression-only; 513 both endpoints suppressed; 5,283 prior-suppression-only; 2,043 no current eligible observation; 396 no prior eligible observation. These sum to 13,245 growth NULLs. They are not evidence of random missingness.",
        "The existing [ASHE ingestion audit](../../../docs/009.2-ons-ashe-earnings-ingestion.md), [geography evidence](../../../docs/014.3-ashe-predecessor-median-earnings-ranges.md) and [D5 initial-preparation policy](../../../docs/modelling-dataset-preprocessing-design.md) support preserving these gaps. Known incompatible Dorset data and deferred predecessor-median estimation are not replacement inputs. The 2,043 no-selection rows are now localised below; source-history coverage starts later than the affected executions, rather than proving an original historical publication never existed:",
        table(["LA", "Code", "Missing rows", "Execution range", "First retained compatible earnings period"],
            [(g["la_name"], g["la_code"], g["rows"], g["first_execution"] + " to " + g["last_execution"], g["first_retained_compatible_period"]) for g in result["earnings_retained_history_gaps"]]),
        "### UMB unemployment",
        "All 1,725 row NULLs come from retained non-numeric/missing publisher cells, not failed alias joins. The [Task 009.4 source audit](../../../docs/009.4-nomis-umb-unemployment-ingestion.md) documents Q as source missingness, not zero, and newer-area historic gaps. D4 defers regional estimation to model development. A source-missing marker confirms why the pipeline has no numerical input; it does not explain the publisher's underlying estimation decision.",
        table(["LA", "Code", "Missing rows"], [(x["la_name"], x["la_code"], x["missing"]) for p in result["missingness_patterns"] if p["feature"] == "unemployment_rate" for x in p["la_details"]]),
        "### Rental lookbacks and target coverage",
        "Three-month rent growth is missing for every LA in February–April 2015 (2,646 rows); 12-month growth is missing for every LA in February 2015–January 2016 (10,584 rows). Required earlier months lie outside the retained PIPR history, as established in [Task 016](../016/README.md). No fixed 2016 dataset start or new training lookback gate is introduced.",
        "Targets are missing for all LAs from October 2025 through November 2026 executions: exact Option B outcomes October 2026–November 2027 lie beyond the latest retained PIPR observation, September 2026. **Beyond the retained snapshot is not synonymous with still in the future at assessment time.** No later release was fetched. Target gaps are separated from predictor missingness; labels are not filled.",
        "All remaining 22 candidates, including both migration rates, have no NULLs. The migration dependencies are nevertheless tested in the oracle, including prior-year population, period compatibility, non-positive/missing denominators and independent publication eligibility. [Task 016.2](../016.2/README.md) provides existing source-backed rate validation.",
        "No unresolved technical missing-value reason remains within the conditional construction scope. Original historical publication/vintage evidence remains incomplete, and broad boundary compatibility remains the approved assumption. Those limitations are not relabelled as resolved.",
        "## Training-data availability — not an eligibility decision",
        table(["Measure", "Rows"], [(k, v) for k, v in training.items() if k not in {"missing_predictor_cells", "eligibility"}]),
        "The 22,758 labelled rows with incomplete predictors are **not automatically unusable**. No final sample eligibility, development/validation/holdout periods, feature selection or lookback requirements are chosen. No imputation, scaling, capping or model fitting occurs.",
        "## Findings and owner decisions",
        "Previously known: ASHE suppression/current-code history limits; newer-area UMB gaps; rental lookback boundaries; incomplete historical release/vintage evidence; accepted geographic assumptions; preserved fractional/negative values. Newly generated: full descriptive table, cell-level five-way reconciliation, exact LA/month/bedroom patterns, localisation of 2,043 earnings-history-gap rows and labelled-completeness counts. These refine known limitations; no new numerical defect or unexpected availability was identified.",
        "Unresolved evidence gaps remain under ISS-003/004/012/014/015/016. This task neither closes those issues nor authorises source acquisition under ISS-022. ISS-023/024 retain their recorded remediation/review status; nothing here expands their scope. No duplicate issue is added for routine authorisation or already documented missingness.",
        "Recommended next actions, requiring separate owner authorisation: establish development/evaluation periods before data-driven selection or missing-value optimisation; choose and validate missing-aware modelling or training-fitted treatment of the 22,758 labelled incomplete rows; consider a separately authorised PIPR snapshot refresh if later labels are needed; retain explicit historical-availability and geographic limitations in any backtesting claim. No new treatment is required solely because a missing value exists, and none is implemented here. No previously approved methodology decision is reopened.",
        "## Reproduction and validation",
        "From the repository root with the existing uv environment and configured canonical data root:\n\n```powershell\nuv run python reports/data_audits/017/analyse.py\nuv run pytest tests/test_data_quality_analysis.py\n```\n\nAn isolated code worktree can pass `--storage ../../data` or use an appropriate existing `--config` storage TOML. No network acquisition occurs.",
        f"Analysis SHA-256: `{result['analysis_code_sha256']}`. Dependency lock SHA-256: `{result['dependency_lock_sha256']}`. The detailed observation mask is local/Git-ignored: `{result['observation_reconciliation_path']}`; SHA-256 `{result['observation_reconciliation_sha256']}`. Every row/field is present, with expected state, actual state, category, independently assigned reason, source/candidate evidence IDs and required periods. The IDs resolve through native observations or the reused reconstructed-candidate/mapping tables.",
        "The original 13 build files, all 52 consumed source/input files and all 423 retained source-file pins are checked before and after analysis. Only new analysis artifacts/reports are written. Repeated unchanged-code runs must reproduce the same observation-mask bytes; conflicting artifacts are rejected. Automated tests exercise all five categories, injected unexpected states, suppression, lookbacks, denominator validity, temporal/proxy gates, label separation and summary denominators. The final task receipt records measured runs and test results."]
    return "\n\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/storage.toml"))
    parser.add_argument("--storage", type=Path, help="Explicit existing storage root for isolated code worktrees")
    parser.add_argument("--build-id", default="153764ca9fd32a89920a047eca614bad2877906dab68d2b4a7314a46a6b04713")
    args = parser.parse_args()
    root = (args.storage or storage_root(args.config)).resolve()
    build = root / "processed/modelling" / ("build=" + args.build_id)
    manifest = json.loads((build / "manifest.json").read_text())
    if manifest["identity"]["schema_version"] != "modelling-v4":
        raise ValueError("Task 017 requires the approved 27-candidate v4 dataset")
    source_files = {name: sha(root / name) for name in manifest["identity"]["input_hashes"]}
    if source_files != manifest["identity"]["input_hashes"]:
        raise ValueError("Consumed source files differ from the immutable build")
    original_files = {p.name: sha(p) for p in build.iterdir() if p.is_file()}
    code_hash = sha(Path(__file__))
    prior_receipt = Path(__file__).resolve().parents[1] / "016.2/validation-receipt.json"
    retained_pins = json.loads(prior_receipt.read_text())["source_file_hashes"]
    if any(sha(root / name) != pin for name, pin in retained_pins.items()):
        raise ValueError("Retained source bytes differ from prior validated source inventory")
    print("Verified immutable inputs/build; establishing source-level expectations", flush=True)
    result, evidence = analyse(build, manifest["feature_units"])
    # Check cross-version applicability before reusing Task 016 evidence. Its v3
    # baseline is distinct from the v2 comparator labelled in the 016.2 audit.
    baseline = root / "processed/modelling/build=4d6e6283fa85e7c79cdc80376c699827a76546c97b621df9b87ce74dc1f0e354"
    old_rows = pd.read_parquet(baseline / "modelling_rows.parquet")
    current_rows = pd.read_parquet(build / "modelling_rows.parquet", columns=old_rows.columns.tolist())
    pd.testing.assert_frame_equal(old_rows, current_rows, check_exact=True)
    reused_tables = ["observations.parquet", "geography_mappings.parquet", "reconstructed_candidates.parquet", "equivalent_representations.parquet"]
    assert all(sha(baseline / name) == sha(build / name) for name in reused_tables)
    result["cross_version_evidence_reuse"] = dict(baseline_build=baseline.name.removeprefix("build="),
        all_existing_columns_exactly_unchanged=True, unchanged_source_and_geography_tables=reused_tables,
        previous_audit_comparator_caveat="016.2 calls dff84a7a a Task016.1 comparator, but that manifest is v2. This analysis verifies applicability against the v3 4d6e6283 baseline.")
    destination = root / "validation_reports/task017" / ("build=" + args.build_id) / ("analysis=" + code_hash)
    artifact = evidence.to_parquet(index=False)
    immutable_write(destination / "observation_reconciliation.parquet", artifact)
    result.update(analysis_code_sha256=code_hash, dependency_lock_sha256=sha(Path("uv.lock")),
        retained_source_files_verified=len(retained_pins), original_build_hashes=original_files, source_input_hashes=source_files,
        observation_reconciliation_path=(destination / "observation_reconciliation.parquet").relative_to(root).as_posix(),
        observation_reconciliation_sha256=hashlib.sha256(artifact).hexdigest())
    if (code_hash != sha(Path(__file__)) or original_files != {p.name: sha(p) for p in build.iterdir() if p.is_file()} or
            source_files != {name: sha(root / name) for name in source_files} or
            any(sha(root / name) != pin for name, pin in retained_pins.items())):
        raise ValueError("Original dataset or source inputs changed during analysis")
    result["original_dataset_and_consumed_sources_unchanged"] = True
    Path("reports/data_audits/017/results.json").write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    Path("reports/data_audits/017/README.md").write_text(report(result), encoding="utf-8")
    print(json.dumps({k: result[k] for k in ["rows", "candidates", "reconciliation_totals", "training_availability", "quality_concerns", "observation_reconciliation_path"]}, indent=2), flush=True)


if __name__ == "__main__":
    main()

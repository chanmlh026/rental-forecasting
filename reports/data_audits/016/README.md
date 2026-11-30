# Task 016 preprocessing execution audit

Status: **PASS WITH CONDITIONS**. The implementation supports all nine approved
source contracts and preserves every agreed candidate column. The available local
inputs do not contain the pinned UMB, population/migration or MHCLG housing
processed bundles. This is not a complete all-source modelling dataset.

The [quality report](data-quality.json) is the persisted build's validation report,
with coverage and earliest/latest non-null execution dates for every candidate.
The [execution receipt](validation-receipt.json) records actual tests, input/output
hash evidence and reproducibility results. [Reconciliations](reconciliations.json)
use a separate read-only script and Decimal arithmetic; they do not constitute an
independent human/external data-integrity review. That review remains outstanding.

## Reproduce

Use `uv run python -m pipelines.preprocess` from repository root with an existing
`configs/storage.toml` pointing at retained ingested data. Source directories are
explicitly pinned in `configs/preprocessing_sources.json`. No network request or
automatic ingestion occurs. Restore missing approved bundles and update snapshot
paths where necessary; do not fabricate replacements. `--require-complete` fails
before publishing if a table/manifest is missing.

```powershell
uv run pytest
uv run python -m pipelines.preprocess
uv run python reports/data_audits/016/reconcile.py --build data/processed/modelling/build=BUILD_HASH --storage data
```

All generated Parquet and native metadata stay in ignored processed storage.
These small reports contain only audit summaries and selected aggregate statistical
reconciliations, not the full modelling panel or private machine paths.

## Coverage and temporal interpretation

There is no fixed 2016 start, growth-completeness filter or shortest-source join.
The default first candidate execution month follows the first complete retained
rent observation period. This is not evidence that PIPR existed or was public then:
earlier values in later editions are expressly retrospective approximations.
Earlier supporting HPI/earnings/rates remain available for candidate calculations.

Missing release/MPC schedules retain NULL cutoff timestamps and unresolved monthly
intervals. Their bounds are not invented actual execution dates. Original edition
dates remain unchanged. Verified dates constrain selections; uncertain later
histories are flagged proxies and cannot become exact PIT claims. Known future
original releases cannot enter an earlier run even as a proxy. Bank Rate effective
events without announcement evidence remain approximate, with no artificial lag.
For unresolved HPI proxies only, the normal two-month expectation is used; actual
verified eligibility takes precedence, so it is not a universal fixed-lag rule.

## Validation coverage

| Design requirements | Executed evidence |
|---|---|
| V1/V2 keys, cohort, Option B | Full 294-reference/882-row integration fixture and real panel structure checks; December rollover fixture |
| V3/V4 timing and numerical vintage | Before/after/unknown original-release and revised-vintage fixtures; actual edition dates retained; uncertain schedules never exact |
| V5/V6 labels and leakage | Independent target lookup; added future original/revision cannot affect earlier verified inputs; missing labels remain NULL |
| V7 geography | A alias fixture, complete/incomplete/duplicate precursor checks and Somerset overlap; modern-code/source identity preserved; Dorset rejected |
| V8/V9 no non-additive imputation | Suppressed ASHE/UMB states preserved; initial averaging methods forbidden; deferred candidate methods remain documented |
| V10/V11/V17 arithmetic, units, periods | Independent numerical expectations for all seven agreed growth/ratios; beginning-FY stock, zero/negative denominator, fractional/negative counts, density and incompatible-index cases |
| V12 audit provenance | Field/selection/native-observation foreign-key validation, dependency lineage and missingness classes |
| V13 historical/production parity | Shared selector/features; explicit identical eligible ledger fixture; production older-rent approval gate |
| V14/V15 repeatability and immutability | Two fixture builds identical, corrupt input rejected and valid output preserved; real input hashes and repeat execution compared |
| V16 delays | Explicit owner authorisation required for production rental fallback; no scheduler or arbitrary age thresholds |

Production-source tests for currently missing UMB/population/housing bundles
cannot be claimed. Their actual schemas have adapters and reproducible native-shape
fixtures, but full-source reconciliation must follow restoration of those inputs.
No PIPR ingestion coverage investigation was repeated; normal modelling structural
validation was performed. No model development or automatic PR merge is included.


## Available-input execution results

The final historical build contains **125,244 rows / 142 months**, February 2015
through November 2026, exactly 882 per month. Fourteen of 25 candidates contain
numeric observations; eleven remain entirely NULL because their three source
bundles are unavailable locally. Target labels exist for 112,896 rows, through
September 2025 executions (targets through September 2026). All retained numerical
historical selections are approximate under the available release/vintage and
schedule evidence; no exact historical PIT reconstruction is certified.

No additive count reconstruction is selected in the available-source execution,
because population/housing count inputs are absent. Forty-two native mapping
records use approved code aliases; the remaining mapped source records are direct.
The corresponding methods and complete/incomplete count arithmetic are fixture-
validated, not claimed independently reconciled against missing production files.

| Candidate | Unit | Non-null rows | First non-null execution | Last non-null execution |
|---|---|---:|---|---|
| bank_rate | % | 125244 | 2015-02-01 | 2026-11-01 |
| btl_rate | % | 125244 | 2015-02-01 | 2026-11-01 |
| completion_rate | % | 0 | NULL | NULL |
| cpi_index | index | 125244 | 2015-02-01 | 2026-11-01 |
| cpi_inflation | % | 125244 | 2015-02-01 | 2026-11-01 |
| cpih_index | index | 125244 | 2015-02-01 | 2026-11-01 |
| cpih_inflation | % | 125244 | 2015-02-01 | 2026-11-01 |
| current_rent_gbp | GBP/month | 125244 | 2015-02-01 | 2026-11-01 |
| dwelling_stock | dwellings | 0 | NULL | NULL |
| earnings_gbp | GBP/year | 117678 | 2015-02-01 | 2026-11-01 |
| earnings_growth | % | 111999 | 2015-02-01 | 2026-11-01 |
| future_rent_gbp | GBP/month | 112896 | 2015-02-01 | 2025-09-01 |
| house_price_gbp | GBP | 125244 | 2015-02-01 | 2026-11-01 |
| hpi_growth_12m | % | 125244 | 2015-02-01 | 2026-11-01 |
| hpi_index | index | 125244 | 2015-02-01 | 2026-11-01 |
| net_additions | dwellings | 0 | NULL | NULL |
| net_additions_rate | % | 0 | NULL | NULL |
| net_internal_migration | persons | 0 | NULL | NULL |
| net_international_migration | persons | 0 | NULL | NULL |
| new_build_completions | dwellings | 0 | NULL | NULL |
| population | persons | 0 | NULL | NULL |
| population_density | persons/km2 | 0 | NULL | NULL |
| population_growth | % | 0 | NULL | NULL |
| rent_growth_12m | % | 114660 | 2016-02-01 | 2026-11-01 |
| rent_growth_3m | % | 122598 | 2015-05-01 | 2026-11-01 |
| unemployment_rate | % | 0 | NULL | NULL |

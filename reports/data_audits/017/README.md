# Task 017 modelling dataset quality and missingness reconciliation

**Assessment completed: no unexplained construction-missingness discrepancy or logical value-domain violation was found.** This is a descriptive assessment, not final training eligibility or an exact historical PIT certification.

Dataset `modelling-v4`, build `153764ca9fd32a89920a047eca614bad2877906dab68d2b4a7314a46a6b04713`: **125,244 rows**, **27 candidates**, 294 LAs, three bedrooms, 882 rows per execution month, 2015-02-01 to 2026-11-01 (142 months). Main baseline for this task: `28b2554` (PR #24 merged).

## Evidence reused and new work

Reused [Task 016 source/arithmetic/geography validation](../016/README.md), [016.1 remediation](../016.1/remediation-checks.json), [016.2 migration reconciliation](../016.2/README.md), source ingestion audits, and [approved D1-D7/T1-T7 and geography rules](../../../docs/modelling-dataset-preprocessing-design.md). Task 016 already reconciled 336 representative candidate/year calculations, housing ratios, predecessor sums and native equivalences; Task 016.2 checked migration arithmetic. Those source investigations were not repeated.

Applicability is verified: all pre-existing modelling columns are exactly equal to the v3 `4d6e6283…` baseline, and native observations, geography mappings, reconstructed candidates and equivalence records are byte-identical. The 016.2 report labels its `dff84a7a…` comparator as Task 016.1, but that manifest is v2; the v3 comparison here closes that evidence-label gap without altering historical reports.

New work: missing/distinct/minimum/median/maximum/zero statistics at the full model-row level; independent observation-level expected availability; expanded LA/month/bedroom/reason patterns; and labelled-row coverage accounting. Existing coverage counts are reused as corroborating benchmarks, never as an oracle.

## Consolidated statistics — all 27 candidates

Total count includes NULLs. Missing and zero percentages both use all 125,244 rows; min/median/max/distinct use non-missing values. Carried annual/national values and bedroom replication contribute at model-row frequency. These are descriptive quality statistics, not independent-sample distribution estimates.

| Candidate | Unit | Total | Missing | Missing % | Distinct | Min | Median | Max | Zeros | Zero % |
|---|---|---|---|---|---|---|---|---|---|---|
| bank_rate | % | 125244 | 0 | 0.0000 | 17 | 0.1 | 0.75 | 5.25 | 0 | 0.0000 |
| btl_rate | % | 125244 | 0 | 0.0000 | 114 | 1.64 | 3.06 | 6.18 | 0 | 0.0000 |
| completion_rate | % | 125244 | 0 | 0.0000 | 3527 | 0 | 0.709852 | 4.04679 | 36 | 0.0287 |
| cpi_index | index | 125244 | 0 | 0.0000 | 109 | 99.3 | 109.1 | 144.9 | 0 | 0.0000 |
| cpi_inflation | % | 125244 | 0 | 0.0000 | 59 | -0.1 | 2.45 | 11.1 | 3528 | 2.8169 |
| cpih_index | index | 125244 | 0 | 0.0000 | 113 | 99.2 | 109.25 | 144.6 | 0 | 0.0000 |
| cpih_inflation | % | 125244 | 0 | 0.0000 | 58 | 0.2 | 2.6 | 9.6 | 0 | 0.0000 |
| current_rent_gbp | GBP/month | 125244 | 0 | 0.0000 | 2681 | 313 | 752 | 4,130 | 0 | 0.0000 |
| dwelling_stock | dwellings | 125244 | 0 | 0.0000 | 3509 | 16,334.7 | 65,403 | 461,530 | 0 | 0.0000 |
| earnings_gbp | GBP/year | 125244 | 7566 | 6.0410 | 3293 | 16,111 | 26,990 | 57,609.8 | 0 | 0.0000 |
| earnings_growth | % | 125244 | 13245 | 10.5754 | 3434 | -18.736836 | 3.503702 | 29.78828 | 72 | 0.0575 |
| house_price_gbp | GBP | 125244 | 0 | 0.0000 | 39763 | 70,528 | 259,793.5 | 1,656,986 | 0 | 0.0000 |
| hpi_growth_12m | % | 125244 | 0 | 0.0000 | 26368 | -21.925134 | 3.585657 | 27.461859 | 888 | 0.7090 |
| hpi_index | index | 125244 | 0 | 0.0000 | 628 | 51.6 | 88 | 119.1 | 0 | 0.0000 |
| net_additions | dwellings | 125244 | 0 | 0.0000 | 2852 | -284.5 | 574 | 5,339.187074 | 0 | 0.0000 |
| net_additions_rate | % | 125244 | 0 | 0.0000 | 3528 | -0.353994 | 0.819973 | 4.612846 | 0 | 0.0000 |
| net_internal_migration | persons | 125244 | 0 | 0.0000 | 2570 | -21,850 | 337 | 10,031 | 36 | 0.0287 |
| net_internal_migration_per_1000 | persons/1000 residents/year | 125244 | 0 | 0.0000 | 3528 | -43.348473 | 2.670753 | 32.027823 | 36 | 0.0287 |
| net_international_migration | persons | 125244 | 0 | 0.0000 | 1849 | -897 | 286 | 24,527 | 144 | 0.1150 |
| net_international_migration_per_1000 | persons/1000 residents/year | 125244 | 0 | 0.0000 | 3525 | -4.023635 | 1.909789 | 47.507668 | 144 | 0.1150 |
| new_build_completions | dwellings | 125244 | 0 | 0.0000 | 1375 | 0 | 494 | 4,684 | 36 | 0.0287 |
| population | persons | 125244 | 0 | 0.0000 | 3496 | 38,294 | 146,620 | 1,183,618 | 0 | 0.0000 |
| population_density | persons/km2 | 125244 | 0 | 0.0000 | 2041 | 47 | 874 | 16,906 | 0 | 0.0000 |
| population_growth | % | 125244 | 0 | 0.0000 | 3528 | -2.407174 | 0.650604 | 4.695737 | 84 | 0.0671 |
| rent_growth_12m | % | 125244 | 10584 | 8.4507 | 44608 | -11.766467 | 3.428571 | 33.415033 | 825 | 0.6587 |
| rent_growth_3m | % | 125244 | 2646 | 2.1127 | 27674 | -10.034208 | 0.808625 | 22.272727 | 5130 | 4.0960 |
| unemployment_rate | % | 125244 | 1725 | 1.3773 | 101 | 1.1 | 3.8 | 12.5 | 0 | 0.0000 |

No constant/all-NULL candidate, non-finite value, unit mismatch, non-positive required level, negative completion count/rate or unemployment rate outside 0–100 was found. Negative inflation, migration, growth and net additions are valid observations. Source fractions are retained. Extremes alone do not establish errors; no outlier cap, exclusion or detailed distribution/correlation analysis was performed.

## Observation-level expected versus actual missingness

The expectation oracle is separate analysis code: it imports no production selector or feature builder and does not read `value_selections`, `row_lineage` or final missing-reason flags. It first builds expectations from the row-key spine, run ledger, immutable native source observations (including source suppression/missing markers) and previously validated geographic candidates. Only afterwards does it join the model values for classification. The full 28-field observation mask is saved separately under the validation path below; the model dataset is not rewritten.

Expectations are **conditional on the approved retrospective construction and retained inputs**. Published editions, known period-release floors, original/earliest/proxy hierarchy, source periods, aliases and permitted complete count reconstruction are enforced. Missing ASHE/UMB is not imputed. Growth requires compatible earlier endpoints (same edition for monthly rent/HPI); supply ratios require beginning-FY stock; both migration rates require preceding mid-year population independently eligible at the cutoff. Labels use the exact execution-month-plus-12 outcome, independent of predictor cutoff availability.

Five categories, per field (EA/AA = expected/actually available; EM/AM = expected/actually missing):

| Field | EA/AA | EM/AM | Unexpected missing | Unexpected availability | Expectation unknown |
|---|---|---|---|---|---|
| bank_rate | 125244 | 0 | 0 | 0 | 0 |
| btl_rate | 125244 | 0 | 0 | 0 | 0 |
| completion_rate | 125244 | 0 | 0 | 0 | 0 |
| cpi_index | 125244 | 0 | 0 | 0 | 0 |
| cpi_inflation | 125244 | 0 | 0 | 0 | 0 |
| cpih_index | 125244 | 0 | 0 | 0 | 0 |
| cpih_inflation | 125244 | 0 | 0 | 0 | 0 |
| current_rent_gbp | 125244 | 0 | 0 | 0 | 0 |
| dwelling_stock | 125244 | 0 | 0 | 0 | 0 |
| earnings_gbp | 117678 | 7566 | 0 | 0 | 0 |
| earnings_growth | 111999 | 13245 | 0 | 0 | 0 |
| house_price_gbp | 125244 | 0 | 0 | 0 | 0 |
| hpi_growth_12m | 125244 | 0 | 0 | 0 | 0 |
| hpi_index | 125244 | 0 | 0 | 0 | 0 |
| net_additions | 125244 | 0 | 0 | 0 | 0 |
| net_additions_rate | 125244 | 0 | 0 | 0 | 0 |
| net_internal_migration | 125244 | 0 | 0 | 0 | 0 |
| net_internal_migration_per_1000 | 125244 | 0 | 0 | 0 | 0 |
| net_international_migration | 125244 | 0 | 0 | 0 | 0 |
| net_international_migration_per_1000 | 125244 | 0 | 0 | 0 | 0 |
| new_build_completions | 125244 | 0 | 0 | 0 | 0 |
| population | 125244 | 0 | 0 | 0 | 0 |
| population_density | 125244 | 0 | 0 | 0 | 0 |
| population_growth | 125244 | 0 | 0 | 0 | 0 |
| rent_growth_12m | 114660 | 10584 | 0 | 0 | 0 |
| rent_growth_3m | 122598 | 2646 | 0 | 0 | 0 |
| unemployment_rate | 123519 | 1725 | 0 | 0 | 0 |
| future_rent_gbp | 112896 | 12348 | 0 | 0 | 0 |

All **3,506,832 cells** are accounted for. Totals: {"expectation_unknown": 0, "expected_available_actually_available": 3458718, "expected_missing_actually_missing": 48114, "unexpected_availability": 0, "unexpected_missing": 0}. Predictor cells: 3,381,588; target cells: 125,244. Missing predictor cells: 35,766; missing targets: 12,348. All marginal counts reconcile exactly with the cell-level artifact.

**Scope of zero unknown expectations:** the retained-input construction rules determine a result for every cell. This does not mean original real-world historical availability is known. Missing original release calendars/vintages and unresolved execution-day evidence remain under ISS-004/014; all panel predictor-row classifications are approximate. Source parsing and approved geography assumptions are reused from validated evidence, not independently recertified here. A no-eligible-retained-observation reason establishes a gap in this retained compatible history, not that no original historical statistic ever existed.

No unexpected missingness or unexpected availability was found, so there is no discrepancy requiring a new source investigation or treatment. No cell was moved to unknown merely to hide a mismatch.

## Missing-value patterns and confirmed reasons

| Field | Missing rows | Affected LAs | Completely missing LAs | Partially missing LAs | Execution range | Bedroom-specific LA-months |
|---|---|---|---|---|---|---|
| earnings_gbp | 7566 | 114 | 0 | 114 | 2015-02-01 to 2026-11-01 | 0 |
| earnings_growth | 13245 | 114 | 0 | 114 | 2015-02-01 to 2026-11-01 | 0 |
| rent_growth_12m | 10584 | 294 | 0 | 294 | 2015-02-01 to 2016-01-01 | 0 |
| rent_growth_3m | 2646 | 294 | 0 | 294 | 2015-02-01 to 2015-04-01 | 0 |
| unemployment_rate | 1725 | 7 | 0 | 7 | 2015-02-01 to 2024-06-01 | 0 |
| future_rent_gbp | 12348 | 294 | 0 | 294 | 2025-10-01 to 2026-11-01 | 0 |

No affected LA is missing a whole field over the entire panel. All observed missing masks are identical across the three bedrooms within each LA/month; the equal counts are not merely aggregate coincidences. The JSON gives every affected LA identity, its complete/partial status, all affected execution months through reusable calendar IDs, per-month/per-bedroom counts, selected source reference periods and required lookback periods. See `missingness_patterns[].la_details`, `execution_calendars`, `reference_periods` and `required_prior_periods` in [results.json](results.json).

### Earnings and earnings growth

Both affect 114 LAs in partial, geographically and temporally structured blocks. Earnings: 5,523 row NULLs follow retained source suppression; 2,043 have no eligible retained compatible observation. Growth adds prior-year endpoint requirements: 5,010 current-suppression-only; 513 both endpoints suppressed; 5,283 prior-suppression-only; 2,043 no current eligible observation; 396 no prior eligible observation. These sum to 13,245 growth NULLs. They are not evidence of random missingness.

The existing [ASHE ingestion audit](../../../docs/009.2-ons-ashe-earnings-ingestion.md), [geography evidence](../../../docs/014.3-ashe-predecessor-median-earnings-ranges.md) and [D5 initial-preparation policy](../../../docs/modelling-dataset-preprocessing-design.md) support preserving these gaps. Known incompatible Dorset data and deferred predecessor-median estimation are not replacement inputs. The 2,043 no-selection rows are now localised below; source-history coverage starts later than the affected executions, rather than proving an original historical publication never existed:

| LA | Code | Missing rows | Execution range | First retained compatible earnings period |
|---|---|---|---|---|
| Bournemouth, Christchurch and Poole | E06000058 | 117 | 2015-02-01 to 2018-04-01 | 2018-04-05 |
| Dorset | E06000059 | 117 | 2015-02-01 to 2018-04-01 | 2018-04-05 |
| Buckinghamshire | E06000060 | 153 | 2015-02-01 to 2019-04-01 | 2019-04-05 |
| North Northamptonshire | E06000061 | 189 | 2015-02-01 to 2020-04-01 | 2020-04-05 |
| West Northamptonshire | E06000062 | 189 | 2015-02-01 to 2020-04-01 | 2020-04-05 |
| Cumberland | E06000063 | 261 | 2015-02-01 to 2022-04-01 | 2022-04-05 |
| Westmorland and Furness | E06000064 | 261 | 2015-02-01 to 2022-04-01 | 2022-04-05 |
| North Yorkshire | E06000065 | 261 | 2015-02-01 to 2022-04-01 | 2022-04-05 |
| Somerset | E06000066 | 261 | 2015-02-01 to 2022-04-01 | 2022-04-05 |
| East Suffolk | E07000244 | 117 | 2015-02-01 to 2018-04-01 | 2018-04-05 |
| West Suffolk | E07000245 | 117 | 2015-02-01 to 2018-04-01 | 2018-04-05 |

### UMB unemployment

All 1,725 row NULLs come from retained non-numeric/missing publisher cells, not failed alias joins. The [Task 009.4 source audit](../../../docs/009.4-nomis-umb-unemployment-ingestion.md) documents Q as source missingness, not zero, and newer-area historic gaps. D4 defers regional estimation to model development. A source-missing marker confirms why the pipeline has no numerical input; it does not explain the publisher's underlying estimation decision.

| LA | Code | Missing rows |
|---|---|---|
| Buckinghamshire | E06000060 | 42 |
| North Northamptonshire | E06000061 | 339 |
| West Northamptonshire | E06000062 | 204 |
| Cumberland | E06000063 | 285 |
| Westmorland and Furness | E06000064 | 285 |
| North Yorkshire | E06000065 | 285 |
| Somerset | E06000066 | 285 |

### Rental lookbacks and target coverage

Three-month rent growth is missing for every LA in February–April 2015 (2,646 rows); 12-month growth is missing for every LA in February 2015–January 2016 (10,584 rows). Required earlier months lie outside the retained PIPR history, as established in [Task 016](../016/README.md). No fixed 2016 dataset start or new training lookback gate is introduced.

Targets are missing for all LAs from October 2025 through November 2026 executions: exact Option B outcomes October 2026–November 2027 lie beyond the latest retained PIPR observation, September 2026. **Beyond the retained snapshot is not synonymous with still in the future at assessment time.** No later release was fetched. Target gaps are separated from predictor missingness; labels are not filled.

All remaining 22 candidates, including both migration rates, have no NULLs. The migration dependencies are nevertheless tested in the oracle, including prior-year population, period compatibility, non-positive/missing denominators and independent publication eligibility. [Task 016.2](../016.2/README.md) provides existing source-backed rate validation.

No unresolved technical missing-value reason remains within the conditional construction scope. Original historical publication/vintage evidence remains incomplete, and broad boundary compatibility remains the approved assumption. Those limitations are not relabelled as resolved.

## Training-data availability — not an eligibility decision

| Measure | Rows |
|---|---|
| total | 125244 |
| available_targets | 112896 |
| missing_targets | 12348 |
| labelled_complete_predictors | 90138 |
| labelled_incomplete_predictors | 22758 |

The 22,758 labelled rows with incomplete predictors are **not automatically unusable**. No final sample eligibility, development/validation/holdout periods, feature selection or lookback requirements are chosen. No imputation, scaling, capping or model fitting occurs.

## Findings and owner decisions

Previously known: ASHE suppression/current-code history limits; newer-area UMB gaps; rental lookback boundaries; incomplete historical release/vintage evidence; accepted geographic assumptions; preserved fractional/negative values. Newly generated: full descriptive table, cell-level five-way reconciliation, exact LA/month/bedroom patterns, localisation of 2,043 earnings-history-gap rows and labelled-completeness counts. These refine known limitations; no new numerical defect or unexpected availability was identified.

Unresolved evidence gaps remain under ISS-003/004/012/014/015/016. This task neither closes those issues nor authorises source acquisition under ISS-022. ISS-023/024 retain their recorded remediation/review status; nothing here expands their scope. No duplicate issue is added for routine authorisation or already documented missingness.

Recommended next actions, requiring separate owner authorisation: establish development/evaluation periods before data-driven selection or missing-value optimisation; choose and validate missing-aware modelling or training-fitted treatment of the 22,758 labelled incomplete rows; consider a separately authorised PIPR snapshot refresh if later labels are needed; retain explicit historical-availability and geographic limitations in any backtesting claim. No new treatment is required solely because a missing value exists, and none is implemented here. No previously approved methodology decision is reopened.

## Reproduction and validation

From the repository root with the existing uv environment and configured canonical data root:

```powershell
uv run python reports/data_audits/017/analyse.py
uv run pytest tests/test_data_quality_analysis.py
```

An isolated code worktree can pass `--storage ../../data` or use an appropriate existing `--config` storage TOML. No network acquisition occurs.

Analysis SHA-256: `a718b3cd912d4d37a50b11fa4cb0759813443ffc0ec7a734600b97dfbda267cf`. Dependency lock SHA-256: `234912334d25f561138c89ddc191f6750fa5b7242fe72e5eac3666d473c3e8a3`. The detailed observation mask is local/Git-ignored: `validation_reports/task017/build=153764ca9fd32a89920a047eca614bad2877906dab68d2b4a7314a46a6b04713/analysis=a718b3cd912d4d37a50b11fa4cb0759813443ffc0ec7a734600b97dfbda267cf/observation_reconciliation.parquet`; SHA-256 `2dd9bc0c533d47515560a39aa14ff20d192e68498b80632deeaf5eaeb64c3de8`. Every row/field is present, with expected state, actual state, category, independently assigned reason, source/candidate evidence IDs and required periods. The IDs resolve through native observations or the reused reconstructed-candidate/mapping tables.

The original 13 build files, all 52 consumed source/input files and all 423 retained source-file pins are checked before and after analysis. Only new analysis artifacts/reports are written. Repeated unchanged-code runs must reproduce the same observation-mask bytes; conflicting artifacts are rejected. Automated tests exercise all five categories, injected unexpected states, suppression, lookbacks, denominator validity, temporal/proxy gates, label separation and summary denominators. The final task receipt records measured runs and test results.

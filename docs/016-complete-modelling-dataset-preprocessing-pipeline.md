# 016. Implement the Complete Modelling Dataset Preprocessing Pipeline

## 1. Objective

Implement a production-ready, reproducible preprocessing pipeline that combines all approved ingested datasets into one comprehensive UK rental forecasting modelling dataset.

The objective of this development phase is **data preparation, not model feature selection**.

The resulting dataset must contain all approved original measures and agreed derived candidate features, preserving historical coverage, missing values and source provenance.

This task includes implementation, execution, automated testing, data-quality assessment and validation.

Work from the latest `main`, including merged PR #22.

Follow:

- `AGENTS.md`
- `docs/ENGINEERING_STANDARDS.md`
- `docs/data-architecture-and-dictionary.md`
- `docs/modelling-dataset-preprocessing-design.md`
- Relevant development journals, issue records and approved methodology decisions.

**This is one integrated implementation task.** Codex may organise development and testing into internal stages without creating unnecessary intermediate PRs or requesting approval for routine engineering decisions.

Do not alter approved methodology without owner approval.

## 2. Modelling Dataset Structure

Construct the modelling dataset at the following logical grain:

**Local Authority × bedroom category × forecast execution month**

Requirements:

- 294 approved English Local Authorities.
- Bedroom categories 1, 2 and 3.
- Exactly 882 rows per included forecast execution month.
- Preserve the approved Option B forecasting horizon.
- Include original numerical measures and all agreed derived candidate variables.
- Preserve missing values and historical uncertainty.
- Include future rental targets where those outcomes are available.

For each execution month:

`target_month = forecast_execution_month + 12 calendar months`

The target month must never depend on the latest available rental observation.

### Historical coverage — Important owner clarification

**Do not impose a fixed modelling dataset start date, including January 2016.**

Construct the historical dataset using the earliest forecast execution months supportable by the approved source data and temporal-alignment methodology.

Preserve historical observations even where some candidate features are not yet available.

For example:

- A 12-month growth rate requires two compatible observations separated by 12 months.
- A 3-month growth rate requires two compatible observations separated by 3 months.
- Earlier modelling rows must not be discarded merely because these growth rates are NULL.
- If a feature is subsequently excluded during model development, earlier observations may become eligible for training.

Distinguish the earliest source observation month from the earliest supportable historical forecast execution month.

Do not manufacture historical forecast cutoffs or claim that a retrospective observation was available before its publication.

**The final training start date and training-sample eligibility will be decided during model development**, based on selected predictors, availability and validation requirements.

Report the earliest available historical date for each candidate variable and the overall dataset coverage.

Retain sufficient earlier supporting source observations to calculate eligible lagged and growth features.

Do not automatically constrain the dataset to the date range of the shortest available predictor series.

## 3. Approved Source Integration

Integrate all approved initial-model data sources:

- ONS PIPR monthly rental prices.
- ONS CPI and CPIH.
- Bank of England Bank Rate.
- Bank of England IUMZID4 BTL mortgage rates.
- UK House Price Index.
- ASHE median earnings.
- Nomis UMB unemployment.
- Population and population density.
- Net internal and international migration.
- MHCLG total dwelling stock.
- MHCLG new-build completions and net additional dwellings.

Use existing ingestion outputs and their documented data contracts.

Inspect actual implemented source schemas, manifests, quality flags and edition metadata before constructing adapters.

Do not assume all ingestion outputs have identical structures.

Do not modify ingested datasets or silently substitute unavailable sources.

Retain the approved exclusions and deferrals:

- Household growth.
- Student population share.
- Residential planning application counts.
- Residential planning-permission units, deferred to a future phase.

## 4. Comprehensive Candidate Variables

Include both original numerical measures and all approved derived candidate variables.

**Do not perform final feature selection during preprocessing.**

### 4.1 Rental prices

Include:

- Latest eligible monthly rent.
- Three-month rental growth.
- Twelve-month rental growth.

Calculate growth using compatible observations for the same Local Authority and bedroom category.

Use the latest eligible rental observation as the current-period endpoint, with historical endpoint selection respecting publication and vintage eligibility.

Do not substitute future information for missing historical values.

### 4.2 Inflation and interest rates

Include:

- CPI inflation.
- CPIH inflation.
- Approved CPI/CPIH underlying indices.
- Bank Rate.
- IUMZID4 BTL mortgage rate.

Preserve source-defined units and publication periods.

### 4.3 Earnings and unemployment

Include:

- ASHE median annual earnings.
- Annual earnings growth.
- Nomis UMB unemployment rate.

Preserve the approved ASHE and UMB definitions.

Do not perform non-additive missing-value imputation during this task.

### 4.4 House prices

Include:

- Average house price.
- HPI index.
- Twelve-month house price growth.

Retain underlying price and index values.

Ensure growth-rate endpoints use compatible index definitions and historically eligible observations.

### 4.5 Population and migration

Include:

- Total population.
- Annual population growth.
- Population density.
- Net internal migration.
- Net international migration.

Preserve applicable source reference periods and geographical definitions.

### 4.6 Housing supply

Include:

- Total dwelling stock.
- Annual new-build completions.
- Annual net additional dwellings.
- New-build completion rate (%).
- Net additions rate (%).

Both ratios must be expressed as percentages.

**New-build completion rate:**

`100 × annual new-build completions / compatible beginning-of-financial-year dwelling stock`

**Net additions rate:**

`100 × annual net additional dwellings / compatible beginning-of-financial-year dwelling stock`

The denominator must be the geographically compatible dwelling stock at 31 March immediately preceding the relevant financial year.

Do not substitute end-of-year stock, average stock or an unrelated latest available stock observation.

Both numerator and denominator must satisfy historical availability requirements before the ratio is considered eligible.

Preserve original numerical precision, including fractional dwelling counts and valid negative net additions.

### 4.7 Derived-feature general requirements

For every growth rate or ratio:

- Validate unit and geographical compatibility.
- Validate observation-period compatibility.
- Apply approved temporal and vintage-selection rules.
- Preserve source input references.
- Record transformation methodology and provenance.
- Prevent division by zero and invalid arithmetic.
- Preserve NULL where required inputs are unavailable.
- Do not introduce future-information leakage.

Preserve all underlying numerical measures.

The final decision about which original or derived features should enter an ML model belongs to model development.

## 5. Temporal Alignment and Historical Vintage Selection

Implement the approved T1–T7 and D1–D7 decisions, including Task 015.1 refinements.

### 5.1 Historical forecast execution

Reconstruct historical monthly forecast cutoffs after relevant scheduled official data releases and MPC announcements, within the execution month.

Use verified release dates and historical availability evidence wherever possible.

Where historical information is incomplete:

- Preserve the uncertainty.
- Apply previously authorised retrospective approximation policies.
- Do not invent exact publication timestamps.
- Do not label an approximate reconstruction as exact point-in-time data.

The absence of precise historical release evidence must not automatically lead to discarding all otherwise useful historical modelling observations.

### 5.2 Observation selection

For each source, select the latest eligible observation period at the historical forecast cutoff.

Respect:

- Monthly, quarterly and annual reporting frequencies.
- Financial-year and rolling-period definitions.
- Official publication dates where available.
- Ordinary publication lags without turning them into universal fixed rules.
- Approved source-specific exceptions.

Preserve actual observation reference periods, numerical editions and availability evidence.

### 5.3 Historical numerical vintages

Apply the approved hierarchy:

1. Original first-release value where identifiable.
2. Earliest identifiable retained version otherwise.
3. Explicitly flagged retrospective approximation where necessary.

Never silently backdate later releases.

Preserve the specific approved IUMZID4 numerical-vintage policy.

A later historical archive must not be represented as genuine historical availability without supporting evidence.

### 5.4 Bank Rate

Apply the approved same-month treatment.

Historical forecasts should be reconstructed after the relevant scheduled MPC announcement where applicable.

Use only rates already announced and effective by the selected forecast cutoff.

Do not introduce an artificial monthly lag.

### 5.5 Target selection

Select PIPR target values independently from predictor construction.

For primary historical evaluation targets:

1. Prefer the original first-published value.
2. Otherwise use the earliest identifiable retained version.
3. Flag retrospective approximations.

Do not forward-fill missing target labels.

Do not allow future target availability to influence predictor values.

## 6. Geographical Harmonisation

Implement the approved geography methodology.

Requirements:

- Use the pinned 294-LA reference.
- Apply Decision A for Barnsley and Sheffield.
- Apply approved Decision B1 mappings.
- Preserve Issue E's code-based HPI matching.
- Respect the approved modern-code compatibility assumption.
- Preserve original geographic identifiers and source vintages.
- Reject known incompatible Dorset ASHE observations.
- Prevent duplicate and invalid many-to-many joins.

### Additive reconstruction

Where explicitly authorised and compatible, reconstruct additive historical measures by summing complete, non-overlapping predecessor observations.

Examples may include:

- Total population, where source geography and temporal contracts support aggregation.
- Dwelling stock.
- New-build completions.
- Net additional dwellings.

Validate geographical coverage, predecessor membership, observation periods and numerical compatibility.

Do not aggregate incomplete or overlapping predecessor sets.

Preserve original precision and transformation lineage.

Do not apply these additive methods to medians, rates or other non-additive statistics.

## 7. Missing Values

Apply the owner's approved D2, D4 and D5 decisions.

### During initial data preparation

- Preserve missing numerical observations as NULL.
- Retain all expected LA-bedroom-month rows.
- Do not automatically remove observations with missing predictors.
- Perform authorised additive geographical reconstruction.
- Do not perform ASHE predecessor-median averaging.
- Do not perform UMB regional-average unemployment imputation.
- Do not introduce new missing-value estimation methods.

The previously approved ASHE and unemployment approximation approaches remain documented for possible application during model development.

Distinguish missingness caused by:

- Source absence.
- Publication not yet available.
- Suppressed or non-numeric observations.
- Incompatible geography.
- Insufficient historical observations for a derived feature.
- Historical publication uncertainty.

### Historical rental completeness

Our historical PIPR coverage has already been validated.

Do not repeat the completed ingestion investigation without new contradictory evidence.

Normal structural validation of the modelling dataset is still required.

### Future production fallback

When an expected ONS rental publication is delayed:

- Report the delay.
- Do not automatically substitute a previous rental observation as an exceptional production fallback.
- Allow the project owner to decide whether to wait or authorise use of the previous available value.

Similarly, report exceptional delays or unusually old predictor observations for owner review.

Do not introduce arbitrary maximum-age thresholds.

This task does not implement production scheduling.

## 8. Dataset Contracts and Provenance

Follow the approved Task 015 dataset design, including:

- A comprehensive modelling-row table.
- A versioned forecast-cutoff ledger.
- Source-edition metadata.
- Native observation references.
- Geographical mapping records.
- Value-selection and transformation lineage.
- Dataset build manifest.
- Data-quality validation report.

Every model-ready numerical field must have traceable source provenance.

Maintain a clear distinction between:

- Verified historical availability.
- Earliest retained editions.
- Retrospective approximations.
- Missing and unresolved observations.

Use deterministic, versioned processing with immutable source inputs.

Maintain consistency between historical dataset construction and future production feature computation.

Do not automatically include audit metadata, missingness indicators or predictor-age variables as ML predictors.

## 9. Implementation Architecture

Use existing repository conventions and dependencies.

Prefer simple, maintainable modules with well-defined responsibilities.

Codex may implement the pipeline through internal stages:

1. Source adapters and contracts.
2. Geographical harmonisation.
3. Temporal and vintage selection.
4. Additive reconstruction and approved derived-feature calculations.
5. Comprehensive dataset assembly.
6. Provenance and audit generation.
7. Automated testing and reconciliation.

These are internal engineering stages, not separate owner-approval checkpoints.

**Produce one integrated preprocessing pipeline that processes all approved available sources in a reproducible execution.**

Do not introduce unnecessary frameworks, services, dependencies or infrastructure.

Do not implement ML training, final feature selection or GCP deployment.

## 10. Pipeline Execution

Execute the complete pipeline against the approved ingested datasets available in the project environment.

The resulting dataset should contain:

- All supportable historical forecast execution months.
- All 294 approved Local Authorities.
- Three bedroom categories.
- All agreed candidate variables.
- Appropriate NULL values where historical data are not available.
- Historical target values where the target month has been observed.
- Complete lineage and data-quality metadata.

**Do not truncate the dataset to January 2016 or to the earliest common non-null date across predictors.**

If the pipeline supports an explicitly configured execution window for operational purposes, its default historical build must preserve the maximum supportable range and must not use a fixed 2016 start.

If required local source data are unavailable:

- Identify the exact missing inputs.
- Validate the implementation using approved reproducible fixtures.
- Do not fabricate source observations.
- Do not claim that a complete modelling dataset has been generated.

Provide reproducible instructions to execute the full build when the required inputs are available.

## 11. Testing and Validation

Implement and execute the relevant validation requirements V1–V17 from the latest approved preprocessing specification, adjusted for the owner's historical-coverage clarification.

### Dataset structure

Verify:

- Exactly 882 unique LA-bedroom rows per included execution month.
- Correct approved geography and bedroom categories.
- No duplicate primary keys.
- Correct Option B target-month calculation.
- Correct handling of calendar-year boundaries.

### Historical coverage

Verify:

- No arbitrary 2016 starting-date restriction.
- Earlier eligible modelling observations are retained.
- Growth-rate values become available only when the necessary historical endpoints exist and are eligible.
- Missing growth features do not cause entire rows to be discarded.
- The earliest non-null date of each candidate variable is correctly reported.

### Temporal integrity

Verify:

- Publication eligibility.
- Numerical-vintage selection.
- Bank Rate alignment.
- Correct monthly, quarterly and annual reference periods.
- No future-information leakage.
- Separation between predictors and future targets.

### Geographical integrity

Verify:

- Approved mappings.
- Original geography preservation.
- Valid additive predecessor reconstruction.
- No overlapping or duplicate contributors.
- Known Dorset ASHE incompatibility handling.

### Derived-feature calculations

Independently reconcile:

- Three-month rental growth.
- Twelve-month rental growth.
- Annual earnings growth.
- Annual population growth.
- Twelve-month HPI growth.
- New-build completion percentage.
- Net additions percentage.

Check denominator selection, units, historical eligibility and numerical precision.

### Missing values and provenance

Verify:

- Missingness classifications.
- Original numerical precision preservation.
- No ASHE predecessor-median approximation.
- No UMB regional-average imputation.
- Complete traceability of derived calculations.
- Retrospective approximations are not labelled as exact historical data.

### Reproducibility

Verify:

- Source input immutability.
- Deterministic processing.
- Stable dataset schema.
- Repeatable output values.
- Appropriate behaviour after validation failure.
- Consistent historical and production feature-construction logic.

Use independently calculated expected results or separate reconciliation fixtures for critical transformations.

Do not rely solely on tests that call the same production calculations being tested.

## 12. Data-Quality Reporting

Generate a concise but comprehensive audit report containing:

- Total dataset rows.
- First and last forecast execution months.
- Number of execution months.
- LA and bedroom coverage.
- All candidate feature names and units.
- Non-null and missing counts by feature.
- Earliest and latest non-null dates by feature.
- Missingness by year.
- Derived-feature coverage.
- Historical vintage and availability classifications.
- Geographical reconstruction counts.
- Rejected incompatible observations.
- Historical target coverage.
- Relevant validation failures or unresolved limitations.

Provide sample reconciliations between source observations and processed numerical results.

The audit should help the owner assess dataset readiness before EDA and model development.

Do not treat feature missingness alone as justification to remove historical rows.

## 13. Deliverables

Produce:

1. Complete preprocessing pipeline implementation.
2. Reproducible execution interface.
3. Comprehensive modelling dataset where approved source inputs are available.
4. Dataset schema and build manifest.
5. Historical provenance and transformation lineage.
6. Automated tests covering the approved contracts.
7. Independent numerical reconciliation evidence.
8. Data-quality and historical-coverage audit report.
9. Updated relevant documentation, Issue Register and Phase 2 journal.
10. Archived task prompt, execution receipt and measured task duration.

Keep generated datasets in approved processed-data storage, respecting Git exclusions.

Do not commit large generated datasets or modify original ingested files.

## 14. Acceptance Criteria

Task 016 can achieve PASS only when:

1. All available approved initial-model sources are correctly integrated.
2. Every agreed original and derived candidate variable is represented.
3. The historical modelling dataset preserves the maximum supportable execution-month coverage rather than imposing a fixed 2016 start.
4. Exactly 882 LA-bedroom records exist for each included month.
5. Option B target alignment is correct.
6. Geographic transformations follow approved decisions.
7. Historical availability and numerical-vintage handling follow approved methodology.
8. No unauthorised non-additive imputation is performed.
9. Growth rates and housing-supply percentages are correctly calculated.
10. Original source data and numerical precision are preserved.
11. Missing values and historical approximations are accurately classified.
12. Relevant automated tests and independent reconciliation checks pass.
13. The complete dataset is generated and validated against the available approved source inputs.
14. Reproducibility and source immutability are demonstrated.

Do not claim complete PASS where required input datasets are unavailable, essential source integration is incomplete or material validation remains unresolved.

Report PASS WITH CONDITIONS, BLOCKED or FAIL as appropriate.

## 15. Constraints

- No changes to approved methodology without owner approval.
- No repeated ingestion research without new contradictory evidence.
- No ASHE or UMB missing-value imputation.
- No final predictor selection.
- No automatic sample exclusion based on predictor completeness.
- No arbitrary historical starting-date restriction.
- No ML training.
- No production scheduler.
- No GCP deployment.
- No changes to immutable ingested source data.
- No automatic PR merge.

Resolve routine engineering decisions independently.

Escalate material methodological contradictions and unresolved dependencies requiring owner approval.

## 16. Final Report

Report:

- PASS / PASS WITH CONDITIONS / BLOCKED / FAIL.
- Implementation summary.
- Dataset location and schema.
- Actual first and last historical execution months.
- Total rows and months.
- Candidate-feature completeness summary.
- Earliest available date by feature.
- Historical temporal-alignment findings.
- Geographical reconstruction results.
- Test results and independent reconciliation evidence.
- Outstanding issues and limitations.
- Branch, commit and PR link.
- Measured task duration in minutes.

Update the project documentation to remove the previous provisional January 2016 modelling-start assumption. Preserve the original historical decision records and identify this clarification as the latest approved policy.

Create **one focused implementation PR** against `main`.

**Do not merge automatically.**

## 17. Implementation Review

Following completion, the project owner will review the delivered modelling dataset and validation evidence before authorising model development.

An independent data-integrity review should validate the actual transformation results, historical information availability and geographical correctness.

Codex must not claim independent validation unless such a review has actually been performed.

## Execution receipt - 30 November 2026

**PASS WITH CONDITIONS; implementation and available-source execution completed.**
No complete all-source historical dataset or exact historical PIT reconstruction
is claimed. Required local UMB, population/migration and MHCLG housing bundles
are absent; their adapters/calculations are validated with reproducible fixtures.

- Baseline: latest main `4e5cdaca322716bb1580aa0eb00d84fa10bbb7dc`, merged PR #22.
  Existing dirty outer checkout preserved through isolated implementation branch.
- Implemented source-specific adapters, explicit source inventory, A/B1 mappings,
  complete compatible additive reconstruction, temporal/vintage selection, all 25
  approved candidates, independent label path, shared audit lineage, immutable
  build publication and data-quality reporting. No non-additive ASHE/UMB imputation,
  final ML predictor/sample selection, training, scheduler, deployment or source
  acquisition/modification. Both supply ratios are percentages, without rounding.
- Default historical range has no fixed 2016 start and is not truncated by the
  shortest source: first candidate execution follows the first retained rent
  observation period; last uses the latest evidenced approved source-edition month.
  These are supportable approximate historical rows, not invented actual forecasts.
  Unknown schedules have NULL timestamps and unresolved intervals; known release
  dates constrain interval bounds without supplying fabricated exact execution days.
- Final dataset: `data/processed/modelling/build=817498e28db4c7dedd321ba9540b6392fb6fa3cce5b2fb6867f92cadf284e4fa/`.
  125,244 rows, 142 months, February 2015-November 2026; exactly 882 LA-bedroom
  rows per month. The Parquet row schema, feature units and input/config/code
  hashes are in manifest.json; normalised provenance and validation.json coexist.
  Generated datasets remain ignored by Git. Superseded development trial builds
  are not the final reported build; one trial was stopped before publication
  while the end-bound/schema correction was completed.
- Coverage: 14 of 25 candidates have numerical values; 11 entirely NULL because
  their three source bundles are unavailable. Earliest available executions are
  February 2015 for those available levels, earnings growth and HPI growth;
  May 2015 for rent growth 3m; February 2016 for rent growth 12m. Full per-feature
  first/last/non-null/yearly missingness is in [audit](../reports/data_audits/016/README.md)
  and [quality JSON](../reports/data_audits/016/data-quality.json). 112,896 future
  rental labels exist, through September 2025 executions/September 2026 targets.
- Missing paths: `processed/nomis_umb/snapshot=2026-11-22-task009-4/`,
  `processed/ons_population/snapshot=2026-11-22-task010/`,
  `processed/mhclg_housing/snapshot=2026-11-22-task011/` require their pinned
  observations.parquet and manifest.json. Restore approved retained inputs or
  configure their actual paths, then rerun; --require-complete fails when missing.
- Temporal findings: actual later edition dates preserved, no backdating. Available
  numerical selections are approximate under incomplete original-vintage and
  release/MPC evidence; no exact PIT certification. Bank Rate same-month treatment
  retained, with announcement uncertainty flagged. Training eligibility remains
  deferred. Production delayed-rent fallback requires explicit owner approval.
- Geography: 42 native mapping records use approved aliases; remaining mapped
  native records direct. No additive reconstruction is selected in this local
  execution because the relevant count sources are absent; complete/incomplete
  and overlapping rosters, population contracts and arithmetic fixture-tested.
  Dorset rejection gate fixture-tested; no assumption that contradictory evidence
  is resolved because the retained original ASHE has no such candidate.
- Validation: **377 tests passed in 48.40 seconds** via uv, including all nine
  source schemas and independently specified expected arithmetic for all seven
  derived candidates. **15 actual persisted numerical/source samples** pass a
  separate source-endpoint/Decimal reconciliation. A full repeated calculation
  reproduced the same build ID and **11 byte-identical outputs**; **29 pinned
  input files unchanged**, executed source-code hashes verified. Prompt/CSV,
  historical records/issue statuses, links, scope, disclosure review and whitespace
  checks passed. [Evidence](../reports/data_audits/016/validation-receipt.json),
  [reconciliations](../reports/data_audits/016/reconciliations.json).
  No independent human/external data-integrity review performed; still required.
- Updated README/current specification/dictionary to supersede provisional 2016
  while preserving original historical decisions. Issue dependencies updated:
  ISS-003/004/009/012/015/016 with relevant other Open evidence duties retained;
  no new or resolved issue and all 22 statuses preserved. ISS-010/017 Deferred;
  ISS-022 acquisition and ISS-020 historical exposure scope unchanged.
- Branch `feature/016-preprocessing`; substantive commit
  `70ab2ab5649a6743bb190ca6200e869c5f2164e0`. [PR #23](https://github.com/chanmlh026/rental-forecasting/pull/23)
  verified OPEN, non-draft, MERGEABLE/CLEAN against main, unmerged, no auto-merge;
  empty CI rollup. Final receipt commit follows measurement cutoff.
- Task 016 start 2026-11-30T21:07:41+00:00, end 2026-11-30T21:39:18+00:00:
  1,897 seconds / 60 = **31.616667 minutes**, Completed with documented conditions.
  UTC clock-tool whole-second precision; one session, tool/network/automatic
  approval waits included and not separately measured. Initial commentary and
  final receipt/timing write, commit/push, remote verification and reporting
  excluded. Source restoration/full-source review remain prerequisites to claiming
  a complete all-source dataset or authorising model development.


## Owner continuation - 30 November 2026 (verbatim)

Continue Task 016 on the existing PR #23 branch. Do not start a new implementation task.

The current build is incomplete because the UMB, population/migration and MHCLG housing processed source bundles were not found.

1. Locate the previously ingested outputs from Tasks 009.4, 010 and 011. Check the configured storage root, snapshot paths and existing manifests before considering any regeneration.
2. Restore or correctly reference those immutable source bundles without changing their original contents.
3. Execute the full integrated preprocessing pipeline with all approved sources.
4. Validate all candidate variables against actual source data, including additive geographical reconstruction and both housing-supply percentages.
5. Report remaining genuine missing values separately from unavailable source bundles.
6. Perform independent numerical reconciliations and preserve historical leakage and provenance checks.
7. Rerun automated tests, reproducibility and source-immutability checks.

If the files cannot be recovered, identify the exact blocker. Do not fabricate data, silently substitute a source or claim the complete dataset is ready.

Update PR #23 with the results. Do not merge automatically.


## Continuation receipt - 30 November 2026

**PASS WITH CONDITIONS: full-source integration and numerical validation complete.**
This continues Task 016 on the existing PR #23 branch; no new task was created.
The earlier missing-input finding is superseded. All approved source bundles are
available, and the complete integrated dataset is generated from actual sources.
Historical PIT uncertainty, genuine NULLs and external review remain explicit.

- Recovery: checked storage TOMLs, migration records, snapshot paths/manifests;
  found Tasks 009.4/010/011 in the sibling clean checkout. Verified/copy-restored
  23 registered processed files/manifests into the canonical project data root
  without modifying bytes. No regeneration, download, fabrication or substitution.
  Original and copied source files remain unchanged after both full executions.
  [Recovery evidence](../reports/data_audits/016/source-recovery.json).
- Real-data interface/provenance fixes: explicit equal-value population geography-
  sheet resolutions retaining both native records; conflicting values/aliases
  fail. Population concept kept distinct from geography-vintage metadata. Known
  annual period releases constrain proxies; actual UMB per-period revision-release
  metadata retained without certifying original publication. Reused stock levels/
  denominators reuse one native-reference set; duplicate provenance now fails.
- Full build: `data/processed/modelling/build=dff84a7a02ef621e66ad5f45cde0e0c171033a305fa915842ae7064e66fdf6ef/`.
  125,244 rows, 142 months, February 2015-November 2026; exactly 882 rows/month,
  294 LAs, three bedroom categories, all 25 candidates with actual numerical
  coverage and unchanged Option B targets. Zero unavailable source bundles.
  Schema v2/units/config/code/source hashes in manifest; generated data ignored
  by Git. Execution uses explicit storage configuration for the shared canonical
  data root rather than the separate code worktree's empty ./data directory.
- Genuine remaining NULLs: earnings 7,566 (5,523 source suppression-marker states,
  2,043 unresolved eligible compatible-observation availability); UMB 1,725 source
  missing/non-numeric states; 3m/12m rent growth 2,646/10,584; earnings growth
  13,245 lacking compatible inputs; future labels 12,348 unobserved outcomes.
  All other candidate columns are complete in this reconstructed panel. No row
  removal, ASHE/UMB missing-value estimation or target filling was performed.
- Actual numerical validation: **381 tests pass** (47.07 seconds); separate
  native-source/Decimal program passed **336 source-backed candidate/year
  examples**, all 25 candidates plus labels; **3,896 additive selections / 272
  distinct complete non-overlapping predecessor groups**; **83,496 housing
  percentage selections / 7,056 input pairs**, using original compatible stock
  at the beginning of each native financial year. Original fractional/negative
  values retained. All **9,928 equivalent representations** and **61,740 known
  period-release dependency links** checked. No population sum was needed where
  compatible official retrospective values existed; housing counts were actually
  reconstructed/reconciled. [Reconciliations](../reports/data_audits/016/reconciliations.json).
- Full repeated calculation: same build ID and **12 byte-identical output files**;
  **52 active input files** unchanged; recovered originals/copies rechecked.
  Executed source code matches recorded hashes. [Current receipt](../reports/data_audits/016/validation-receipt.json),
  [quality/missingness](../reports/data_audits/016/data-quality.json),
  [readable audit](../reports/data_audits/016/README.md).
- No exact historical PIT certification: missing original-release/vintage and MPC
  evidence remains flagged, with no invented timestamps. No independent human/
  external data-integrity review is claimed. No modelling, final predictor/sample
  selection, scheduler, deployment, source acquisition or source-content changes.
- Issue summary: local availability prerequisite corrected under ISS-012; relevant
  ISS-003/004/009/011/012 actions/evidence updated, all prior statuses retained.
  No new issue or blanket resolution; remaining source/history/quality checkpoints
  and independent external review remain before model development.
- Same branch `feature/016-preprocessing`, substantive recovery commit
  `aad4e1b4011dbdbf4423081126af60ce02a1170c`. [PR #23](https://github.com/chanmlh026/rental-forecasting/pull/23)
  title/body updated with full-source results, verified OPEN/MERGEABLE/CLEAN
  against main; no merge or auto-merge, empty reported CI rollup. Final receipt
  commit follows this measurement cutoff.
- Measured continuation: 2026-11-30T21:47:09+00:00 to
  2026-11-30T22:35:59+00:00 = 2,930 seconds / 60 = **48.833333 minutes**.
  Retain prior 1,897 seconds; cumulative Task 016 = 4,827 / 60 = **80.45 minutes**,
  Completed. First start remains 2026-11-30T21:07:41+00:00; latest stop is above.
  UTC clock-tool whole-second precision, gap excluded; in-session waits included,
  not separately measured. Final receipt/timing write, commit/push, remote
  read-back and final response excluded. No new execution-log row/task created.

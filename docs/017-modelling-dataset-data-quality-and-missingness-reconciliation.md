# 017. Modelling Dataset Data Quality Analysis and Missingness Reconciliation

## 1. Objective

Assess the modelling dataset's readiness for model development, focusing on basic summary statistics and reconciliation of expected versus actual missing values.

The primary objective is to identify previously unknown data quality issues and discrepancies between expected and actual missingness, rather than repeat completed data ingestion and preprocessing investigations.

## 2. Prerequisites

- Review `AGENTS.md` and the Engineering Standards.
- Identify and record the current modelling dataset version and build ID.
- Confirm that the modelling dataset includes all 27 candidate variables, including the two newly added standardised migration variables.
- Review existing data ingestion audits, data preparation reports, approved methodology decisions, the Issue Register and preprocessing validation evidence.
- Identify which data quality checks and missingness investigations have already been completed.

Reuse existing evidence wherever sufficient and applicable to the current dataset version.

## 3. Requirements

### 3.1 Basic Summary Statistics

Produce a consolidated summary table for all 27 candidate variables, including:

- Measurement units.
- Total observation count.
- Missing count and percentage.
- Distinct non-missing value count.
- Minimum, median and maximum.
- Zero count and percentage.

Calculate statistics at the modelling dataset level.

Separate natural-granularity, LA-level and bedroom-level summary statistics are not required.

Reuse existing statistics where they remain applicable to the current dataset version. Generate additional statistics only where necessary.

Identify any obvious data quality concerns requiring further investigation, including potentially invalid values, unexpected units and constant variables.

### 3.2 Expected vs Actual Missingness Reconciliation

Establish expected missingness using existing evidence, including:

- Source data coverage and known missing observations.
- Approved geographical mapping and reconstruction decisions.
- Documented historical data limitations.
- Point-in-time availability and selection rules.
- Derived variable calculation requirements and historical lookback periods.
- Existing preprocessing validation and reconciliation results.

Account for the dependencies and calculation rules of derived variables, including the two newly added standardised migration variables.

Compare expected and actual missingness at observation level, rather than comparing aggregate missing counts alone.

Classify observations into five categories:

- Expected available and actually available.
- Expected missing and actually missing.
- Unexpected missing.
- Unexpected availability.
- Expectation unknown.

Expected missingness must be established independently of the actual modelling dataset's missing values. Do not infer expectations solely from observed missingness.

Reuse existing reconciliation evidence wherever it sufficiently demonstrates the required result.

Investigate unexpected missingness and unexpected availability. Where existing evidence is insufficient to establish an expectation, explicitly document the evidence gap.

Do not repeat previous source investigations unless necessary to resolve a material discrepancy or evidence gap.

### 3.3 Missing Value Pattern and Reason Analysis

For variables containing missing values, provide a consolidated breakdown covering:

- Number and identity of affected LAs.
- LAs with complete or partial missingness.
- Affected forecast origins and historical periods.
- Bedroom-specific missingness, where applicable.
- Confirmed reasons for missingness.
- Missing observations with unresolved reasons.

Identify whether missingness is concentrated geographically, temporally or across particular bedroom categories, or is scattered across observations.

Do not assume scattered missingness is statistically random.

Reuse previously established findings and distinguish them from newly identified missingness patterns.

Provide references to supporting evidence for confirmed missingness reasons.

### 3.4 Training Data Availability

Quantify:

- Total modelling dataset observations.
- Observations with available target values.
- Observations with missing target values.
- Labelled observations with complete candidate predictor coverage.
- Labelled observations with one or more missing candidate predictors.

Distinguish expected target unavailability from predictor missingness.

Missing predictor values should not automatically be classified as making an observation unusable for training.

Do not determine final training dataset eligibility or finalise feature lookback requirements within this task.

### 3.5 Analysis Period

Perform the data quality assessment and missingness reconciliation across the entire modelling dataset.

Treat summary statistics as descriptive data quality information only.

Do not define development, validation or holdout periods as part of this task.

Defer data-driven feature selection, missing value treatment optimisation and other statistical modelling decisions until the appropriate development and evaluation periods have been established.

### 3.6 Findings and Recommended Actions

Summarise the key findings, distinguishing between:

- Previously known and expected data limitations.
- Newly identified data quality concerns.
- Unexpected missingness or availability.
- Unresolved evidence gaps.
- Potential implications for subsequent model development.

Where further action may be necessary, explain the issue, supporting evidence, affected observations and potential treatment options.

Do not implement any treatment without owner approval.

## 4. Constraints

- Do not modify the modelling dataset.
- Do not modify source data.
- Do not perform missing value imputation.
- Do not remove or cap outliers.
- Do not exclude candidate variables.
- Do not change approved preprocessing methodology.
- Do not perform detailed statistical distribution analysis, histograms or box plots.
- Do not perform correlation analysis or feature selection.
- Do not repeat completed source investigations without justification.
- Do not automatically merge the pull request.

## 5. Deliverables

1. Consolidated summary statistics report covering all 27 candidate variables.
2. Expected versus actual missingness reconciliation report.
3. Missingness pattern and reason breakdown.
4. Training data availability assessment.
5. Summary of discrepancies, unresolved issues and evidence gaps.
6. Recommended actions requiring owner approval.
7. Reproducible analysis and validation evidence.

Consolidate related findings where practical to avoid unnecessary duplication across reports.

Clearly distinguish reused evidence from newly generated findings and provide references to relevant existing reports and approved decisions.

## 6. Acceptance Criteria

- All 27 candidate variables are accounted for.
- The analysed dataset version and build ID are recorded.
- Existing validation evidence is reused wherever sufficient and applicable.
- Expected and actual missingness are reconciled at observation level wherever evidence permits.
- All observations are accounted for across the five missingness reconciliation categories.
- Unexpected missingness and unexpected availability are investigated.
- Unknown expectations and unresolved discrepancies are explicitly documented.
- Aggregate missingness counts reconcile with observation-level results.
- Confirmed missingness reasons are supported by evidence.
- Missing target values are assessed separately from missing predictors.
- Derived variable dependencies are appropriately considered.
- All new results are reproducible.
- Source data and the original modelling dataset remain unchanged.
- Relevant project documentation and the Issue Register are updated where necessary, in accordance with existing Engineering Standards.

Submit the completed task through a pull request for owner review and approval.

Do not automatically merge.

## Resumption instructions - 5 December 2026 (verbatim)

Resume Task 017 from the existing implementation and current working state.

Preserve all completed analysis and reuse existing evidence. Do not restart the task or repeat completed investigations unnecessarily.

Review the current progress against the original Task 017 requirements and acceptance criteria.

Complete the outstanding analysis, reports, reproducibility checks, tests and documentation updates.

Investigate the previously declined execution command and resolve it through the approved execution and permission mechanisms without bypassing security controls.

Clearly distinguish approved reconstruction consistency from independently verified historical point-in-time availability.

Submit the completed task through a pull request for owner review. Do not automatically merge.

## Implementation and acceptance report - 5 December 2026

Analysed the entire unchanged 27-candidate `modelling-v4` build
`153764ca9fd32a89920a047eca614bad2877906dab68d2b4a7314a46a6b04713`,
from main `28b2554` (PR #24 merged). Production preprocessing and source datasets
were not changed. The original prompt above remains verbatim; resumption instructions
are appended chronologically. The supplied older AGENTS text mentions Option A;
current main's approved instructions/dictionary use Option B. This task preserves
all existing targets and makes no forecast-horizon decision.

The [consolidated report](../reports/data_audits/017/README.md) and
[results JSON](../reports/data_audits/017/results.json) contain all 27 summary rows,
measurement units, total/missing/distinct/minimum/median/maximum/zero statistics;
28-field cell-level reconciliation totals (27 candidates plus target); affected
LA identities/calendars, complete/partial missingness, bedrooms, source periods,
lookback periods and independently established reasons; and training-availability
counts. The detailed 3,506,832-cell artifact is separately saved under the ignored
`data/validation_reports/task017/` path pinned in results.json, with source IDs.

### Acceptance evidence

| Requirement | Result and evidence |
|---|---|
| Dataset identity / all 27 candidates | v4 build ID above, 125,244 rows, 294 LAs, three bedrooms, 142 execution months, 882 rows per month. |
| Reuse applicable existing evidence | Tasks 016/016.1 source/arithmetic/geography evidence and 016.2 migration checks reused; old columns exactly match the v3 baseline and source/geography tables are byte-identical. No source investigation or acquisition repeated. |
| Complete descriptive statistics | All requested fields for all 27 candidates in the consolidated report and JSON; whole-panel frequencies, no distribution/correlation analysis or selection. |
| Independent observation expectations | Separate oracle reads source-level observations, approved geographic evidence and run ledger. It does not use final selection/missing-reason records or final NULLs to establish expectations. Growth, stock ratios and beginning-period population migration dependencies included. |
| Five categories / every cell accounted | 3,458,718 expected/actually available; 48,114 expected/actually missing; zero unexpected missing, unexpected availability and construction-unknown cells. Predictor NULLs 35,766; target NULLs 12,348. |
| Discrepancy investigation / evidence gaps | No unexpected construction discrepancy found. Original historical calendars/vintages and accepted geography assumptions remain explicit limitations, not closed issues. |
| Missingness patterns and reasons | Earnings and growth affect 114 LAs; UMB seven LAs; early rent-growth and final target-coverage blocks affect all 294. No wholly missing LA-field, no bedroom-specific LA-month masks. All identities, periods and counts are recoverable in JSON/detailed artifact. |
| Training availability separate from targets | 112,896 labelled rows: 90,138 complete and 22,758 incomplete candidate coverage. The incomplete rows are not automatically excluded. No final eligibility, lookback or development/evaluation periods selected. |
| Independent numerical validation | `validate_results.py` independently checks every category and actual cell mask, all summary rows, LA calendars, bedroom concentration, source-ID relationships, previous coverage counts and training counts; [validation evidence](../reports/data_audits/017/validation-evidence.json) PASS. |
| Tests / reproducibility | 461 tests passed in 56.57 seconds (21 Task 017 tests). Two complete unchanged-code analysis runs produced byte-identical reports and detailed observation artifact. Original 13 build files, 52 consumed inputs and all 423 retained-source pins remained unchanged. |
| Documentation and dependencies | README, dictionary, data-preparation journal and issue register updated. No new dependency, data source, treatment, candidate exclusion, code-path change to preprocessing or methodological decision. |

**Scope of availability claims:** expected availability here means consistency with
approved reconstruction using retained inputs. It is independent of the final
model NULL mask but reuses validated source adaptation/geography evidence. It does
not independently establish that later source editions were available at original
historical executions. All existing predictor-row PIT classifications remain
approximate. Zero unknown construction expectations is not zero uncertainty about
real historical availability. Missing target periods lie beyond the retained
September 2026 PIPR snapshot; some may no longer be future periods at assessment time.

Known limitations are retained under ISS-003/004/012/014/015/016. Existing source,
ratio, index and regime issues ISS-005/009/011/013 do not block this descriptive
assessment; their approvals are not reopened. ISS-023/024 status retained;
ISS-010/017 remain Deferred and ISS-020/022 limits unchanged. No new material issue
or status closure, and no remaining prerequisite blocks this task. Owner decisions
remain for development/evaluation periods, missing-aware or training-fitted
handling of incomplete labelled rows and any separately authorised label refresh.
No treatment is implemented or required merely because a NULL exists.

### Approval-review interruption and resumption

The original execution request failed at 2026-12-05T14:08:21.650+00:00 because the
automatic approval reviewer hit its usage limit. The requested command was not
executed; the failure did not classify it as unsafe. The owner explicitly requested
resumption and resolution through approved mechanisms. The same analysis command
was retried with `require_escalated`, passed automatic review and completed.
No security control was bypassed. The completed initial analysis and earlier
validation artifacts were preserved; only outstanding report/reproducibility,
test and documentation work was completed.

Reproduction with the existing project environment and canonical storage:

```powershell
uv run python reports/data_audits/017/analyse.py
uv run python reports/data_audits/017/validate_results.py
uv run pytest
```

For the isolated worktree, the executed commands used `--storage ../../data`,
`PYTHONPATH=src`, the existing uv project environment and `--no-cache --offline
--no-sync`; pytest used `-p no:cacheprovider`. No network acquisition occurred.
Final submission and measured two-session timing receipt follows below.


## Final submission and execution receipt

Task **017: Completed**. PR [#25](https://github.com/chanmlh026/rental-forecasting/pull/25) is OPEN, non-draft, mergeable and unmerged against main `28b2554`. Analysis implementation `638760c` was pushed and matched the remote branch. No merge or automatic merge was initiated. Final documentation-only receipt commit follows.

First start **2026-12-05T13:56:33+00:00**; latest end/cutoff **2026-12-05T14:20:23+00:00**. Measured work-session duration **20.927500 minutes**: first interval 708.650 seconds plus resumed interval 547 seconds = 1255.650 seconds / 60. Interruption gap 174.350 seconds excluded.

Two measured sessions: 2026-12-05T13:56:33+00:00 to 2026-12-05T14:08:21.650+00:00 = 708.650 seconds; 2026-12-05T14:11:16+00:00 to 2026-12-05T14:20:23+00:00 = 547 seconds. Sum 1255.650 seconds / 60 = 20.927500 minutes; inter-session gap 174.350 seconds excluded. Start/resume/final cutoff from UTC clock tool at whole-second resolution; first stop is approval-failure timestamp from rollout-2026-12-05T13-13-50-01a24656-e693-7af1-98e3-d4f3cc5706d0.jsonl line 767 (millisecond event resolution). Arithmetic uses recorded endpoints, not estimated active time. Initial and resumed commentary/read time before clock readings excluded. Original command was not executed because automatic review hit a usage limit; owner explicitly resumed and same require_escalated command later passed review, no bypass. Includes completed initial analysis, final full analysis and identical repeat, 461-test suite, independent results validation, documentation, code commit/push and verified OPEN/unmerged/mergeable PR #25 with remote main unchanged. Tool/network/reviewer waits within sessions included and not separately timed; no within-session human-input wait. Final timing/receipt writes, documentation-only commit/push, final read-back and reporting after cutoff excluded. Completed descriptive assessment; original historical PIT availability remains unverified and future modelling decisions are not authorised.

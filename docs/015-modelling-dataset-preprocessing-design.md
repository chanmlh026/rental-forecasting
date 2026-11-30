# 015. Modelling Dataset Preprocessing Design

## 1. Objective

Produce a production-ready technical design for constructing the UK Rental Forecasting modelling dataset.

The design must translate the project's approved data preparation methodology into an implementable preprocessing specification, with clear dataset contracts, transformation rules, validation requirements and unresolved decisions.

**Design and documentation only. Do not implement preprocessing code, create transformed datasets or train models.**

Work from the latest `main` branch, including merged PR #20.

## 2. Project Context

The platform forecasts average monthly private residential rent for:

- 294 approved English Local Authorities.
- Separate 1-, 2- and 3-bedroom categories.
- A forecast target 12 calendar months after the forecast execution month.

The modelling dataset will combine ONS PIPR rental observations with the approved economic, demographic and housing predictors.

Follow:

- `AGENTS.md`
- `docs/ENGINEERING_STANDARDS.md`
- `docs/data-architecture-and-dictionary.md`
- Phase 2 Development Journal
- Relevant Issue Register entries
- Approved decisions and supporting evidence from Tasks 014.1–014.13

Review relevant implemented ingestion contracts and repository structure before designing interfaces.

Distinguish existing implementation from proposed functionality.

## 3. Modelling Dataset Structure

Design the historical modelling dataset around the following logical grain:

**One Local Authority × bedroom category × forecast execution month.**

Specify:

- Approved geography identifier and bedroom category.
- Forecast execution month.
- Historical forecast cutoff.
- Latest eligible rental observation.
- Forecast target month under Option B.
- Future rental target, where available.
- Predictor values.
- Relevant source, availability and transformation audit metadata.

Preserve the current approved Option B definition:

`target_month = forecast_execution_month + 12 calendar months`

The forecast target must not move when an input publication is delayed.

Define how the same dataset structure will support historical training, backtesting and future production inference.

Specify suitable primary keys, uniqueness requirements, data types and dataset contracts.

Avoid unnecessary duplication of source metadata across modelling rows where separate audit manifests would be more maintainable.

Do not introduce new modelling predictors without owner approval.

## 4. Temporal Alignment

Design preprocessing rules for selecting historically eligible observations from monthly, quarterly and annual sources.

Implement the *design* according to the approved T1–T7 methodology from Task 014.13.

### Monthly sources

Cover:

- PIPR.
- CPI and CPIH.
- UK House Price Index.
- IUMZID4 Buy-to-Let mortgage rate.
- Bank of England Bank Rate.

Respect ordinary reporting patterns, verified publication evidence, approved historical vintage policies and known exceptions.

### Quarterly source

Cover Nomis UMB unemployment.

Preserve the source's actual reporting-period definition rather than treating the original rolling annual unemployment measure as an ordinary single-quarter statistic.

### Annual sources

Cover:

- ASHE earnings.
- Population.
- Population density.
- Migration.
- Dwelling stock.
- New-build completions.
- Net additional dwellings.

Use the latest eligible annual observation and carry it forward until a newer eligible observation becomes available.

Preserve native observation periods, including financial-year definitions.

### Historical numerical vintages

Follow the approved hierarchy:

1. Original first-release value where identifiable.
2. Earliest identifiable retained version otherwise.
3. Explicitly flagged retrospective approximation where necessary.

Distinguish numerical-vintage selection from publication-date eligibility.

For primary PIPR evaluation targets, prefer the first published target value, otherwise the earliest identifiable retained version.

Define how exact and approximate PIT reconstruction will be represented and validated.

## 5. Historical Forecast Cutoff Design

Propose a reproducible method for determining the historical monthly forecast cutoff.

It must respect:

- Adaptive execution after relevant official releases.
- The approved same-month Bank Rate treatment.
- Availability of source editions.
- Option B's execution-month target.
- The delayed-release policy approved under T7-B.

Assess how the design handles historical months with incomplete release information.

**Do not silently approve a fixed forecast day, universal fallback date or unsupported historical timestamp.**

Where an operational rule requires owner approval, present the smallest practical set of alternatives and recommend one with supporting rationale.

## 6. Geographical Harmonisation

Design how approved historical source geographies will be mapped to the 294 reference Local Authorities.

Include:

- Approved modern-code compatibility assumption.
- Decision A: Barnsley and Sheffield.
- Decision B1 and Issue E.
- Existing approved predecessor-area reconstruction rules.
- Geography-vintage and original-identifier preservation.
- Known contradictory geography evidence, including the Dorset ASHE exception.
- Protection against duplicate mappings, missing target authorities and invalid many-to-many joins.

Distinguish direct compatible observations from geographically reconstructed estimates.

Do not reopen broad historical geography research.

Exclude residential planning application counts and deferred new homes permitted from the initial modelling dataset.

## 7. Variable-Specific Transformations

Design the approved transformations for each relevant predictor.

| Variable | Approved preprocessing principle |
|---|---|
| ASHE earnings | Unweighted average of available numeric predecessor medians in the approved reconstruction scope |
| UMB unemployment | Same-quarter, same-region mean of eligible other LA rates for the identified missing cases |
| Population | Prefer compatible official retrospective values |
| Population density | Prefer official values; derive from compatible population and land area only where genuinely missing |
| Migration | Prefer official retrospective observations; avoid unsupported predecessor gross-flow aggregation |
| Dwelling stock | Sum complete, compatible, non-overlapping predecessor counts where necessary |
| Housing supply | Apply approved predecessor-count aggregation for completions and net additions |

### ASHE partial predecessor treatment

Explicitly support the approved revised T5 policy:

- All available numeric medians: average all.
- Two numeric medians: average those two.
- One numeric median: use directly.
- None: retain missing.

Preserve the total expected predecessor count, actual contributors and partial-estimate status as audit metadata.

Do not describe these estimates as mathematically exact combined-area medians.

### UMB donor limitations

Design controls preventing future-information leakage or inappropriate donor selection.

Identify the unresolved empty-donor-pool situation and recommend a simple treatment for owner approval.

Do not invent an alternative imputation method.

## 8. Missing Data and Feature Eligibility

Distinguish:

- Source observations that are genuinely missing.
- Observations not yet available at a historical cutoff.
- Non-numeric or suppressed values.
- Invalid geographical mappings.
- Retrospective approximation.
- Values reconstructed through approved methods.

Specify how these states are represented in the modelling dataset or associated audit metadata.

Assess whether a missing feature prevents construction of a modelling row or can remain missing for subsequent model development.

Do not automatically exclude an entire Local Authority or historical month because one predictor is unavailable.

Do not invent new imputation methods or feature-selection rules.

**Predictor-age variables and automatic missingness-indicator predictors remain excluded.**

## 9. Data Integrity and Leakage Prevention

Define testable validation requirements covering:

- Unique modelling dataset keys.
- Exactly the approved LA and bedroom cohorts.
- Correct Option B target alignment.
- Historical publication eligibility.
- Numerical-vintage selection.
- Absence of future-information leakage.
- Correct geographical mappings.
- Transformation arithmetic.
- Valid units and observation periods.
- Missingness classification and audit provenance.
- Consistency between training and production feature selection.
- Reproducibility and deterministic processing.
- Immutability of ingested data.

For each significant validation requirement, specify:

- What should be tested.
- The expected outcome.
- Suitable failure behaviour.
- Evidence that Codex must produce during implementation.

Distinguish critical correctness failures from acceptable documented data limitations.

Do not propose arbitrary numerical quality thresholds without evidence.

## 10. Proposed Preprocessing Architecture

Recommend the simplest maintainable pipeline structure consistent with the existing repository.

Describe:

- Main preprocessing stages and their responsibilities.
- Inputs and outputs.
- Intermediate data contracts.
- Geography mapping and temporal selection boundaries.
- Transformation and validation responsibilities.
- Audit metadata and provenance.
- How the process supports repeatable historical rebuilds and monthly production execution.

Prefer existing technologies and repository conventions.

Avoid unnecessary new packages, frameworks, orchestration services or infrastructure components.

Provide an understandable high-level data-flow diagram if useful.

Do not implement code.

## 11. Remaining Owner Decisions

Identify only decisions genuinely required before implementation.

Particular attention should be given to:

1. Historical forecast cutoff and exceptional release scheduling.
2. Essential-input and common-run completeness requirements.
3. Acceptable staleness and delayed-publication exceptions.
4. Empty UMB donor-pool treatment.
5. Any modelling-dataset eligibility rules not already approved.

For each decision:

- Explain the problem using a concrete example.
- Present practical alternatives.
- Recommend the simplest defensible approach.
- Explain the accuracy, leakage and maintainability implications.
- Mark the recommendation **Proposed — Not Approved**.

Do not reopen approved T1–T7 decisions unless a direct contradiction or material implementation problem is identified.

## 12. Deliverables

Produce a focused design specification covering:

1. Modelling dataset schema and contracts.
2. Source-to-feature alignment and transformation matrix.
3. Historical cutoff and vintage-selection design.
4. Geographical harmonisation design.
5. Missing-value and data-quality treatment.
6. Preprocessing architecture and execution flow.
7. Validation and acceptance-test specification.
8. Outstanding owner decision register.

Prefer existing documentation locations and avoid unnecessary duplication.

Update the Phase 2 Development Journal and Issue Register where appropriate.

Archive the task prompt and execution receipt. Record actual execution duration in minutes according to repository conventions.

## 13. Constraints

- No production preprocessing implementation.
- No transformed modelling dataset generation.
- No source-data modifications.
- No model training or evaluation runs.
- No new data acquisition or broad source investigation.
- No automatic methodological changes.
- No changes to approved model scope.
- No automatic PR merge.

Preserve all approved decisions, source evidence and existing implementation.

## 14. Acceptance Criteria

The task is complete when:

1. Every approved initial-model source has a documented preprocessing treatment.
2. The historical modelling dataset grain, keys and contracts are defined.
3. Option B forecasting alignment is unambiguous.
4. T1–T7 policies are incorporated consistently.
5. Geography and missing-value rules match approved decisions.
6. Original data preservation and historical leakage controls are explicit.
7. Proposed validation checks are objectively testable.
8. Remaining owner decisions are clearly distinguished from approved requirements.
9. No preprocessing code or transformed datasets have been produced.
10. Documentation consistency and relevant repository checks pass.

Create a focused PR against `main`. Do not merge automatically.

## 15. Final Report

Return:

- PASS / PASS WITH CONDITIONS / FAIL.
- Design documents created or updated.
- Main architectural recommendations.
- Number and summary of remaining owner decisions.
- Any contradictions or implementation blockers discovered.
- Validation results and evidence.
- Branch, commit and PR link.
- Actual task duration in minutes.

Conclude with a recommended implementation sequence, but **do not begin implementation without separate authorisation**.

## Execution receipt - 30 November 2026

**PASS WITH CONDITIONS for the design; task Blocked at PR creation.**

- Base: latest main `43f84a15ce558f37ba294c744305d8a3d81abed3`, merged PR #20.
- Design: [specification](modelling-dataset-preprocessing-design.md); README,
  Phase 2 journal and issue register updated; no production/config/data changes.
- Architecture: immutable builds, 882 monthly skeleton rows, shared audit tables,
  cutoff-aware source selection, separate target-label path, identical historical
  and inference feature projection. V1-V16 specify future acceptance evidence.
- Seven Proposed - Not Approved owner decision groups D1-D7; no settled T1-T7
  policy reopened. Remaining affected implementation waits for approval and
  separate authorisation. Dorset contradiction retained. ISS-020 evidence updated
  because read-only GitHub verification reports PUBLIC, contrary to earlier
  private-containment history; actor/date/authorisation of that change unknown.
- Validation passed: verbatim attachment, preserved prior documentation/CSV rows
  and all 22 issue statuses, seven-column unique-ID CSV, relative links/anchors,
  documentation-only scope, conflict scan, git diff --check, Git connectivity.
  Existing dangling Git objects retained. [Evidence](../reports/data_audits/015/validation-receipt.json).
  Production/source-data tests and future preprocessing tests not run: this task
  changes only documentation. No source acquisition, transformed data or models.
- Branch: `design/015-modelling-dataset`; design commit `e92bfce2d00b66fd61d9dc996c2d87659c8747d7`
  pushed to origin. Unrelated dirty outer checkout preserved. No PR link exists.
- PR creation through the GitHub connector was rejected by automatic approval
  review: a non-draft PR would disclose design/internal governance information
  to the currently public repository, and review required explicit approval for
  this public disclosure/destination. No retry/workaround, PR or merge. The
  documentation branch had already been pushed before that rejection; this
  receipt does not imply the documents remain private. Explicit owner approval
  of public disclosure is required to finish PR submission.
- Task 015: start 2026-11-30T20:06:59+00:00, stop 2026-11-30T20:13:24+00:00;
  385 measured seconds / 60 = **6.416667 minutes**, status **Blocked**. UTC clock
  tool, whole-second precision; one session, waits included/not separately
  measured. Initial commentary and final receipt/timing write, commit/push,
  verification and final response are outside the cutoff. See shared CSV.
- Issue summary: ISS-003/004/005/009/011/012/013/014/015/016 reviewed and retained
  Open with design dependencies; ISS-020 evidence updated/Open. ISS-022 remains
  an acquisition checkpoint; ISS-010/017 Deferred. No new/resolved issue.
- Recommended implementation sequence: owner decisions; adapters/contracts;
  geography/arithmetic fixtures; temporal/vintage selector; approved transforms
  and assembly/separate labels; reproducibility/leakage/parity checks; owner
  review before scheduling/modelling. Do not begin implementation under this task.


## Owner resumption instructions - 30 November 2026 (verbatim)

The repository's Public visibility is intentional and explicitly approved by the project owner. Do not treat public visibility itself as a blocker.

Resume Task 015 from the existing branch `design/015-modelling-dataset`.

Before submitting, check that the proposed changes contain no credentials, secrets, personal information or other material unsuitable for public disclosure.

Complete the outstanding validation and push the local receipt commit. Create a PR against `main` without repeating the completed design work.

Do not merge automatically. Report the final PR status, commit and validation results.


## Resumption and final submission receipt - 30 November 2026

**PASS WITH CONDITIONS; Task 015 Completed.** The owner explicitly confirmed
intentional approved Public visibility and authorised checks/push/PR creation.
The prior submission blocker is superseded; no new implementation was performed.

- Reviewed all proposed additions for public suitability: no credential values,
  secrets, private contact details, personal machine paths, individual-level data
  or unrelated private material identified by pattern scanning and manual review.
  This is a review of this PR, not certification of historical repository erasure.
- Revalidated documentation-only scope, verbatim original prompt and archived
  resumption, preserved prior records/all 22 issue statuses, CSV structure and
  unique IDs, all changed Markdown links/anchors, conflict markers and diff
  whitespace. All passed; details in the existing validation receipt.
- Pushed local receipt commit `8f80f48` and resumption commit
  `16512a374112df7c5c864f0e67bc45ef4e62257b` on the same design branch.
- Created [PR #21](https://github.com/chanmlh026/rental-forecasting/pull/21)
  against `main`; verified OPEN, non-draft, MERGEABLE/CLEAN, unmerged, auto-merge
  disabled. Check rollup is empty: no CI result is claimed. Final receipt commit
  follows this verification. Production/data tests remain unrun because no code
  or dataset changed. Seven proposed implementation decision groups remain.
- Timing: first start 2026-11-30T20:06:59+00:00; latest stop
  2026-11-30T20:18:15+00:00. Session 1 = 385 seconds; session 2
  (20:16:52 to 20:18:15 UTC) = 83 seconds; total 468 / 60 = **7.8 minutes**.
  UTC clock-tool whole-second precision; gap excluded, in-session waits included
  and not separately measured. Final receipt/timing write, commit/push, final
  verification and reporting excluded. Shared CSV now Completed.
- No issue closed or new issue created. ISS-020 owner-visibility authorisation
  clarified without claiming historical exposure remediation. No merge and no
  preprocessing implementation. Recommended implementation sequence in the design
  remains subject to separate owner authorisation.

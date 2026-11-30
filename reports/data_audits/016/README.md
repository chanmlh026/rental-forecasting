# Task 016 full-source preprocessing validation

**PASS WITH CONDITIONS: all approved source bundles are integrated and numerically
validated.** There are no unavailable bundles. Historical point-in-time evidence
remains incomplete; no exact PIT or independent human review is claimed.

## Source recovery and execution

The original execution searched the original checkout's storage only. All three
missing snapshots were found in the sibling clean checkout's configured `./data`:
Tasks 009.4 UMB, 010 population/migration and 011 MHCLG housing. The 23 registered
files/manifests were verified and copied without alteration into the canonical
project data root. Original and restored files remain byte-identical after the
full build and repeat. No regeneration, source substitution or download occurred.
[Recovery evidence](source-recovery.json) includes exact identities and checksums.
A separate code worktree must reference that canonical root via storage TOML.

Run from the repository root with the uv project environment and correct storage:

```powershell
uv run python -m pipelines.preprocess --require-complete
uv run pytest
uv run python reports/data_audits/016/reconcile.py --build data/processed/modelling/build=BUILD_HASH --storage data
```

The explicit source inventory pins all nine ingestion contracts. Restore existing
approved bundles or correct inventory paths before a complete build; missing
bundles are never fabricated. `--require-complete` fails if an input is absent.

## Full-source result

The final dataset contains **125,244 rows over 142 months**, February 2015 through
November 2026, with 294 LAs ? three bedrooms = **882 rows per month**. All 25
candidate columns have actual numerical observations. No fixed 2016/common-non-null
start or completeness-based row exclusion is applied. Underlying measures, fractions,
valid negative net additions and Option B targets are preserved. Target labels
exist for 112,896 rows, through September 2025 executions/September 2026 outcomes.

Build: `data/processed/modelling/build=4d6e6283fa85e7c79cdc80376c699827a76546c97b621df9b87ce74dc1f0e354/`.
Parquet schema and source/config/code hashes are recorded in its manifest. Native
observations, editions, equivalence/mapping records, value selections, unique native
input links and row lineage accompany the modelling table. Full rejected-record
evidence stays in the ignored build; this tracked quality report includes counts
and representative examples rather than thousands of repeated metadata records.

## Source-backed numerical checks and reproducibility

A separate read-only program reads original ingested Parquet endpoints and uses
Decimal arithmetic; it imports no production feature/selection calculations.
This is numerical independence, **not an external/human data-integrity review**.

- **415 automated tests passed** (48.83 seconds).
- **336 source-backed candidate/year examples**, covering all 25 candidates and
  labels, including independently checked growth endpoint separations.
- **3,896 executed additive selections / 272 unique input groups** reconcile to
  complete non-overlapping native predecessor rosters and original counts.
  Official retrospective population supplies the panel directly; actual sums
  concern stock, completions and net additions, not rates/medians/migration flows.
- **83,496 housing-percentage selections / 7,056 unique input pairs** checked:
  `100 * annual flow / compatible beginning-FY stock`. The original stock date
  must be 31 March immediately before the native financial year. Both input
  values are checked against the actual source, without rounding.
- **9,928 equivalent geography representations** verified numerically and by
  original code/period/edition identity. Both native records remain auditable.
- **61,740 known-release dependency checks** passed. Retrospective proxies cannot
  enter before an evidenced annual period release. UMB revision-release dates
  are retained as edition evidence, not certified original first publication.
- A final full repeat returned the same build ID and **13 byte-identical output files**.
  **52 active input files** and all 23 recovered originals/copies remain unchanged.

See [reconciliations](reconciliations.json), [quality](data-quality.json) and
[execution receipt](validation-receipt.json). Real-data checks exposed and fixed
same-edition population geography-sheet ambiguity and duplicate stock provenance
when a level was reused as a denominator. No source numerical contents changed.

## Genuine NULLs versus missing files

**Unavailable source bundles: zero.** Remaining model-row NULLs are:

| Field | NULL rows | Cause |
|---|---:|---|
| Earnings | 7,566 | 5,523 suppressed; 2,043 without resolved eligible compatible observation availability |
| Unemployment | 1,725 | Published missing/non-numeric source cells; raw markers retained, no regional imputation |
| Rent growth 3m | 2,646 | Earlier compatible endpoints absent |
| Rent growth 12m | 10,584 | Earlier compatible endpoints absent |
| Earnings growth | 13,245 | Current/prior compatible annual earnings inputs unavailable |
| Future rent label | 12,348 | Target outcomes not yet observed; no label filling |

Other candidate columns have no NULLs in this reconstructed panel. `not_yet_available`
in lineage concerns a source period/target at execution, not an absent bundle.
No ASHE predecessor means, UMB regional averages, automatic missingness predictors
or training sample selection are performed. Publisher-provided imputation flags
remain provenance and are not newly performed project imputation.

## Temporal/geography limitations

Unknown release/MPC schedules retain unresolved monthly intervals and NULL exact
cutoff timestamps. Bounds are evidence windows, not invented execution dates.
Known edition dates and known period-release evidence remain separate. Later
numerical histories can enter only as flagged retrospective approximations where
permitted; first-release identity and exact historical availability are not thereby
certified. No exact historical PIT claim, fixed day or arbitrary age rule is made.
Bank Rate same-month treatment and IUMZID4's specific retained-value policy remain.

Matching modern codes use the approved compatibility assumption, preserving A/B1,
Issue E and native identifiers. Population concept and source geography vintage are
stored separately. Equal-value alternate geography sheets have explicit resolutions;
conflicts/alias coexistence remain failures. Known Dorset ASHE is rejected without
replacement estimates. No broad boundary research or repeated PIPR investigation.

## Candidate coverage

First/last dates below are non-null execution dates in this approximate historical
panel, not proof of each observation's original publication date. Native observation
coverage and yearly missingness are available in the quality JSON.

| Candidate | Unit | Non-null rows | First non-null execution | Last non-null execution |
|---|---|---:|---|---|
| bank_rate | % | 125244 | 2015-02-01 | 2026-11-01 |
| btl_rate | % | 125244 | 2015-02-01 | 2026-11-01 |
| completion_rate | % | 125244 | 2015-02-01 | 2026-11-01 |
| cpi_index | index | 125244 | 2015-02-01 | 2026-11-01 |
| cpi_inflation | % | 125244 | 2015-02-01 | 2026-11-01 |
| cpih_index | index | 125244 | 2015-02-01 | 2026-11-01 |
| cpih_inflation | % | 125244 | 2015-02-01 | 2026-11-01 |
| current_rent_gbp | GBP/month | 125244 | 2015-02-01 | 2026-11-01 |
| dwelling_stock | dwellings | 125244 | 2015-02-01 | 2026-11-01 |
| earnings_gbp | GBP/year | 117678 | 2015-02-01 | 2026-11-01 |
| earnings_growth | % | 111999 | 2015-02-01 | 2026-11-01 |
| future_rent_gbp | GBP/month | 112896 | 2015-02-01 | 2025-09-01 |
| house_price_gbp | GBP | 125244 | 2015-02-01 | 2026-11-01 |
| hpi_growth_12m | % | 125244 | 2015-02-01 | 2026-11-01 |
| hpi_index | index | 125244 | 2015-02-01 | 2026-11-01 |
| net_additions | dwellings | 125244 | 2015-02-01 | 2026-11-01 |
| net_additions_rate | % | 125244 | 2015-02-01 | 2026-11-01 |
| net_internal_migration | persons | 125244 | 2015-02-01 | 2026-11-01 |
| net_international_migration | persons | 125244 | 2015-02-01 | 2026-11-01 |
| new_build_completions | dwellings | 125244 | 2015-02-01 | 2026-11-01 |
| population | persons | 125244 | 2015-02-01 | 2026-11-01 |
| population_density | persons/km2 | 125244 | 2015-02-01 | 2026-11-01 |
| population_growth | % | 125244 | 2015-02-01 | 2026-11-01 |
| rent_growth_12m | % | 114660 | 2016-02-01 | 2026-11-01 |
| rent_growth_3m | % | 122598 | 2015-05-01 | 2026-11-01 |
| unemployment_rate | % | 123519 | 2015-02-01 | 2026-11-01 |


## Task 016.1: review findings and focused remediation

[Task 016.R](../../../docs/016.r-independent-data-integrity-review.md) found one
High and two Medium defects. The original review, probes and results are retained
unchanged under `reports/data_audits/016.r/` and were committed before the fixes.
The following is implementation-agent regression evidence, not independent review
sign-off. Owner approval follows a focused independent re-review; no merge is
authorised here.

- **ISS-023:** Selector effectivity previously used the execution-window upper
  bound, and exact validation repeated that insufficient check. Bank Rate now
  uses the evidenced actual UTC cutoff or conservative earliest interval bound
  for verified eligibility, with known announcement eligibility. A historical
  proxy cannot bypass a recorded cutoff or known later announcement. Unresolved
  monthly proxies retain the approved same-month T3 approximation, clearly
  flagged; no artificial monthly lag or invented announcement timestamp. The
  validator independently rejects future-effective/unannounced input in any
  verified/recorded-cutoff selection, including one labelled approximate. Naive
  or out-of-bounds cutoff instants fail. Original 20-May-noon case now selects
  0.5 instead of the future-effective 0.75.
- **ISS-024:** Loader previously hashed a registered basename but could read a
  different configured table path. Configured tables and registered artifacts
  now require safe basenames and resolved bundle containment; source bundles
  must remain inside the configured root. Main tables and UMB period metadata
  are parsed from the exact verified byte buffers. All consumed artifacts and
  manifests remain in input hashes. Traversal/absolute/stream paths and real
  filesystem link escapes are rejected; normal inventory paths pass.
- **ISS-003 audit finding:** New schema `modelling-v3` adds
  `reconstructed_candidates.parquet`: 466 explicitly reconstructed candidates,
  separate from native `observations`. `geography_mappings` now links every
  candidate to its native contributors: **1,783 relationships**, with measure,
  edition, target, method and contributor order. Native direct/alias mappings
  have no candidate ID. Every relationship, complete roster, native identity,
  unit/period/edition, sum and agreement with selected input lineage is checked.
  There are zero orphan native/candidate references. All 466 original generated
  candidate IDs are preserved in the new table. Candidate counts include 40
  population, 230 stock, 98 completions and 98 net-addition cases; the selected
  panel still uses direct official population, with no selected population sum.

**Comparison with the reviewed build:** Previous build
`dff84a7a02ef621e66ad5f45cde0e0c171033a305fa915842ae7064e66fdf6ef`
is retained immutable. Numerical values, missingness, row keys and historical
PIT classifications are unchanged. Nine common files are byte-identical, including
modelling rows, value selections, native observations, selection inputs, row
lineage and run ledger. Changed files are geography mappings, validation report
and manifest; the candidate table is added. Mapping counts now count native
contributor links (1,783), separately from reconstructed candidates (466). Build
identity/hashes change because code/schema/provenance changed, not because source
bytes or approved methodology changed. Historical selections remain 1,536,447
approximate / 45,738 unresolved / zero exact.

**Regressions:** Final full suite 415 passed in 48.83 seconds. Cases include the
original temporal example, before/at/after effectivity and announcement boundaries,
unknown historical windows, historical proxies, independently injected false
exact/approximate selections, source-path bypasses and actual filesystem links,
multiple native contributors, orphan/missing/duplicate/wrong-identity links,
incorrect sums, direct records and aliases.

[Focused checks](../016.1/remediation-checks.json) independently read native
source values for all 466 candidates / 1,783 contributors and compare the complete
old/new numerical tables. [Validation program](../016.1/validate_remediation.py)
also reruns the original temporal and source-bypass functions without editing
them. The original geography probe deliberately points at the immutable old
build and still reports its historical 466 unresolved IDs; the same native-ID
anti-join on the corrected build is zero, and all candidate relationships are
validated explicitly. Do not overwrite the old build to make its probe pass.

```powershell
uv run python reports/data_audits/016.1/validate_remediation.py --build data/processed/modelling/build=4d6e6283fa85e7c79cdc80376c699827a76546c97b621df9b87ce74dc1f0e354 --storage data --previous data/processed/modelling/build=dff84a7a02ef621e66ad5f45cde0e0c171033a305fa915842ae7064e66fdf6ef --output reports/data_audits/016.1/remediation-checks.json
```

Use the shared data-root paths when running from the code worktree. Full
source-backed reconciliation is rerun on the final build with the existing
`reconcile.py`; final repeat/source-integrity evidence is recorded in the receipt.
Known source/history/quality and independent-review conditions remain. No source
regeneration, substitution, ASHE/UMB imputation, model development or merge.

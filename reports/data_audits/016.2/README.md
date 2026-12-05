# Task 016.2 population-normalised migration validation

The complete modelling panel has 125,244 rows over 142 execution months
(February 2015-November 2026), 294 LAs and three bedroom categories: 882 rows
per month. Schema `modelling-v4` contains 27 candidates.

Build: `data/processed/modelling/build=153764ca9fd32a89920a047eca614bad2877906dab68d2b4a7314a46a6b04713/`.
The generated dataset and its provenance tables remain local and Git-ignored.

| Feature | Non-null rows | Missing rows | First execution month |
|---|---:|---:|---|
| `net_internal_migration_per_1000` | 125,244 (100%) | 0 | 2015-02 |
| `net_international_migration_per_1000` | 125,244 (100%) | 0 | 2015-02 |

Every existing column compares exactly against the Task 016.1 build
`dff84a7a02ef621e66ad5f45cde0e0c171033a305fa915842ae7064e66fdf6ef`,
including all 25 original candidates, both migration counts, LA-bedroom-month
keys, targets, original selection IDs and row classifications. There is no new
imputation or row exclusion. Coverage reflects retained historical approximations;
it does not certify contemporaneous publication availability in February 2015.

The final automated suite passed **440 tests in 64.86 seconds** via
`uv run --offline --no-sync pytest -q`, using the existing project environment.
The 25 focused rate tests cover positive/negative/zero migration, beginning-period
population, missing/non-positive population, wrong periods/geography/definitions,
independent publication/vintage eligibility, proxy inheritance, approved population
reconstruction, prohibition of migration aggregation, and preservation of the
original candidates/targets. The initial test attempt had sandbox temp-directory
errors and two test-fixture cache-identity mistakes; corrected fixtures use a new
builder for each distinct cutoff policy. The authorised full run passed.

## Reproduce and inspect

From the repository root, use the uv project environment and the configured data
root containing the approved immutable bundles:

```powershell
uv run python -m pipelines.preprocess --require-complete
uv run pytest
uv run python reports/data_audits/016.2/validate_rates.py --storage data --baseline data/processed/modelling/build=dff84a7a02ef621e66ad5f45cde0e0c171033a305fa915842ae7064e66fdf6ef
```

In an isolated code worktree, point `--config` at a storage TOML for the canonical
data root; the audit's `--storage` likewise selects that existing root. The audit
accepts `--existing PATH` to verify a completed build and perform one full repeat.
No downloading occurs. The exact source inventory, source files, source code,
configuration, dependencies, row schema and feature units are pinned in the build
manifest. This run started from main `0516489` (PR #23 merged).

## Calculation and provenance

For migration measured from 1 July Y through 30 June Y+1, use population at
30 June Y. Independently select each input's numerical edition using existing
cutoff/publication/vintage rules. Multiply the signed net flow by 1,000 and divide
by positive compatible beginning-period population. Matching modern statistical
codes use the already approved compatibility assumption; approved aliases and
complete population reconstruction remain available. No migration-flow aggregation
or new geography estimation is introduced.

`value_selections.input_selection_ids` orders numerator then denominator. Follow
each dependency through `selection_inputs` to `observations.metadata_json` for
original ingested row, edition, geographic vintage, sheet/cell, source SHA-256 and
URL; reconstructed population dependencies retain native contributor links.
The rate inherits the weaker PIT/vintage classification. No new publication dates,
fixed lags, first-release claims or historical certainty are introduced.

The independent audit uses Decimal arithmetic directly from original ingested
population/migration observations; it does not call the production calculation.
Representative cases retain source cells and input editions in
[the machine-readable receipt](validation-receipt.json). These are Codex
programmatic independent calculations, not external/human review sign-off.

The real panel has no missing rate rows. Automated adversarial tests exercise
`missing_migration_numerator`, `incorrect_migration_annual_period`,
`missing_or_ineligible_beginning_population`, `incorrect_population_reference_period`,
`incompatible_population_geography_or_definition`, `missing_beginning_population`
and `non_positive_beginning_population`. `invalid_arithmetic` guards non-finite
results. Dependency selections preserve the more specific underlying availability
or suppression reason. Existing historical-PIT/source-quality/geography issues
remain documented in the shared register; no new owner decision is required.

Each rate has 41,748 distinct LA-month selections, shared across bedrooms:
33,222 `retrospective_proxy` and 8,526 `earliest_retained`. All 41,748 are
`approximate` PIT; none claims exact historical availability. Known original-period
release floors remain enforced. The manifest independently confirms 27 feature
units, and original numerical-column comparison uses exact equality, not tolerance.

The initial audit passed the complete repeated-build and source-integrity assertions,
then stopped while comparing a nullable publication floor: pandas represents
unavailable string dates as floating `NaN`. The audit now normalises that missing
value to `None` without assigning any publication date. Reconciliation resumed
from [the recorded build verification](build-verification.json), checking its
build ID and every source/output hash before reuse and rechecking them afterwards.
No production calculation, source file or completed build was changed by this
routine audit correction. The final receipt records the completed reconciliation.

## Final outcome

**PASS WITH CONDITIONS** for inherited historical-PIT/geography evidence limits.
All **83,496 non-null LA-month selections** (41,748 per rate) reconcile by
independent Decimal arithmetic against original ingested observations. All
**250,488 published rate cells** match their selected provenance values. The receipt
retains 51 representative source-backed cases: 24 negative, 24 positive and
three zero rates. Every original column is exactly unchanged. All 13 repeated
output files and all 423 retained source files passed byte/hash checks, including
final rechecks after reconciliation. No denominator/geography ambiguity requiring
a new owner decision was found within the existing approved compatibility policy.

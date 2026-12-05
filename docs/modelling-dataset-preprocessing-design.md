# Modelling dataset preprocessing specification

Task 015 design, updated by owner-approved Task 015.1, 30 November 2026.
**Task 016 authorises implementation of this specification.** No ML training or production scheduler is authorised.
Baseline: `586bc8fb807c2d6eceb71fb45c8ff5b65d521319`, main including merged PR #21.
Requirements: [Task 015](015-modelling-dataset-preprocessing-design.md) and
[Task 015.1 approved decisions](015.1-incorporate-approved-preprocessing-decisions.md).
Task 015.1 D1-D7 supersede Task 015's proposals and refine the execution stage of
Tasks 014.10/014.13 without rewriting their historical decisions or evidence.
Authority: [dictionary](data-architecture-and-dictionary.md#task-0151-approved-preprocessing-decisions---30-november-2026),
[Phase 2 journal](development-journal/02-data-preparation.md), [issues](issue-register.md).

## 1. Boundary and existing interfaces

The initial dataset covers the pinned 294 English LAs and bedrooms 1/2/3, using
all earlier supporting source observations needed for eligible features.
**Task 016 supersedes the provisional 2016 modelling start: there is no fixed
start date.** Retain the maximum supportable execution-month history, including
rows with NULL growth features; final training eligibility is model-development
work. Publication
eligibility, label maturity and coverage are separate from that requested window.
City of London and Isles of Scilly remain excluded. Do not extend the window
automatically or infer availability from a source's long retrospective history.

Existing ingestion modules under `src/ingestion/` retain immutable snapshots and
source-derived Parquet. PIPR uses release directories and `rent_observations.parquet`;
BoE exposes `events`, `selected` and `history`; inflation retains source-version
observations; HPI retains source and cohort views; ASHE, UMB, population and MHCLG
retain native observations, metadata and source flags through `publish_tables`.
Adapters must inspect each pinned manifest/schema rather than glob every snapshot
and concatenate. `source_io.storage_root` already reads `configs/storage.toml`;
its implemented backend is local. No new cloud adapter is required here.
At the Task 015 baseline, `processing`, `features` and `pipelines` were package
placeholders. Task 016 implements the pipeline under those packages; the execution
guide distinguishes verified behavior from retained evidence limitations.

Use existing pandas/pyarrow and JSON/TOML, with no new dependencies or service.
Keep production transformations in `src/processing/`, feature projection in
`src/features/`, and a thin coordinator in `src/pipelines/`. Configuration belongs
in `configs/`; reuse storage settings. Preprocessing combines all approved measures and agreed candidate features.
Final predictor selection, remaining missing-value treatment, fitting, encoding,
scaling, training-sample eligibility and splits belong to model development.

## 2. Dataset contracts

Implemented storage: `data/processed/modelling/build={build_id}/`, ignored by Git.
One immutable build contains Parquet tables, a JSON manifest and validation report.
`build_id` identifies the pinned input/config/code/schema combination; reruns must
verify existing content, never overwrite a conflicting build. Operational receipt
timestamps are separate from deterministic content hashes.

### Row table (`modelling_rows`)

Within a build the primary key is `(la_code, bedroom_category, forecast_execution_month)`.
Across builds include `build_id`. All dates representing months are Arrow `date32`
on the first of the month, with calendar-month arithmetic; no 365-day offsets.

| Field | Type / nullability | Contract |
|---|---|---|
| `la_code`, `bedroom_category` | string, int8; required | Pinned GSS reference member; bedroom in {1,2,3} |
| `forecast_execution_month` | date32; required | Common intended execution month, distinct from rent observation month |
| `cutoff_id` | string; required | FK to one shared run-ledger entry for that execution month |
| `latest_rent_month`, `current_rent_gbp` | date32, float64; nullable together | Latest eligible PIPR observation for this LA/bedroom; GBP/month |
| `target_month` | date32; required | Execution month + 12 calendar months, independent of source delay |
| `future_rent_gbp`, `label_selection_id` | float64, string; nullable together | PIPR for this exact target month, selected independently of predictors |
| Named measure/candidate-feature columns | nullable float64 | Comprehensive approved measures and derived variables in Section 3; units fixed by schema |
| `predictor_pit_status`, `row_status` | string enums; required | Evidence summary and construction/readiness state, never model features |

Generate the full reference cross-product: **882 keys per execution month**,
including missing-input and unresolved-cutoff rows. Constructing a row does not
assert it is eligible for model fitting or a publishable forecast. A missing
label is normal for inference and immature history. Observed numeric target and label lineage describe label availability, not an
automatic training-sample filter; training eligibility belongs to model development.
No requirement for a future label may influence predictor selection.

Example: execution November 2026 targets November 2027. October rent may be
current, or September if the next release is delayed; both target November 2027.
For production, older rental data require explicit owner approval under D2.
At a December execution the target becomes December 2027, not the delayed prior
run's target. A run unable to execute within November is a scheduling exception
under D1, never silently relabelled a November production execution.

### Normalised audit tables

| Table / key | Required fields and relationship |
|---|---|
| `run_ledger` / `cutoff_id` | Execution month; cutoff timestamp UTC nullable; original local timezone; date/window bounds; precision; evidence IDs; schedule policy/version; expected/actual release editions; delayed-source list; essential-validation and run status |
| `editions` / `edition_id` | Source, snapshot/release identifier, immutable path/hash, actual edition publication bounds/precision/timezone, retrieval time, original/provisional/revised status, availability evidence and limitations |
| `observations` / `observation_id` | Edition FK; native row/cell identity; original code/name/geography family/vintage; native period label/start/end/reference date; measure/unit/base; raw token and nullable numeric value; quality markers/notes/CVs |
| `geography_mappings` / `mapping_id` | Source-family and validity-scoped identity; target GSS code; method/approval/evidence; predecessor roster version; original identifier preserved |
| `value_selections` / `selection_id` | Source measure, target LA or national scope, cutoff FK, selected native period, value/unit, numerical-vintage tier, timing class, actual edition FK, geography method, transformation version, missing reason and proxy rationale |
| `selection_inputs` / (`selection_id`, `observation_id`, `role`) | Contributing observations, donor/predecessor roles and raw values; expected and actual contribution counts on parent selection; no duplicate contributor |
| `row_lineage` / (row key, `field_name`) | FK to selected value; shared national/LA values referenced rather than copied provenance; explicit missing-selection record when no value |

Selections can be reused across bedrooms and national selections across LAs;
wide numeric columns repeat as needed for model input, source metadata does not.
Every field including current rent and labels has exactly one lineage record.
The manifest pins input hashes, reference/roster hashes, Git SHA, dependency-lock
hash, schema version, approved feature list, decision/config hashes, build mode,
requested months, label assessment date and evidence summary counts.
Names come from the pinned reference by code; native names live in observations.

Audit enums are orthogonal: `missing_reason` = none / source_absent /
not_yet_available / suppressed / non_numeric / invalid_geography /
unresolved_availability / empty_donor_pool; `transformation_method` = direct /
approved_code_alias / predecessor_sum / density_derived / growth_rate / supply_ratio;
`predecessor_mean` and `regional_mean` are reserved for later model-development
outputs and must not occur in initial preprocessing; `vintage_tier` = first_release / earliest_retained /
retrospective_proxy. Preserve multiple source markers rather than forcing all
uncertainty into one boolean. Missing numeric values use Arrow null, never zero,
NaN-as-an-observation, infinity or a suppression string.

## 3. Source alignment and transformation matrix

Every selection uses Section 4, then geographically compatible inputs under
Section 5. Ordinary lags below are diagnostics, never release-date substitutes.
All source quality/revision markers remain in lineage.

| Source / output measure | Native period, unit | Selection and transformation |
|---|---|---|
| PIPR / current rent and separate future target | Calendar month; GBP/month; LA/bedroom | Latest eligible rental month for predictor. Target is exact Option B month; T2 first-published outcome, else earliest retained, else flagged proxy. Normal input lag one month; backcast history is not original availability. |
| CPI D7G7 / CPIH L55O | Calendar month; published annual inflation % | Latest eligible monthly rates, normally one-month lag. No recalculation from indices. Retain D7BT/L522 index histories as underlying numerical measures alongside inflation rates; final model use is deferred. |
| UK HPI / all-property GBP price, published index and price growth | Calendar month; GBP, index with retained base and % | Latest eligible month, normally two-month lag; T1/T2 vintage hierarchy. Preserve price and index and calculate eligible 12-month price growth below. No rebasing or inference of LA vintages from England revision matrices. |
| IUMZID4 / BTL mortgage rate | Calendar month; % | Latest eligible observation, ordinary one-month lag, T4 earliest-recorded including provisional value. Preserve entire recorded revision chain and uncertified/backfill flags; no correction for accepted 2018/2019 regime breaks. Current fifth-working-day cadence cannot date all history. |
| Bank Rate | Effective-date events; % | T3 latest publicly announced AND effective by cutoff; same-month scheduled MPC decision incorporated after announcement. Carry unchanged rate; no full-month mean or artificial monthly lag. |
| Nomis UMB / published rate | Quarterly updates of overlapping 12-month periods; % of economically active residents 16+ | NM_127_1 ITEM 2 / MEASURES 20100; retain paired 20701 uncertainty in audit. Select latest eligible update, keeping native start/end. Same-quarter means mean same published rolling window, not single-quarter unemployment. Preserve missing rates as NULL; regional averaging is deferred to model development under D4. No APS/M01 substitution. |
| ASHE / earnings | Annual tax year 6 April to 5 April; GBP/year | Residence Table 8.7a All D gross median; retain 8.7b CV/markers. T5 verified edition-to-bulletin dates and T2 hierarchy, then carry forward. No missing-earnings approximation in initial preprocessing. Retain scoped predecessor mean as deferred methodology below, not an exact combined median. |
| Population / underlying measure and growth input | Mid-year reference date; persons | T6 latest eligible compatible official retrospective estimate preferred; later backcast used historically is a flagged proxy, not an exact PIT observation. Retain underlying population. Combine counts only with valid non-overlapping geographic, temporal and source contracts; otherwise NULL. This is additive reconstruction, not missing-value imputation. |
| Population density | Mid-year; persons/km² | Prefer compatible published MYE5 density. Only when genuinely absent derive population / compatible area in km², area > 0; both inputs need eligible vintages/reference compatibility. Not a response to an unreleased publication. |
| Migration / net internal and net international | Year 1 July to 30 June; persons | Latest eligible official retrospective LA observations; preserve native year and components. Where net computed from published components, inflow minus outflow from same compatible period/edition; no unsupported predecessor gross-flow aggregation. |
| Table 125 / total dwelling stock | Stock at 31 March; dwellings including vacants | Latest eligible compatible official value; otherwise complete disjoint predecessor sum. Separate from households/private rented stock; keep original unrounded values in lineage. |
| Table 123 / new-build completions and net additional dwellings | Financial year 1 April to 31 March; dwellings | Exclusive modelling flow source; latest eligible annual values carried forward, complete compatible predecessor sums if necessary. Negative net additions permitted. Table 122 audit-only. Preserve fractional precision under D7; construct D6 ratios with compatible beginning-of-financial-year stock. |

Annual and quarterly values change only when a newer eligible observation is
released, not on 1 January or an assumed summer/autumn publication date. A newly
published revision of an older period does not displace a newer eligible period
merely because its edition is newer. Density calculations and reconstruction
inherit the latest availability of all dependencies and their weakest evidence.

### Comprehensive candidate-feature contract (D6)

Preprocessing is not final ML predictor selection. Retain original numerical
measures alongside derived candidates: current rent, CPI/CPIH rates, Bank Rate,
IUMZID4, ASHE earnings, UMB, HPI price/index, population, density, migration and
stock/completions/net additions. D7 preserves native fractional precision and
valid negative net additions. Audit columns stay outside actual model predictors;
predictor-age and automatic missingness-indicator predictors remain excluded.

| Derived candidate | Calculation and eligible inputs |
|---|---|
| 3-month rental growth (%) | `100 * (R[t] / R[t-3] - 1)` for LA/bedroom, where t is latest eligible rental month |
| 12-month rental growth (%) | `100 * (R[t] / R[t-12] - 1)`, same scope and endpoint rule |
| Earnings growth (%) | `100 * (E[y] / E[y-1] - 1)` using consecutive comparable annual ASHE periods; no missing-median approximation |
| Population growth (%) | `100 * (P[y] / P[y-1] - 1)` using consecutive compatible mid-year population measures |
| HPI price growth (%) | `100 * (I[t] / I[t-12] - 1)` using same all-property index definition/base; retain underlying GBP prices and index |
| New-build completion rate (%) | `100 * completions[FY Y/Y+1] / stock[31 March Y]` |
| Net additions as % of dwelling stock | `100 * net_additions[FY Y/Y+1] / stock[31 March Y]` |

Beginning-of-financial-year stock means the 31 March immediately preceding
1 April at the start of that flow year. Do not substitute end-year, average or
latest unrelated stock. Each numerator/denominator and each growth endpoint must
be geographically/definitionally compatible and temporally eligible at the same
forecast cutoff. For monthly rent/HPI growth retain comparable same-vintage endpoints as in the
existing dictionary. Annual ASHE/population growth uses comparable consecutive-year
definitions and separately traced eligible annual editions under T1/T2; an ASHE
workbook need not contain both years. If a compatible eligible endpoint/edition is
absent, retain NULL with reason/lineage rather than mix incompatible definitions
or interpolate.
A later backcast remains explicitly approximate under T1/T2; derived results
inherit the weakest timing/vintage evidence from all inputs. Ratios become eligible
no earlier than both input editions, even when the beginning-year stock release
is later than the flow release. Reject zero/non-positive denominators; missing
endpoints retain NULL. No rounding, annual-to-month disaggregation, compounding of
carry-forward values or automatic row exclusion. Store endpoint selection IDs,
raw measures, formula version, units, periods and availability in lineage. These
calculations are candidate-feature construction, not missing-value imputation.

Task 016 retains all supportable earlier execution months and sufficient supporting
observations, without a fixed 2016 start or a common non-null-feature start.
Earliest source periods differ from earliest supportable execution months;
unverified retrospective histories are explicitly approximate, never backdated. Preserve every expected row for requested months even
when derived candidates remain NULL. Model development decides training eligibility,
remaining missingness treatment and final predictors. Household growth, student
share and residential planning counts remain excluded; new homes permitted deferred.

## 4. Cutoff, eligibility and numerical vintage

Maintain a versioned monthly run ledger from retained release evidence. Under
approved D1 reconstruct after relevant scheduled data releases and MPC
announcements, within the execution month, using verified dates where available.
Flag incomplete-evidence approximations and preserve Option B. Record dependencies and the
chosen cutoff without fabricating a timestamp from an edition month or retrieval.
An actual historical execution log, if available, takes priority for that run.

Availability is an interval when evidence is coarse: an exact timestamp is a
point, a verified publication date spans that local date, and a verified month
spans that month. Preserve precision/timezone; unknown is not midnight UTC.
An edition is certainly eligible only if its latest plausible availability is
no later than the cutoff. A cutoff overlapping the interval is ambiguous, not
certified eligible. D1 approves no invented exact timestamp or fixed day, including
Task 015's proposed next-local-day default. Retain date/window precision and flag
approximations rather than asserting intraday certainty. T3
does not require minute-level MPC history. In particular, effective date alone
does not establish that a same-day Bank Rate announcement preceded execution.

Selection order for each feature/scope/cutoff:

1. Establish period/publication eligibility independently from statistical value
   vintage; reject contradictory geography candidates and incompatible measures.
2. Among historically eligible periods choose the most recent native observation
   period, preserving its full bounds. Do not search for a later value just because
   the selected period's numeric cell is suppressed. Record missingness instead.
3. For that period apply T1/T2 first release, else earliest identifiable retained,
   else a disclosed retrospective proxy. Original value identifiable in a later
   archive can be exact only with evidence of original numerical identity and
   original availability; the archive's retrieval date alone proves neither.
4. If the earliest retained numerical version itself postdates cutoff, it cannot
   be a genuinely eligible historical value. Keep that actual edition date and
   mark proxy use explicitly. Unknown original publication is unresolved, not an
   ordinary one-/two-month subtraction. IUMZID4 keeps its specific recorded-value
   policy even where that makes reconstruction uncertified.
5. Apply only approved transformations with eligible inputs; attach lineage and
   inherit uncertainty from every contributor. No proxy may enter an exact claim.

Use `timing_class` = verified_timestamp / verified_date / verified_window /
assumed / unknown. `predictor_pit_status` is exact only with evidenced original
numerical identity, sufficient publication eligibility, resolved cutoff and no
proxy dependency; otherwise approximate or unresolved. Geography assumptions are
reported separately, so exact temporal evidence is never called boundary proof.
Primary labels have their own vintage/quality status and assessment date; their
post-cutoff publication is expected and cannot be joined into features.

With incomplete release information produce an unresolved run-ledger entry and
882 inspectable rows, not an invented historical day. T1 permits retrospective
approximation; D6 defers training/evaluation sample eligibility to model development.
Preserve exact/approximate/unresolved statuses rather than dropping such rows. Report evidence counts by source/month, not a fictitious complete
PIT coverage percentage. Task 014.12's 76 evidence units are not forecast months.

Task 015.1 refines T7-B by stage. Historically select the latest eligible published
observations, preserving dates, release evidence and provenance. In future
production, report delayed ONS rental releases to the owner: wait unless the
owner explicitly authorises the previous available rental observation. There is
no automatic rental fallback. Report delayed or unusually old predictor values;
the owner decides proceed/wait for exceptional delays. Ordinary annual/quarterly
carry-forward is preserved. No arbitrary maximum age, target-label imputation or
shift of Option B is allowed. No scheduler is implemented here.

## 5. Geography and approved reconstruction

Use the pinned `configs/ons_lad_apr2025_v2.csv` and PIPR reference boundaries.
Modern matching statistical codes are assumed compatible unless contrary
evidence exists, per 014.10; retained research `Unverified` labels remain evidence
labels, not a reason to reopen broad boundary research. Direct-compatible and
reconstructed observations must have distinct methods in audit metadata.

Apply Decision A aliases Barnsley E08000016 -> E08000038 and Sheffield
E08000019 -> E08000039 without numerical adjustment. Apply B1 Gateshead
E08000020 -> E08000037, Northumberland E06000048 -> E06000057,
East Hertfordshire E07000097 -> E07000242 and Stevenage E07000101 -> E07000243.
Keep originals and approval references; these are accepted approximations, not
zero-impact findings. Issue E: HPI joins on verified code, never name; preserve
native names and display reference names.

An adapter preserves old numeric identifier strings, source family and row/cell
identity: ASHE legacy 68/69 can identify both LA and aggregate rows. Never map on
the bare identifier alone. A mapping must resolve a source row to at most one
target per measure/period/edition. Direct and predecessor candidates must not
both contribute to the same target. Coexisting alias/current rows with conflicting
values fail selection; identical duplicates still require recorded resolution,
never a blind `drop_duplicates` or many-to-many modelling join.

Reuse retained [dated predecessor rosters](../reports/data_audits/014.3/predecessors.json)
as evidence to validate the authorised variable-specific mapping, not as blanket
approval to aggregate every field. Confirm complete disjoint membership, same
period/measure/vintage and original source-row identity before count summation.
Somerset's pre-/post-April-2019 roster must not include both intermediate Somerset
West and Taunton and its predecessors. Dorset excludes Christchurch; the known
2015-2017 ASHE current-family old-county candidate must be rejected despite its
modern label. The separately retained compatible ad hoc evidence is not silently
onboarded as a production replacement. Leave the affected field missing and
retain NULL under D5; no replacement estimates enter initial preparation.

**Deferred model-development methodology, not initial preprocessing:** ASHE
predecessor means remain restricted to **24 LA-years**: North/West Northamptonshire
2015-2019 each; Cumberland/Westmorland and Furness 2015-2021 each. Use all available
numeric compatible predecessor medians, two if two, one directly if one, null if
none. Expected roster count is not changed by suppression; record contributors,
expected/actual counts, original medians/CVs/markers and `partial_estimate` when
0 < actual < expected. For four-predecessor rosters three available medians are
also averaged. The eight historically incomplete cases are allowed partial
estimates under revised T5, not declared recovered inputs. No weighting or median
of medians; no expansion to other reorganisations.

**Deferred model-development candidate, not initial preprocessing:** UMB regional
imputation applies only to identified missing target LA/window cases.
Donors must be other eligible LAs in that region, same ITEM/measure and exact
rolling window, with numeric original rates, approved geography and eligible
publication/vintage. Exclude self, region aggregates, duplicate aliases, future
releases and already-imputed rates; compute unweighted arithmetic mean once.
Pin regional membership evidence with the mapping and preserve donor IDs/values
and count. Unknown region cannot be guessed from a name. Retro-proxy donors
propagate approximation and cannot enter exact rows. Do not average rates across
predecessors, borrow another region/window or substitute confidence margins.
Under D4, an empty suitable donor pool retains NULL, with no alternative fallback.
Initial preparation retains missing rates as NULL without constructing donor means.

Missing predecessors invalidate a count sum (null plus missing-input reason),
and population aggregation requires the same valid non-overlapping source/period
contracts. ASHE's partial mean remains documented but its execution is deferred. Migration gross flows must
not be summed across predecessors, since internal moves can cross predecessor
boundaries. Preserve missing net migration absent compatible official observations.

## 6. Missingness, construction and downstream use

Source absence, suppressed/non-numeric source cells, publication not yet eligible,
unknown availability and invalid mapping remain distinct. A reconstructed numeric
value retains its original missing trigger and transformation method; a proxy is
not a missing observation. Newer annual publications are not expected each month:
ordinary carry-forward is not imputation or evidence of an overdue release.

Any missing predictor leaves the row in the construction panel. A corrupt input
schema or invalid join prevents publishing a validated build; an isolated invalid
geography candidate is quarantined with a null field and explicit diagnostic,
not silently accepted or used to remove its LA. D2 preserves every expected row;
D6 defers model-ready/sample eligibility and final feature selection to model
development. Historical PIPR coverage is already validated: do not repeat that
investigation absent new evidence. Routine structural checks are still required. No entire authority/month is removed for
one missing predictor; no new fill, winsorisation, missingness features or
numerical quality thresholds are introduced. Never carry forward target labels.

## 7. Execution stages (implemented in Task 016)

```mermaid
flowchart LR
  A[Pinned immutable ingestion manifests] --> B[Native observation adapters]
  B --> C[Geography candidates and validated rosters]
  L[Versioned cutoff and policy ledger] --> D[Period eligibility and vintage selection]
  C --> D
  D --> E[Approved arithmetic and lineage]
  E --> F[882-row monthly skeleton and feature projection]
  T[Separately selected PIPR labels] --> F
  F --> G[Validation then immutable build publication]
```

Adapters emit observations/editions without changing ingested tables. Geography
stage emits candidates and mappings without collapsing numerical vintages.
Selection consumes cutoff-ledger and evidence; reconstruction consumes selected
contributors, so a future contributor cannot sneak through a precomputed aggregate.
Assembler left-joins selections onto the full skeleton with explicit join
cardinality assertions. Labels run in a separate path and may be refreshed only
as a new build. A single explicit comprehensive candidate schema feeds historical and production
construction; only the label path differs. A separately versioned model-development
selection later chooses actual predictors and missing-value handling. Future inference pins the actual
execution cutoff and available ingested editions; historical rebuilds pin the
reconstructed ledger. No live network lookup or system-clock default belongs in
selection. Failures leave the last validated build intact; retry uses identical
inputs. Model training later fits learned transforms on training partitions only.

## 8. Validation and implementation acceptance evidence

These are **future tests to implement**, not tests claimed to have run in Task
015. Critical failures stop publication and preserve previous builds. Limitations
publish only with explicit audit classification; downstream sample admission is deferred.

| ID / test | Expected outcome | Failure behaviour | Required implementation evidence |
|---|---|---|---|
| V1 keys/cohort | Exactly reference set x {1,2,3} per requested month; 882 unique keys, no null keys | Stop build on extra/missing/duplicate key | Anti-joins, per-month counts; injected duplicate and excluded-LA fixtures |
| V2 Option B | Every target = execution + 12 calendar months | Stop build | December rollover/leap-year and delayed-PIPR fixtures; zero mismatches |
| V3 eligibility | Exact inputs have availability upper bound <= cutoff; Bank Rate announced and effective <= cutoff | Reject candidate; stop any false exact claim | Before/after release, ambiguous date, no-MPC, future-effective and exceptional-event fixtures |
| V4 vintage | First original preferred, else earliest retained; proxies retain true later edition date; IUMZID4 recorded policy preserved | Stop wrong numerical tier or silent backdate | Competing edition/revision fixtures and selection trace, including later archive with certified original value |
| V5 labels | Exact target-month/LA/bedroom outcome; first/earliest target vintage; immature label stays null | Stop wrong join or filled target | Label-vintage trace; perturb labels and prove feature table unchanged |
| V6 leakage | Future editions, donor rates and learned statistics cannot affect earlier exact features | Stop leakage; disclosed proxy classified approximate | Append future releases and assert unchanged eligible exact outputs; split-boundary checks at later modelling stage |
| V7 geography | Alias mapping unique; original identity retained; correct disjoint rosters | Stop ambiguous mapping/duplicate join; isolate unsupported candidate | A/B1/HPI-name fixtures, ASHE 68/69 collision, Dorset rejection, Somerset intermediate double-count test |
| V8 ASHE | Initial missing earnings stay NULL; known Dorset candidates rejected; no predecessor mean executed | Stop any new non-additive replacement | Fixtures preserving source numeric values/suppression and NULL; assert no predecessor-mean output. Documented all/three/two/one/none and 24-case checks belong to later authorised model development |
| V9 UMB | Initial missing rates stay NULL; no regional imputation | Stop initial regional-mean output | Missing/suppressed-rate fixtures; later authorised imputation tests same-region/window eligible donors and NULL for empty pool |
| V10 counts/density/migration | Complete compatible sums; area > 0; valid net flows; original fractional counts and negative net additions preserved, no rounding | Stop invalid arithmetic/unit/rounding; missing inputs remain NULL | Independent sums/division; population overlap/contract rejection, incomplete roster/zero-area, fractional and negative-count fixtures |
| V11 periods/units | GBP/month vs GBP/year, % vs fraction, km², annual/financial/rolling bounds and HPI base retained | Stop contract mismatch | Source-to-contract assertions; native FY and 12-month UMB examples |
| V12 missingness/provenance | Every value/null has selection lineage; all FKs resolve; approximation inherits weakest input status | Stop orphan/false-exact records; documented missingness acceptable | State-count reconciliation and FK checks; no numeric suppression sentinel |
| V13 mode parity | Identical approved cutoff/input/config yields identical comprehensive candidate columns in historical and inference construction; production exceptions separately authorised | Stop mismatch | Column/schema/hash comparison with labels disabled; audit columns excluded |
| V14 reproducibility | Same pins yield same sorted semantic values/lineage and content hashes | Stop divergent/conflicting rebuild | Two offline rebuild comparisons, stable tie handling, manifest dependency/code hashes |
| V15 immutability | Ingested bytes/manifests unchanged; failed build cannot replace valid output | Stop mutation/publication | Before/after SHA-256 inventory and simulated failure/retry evidence |
| V16 delayed sources | Historical latest eligible values; production delayed rental use requires explicit owner approval; exceptional predictor delays reported | Hold affected production decision pending owner action; preserve skeleton and target | With/without approval fixtures, prior-edition provenance, unusual-delay report, no automatic rental fallback or maximum-age threshold |
| V17 candidate formulas | Growth lags 3/12 months and consecutive annual endpoints; both supply ratios are percentages (100 times flow / compatible beginning-FY stock); retain original measures | Stop wrong formula/denominator or future input; missing endpoint yields NULL without row loss | Independent endpoint/ratio arithmetic, late stock-publication, zero denominator, missing lag and fractional precision fixtures |

No arbitrary coverage percentage, maximum age or generic tolerance is set.
Compare arithmetic to independently calculated expected values with explicit
floating-point representation handling; do not turn Task 011's observed 0.5
difference into a universal tolerance. Source CVs, revisions, partial ASHE and
flagged retrospective histories are limitations, not automatic rejection rules.

## 9. Approved D1-D7 and remaining implementation limitations

The owner decisions in [Task 015.1](015.1-incorporate-approved-preprocessing-decisions.md)
are **Approved**, superseding the Task 015 proposals. The original Task 015 archive,
merged PR #21 and Git history retain the proposal record; those proposals are not
operating defaults. In particular no next-local-day cutoff, all-882-rent publication
gate, initial regional averaging, restricted source-level-only projection or
half-away-from-zero rounding is approved by the earlier proposal.

| Decision | Approved current requirement | Reconciliation / checkpoint |
|---|---|---|
| D1 | Historical reconstruction after relevant scheduled releases/MPC within execution month; verified dates preferred; incomplete evidence flagged; no fabricated timestamp or fixed day; Option B unchanged | Ledger must expose uncertainty and exceptional month-end conflicts, not invent dates |
| D2 | Preserve all expected LA-bedroom-month rows, permit missing predictors, authorised additive reconstruction, other missing values NULL; no repeat historical PIPR investigation absent new evidence | Production delayed ONS rent is reported; owner chooses wait or explicitly approves previous observation, never automatic fallback |
| D3 | Historical latest eligible published observations with dates/evidence/provenance | Report production delays/unusually old predictors; owner decides exceptional proceed/wait; no arbitrary maximum age |
| D4 | Initial missing unemployment stays NULL; imputation deferred to model development | Same-region/same-period mean retained as candidate methodology; empty eligible pool stays NULL |
| D5 | Only compatible authorised Dorset ASHE observations; reject known incompatible candidates and preserve unavailable earnings NULL | No replacement estimates in initial preparation |
| D6 | Comprehensive underlying measures plus agreed growth/ratios, beginning-FY stock denominator; maximum supportable history without a fixed start (Task 016 supersedes provisional 2016) | Final predictors, remaining missingness treatment and training-sample eligibility deferred to model development; exclusions unchanged |
| D7 | Preserve original numerical precision including fractions and valid negative net additions | Supersedes initial-preparation rounding requirement; model-specific rounding deferred until needed |

Stage boundaries: ingestion retains immutable source values. Preprocessing performs
only authorised compatible additive reconstruction and eligible candidate formulas.
ASHE available-numeric predecessor means (including revised T5 partial treatment)
and UMB regional means from Tasks 014.10/014.13 remain documented methodologies,
but Task 015.1 defers their execution to model development. Source-provided
publisher imputation remains a source-quality fact; it is not newly performed
project imputation. Production exceptions require the owner actions in D2/D3.

Proceed with documented limitations: ISS-003/004/005/009/011/012/013/014/015/016
retain evidence/implementation validation work; no D1-D7 policy reapproval is
required. Implementation must still pin source editions and compatible geography,
record unresolved cutoff windows/exceptional scheduling and evidence gaps, and
verify formulas/lineage. Nulls do not block construction. D6 leaves final predictor
selection and training-sample eligibility to model development. Concrete production
rental/predictor exceptions await owner decisions only when they occur. No further
broad source/geography research or PIPR coverage reinvestigation is authorised.
ISS-010/017 stay Deferred/excluded; ISS-022 blocks affected new automated ONS
acquisition, not this design. Owner-approved intentional Public visibility is not
a blocker; ISS-020 historical exposure evidence remains separate and unchanged.
No issue is closed solely because a policy was documented.

Recommended separately authorised sequence: pin adapters/contracts and release
ledger; validate geography/additive reconstruction; implement vintage-safe candidate
formulas and full row assembly with separate labels; prove leakage, preservation,
precision and historical/production schema parity. Then model development chooses
predictors, missing-value treatment and eligible training samples; production
execution reports exceptions for owner action. Task 016 separately authorises implementation; model development still requires owner review.


## Task 016 implementation and historical-coverage clarification

Latest authority: [Task 016](016-complete-modelling-dataset-preprocessing-pipeline.md).
Ingestion remains immutable. The implementation uses explicit source inventory
`configs/preprocessing_sources.json`, native-schema adapters, shared selection/
feature logic and immutable hash-addressed build outputs. See [execution guide](../README.md#modelling-dataset-preprocessing-task-016).

No default January 2016 restriction: default candidate historical range begins
after the earliest retained complete PIPR observation period and ends at the latest evidenced approved source-edition month. This earliest candidate month is an **approximation** where
original release dates are unverified, not proof a PIPR forecast was possible then.
No source-observation date is rewritten as publication date. Unknown monthly
release/MPC schedules retain NULL `cutoff_at` and an unresolved execution-month
interval. Month bounds are mathematical interval bounds, never actual execution
timestamps. Values from those runs cannot be labelled exact. Numerical vintage
and actual edition publication remain separate. Unknown history uses expressly
flagged retrospective proxies; ordinary HPI lag is only an approximation diagnostic/
selection safeguard, never a replacement for verified eligible releases.

Production mode requires an explicit evidenced cutoff ledger, verified schedule,
rental release status and owner exception approval when delayed older rent is used;
no scheduling is implemented. Default historical builds may report partial inputs;
`--require-complete` fails before publication if any pinned table/manifest is
unavailable. Missing input filenames are listed, not silently substituted. This
does not certify a complete dataset where source inputs are unavailable.


### Task 016 continuation: recovered full-source contracts

The original missing-bundle report described the original checkout only. The
three retained snapshots were found in the sibling clean checkout and restored
without byte changes; see the [recovery record](../reports/data_audits/016/source-recovery.json).
No source regeneration or substitution is involved. The full-source quality report
now separates missing inputs from genuine source/derived NULLs.

Population `detail2022` contains both 2021- and 2023-geography sheets. Native
observations are retained from both. Identical same-code/period/edition values
can have an explicit equivalence resolution to a deterministic native locator;
no arithmetic, imputation or alias conflict is hidden by that resolution. Different
values and original-code/alias coexistence remain critical failures. The population
measure definition remains usual-resident mid-year counts across approved compatible
codes; geography vintage is preserved independently. Complete population predecessor
sums still require a consistent native geography vintage.

Verified annual period-release evidence is a separate field from edition publication.
It constrains the retrospective selection path as well as exact selection: a known
new annual period cannot enter before its evidenced release merely because a later
retrospective numerical edition exists. Unsupported periods retain uncertainty rather
than invented release dates. Reusing one source value as a current level and a growth/
ratio endpoint must reuse its selection/native references without duplicate input rows.


### Task 016.1 integrity remediation contract

Schema `modelling-v3` preserves the 25 numerical candidates and approved
methodology. Bank Rate eligibility additionally enforces its date-grained
effectivity at an evidenced actual UTC cutoff, or the conservative earliest
interval bound for verified eligibility. Date-only announcement evidence must
precede that boundary; no intraday release time is invented. Unresolved monthly
retrospective proxies retain their existing approximate classification and the
approved same-month T3 treatment. An explicit cutoff timestamp must be aware and
within its declared UTC date bounds; exact validation independently checks
effectivity.

Configured source table paths must be registered basenames, resolving inside
their intended bundle. Every consumed main/auxiliary source table is parsed from
the same byte buffer whose checksum was verified. Immutable inputs are rechecked
before publication as before.

`observations` remains exclusively native. New `reconstructed_candidates` has
`candidate_id`, explicit `record_kind=reconstructed`, source dataset/edition,
measure/unit/period, target, method, value and expected contributor count, with
availability/certification metadata. `geography_mappings` now has a unique
`mapping_id`, native `observation_id`, nullable `candidate_id`, explicit record
kind, measure/unit and contributor order. Native direct/alias mappings have no
candidate ID; reconstructed mappings have one row per native contributor. Both
FK paths, complete disjoint roster membership, source identities/contracts,
arithmetic and agreement with selected native inputs are validated. Generated
candidates are never presented as ingested observations. This repairs provenance
and changes mapping-row counts; it does not alter approved additive arithmetic.

See [Task 016.1](016.1-remediate-data-integrity-review-findings.md) and the preserved
[Task 016.R findings](016.r-independent-data-integrity-review.md).

## Task 016.2 migration-rate extension - 5 December 2026

The current schema has 27 candidates, retaining all original 25 unchanged.
Add `net_internal_migration_per_1000` and
`net_international_migration_per_1000` as 1,000 times the selected annual net flow
divided by compatible population at 30 June immediately before its 1 July start.
Both inputs use existing selectors independently; no latest-population substitution,
new lag, migration-flow aggregation, imputation or training is introduced.
The dictionary records units, NULL reasons and ordered dependency provenance.
See [approved task](016.2-add-population-normalised-migration-features.md) and
[validation evidence](../reports/data_audits/016.2/README.md).

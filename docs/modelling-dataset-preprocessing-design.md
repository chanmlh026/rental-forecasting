# Modelling dataset preprocessing specification

Task 015, 30 November 2026. **Design only; implementation is not authorised.**
Baseline: `43f84a15ce558f37ba294c744305d8a3d81abed3`, latest main including
merged PR #20. Requirements: [verbatim task](015-modelling-dataset-preprocessing-design.md).
Authority: [dictionary Sections 4/6 and dated 014.10/014.13 decisions](data-architecture-and-dictionary.md),
[Phase 2 journal](development-journal/02-data-preparation.md),
[issue register](issue-register.md). The supplied repository instructions' Option A
pointer is superseded by the current approved Option B; historical approvals remain history.

## 1. Boundary and existing interfaces

The initial dataset covers the pinned 294 English LAs, bedrooms 1/2/3 and
execution months from 2015 through 2026 where information exists. Publication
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
`processing`, `features` and `pipelines` are currently package placeholders;
all stages described below are proposed functionality, not existing APIs.

Use existing pandas/pyarrow and JSON/TOML, with no new dependencies or service.
Keep production transformations in `src/processing/`, feature projection in
`src/features/`, and a thin coordinator in `src/pipelines/`. Configuration belongs
in `configs/`; reuse storage settings. No fitting, encoding, scaling, train/test
splitting or model execution belongs in dataset assembly.

## 2. Dataset contracts

Proposed storage: `data/processed/modelling/build={build_id}/`, ignored by Git.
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
| Named predictor columns | nullable float64 | Only approved projection listed below; units fixed by schema |
| `predictor_pit_status`, `row_status` | string enums; required | Evidence summary and construction/readiness state, never model features |

Generate the full reference cross-product: **882 keys per execution month**,
including missing-input and unresolved-cutoff rows. Constructing a row does not
assert it is eligible for model fitting or a publishable forecast. A missing
label is normal for inference and immature history. Label-ready historical rows
require an observed numeric target and label lineage, not forward-filled outcomes.
No requirement for a future label may influence predictor selection.

Example: execution November 2026 targets November 2027. October rent may be
current, or September if the next release is delayed; both target November 2027.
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
approved_code_alias / predecessor_sum / predecessor_mean / regional_mean /
density_derived; `vintage_tier` = first_release / earliest_retained /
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
| CPI D7G7 / CPIH L55O | Calendar month; published annual inflation % | Latest eligible monthly rates, normally one-month lag. No recalculation from indices. D7BT/L522 index histories remain retained audit inputs, not extra predictors. |
| UK HPI / all-property GBP price and published index | Calendar month; GBP and index with retained base | Latest eligible month, normally two-month lag; T1/T2 vintage hierarchy. Keep price/index separate; no rebasing, annual-growth derivation or inference of LA vintages from England revision matrices. Projection choice remains D6. |
| IUMZID4 / BTL mortgage rate | Calendar month; % | Latest eligible observation, ordinary one-month lag, T4 earliest-recorded including provisional value. Preserve entire recorded revision chain and uncertified/backfill flags; no correction for accepted 2018/2019 regime breaks. Current fifth-working-day cadence cannot date all history. |
| Bank Rate | Effective-date events; % | T3 latest publicly announced AND effective by cutoff; same-month scheduled MPC decision incorporated after announcement. Carry unchanged rate; no full-month mean or artificial monthly lag. |
| Nomis UMB / published rate | Quarterly updates of overlapping 12-month periods; % of economically active residents 16+ | NM_127_1 ITEM 2 / MEASURES 20100; retain paired 20701 uncertainty in audit. Select latest eligible update, keeping native start/end. Same-quarter means mean same published rolling window, not single-quarter unemployment. Identified missing cases only: cutoff-eligible other-LA regional mean under Section 5. No APS/M01 substitution. |
| ASHE / earnings | Annual tax year 6 April to 5 April; GBP/year | Residence Table 8.7a All D gross median; retain 8.7b CV/markers. T5 verified edition-to-bulletin dates and T2 hierarchy, then carry forward. Scoped predecessor mean below; never describe as exact combined median. |
| Population / population audit input | Mid-year reference date; persons | T6 latest eligible compatible official retrospective estimate preferred; later backcast used historically is a flagged proxy, not an exact PIT observation. No automatic predecessor summation or new population-level predictor. |
| Population density | Mid-year; persons/km² | Prefer compatible published MYE5 density. Only when genuinely absent derive population / compatible area in km², area > 0; both inputs need eligible vintages/reference compatibility. Not a response to an unreleased publication. |
| Migration / net internal and net international | Year 1 July to 30 June; persons | Latest eligible official retrospective LA observations; preserve native year and components. Where net computed from published components, inflow minus outflow from same compatible period/edition; no unsupported predecessor gross-flow aggregation. |
| Table 125 / total dwelling stock | Stock at 31 March; dwellings including vacants | Latest eligible compatible official value; otherwise complete disjoint predecessor sum. Separate from households/private rented stock; keep original unrounded values in lineage. |
| Table 123 / new-build completions and net additional dwellings | Financial year 1 April to 31 March; dwellings | Exclusive modelling flow source; latest eligible annual values carried forward, complete compatible predecessor sums if necessary. Negative net additions permitted. Table 122 audit-only. Round model-ready counts only after D7; ratios await D6. |

Annual and quarterly values change only when a newer eligible observation is
released, not on 1 January or an assumed summer/autumn publication date. A newly
published revision of an older period does not displace a newer eligible period
merely because its edition is newer. Density calculations and reconstruction
inherit the latest availability of all dependencies and their weakest evidence.

Current rent, Bank Rate, BTL rate, inflation rates, earnings, UMB, density and net
migration form the source-defined core. Housing counts and HPI have their approved
source definitions, with projection/rounding gates below. Existing proposed rent
growth (3/12 months), earnings growth, population growth, house-price growth and
supply ratios are **not automatically authorised features**. Their source
dependencies are covered above; definitions/projection need D6 before construction.
Do not add population/stock levels merely because they are intermediate inputs.
Household growth, student share and residential application counts stay excluded;
new homes permitted stays deferred. Audit age and missingness flags are excluded
from the model projection, as are all label, cutoff and provenance columns.

## 4. Cutoff, eligibility and numerical vintage

Maintain a versioned monthly run ledger from retained release evidence. First
resolve which releases are essential/common-run triggers under D2; then assemble
their evidenced publication events plus the month's scheduled MPC announcement.
Recommend D1's evidence-based post-release cutoff. Record dependencies and the
chosen cutoff without fabricating a timestamp from an edition month or retrieval.
An actual historical execution log, if available, takes priority for that run.

Availability is an interval when evidence is coarse: an exact timestamp is a
point, a verified publication date spans that local date, and a verified month
spans that month. Preserve precision/timezone; unknown is not midnight UTC.
An edition is certainly eligible only if its latest plausible availability is
no later than the cutoff. A cutoff overlapping the interval is ambiguous, not
certified eligible. D1 must approve the operational date-level convention; T3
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
approximation; D6 sets how such rows enter training/evaluation and how results
are labelled. Report evidence counts by source/month, not a fictitious complete
PIT coverage percentage. Task 014.12's 76 evidence units are not forecast months.

T7-B: a genuinely delayed monthly update can retain the latest previously
published valid observation, with actual edition and delay recorded, when
essential validation passes. It does not authorise substituting a suppressed
new observation, unlimited staleness, label imputation or moving the target.
No scheduler or fallback dates are implemented here.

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
record a specific owner/source decision if existing approved inputs cannot supply it.

ASHE predecessor means are restricted to **24 LA-years**: North/West Northamptonshire
2015-2019 each; Cumberland/Westmorland and Furness 2015-2021 each. Use all available
numeric compatible predecessor medians, two if two, one directly if one, null if
none. Expected roster count is not changed by suppression; record contributors,
expected/actual counts, original medians/CVs/markers and `partial_estimate` when
0 < actual < expected. For four-predecessor rosters three available medians are
also averaged. The eight historically incomplete cases are allowed partial
estimates under revised T5, not declared recovered inputs. No weighting or median
of medians; no expansion to other reorganisations.

UMB regional imputation uses identified missing target LA/window cases only.
Donors must be other eligible LAs in that region, same ITEM/measure and exact
rolling window, with numeric original rates, approved geography and eligible
publication/vintage. Exclude self, region aggregates, duplicate aliases, future
releases and already-imputed rates; compute unweighted arithmetic mean once.
Pin regional membership evidence with the mapping and preserve donor IDs/values
and count. Unknown region cannot be guessed from a name. Retro-proxy donors
propagate approximation and cannot enter exact rows. Do not average rates across
predecessors, borrow another region/window or substitute confidence margins.
Empty donor pool is D4, not a new fallback method.

Missing predecessors invalidate a count sum (null plus missing-input reason),
whereas ASHE's partial mean is specifically approved. Migration gross flows must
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
not silently accepted or used to remove its LA. Model-ready eligibility and
production completeness remain D2/D6. No entire authority/month is removed for
one missing predictor; no new fill, winsorisation, missingness features or
numerical quality thresholds are introduced. Never carry forward target labels.

## 7. Proposed execution stages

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
as a new build. A single explicit feature projection feeds both historical and
production modes; only the label path differs. Future inference pins the actual
execution cutoff and available ingested editions; historical rebuilds pin the
reconstructed ledger. No live network lookup or system-clock default belongs in
selection. Failures leave the last validated build intact; retry uses identical
inputs. Model training later fits learned transforms on training partitions only.

## 8. Validation and implementation acceptance evidence

These are **future tests to implement**, not tests claimed to have run in Task
015. Critical failures stop publication and preserve previous builds. Limitations
publish only with explicit audit classification and approved admission policy.

| ID / test | Expected outcome | Failure behaviour | Required implementation evidence |
|---|---|---|---|
| V1 keys/cohort | Exactly reference set x {1,2,3} per requested month; 882 unique keys, no null keys | Stop build on extra/missing/duplicate key | Anti-joins, per-month counts; injected duplicate and excluded-LA fixtures |
| V2 Option B | Every target = execution + 12 calendar months | Stop build | December rollover/leap-year and delayed-PIPR fixtures; zero mismatches |
| V3 eligibility | Exact inputs have availability upper bound <= cutoff; Bank Rate announced and effective <= cutoff | Reject candidate; stop any false exact claim | Before/after release, ambiguous date, no-MPC, future-effective and exceptional-event fixtures |
| V4 vintage | First original preferred, else earliest retained; proxies retain true later edition date; IUMZID4 recorded policy preserved | Stop wrong numerical tier or silent backdate | Competing edition/revision fixtures and selection trace, including later archive with certified original value |
| V5 labels | Exact target-month/LA/bedroom outcome; first/earliest target vintage; immature label stays null | Stop wrong join or filled target | Label-vintage trace; perturb labels and prove feature table unchanged |
| V6 leakage | Future editions, donor rates and learned statistics cannot affect earlier exact features | Stop leakage; disclosed proxy classified approximate | Append future releases and assert unchanged eligible exact outputs; split-boundary checks at later modelling stage |
| V7 geography | Alias mapping unique; original identity retained; correct disjoint rosters | Stop ambiguous mapping/duplicate join; isolate unsupported candidate | A/B1/HPI-name fixtures, ASHE 68/69 collision, Dorset rejection, Somerset intermediate double-count test |
| V8 ASHE | Available-numeric mean only in 24 cases; expected/contributor counts correct | Stop wrong scope/arithmetic; null for zero contributors | All/three/two/one/none fixtures, suppressed-token preservation, partial flags and eight gap-case audit |
| V9 UMB | Same region/window, no self/imputed/future donors; arithmetic agrees | Stop invalid donor; null/policy gate for empty pool | Donor ledger and independent mean reconciliation; wrong-window, duplicate, empty-pool cases |
| V10 counts/density/migration | Complete predecessor sums; compatible area > 0; only approved net-flow construction; chosen rounding applied once | Stop invalid arithmetic/unit; missing inputs remain null | Independent sums/division, incomplete roster/zero-area and negative-net-addition fixtures; pre/post-round values |
| V11 periods/units | GBP/month vs GBP/year, % vs fraction, km², annual/financial/rolling bounds and HPI base retained | Stop contract mismatch | Source-to-contract assertions; native FY and 12-month UMB examples |
| V12 missingness/provenance | Every value/null has selection lineage; all FKs resolve; approximation inherits weakest input status | Stop orphan/false-exact records; documented missingness acceptable | State-count reconciliation and FK checks; no numeric suppression sentinel |
| V13 mode parity | Identical cutoff/input/config yields identical feature projection in historical and inference modes | Stop mismatch | Column/schema/hash comparison with labels disabled; audit columns excluded |
| V14 reproducibility | Same pins yield same sorted semantic values/lineage and content hashes | Stop divergent/conflicting rebuild | Two offline rebuild comparisons, stable tie handling, manifest dependency/code hashes |
| V15 immutability | Ingested bytes/manifests unchanged; failed build cannot replace valid output | Stop mutation/publication | Before/after SHA-256 inventory and simulated failure/retry evidence |
| V16 delayed sources | Prior eligible valid value plus delay/edition flag; unchanged Option B target | Pending policy exception blocks affected release, not skeleton construction | Normal/delayed/unacceptably stale and unknown-release fixtures; approved D1-D3 configuration |

No arbitrary coverage percentage, maximum age or generic tolerance is set.
Compare arithmetic to independently calculated expected values with explicit
floating-point representation handling; do not turn Task 011's observed 0.5
difference into a universal tolerance. Source CVs, revisions, partial ASHE and
flagged retrospective histories are limitations, not automatic rejection rules.

## 9. Remaining owner decisions

Seven decision groups below are **Proposed — Not Approved**. They concern
unresolved implementation choices, not reapproval of T1-T7 or broad geography.
Only affected implementation stages must wait; contracts/adapters and fixtures
can be prepared under separate authorisation without selecting these defaults.

| ID / issue | Concrete problem and practical alternatives | Recommendation, accuracy/leakage/maintenance implications |
|---|---|---|
| D1 / ISS-014,004,005 | A month has a late MPC announcement and only date-level source releases. Choose evidence-led post-release day-level execution, or restrict historical exact runs to documented execution timestamps. Missing evidence cannot support either an invented day or universal fallback. | **Proposed — Not Approved:** use a versioned Europe/London day-level post-trigger ledger, UTC storage, after the latest essential release and scheduled MPC; date-only evidence admits from the next local day unless documented post-release execution exists. No-MPC months follow essential releases. Multiple/exceptional events use only announced/effective information at the chosen cutoff; conflicts crossing month-end require explicit owner exception, with unresolved historical runs flagged. Restrict exact claims where timing remains unknown. Preserves history with disclosed day granularity and a small ledger; avoids intraday invention. |
| D2 / ISS-015 | Rent is present for 881 series and one predictor is absent elsewhere. Require complete inputs for all 882, or retain all rows with readiness states and release only under a defined essential-input contract. | **Proposed — Not Approved:** keep all 882 construction rows; require numeric eligible current rent for each publishable series plus structural/leakage gates, allow other predictors null subject to later model support. Publish a common production run only when all 882 meet that rent requirement; otherwise hold release with a full diagnostic panel. This is a proposed essential-input/common-run policy, not current approval; avoids changing cohort but can delay a run. Owner may approve explicit partial release instead. |
| D3 / ISS-014,015 | A monthly observation is unchanged because a known publication is delayed; how long may it remain usable? Choose manual reviewed exceptions or per-source numerical maximum ages supported by evidence. | **Proposed — Not Approved:** use T7-B prior-valid carry-forward, flag each known missed expected release; review unresolved/prolonged exceptions per run before production publication. Do not invent age limits or infer delay from ordinary lag alone. Keeps pipeline simple and avoids automatic cancellation solely for delay; potentially stale values remain visible, and unknown availability is never exact. |
| D4 / ISS-012,015 | Every eligible LA rate in a target region/window is missing. Leave UMB null or hold affected forecast pending valid donors; no new imputation method is offered. | **Proposed — Not Approved:** retain null with `empty_donor_pool`, keep row, apply D2/later model eligibility. Sacrifices a value rather than borrowing future or unrelated rates; no extra algorithm to maintain. |
| D5 / ISS-003 | Dorset ASHE 2015-2017 current-family candidate conflicts with the required footprint. Keep affected field null using current production inputs, or separately authorise adoption of retained compatible ad hoc observations after source/edition checks. | **Proposed — Not Approved:** quarantine the known incompatible candidate and leave null unless existing authorised compatible inputs resolve it. No broad research or automatic replacement; avoids geographical contamination at cost of coverage. Source adoption is a separate bounded decision only if needed, not a prerequisite to unaffected adapters. |
| D6 / ISS-009,013,015,016,004 | Exact-only history excludes much of 2015 backcasts; the dictionary also proposes HPI/growth/supply variants without final feature projection. Choose exact-only model samples or evidence-labelled approximate history; approve an explicit feature allowlist rather than enabling every ingested measure. | **Proposed — Not Approved:** retain all construction rows, use separately identified exact and approximate sample views, label evaluation claims accordingly, require observed numeric labels for supervised views and no automatic complete-case predictor exclusion. For initial projection retain source-defined levels/rates; owner explicitly chooses HPI price/index/both and whether any proposed growth/ratio enters. Defer unapproved derived fields; if ratios requested, choose denominator reference date explicitly and require both vintages eligible. T2 primary label vintage remains settled. Wider history may contain revision information; separate evidence classes make this visible without presenting approximate backtests as exact. |
| D7 / ISS-009 | Table 123 has 100.5 dwellings (and potentially negative net flows). Round ties to even or away from zero, after or before summation? | **Proposed — Not Approved:** aggregate compatible original counts first, then round final model-ready dwelling counts to nearest integer with ties away from zero; preserve original and rounded values and rule version. This simple explicit convention can differ by one from ties-to-even; no temporal leakage. It fulfils whole-count intent without rounding each predecessor separately. No convention is selected by this design. |

### Dependency outcome and implementation sequence

Proceed with documented limitations for this design: ISS-003/004/005/009/011/012/
013/014/015/016 remain Open for evidence, affected decisions or implementation
validation. ISS-010/017 stay Deferred and excluded from initial modelling;
ISS-022 blocks affected new automated ONS acquisition, not offline design.
ISS-020 remains a public-release checkpoint; this task does not change visibility.
A read-only Task 015 check reports the repository currently PUBLIC. On resumption
the owner explicitly confirmed this is intentional and approved; public visibility
itself is not a submission blocker. Historical exposure/remediation evidence gaps
under ISS-020 remain Open. No new historical-object accessibility assessment was performed.
No issue is resolved by writing a design. No new overlapping issue is necessary:
D1-D7 fit existing register scopes. An unforeseen contradictory mapping must be
registered/referred to owner, never silently repaired with a new method.

Recommended separately authorised implementation sequence: (1) owner settles
D1-D4/D6/D7 and D5 only for affected ASHE use; (2) pinned adapters, contracts and
audit/ledger validation; (3) geography mappings and independent arithmetic
fixtures; (4) period/vintage selector with leakage tests; (5) approved transforms,
882-row assembly and separate labels; (6) offline repeatability/immutability and
mode-parity evidence; (7) owner review of remaining limitations before monthly
production scheduling or model development. **Do not begin implementation under
Task 015 authority.**

# Project Issue Register

This is the single index of material unresolved project decisions, known data
limitations and implementation dependencies. Detailed measurements stay in the
linked dictionary, audits and evidence reports. Initial review: 8 November 2026,
Task 006.7. Entries below are supported by repository evidence; proposed remedies
and ingestion batches are not approved decisions.

## How to use the register

Before a development task, scan the affected areas and required checkpoints.
For relevant unresolved entries, record one of these outcomes in the task's
normal report; no separate checklist file or automated system is required:

| Outcome | When it applies | Action |
|---|---|---|
| Proceed | No unresolved prerequisite affects correct execution of this task. | Continue within the authorised scope. |
| Proceed with documented limitations | The issue can be investigated or its limitation preserved safely within scope. | Record issue IDs, limitations and follow-up checkpoint; do not silently select a new methodology or substitute data. |
| Blocked - Approval Required | A material decision, unapproved substitution or necessary prerequisite prevents the affected work. | Stop that component; report issue ID, reason, required action/approval and viable alternatives. Continue independent, unaffected work when safe. |

An **Open** issue is not automatically a blocker. **Required Before** identifies
the earliest affected action, not a blanket prohibition on earlier research or
raw-source inspection. A blocked prerequisite cannot be bypassed by labelling it
Deferred. Any approval requirement belongs to the affected decision, not to
unrelated tasks. Task numbers 007-013 below refer to the dictionary's proposed
batches, which still require project-owner authorisation.

Preserve the approved 294-LA cohort, 1-/2-/3-bedroom rent-level target and Option B
12-calendar-month horizon from the forecast execution month. The existence of this register does not reopen those
decisions or establish acceptance thresholds. Current PIPR hard-failure/warning
rules remain unchanged.

## Issues

Issue descriptions identify a **Decision**, **Evidence gap**, or **Known
limitation** so an unresolved choice is not mistaken for an established defect.
Rows can combine these when they share one required action. Initial entries are
Open because no new resolution or approval was established by creating this
register.

| Issue ID | Issue | Category | Affected Area | Required Before | Status | Required Action / Decision | Evidence Reference |
|---|---|---|---|---|---|---|---|
| ISS-001 | Decision: median earnings measure and population definition | Methodology | ASHE median earnings / earnings growth | Task 009 selected-field contract, before implementing that measure | Resolved | 21 Nov 2026 Task 009.1: Resolved after explicit owner selection and workbook verification: residence-LA gross annual median pay, All (full-/part-time, both sexes), Table 8.7a All D. Native annual eligibility: adult-rate employee jobs held over a year; tax year ending 5 April. Owner accepts individual earnings versus household-income limitation; predictive usefulness untested. Growth is outside this approval. Original requirement (now satisfied for this definition): obtain project-owner approval for residence-based pay period, working pattern and sex breakdown. Keep employee earnings distinct from household income/GDHI; derive growth only from comparable definitions. | [Dictionary: E1 and GDHI context](data-architecture-and-dictionary.md#underlying-source-characteristics-and-evidence); [Task 009.1 audit](../reports/data_audits/009.1/README.md) |
| ISS-002 | Evidence gap: ASHE file access and field-level coverage | Data Availability | ASHE source acquisition | Task 009 ASHE parsing/publication | Resolved | 21 Nov 2026 Task 009.1: Resolved for demonstrated official access and measured field coverage: all 37 advertised ZIPs (2002–2026) obtained, including 27 paced retries after HTTP 429. Earlier 403 not reproduced; cause unproven. Annual pay/CV pairs verified; historical cohort limits remain under ISS-003/012. Future access failures require respectful retry/stop handling, not bypass or substitution. Original requirement (demonstrated access now satisfies this): resolve the recorded ZIP 403 through an accessible official extract; verify chosen fields and cohort/history. A changed variable or proxy needs owner approval; do not infer completeness from a landing page. | [Dictionary: E1 access limitation](data-architecture-and-dictionary.md#underlying-source-characteristics-and-evidence), [retrieval evidence](../reports/data_audits/006.2/predictor-exploration-evidence.json); [Task 009.1 audit](../reports/data_audits/009.1/README.md) |
| ISS-003 | Decision and known limitation: source codes and boundary vintages differ | Geography | LA predictors, historical geography, PIPR archives | First affected LA ingestion/join (proposed 008 onward), before applying mappings | Open | 21 Nov 2026 Task 009.2: owner explicitly approves preserving original geography at ingestion and resolving cross-dataset harmonisation together during preprocessing. Implemented original names/codes/row identities, per-edition discrepancy reporting and no mappings; 37 editions retained. This is a deferral of harmonisation, not its resolution. Task 009.1: pre-2012 legacy identifiers yield zero direct current-cohort GSS matches (not absent earnings); modern exact matches range 281–294. Codes 68/69 collide between aggregates and LAs in ten editions; retain row identity. No mapping applied; effective-dated code/boundary policy still requires owner approval. 21 Nov 2026 Task 009.3: owner retains deferral of cross-dataset geography harmonisation to preprocessing. Nomis TYPE424 yields 292 exact cohort matches: Barnsley/Sheffield use E08000016/E08000019 versus reference E08000038/E08000039. Retain original families/codes, newer-area missingness and period evidence; no mappings applied. Task 008 (21 Nov 2026): all 294 HPI codes match the approved reference; 11 name variants are preserved/flagged. Retrospective coverage does not certify historic boundary equivalence; no mappings applied. Verify effective-dated code/boundary compatibility, including Barnsley, Sheffield and predecessor authorities. Owner approval required for geography policy/mappings; preserve source codes and distinguish code mismatch from absent observations. Unaffected national sources can proceed when authorised. 22 Nov 2026 Task 009.4: production retains original TYPE424 codes; 292 exact matches and Barnsley/Sheffield discrepancies reconcile; no mappings applied. 22 Nov 2026 Task 010: nine offline source editions retain both native geography families and all levels. 2023 geography matches 292 target codes; 2021 matches 288. Barnsley/Sheffield observed at E08000016/E08000019 versus reference E08000038/E08000039; source notes do not explain changes. 2025 notes/edition geography wording differs; preserved/flagged. No mappings. 22 Nov 2026 Task 011: original current/former/DCLG codes, predecessor rows and uncoded aggregates retained. Latest exact matches 292; Table 123 first-year 277, with Barnsley/Sheffield and 2012-13 Gateshead code discrepancies unchanged. No mappings or boundary reconstruction. 22 Nov 2026 Task 014.1: Decision A methodology approved by the project owner: historical/current Barnsley and Sheffield identifiers resolve to E08000038/E08000039 in future preprocessing, retaining values without numerical adjustment solely for this boundary change and preserving original codes/vintages. Owner accepts the small-area/dwelling/population approximation to preserve useful history and avoid unnecessary adjustment/complexity; no empirical zero-impact claim. Official transfer date, historical review counts and retained population/stock values verified; 284 total-versus-additional wording remains inconsistent across official documents and is qualified in the decision record. Implementation, uniqueness/coexisting-code/duplicate-join validation and mapping provenance remain pending under Task 014. Issues B-E and other historical geography matters remain separate, unreviewed and unapproved in Phase 2; overall issue stays Open. Preserve Decision A and date/reason/evidence any future amendment. Task 012 Phase 1, 22 Nov 2026: native LPA codes/names/regions retained; exact cohort matches since 2015 range 283-294, latest four quarters 294. LPA responsibilities can cover part of LADs. Missing/legacy identifiers, 15 identical PS1 row pairs and historical PS2 shared missing-code groups retained/flagged with original record identities. No deduplication or mappings; Phase 2 Decision A and journal unchanged. 22 Nov 2026 Task 014.2: owner confirms B1 approval for the four minor 2013 changes; original codes/vintages retained, implementation deferred. Nomis annual gross median All verified, with geography-family-dependent missingness and unverified historical assignment; Dorset current-family 2015-2017 values match the old county, not the April 2019 extract. Ad hoc 11165 supplies 12 numeric 2015-2017 pay/CV pairs for the four 2019 authorities on explicitly stated April 2019 boundaries. Overall issue remains Open; no historical reconstruction, source/vintage selection or mapping implemented. Review remaining gaps with owner. 22 Nov 2026 Task 014.3: offline descriptive predecessor-range research retains all editions and statutory rosters, including Somerset's 2019 intermediate merger. Of 65 pre-reorganisation authority-years, 37 have at least one complete retained edition and 28 do not. Wide/partial spreads and separately qualified official comparator overlaps do not approve a reconstructed median. Original codes/vintages, Decisions A/B1 and issue Open retained; no mapping or production change.  22 Nov 2026 Task 014.10: Owner confirms matching approved modern statistical LA codes are assumed compatible unless specific contrary evidence exists; this is a modelling assumption, not historical boundary proof. Existing A/B1 and Issue E methods remain approved. Apply variable-specific predecessor methods only in future authorised preprocessing. Do not reopen boundary research without new contradictory evidence. Overall issue remains Open for implementation/validation and retained exceptions. 22 Nov 2026 Task 014.13: Approved geography remains unchanged; T5 permits available-numeric ASHE predecessor estimates only within the existing 24 scoped LA-years, subject to appropriate roster/period validation. No mapping implemented; issue Open.  30 Nov 2026 Task 015.1: D5 rejects incompatible Dorset ASHE and retains NULL, no replacement estimate in initial preparation. Authorised complete compatible additive reconstruction remains allowed; population aggregation additionally requires non-overlapping geographic/temporal/source contracts. Non-additive ASHE/UMB execution deferred.  30 Nov 2026: Task 016 implements A/B1 aliases, native identity preservation, code-based HPI joins, compatible complete predecessor count reconstruction and Dorset rejection. Fixtures cover these transformations; actual missing population/housing inputs prevent full-source geography reconciliation. Remains Open, no boundary certification inferred.  30 Nov 2026 continuation: Task 016 continuation: real 2022 population dual-geography sheets resolved only for identical same-code/period/edition values, retaining all 9928 equivalence records. Actual housing predecessor arithmetic reconciled across 3896 selections / 272 unique input groups; no population sum needed where official retrospective values exist. Boundaries remain approved assumptions, not newly certified polygons. | [Dictionary: geography findings](data-architecture-and-dictionary.md#quantitative-exploration-and-geography-limitations), [PIPR archive findings](005.1-ons-pipr-workbook-coverage-audit.md#k-historical-vintage-findings); [Task 008 evidence](008-ons-inflation-and-uk-hpi-ingestion.md#implementation-report---21-november-2026); [Task 009.1 audit](../reports/data_audits/009.1/README.md); [Task 009.2 report](009.2-ons-ashe-earnings-ingestion.md#implementation-report---21-november-2026); [Task 009.3 report](009.3-umb-unemployment-availability-and-quality-investigation.md#investigation-report---21-november-2026); [Task 009.4 passing audit](../reports/data_audits/009.4/validation-evidence.json); [Task 010 offline validation](../reports/data_audits/010/README.md); [Task 011 evidence](../reports/data_audits/011/README.md); [Decision A and evidence](data-architecture-and-dictionary.md#decision-a-barnsley-and-sheffield-historical-boundary-harmonisation); [Task 012 source/audit evidence](../reports/data_audits/012/README.md); [Task 014.2 source/geography evidence](../reports/data_audits/014.2/README.md); [Task 014.3 range evidence](../reports/data_audits/014.3/README.md)  [Approved baseline](data-architecture-and-dictionary.md#task-01410-approved-methodological-baseline---22-november-2026) |
| ISS-004 | Known limitation and decision: historical release times/vintages are incomplete | Data Availability | All sources, PIT joins and backtesting | Each source onboarding (007 onward): capture available provenance; before exact PIT claims: verify historical availability | Open | Task 009.2 retains all ASHE editions separately, with verified edition release dates for 2026 provisional/2025 revised only and unverified availability for 35 others. No preferred/earliest/revised modelling policy or PIT joins implemented; historical correction/availability evidence remains incomplete. Task 009.3: Nomis date/revision metadata and two actual 2022 M01 vintages retained. Latest release metadata 20 Oct 2026; timezone and full first-publication history unverified. Two recent period metadata placeholders and inconsistent revision labels require preservation/flags; no vintage policy or PIT joins approved. Task 008 (21 Nov 2026): current/prior ONS versions and Aug/Sep HPI snapshots plus England revision matrices retained, with observation/release/retrieval distinct. Complete first-publication archives and exact historical availability remain unverified; IUMZID4 selection policy is not inherited. 21 Nov 2026 Task 007: owner approved earliest recorded values including provisional states, audit history retention and no replacement by later revisions; implemented with uncertified evidence flags. See dated Task 007 update below. Record observation, availability, retrieval and vintage separately. Task 007.1 (20 Nov 2026) demonstrated IUMZID4 XML Revision records, including provisional and revised values; complete first-publication coverage and source timestamp timezone/public-availability semantics remain unverified. Preserve snapshots and obtain owner approval for material lag/vintage assumptions before exact PIT claims. 22 Nov 2026 Task 009.4: immutable primary snapshots, source time/revision JSON and anomaly flags retained; release timezone and full first-publication timeline remain unverified; no modelling vintage selected. 22 Nov 2026 Task 010: 2022-2025 summary/detail editions and raw publication/revision evidence retained separately; 2011-2025 population and 2012-2025 migration source history validated offline. Five superseded files remain unacquired under ISS-022; no full vintage ledger, timezone or model-input availability claim. 22 Nov 2026 Task 011: three immutable current MHCLG workbooks and two byte-identical official link aliases retained with page/cover publication and revision evidence. Flow cover 20 Nov 2025, stock cover 21 May 2026; complete historic vintage/availability ledger remains unverified. Task 012 Phase 1: current PS1/PS2 retrospective assets and publication documents retained immutably. Release first published 24 Sep 2026; 29 Oct correction explicitly concerns statistical-release Table 3b, not verified CSV corrections. No complete historical vintage/publication/PIT claim; document first/public/internal update dates remain distinct.  22 Nov 2026 Task 014.10: Monthly/annual/quarterly latest-eligible selection and evidence-supported conservative assumptions are approved in principle. Ordinary reporting patterns are not fixed-lag rules; exact historical publication/original-vintage evidence still governs. No fixed fallback months or maximum-age thresholds approved. Source-specific vintage policies and exact-versus-approximate reconstruction distinction retained; issue Open. 22 Nov 2026 Task 014.13: T1/T2 now approves original first-release, else earliest identifiable retained, else explicitly flagged retrospective approximation; earliest retained is not certified original and later editions must not be silently backdated. T3-T7 govern source alignment. Historical publication/vintage gaps remain evidence limitations; issue Open for implementation/validation, not reapproval of this hierarchy.  30 Nov 2026 Task 015.1: D1 uses verified publication evidence for in-month post-release/MPC reconstruction, flags approximations and forbids invented exact timestamps/fixed dates; D6 defers training-sample eligibility. Evidence gaps remain, not a pending D1 policy choice.  30 Nov 2026: Task 016 preserves actual edition dates and explicit retrospective tiers. Missing release/MPC schedules remain unresolved month intervals with NULL cutoff timestamps, never exact PIT claims. Evidence gaps remain Open; no invented execution day or silent backdating.  30 Nov 2026 continuation: Task 016 continuation retains UMB per-period current-revision release dates from registered periods metadata without certifying original publication; known annual release floors constrain proxies. 61740 actual known-release dependency checks passed; unresolved original calendars/vintages still prohibit exact PIT claims. | [Dictionary: PIT interpretation](data-architecture-and-dictionary.md#point-in-time-interpretation), [PIPR limitations](006-ons-pipr-ingestion.md#revisions-publication-timing-and-geography-limitations), [Task 007.1 evidence and limitations](007.1-iumzid4-historical-revisions-and-publication-vintages.md#investigation-report---20-november-2026); [Task 008 evidence](008-ons-inflation-and-uk-hpi-ingestion.md#implementation-report---21-november-2026); [Task 009.2 report](009.2-ons-ashe-earnings-ingestion.md#implementation-report---21-november-2026); [Task 009.3 report](009.3-umb-unemployment-availability-and-quality-investigation.md#investigation-report---21-november-2026); [Task 009.4 passing audit](../reports/data_audits/009.4/validation-evidence.json); [Task 010 offline validation](../reports/data_audits/010/README.md); [Task 011 evidence](../reports/data_audits/011/README.md); [Task 012 source/audit evidence](../reports/data_audits/012/README.md)  [Approved baseline](data-architecture-and-dictionary.md#task-01410-approved-methodological-baseline---22-november-2026) |
| ISS-005 | Known limitation and decisions: financing measurement regimes and release cadence | Methodology | IUMZID4 and Bank Rate | Task 007 source contract; approve derived rate semantics before feature construction | Open | Task 007.1 verified the February 2019 break, limited illustrative -0.17pp BTL comparison, BTL MLAR weights on both sides, and the dated move to monthly fifth-working-day publication; selected update histories do not establish a complete release calendar. 21 Nov 2026 Task 007: owner explicitly accepts the February 2019 transition without correction; implemented source notes and event-level Bank Rate. See dated update below. Owner retains IUMZID4 without statistical correction and defers modelling treatment. Preserve backfill and regime notes (including July 2018 population change); verify remaining calendar/availability gaps. Owner must approve derived Bank Rate/cutoff semantics and any material transformation before feature construction. 22 Nov 2026 Task 014.13: T3 approves monthly Bank Rate at a consistent post-scheduled-MPC cutoff, effective by that cutoff, no artificial monthly lag or minute-level reconstruction requirement. T4 preserves IUMZID4 recorded-vintage policy, normal one-month expected lag and historical cadence constraints. Exceptional decisions/effective dates and scheduling remain to design; issue Open.  30 Nov 2026 Task 015.1: D1 retains post-MPC cutoff and Option B; D3 production predictor delays/unusually old observations are reported for exceptional owner proceed/wait decisions, without arbitrary ages. IUMZID4 vintage/regime policy preserved. | [Dictionary: B1/B2 and BTL history](data-architecture-and-dictionary.md#underlying-source-characteristics-and-evidence), [Task 007.1 findings and owner instructions](007.1-iumzid4-historical-revisions-and-publication-vintages.md#investigation-report---20-november-2026) |
| ISS-006 | Decision: survey-based versus modelled unemployment | Methodology | APS / UMB unemployment | Task 009 unemployment contract | Resolved | Resolved 21 Nov 2026 for source/measure decision: owner explicitly approved UMB first, published unemployment rate for economically active residents 16+, LA residence, APS fallback only if unsuitable. Task 009.3 verifies NM_127_1 ITEM 2 / MEASURES 20100 and quarterly overlapping annual periods. Suitable for original-source capture with limits; no APS substitution, production authorisation or later vintage/cutoff rule is implied. Original requirement (satisfied for this source choice): Obtain owner approval for survey or explicitly labelled model-based rate, denominator/age and rolling-period semantics. Preserve uncertainty and revisions; claimant count is not an interchangeable unemployment rate. 22 Nov 2026 Task 009.4: separately authorised production implemented the same ITEM 2 / 20100 definition with paired 20701 margins; no APS or M01 substitution. | [Dictionary: U1](data-architecture-and-dictionary.md#underlying-source-characteristics-and-evidence); [Task 009.3 report](009.3-umb-unemployment-availability-and-quality-investigation.md#investigation-report---21-november-2026); [Task 009.4 passing audit](../reports/data_audits/009.4/validation-evidence.json) |
| ISS-007 | Decision and known limitation: household growth source/concept | Methodology | Household demand predictors | Current-scope decision completed 21 Nov 2026; new evidence/owner approval before reconsideration | Resolved | Resolved for current scope only: Task 013.1 owner excludes Household Growth. Existing APS 2020–2022/admin-based 2021–2023 estimates and household projections do not establish a consistent, timely observed annual series for the required LA population in 2015–2026. No source is approved or permanently rejected. Previous requirement, retained for any future reconsideration: Owner must choose estimates versus released projections and relevant scenario. Investigate comparable history; retain admin-based development restrictions and uncertainty. Do not silently combine survey estimates, admin-based counts and projections. | [Dictionary: H1/H2](data-architecture-and-dictionary.md#underlying-source-characteristics-and-evidence); [Owner exclusion decision](013.1-predictor-exclusions-and-security-status.md), [current-scope rationale](data-architecture-and-dictionary.md#owner-approved-current-scope-exclusions---task-0131-21-november-2026) |
| ISS-008 | Decision: student-share population universe and residence | Methodology | Student population share | Current-scope decision completed 21 Nov 2026; new evidence/owner approval before reconsideration | Resolved | Resolved for current scope only: Task 013.1 owner excludes Student Population Share. Existing Census 2021 evidence is a snapshot, not an established annual LA panel for 2015–2026. TS068 includes schoolchildren aged 5+ and is not a direct higher-education concentration measure. Alternative datasets are not ruled out; future reconsideration requires new evidence and owner approval. Previous requirement retained for that future scope: Obtain owner approval for ages, numerator, denominator and residence concept. TS068 includes schoolchildren, not only university students; verify Census boundary comparability and dated availability. Do not substitute provider enrolments or invent an annual panel. | [Dictionary: S1](data-architecture-and-dictionary.md#underlying-source-characteristics-and-evidence); [Owner exclusion decision](013.1-predictor-exclusions-and-security-status.md), [current-scope rationale](data-architecture-and-dictionary.md#owner-approved-current-scope-exclusions---task-0131-21-november-2026) |
| ISS-009 | Decision: housing-flow and dwelling-stock denominator compatibility | Methodology | Standardised supply predictors; Tables 122/123/125 | Before Phase 2 stock-denominator, ratio and rounding implementation | Open | Verify periods, all-dwelling definitions, boundaries and revisions. Owner must approve start-year/end-year/other denominator timing. Raw inputs can be retained without constructing ratios; ratio availability cannot precede either input's release. 22 Nov 2026 Task 011: compatibility assessed without ratio construction. All units dwellings, but April-March flows and 31 March stock have distinct reference/publication dates. Table 122 integer stored totals and Table 123 fractional unrounded totals differ in 2925 of 4530 numeric pairs (maximum observed absolute difference 0.5; 98 displayed differences). Both sources retained; no tolerance, rounding, source selection, stock-change equality or denominator timing was approved by that assessment. Task 011.1 owner decision, 22 Nov 2026: SOURCE SELECTION RESOLVED: Table 123 exclusively supplies all modelling housing flows; Table 122 is reconciliation/data-quality audit only. Modelling starts in 2015 through 2026 where available, without assuming unpublished observations; preserve earlier data. Owner accepts the observed maximum 0.5-dwelling difference across 4530 comparable numeric observations for current ingestion; no further detailed reconciliation is required before Task 011 merge. Existing evidence and original values remain unchanged; rounding is not conclusively established as every difference's cause. Phase 2 model-ready dwelling counts will be rounded to whole numbers, with the convention explicitly defined before implementation. Table 125 remains the separate total-stock source. ISSUE REMAINS OPEN for stock-denominator timing, supply-to-stock ratios and other compatibility decisions requiring Phase 2 approval.  22 Nov 2026 Task 014.10: Approved compatible stock and supply count policies do not select denominator timing or override Table 123 modelling/Table 122 audit-only roles. Remaining denominator decisions stay Open.  30 Nov 2026 Task 015.1: D6 approves beginning-of-financial-year Table 125 stock for Table 123 supply ratios. D7 supersedes preparation-stage rounding: preserve fractions/native precision and valid negative additions; model-specific rounding deferred. Source compatibility/implementation validation remains Open; denominator and precision policy no longer await approval.  30 Nov 2026: Task 016 implements both supply ratios as percentages with compatible beginning-FY stock and preserves fractional/negative counts. Independent fixture arithmetic passes; actual local MHCLG bundle unavailable, so real housing integration/reconciliation remains unverified.  30 Nov 2026 continuation: Task 016 continuation: actual source counts and 83496 selected percentages (7056 unique input pairs) independently reconciled with beginning-FY stock. Original fractions and negative values preserved; source bundles restored unchanged. Broader compatibility/history evidence remains Open. | [Dictionary: supply standardisation](data-architecture-and-dictionary.md#dwelling-stock-denominators-and-supply-standardisation); [Task 011 evidence](../reports/data_audits/011/README.md); [Task 011.1 approved policy](data-architecture-and-dictionary.md#task-0111-approved-mhclg-modelling-source-policy---22-november-2026)  [Approved baseline](data-architecture-and-dictionary.md#task-01410-approved-methodological-baseline---22-november-2026) |
| ISS-010 | Evidence gap: accessible LA approved-dwelling-units numerator | Data Availability | Planning units per 1,000 dwellings | Future development phase: on owner-authorised reconsideration of dwelling units permitted, before source acquisition/use | Deferred | Establish a suitable local units-granted source, geography and rights. PS2 application decisions cannot substitute for units; England rolling totals cannot establish an LA series. Owner approval required for any alternative. Independent authorised PS1/PS2 work can continue. Task 012: no suitable openly verified all-residential LA dwelling-units-permission series established. Current official technical notes identify annual LAHS Section I affordable-housing permissions as a partial candidate; affordable-only scope cannot substitute for all-residential units. Permission-field history/completeness/definitions and extract rights unaudited; no candidate data acquired. Separate owner authorisation required before ingestion. PS1/PS2 application-count ingestion completed independently; issue stays Open.  22 Nov 2026 Task 014.7: owner defers this predictor to a future development phase; no additional source investigation for initial modelling. Existing availability/rights evidence remains unresolved. Reconsideration requires explicit owner authorisation and verification of 294-LA coverage, historical observations and intended-use rights. Not Resolved; no application-count or affordable-only substitution. | [Dictionary: planning units limitation](data-architecture-and-dictionary.md#dwelling-stock-denominators-and-supply-standardisation), [inspected extracts](../reports/data_audits/006.2/predictor-exploration-evidence.json); [Task 012 source/audit evidence](../reports/data_audits/012/README.md)  [Task 014.7 approved planning decisions](data-architecture-and-dictionary.md#task-0147-approved-planning-variable-decisions---22-november-2026) |
| ISS-011 | Known limitation: source quality flags, imputation and notes need preservation | Data Quality | Survey uncertainty; annual housing source flags/styles | Source-specific contracts (009/011 in particular), before derived outputs lose these signals | Open | Task 009.2 preserves ASHE pay/CV markers, styles, notes and source rows. Newly found 2022 revised/2023 provisional table eligibility footnotes conflict with their annual guide: both texts retained, all affected rows flagged population_note_conflict, no absence filter/correction. Interpretation/source clarification remains for preprocessing review; broader source-quality duties remain. Task 009.1 quantified ASHE x markers, paired numeric CVs and styles. Latest 2026 has one x among 294 matched authorities; older numeric pay can lack numeric CV. Preserve source quality and original row identity; production preservation and other sources remain pending. Task 009.3: preserve UMB rate plus 20701 confidence margins, OBS_STATUS/OBS_CONF and raw metadata. Latest matched rates 292 numeric but only 273 confidence values; gaps do not justify imputation/rejection. Source metadata contains unrelated generic units/measure text and period placeholders; retain item-specific interpretation and flags. Broader quality duties remain. Retain uncertainty, suppression and publisher-imputation indicators; investigate Table 123 style-dependent flags and inconsistent note-year labels. Numeric cells are not necessarily unadjusted observations. Do not turn flags into automatic exclusions or invent thresholds. 22 Nov 2026 Task 009.4: production preserves original numeric strings, Q missingness, OBS_CONF, confidence margins, metadata/notes and flagged placeholders; independent audit reconciles all 51504 source cells. No imputation or rejection thresholds. 22 Nov 2026 Task 010: exact XML numeric literals, original styles/formats/notes and 76 literal No data aggregate migration cells preserved. Source net flows/density read directly, not recalculated. Case-only historical header variant verified and tested; quality/geography-note limits remain. 22 Nov 2026 Task 011: exact ODS values/display strings, inherited styles and original notes retained; 584 cells have explicit imputation indicators, including 451 red fills. Narrative imputation lists not applied to every authority. Provisional/revised note-year discrepancies, unrounded-sheet rounded wording, standalone PDR labels and native cross-table precision differences remain documented. No source adjustment or filtering. Task 012: all native CSV count fields/strings, .. markers, financial-year labels, PDR preamble category-change note and publisher imputation/revision documents retained. Fifteen identical PS1 historical row pairs and PS2 shared missing-code groups are flagged, not removed. Cell-level unimputed status cannot be inferred; no quality exclusions or source adjustments.  22 Nov 2026 Task 014.10: Approved ASHE estimates and baseline UMB imputation must retain original values/markers, uncertainty, source provenance and estimate/imputation flags. No new automatic quality thresholds or filters; validation remains pending.  30 Nov 2026 Task 015.1: Preserve native precision/quality flags and source-provided imputation provenance. No new ASHE/UMB missing-value estimation in initial preparation; execution deferred to model development.  30 Nov 2026 continuation: Actual source quality/missing/suppressed markers preserved during full-source execution. Equivalent native records stay separately auditable; reused values no longer duplicate native provenance links. No publisher flag converted into project imputation or row exclusion. | [Dictionary: source quality and notes](data-architecture-and-dictionary.md#quantitative-exploration-and-geography-limitations), [source characteristics](data-architecture-and-dictionary.md#underlying-source-characteristics-and-evidence); [Task 009.1 audit](../reports/data_audits/009.1/README.md); [Task 009.2 report](009.2-ons-ashe-earnings-ingestion.md#implementation-report---21-november-2026); [Task 009.3 report](009.3-umb-unemployment-availability-and-quality-investigation.md#investigation-report---21-november-2026); [Task 009.4 passing audit](../reports/data_audits/009.4/validation-evidence.json); [Task 010 offline validation](../reports/data_audits/010/README.md); [Task 011 evidence](../reports/data_audits/011/README.md); [Task 012 source/audit evidence](../reports/data_audits/012/README.md)  [Approved baseline](data-architecture-and-dictionary.md#task-01410-approved-methodological-baseline---22-november-2026) |
| ISS-012 | Evidence gap: selected predictor histories and cohort completeness unmeasured | Data Quality | ASHE, unemployment, households, Census, HPI and older migration components | Respective onboarding tasks 008-013, before claiming full historical/cohort coverage | Open | Task 009.2 measured and ingested all 37 ASHE editions, 2002–2026 (15,965 source rows including aggregates). All coverage counts reconcile to investigation; latest cohort 293 numeric plus one x among 294 matches. Historical geography remains unharmonised; other sources and historical availability remain unresolved. Task 009.1 measured all 37 ASHE editions, 2002–2026: pre-2012 legacy-code joins unresolved, modern exact matches 281–294, 2026 numeric 293/294 and 2025 revised 294/294. Full history is not a harmonised cohort panel; broader sources and historic availability remain unresolved. Task 009.3 measured 87 UMB rolling-year periods, 2004-12–2026-06: 292 exact cohort codes, numeric rates 281–292, latest confidence 273. Separate archived 1996/97–2003/04 periods have 288 matched rows/273 numeric rates. This does not harmonise geography, certify all source families/vintages or resolve other predictors. Task 008 (21 Nov 2026): HPI cohort coverage measured at 294 x 381 months for Sep 2026, with zero missing cohort cells; Aug vintage is separately measured. This does not resolve other predictors or establish historical availability. Measure selected fields after resolving relevant definitions and ISS-003 geography. Keep raw missing/suppressed values and distinguish samples from full panels. Missingness itself is not a rejection decision; owner approval required for material preprocessing/substitution policies. 22 Nov 2026 Task 009.4: approved primary 87-period/296-area production history ingested; all per-period coverage reconciles, matched numerical rates 281–292 and confidence 273–274. Latest 292 rates/273 margins. This is not a harmonised model panel. 22 Nov 2026 Task 010: nine editions, 20 sheets and 198505 source cells independently reconciled; 2011-2025 population/density, year-to-mid-2012-2025 migration. Exact source matches 292/288 by native geography. Five advertised old versions not acquired; broader completeness/PIT/harmonisation remain unresolved. 22 Nov 2026 Task 011: all 102000 selected source cells/589 note cells and 276 coverage rows reconciled; Table 122 2001-02 to 2024-25, Table 123 2012-13 to 2024-25, stock 2001-2025. Historical numeric matches reproduce 272-292/277-292 ranges. This does not harmonise geography, complete all historical vintages or resolve other predictors. Task 012: full PS1 42861 rows/121 quarters from 1996 Q2 and PS2 68583 rows/189 quarters from 1979 Q2 through 2026 Q2 independently reconciled. All native fields retained; source histories since 2015 have 283-294 exact cohort matches, latest 294. Separate recent audit assets each 1240 rows; no double append. Does not establish harmonised boundaries, historical definition comparability or all units-source coverage.  22 Nov 2026 Task 014.10: Approved ASHE mean method targets 24 identified predecessor-only LA-years but requires complete verified medians. Existing Task 014.3 evidence has no complete retained edition for eight of those cases; detailed list and evidence in the Task 014.10 baseline. Do not average a partial roster or treat approval as source completeness. Missing UMB and other input validation remain pending; issue Open. 22 Nov 2026 Task 014.13: T5 explicitly supersedes Task 014.10 complete-predecessor prerequisite: within the same 24 scoped LA-years, average available compatible numeric predecessor medians, use one directly, leave none missing. Eight previously incomplete cases are in scope; source markers and expected/available counts/contributors/partial status stay auditable. Their original missing observations are not restored and completeness is not claimed. Issue Open for source/input validation.  30 Nov 2026 Task 015.1: D2/D4/D5 retain missing predictors/earnings/UMB as NULL without dropping expected rows; no initial regional or predecessor-median imputation. Deferred ASHE/UMB methods remain documented; empty suitable UMB pools retain NULL. No repeat validated historical PIPR coverage investigation without new evidence.  30 Nov 2026: Task 016 local execution lacks processed/nomis_umb/snapshot=2026-11-22-task009-4, processed/ons_population/snapshot=2026-11-22-task010 and processed/mhclg_housing/snapshot=2026-11-22-task011 tables/manifests. All candidate columns retained NULL for these sources; restore approved bundles or supply explicit correct inventory paths before full-source validation. No new acquisition/substitution authorised or performed. 2016 start superseded: maximum supportable execution history preserved, no completeness-based exclusion.  30 Nov 2026 continuation: Task 016 continuation: local bundle-availability blocker corrected. All three snapshots were located in the sibling clean checkout and 23 registered files restored byte-identically. Full-source build has zero missing bundles and all 25 candidates populated. Remaining genuine source/availability gaps and derived NULLs are quantified separately; no ASHE/UMB imputation or row removal. This supersedes the original-checkout-only missing-input finding, not historical source-quality limitations. | [Dictionary: measured coverage limits](data-architecture-and-dictionary.md#quantitative-exploration-and-geography-limitations), [remaining research](data-architecture-and-dictionary.md#decisions-and-research-still-required); [Task 008 evidence](008-ons-inflation-and-uk-hpi-ingestion.md#implementation-report---21-november-2026); [Task 009.1 audit](../reports/data_audits/009.1/README.md); [Task 009.2 report](009.2-ons-ashe-earnings-ingestion.md#implementation-report---21-november-2026); [Task 009.3 report](009.3-umb-unemployment-availability-and-quality-investigation.md#investigation-report---21-november-2026); [Task 009.4 passing audit](../reports/data_audits/009.4/validation-evidence.json); [Task 010 offline validation](../reports/data_audits/010/README.md); [Task 011 evidence](../reports/data_audits/011/README.md); [Task 012 source/audit evidence](../reports/data_audits/012/README.md)  [Approved baseline](data-architecture-and-dictionary.md#task-01410-approved-methodological-baseline---22-november-2026) |
| ISS-013 | Decision: HPI measure/base and release-specific revision treatment | Methodology | Average house price / index / annual growth | Task 008 HPI contract before standardising selected series | Open | Task 008 (21 Nov 2026): owner approved both all-property GBP price and published index. Current Jan 2023 base verified; Aug/Sep vintages and aggregate revisions preserved without choosing first-release inputs. Later feature/vintage/cutoff choices remain unapproved; issue stays Open for that checkpoint. Confirm all-property price versus index, series base, revision policy and available releases. Owner approval required for feature-definition or material vintage-policy choices. Do not infer a complete fixed-boundary panel from national series history. 22 Nov 2026 Task 014.13: T1/T2 historical vintage hierarchy now approved; no automatic latest-revised historical predictor values. Existing price/index definitions and Issue E unchanged; release-specific application/validation still pending, issue Open.  30 Nov 2026 Task 015.1: D6 approves retaining HPI all-property GBP price, index and eligible price-growth candidate together; final ML predictor selection deferred. T1/T2 and compatible series-base/vintage validation still apply. | [Dictionary: M1](data-architecture-and-dictionary.md#underlying-source-characteristics-and-evidence); [Task 008 evidence](008-ons-inflation-and-uk-hpi-ingestion.md#implementation-report---21-november-2026) |
| ISS-014 | Decision: operational forecast timezone and cutoff schedule | Methodology | Forecast generation and PIT feature assembly | Before implementing operational forecast/cutoff rules; not a prerequisite for recording source retrievals | Open | Obtain owner approval for issue/cutoff schedule and timezone. Retain precise timezone-aware cutoffs and distinguish them from origin month; do not infer availability at midnight from an edition date.  22 Nov 2026 Task 014.10: Monthly adaptive execution after required official releases and successful ingestion/validation is approved, with exact timezone-aware cutoffs and Option B execution-month targets. Specific operational timezone/cutoff convention and exceptional release-delay handling remain unselected. Do not impose fixed fallback months or maximum-age thresholds; issue Open. 22 Nov 2026 Task 014.13: T3 post-scheduled-MPC monthly execution and T7-B delayed-release use of previous valid observation now approved. Minute-level historical announcement reconstruction not required. Operational timezone/cutoff, multiple/exceptional decisions/effective dates and late-month conflicts remain future design. Issue Open; no invented rules or scheduling implementation.  30 Nov 2026 Task 015.1: D1 approves within-execution-month post-release/MPC historical reconstruction using verified dates with flagged incomplete evidence, no arbitrary fixed date/exact timestamp. Operational exceptional scheduling evidence remains for implementation; no reapproval of D1 required. | [Dictionary: target specification](data-architecture-and-dictionary.md#4-target-variable-specification), [time fields](data-architecture-and-dictionary.md#required-time-fields)  [Approved baseline](data-architecture-and-dictionary.md#task-01410-approved-methodological-baseline---22-november-2026) |
| ISS-015 | Decision: common-run completeness and delayed/missing target-series handling | Methodology | Forecast cohort completeness and cross-area comparison | Before implementing common-run completeness and comparable model evaluation | Open | Historical pre-014.10 requirement: Retain the approved cohort and no target imputation. Obtain owner approval for the common-origin completeness rule and missing-series behavior; do not silently choose thresholds or mix per-series horizons. Existing ingestion gates remain unchanged.  22 Nov 2026 Task 014.10: Option B supersedes the observation-origin target anchor: all forecasts for the same execution month target that month in the following year. Latest eligible reference/input months may differ without shifting target dates. Common-run completeness thresholds and missing-series handling remain unapproved; target imputation remains prohibited and issue stays Open. 22 Nov 2026 Task 014.13: T7-B permits a forecast despite a delayed expected monthly source update using the latest previously published valid observation, recording delay and edition, provided essential validation passes. Automatic cancellation solely for delay is not required. Detailed essential-input, staleness/completeness and exceptional scheduling rules remain unresolved; no target-label imputation or changed Option B horizon. Issue Open.  30 Nov 2026 Task 015.1: D2 preserves all expected construction rows and NULLs; D6 defers training-sample eligibility and final missing-value treatment. Production delayed ONS rent requires owner report and explicit older-observation approval, never automatic fallback; D3 exceptional predictor delay proceed/wait is owner-decided. No automatic complete-case exclusion or maximum-age threshold.  30 Nov 2026: Task 016 preserves full monthly skeleton and requires explicit production ledger/older-rental authorisation for delayed releases; no scheduler or automatic fallback. Training-sample eligibility remains deferred. | [Dictionary: origin and completeness rules](data-architecture-and-dictionary.md#4-target-variable-specification), [current ingestion validation](006-ons-pipr-ingestion.md#validation-behavior)  [Approved baseline](data-architecture-and-dictionary.md#task-01410-approved-methodological-baseline---22-november-2026) |
| ISS-016 | Decision: canonical target-label vintage for evaluation | Methodology | Training-label eligibility and evaluation truth | Before label construction / backtesting evaluation policy | Open | Owner must choose first-released versus settled/revised evaluation truth and document its distinction from information available at training cutoff. Preserve versions; current retrospective values cannot establish historical availability. 22 Nov 2026 Task 014.13: T2 resolves the primary PIPR backtesting target policy: prefer first published outcome, else earliest identifiable retained target version; flag retrospective approximations and do not default to latest revised targets. Historical owner-choice requirement above is superseded for this policy. Issue remains Open for label construction, provenance and evaluation validation; evidence gaps remain.  30 Nov 2026 Task 015.1: T2 primary label vintage remains unchanged; D6 defers training-sample eligibility to model development while retaining labels/provenance and no target imputation.  30 Nov 2026: Task 016 separates PIPR labels from predictors and prefers identifiable original/earliest retained values. Available target vintages are retrospective; complete original-label history remains unverified. No label filling or model evaluation. | [Dictionary: historical forecast reconstruction](data-architecture-and-dictionary.md#4-target-variable-specification), [PIPR vintage differences](005.1-ons-pipr-workbook-coverage-audit.md#k-historical-vintage-findings) |
| ISS-017 | Evidence gap: access and reuse rights for a potential Glenigan LA permissions extract | Data Availability | Third-party LA dwelling-units-granted data; related source availability in ISS-010 | Future development phase: on owner-authorised reconsideration of dwelling units permitted, before source acquisition/use | Deferred | Establish access terms and permitted use/redistribution for the specific extract, if available; published government aggregates do not establish microdata rights. Record evidence and obtain any necessary owner approval before resolution. Task 007 approval is unrelated and cannot close this issue. Task 012: official national Glenigan aggregates/definitions reviewed without acquiring a restricted local extract. No local extract availability or reuse rights established; general GOV.UK OGL does not confer third-party microdata rights. Issue remains Open; PS1/PS2 government-return ingestion is independent.  22 Nov 2026 Task 014.7: owner defers this predictor to a future development phase; no additional source investigation for initial modelling. Existing availability/rights evidence remains unresolved. Reconsideration requires explicit owner authorisation and verification of 294-LA coverage, historical observations and intended-use rights. Not Resolved; no application-count or affordable-only substitution. | [Dictionary: access/licences](data-architecture-and-dictionary.md#access-licences-and-reproducible-evidence), [planning units limitation](data-architecture-and-dictionary.md#dwelling-stock-denominators-and-supply-standardisation); [Task 012 source/audit evidence](../reports/data_audits/012/README.md)  [Task 014.7 approved planning decisions](data-architecture-and-dictionary.md#task-0147-approved-planning-variable-decisions---22-november-2026) |
| ISS-018 | Known limitation: restored Task 006.1 instructions stop at Section 4 | Other | Historical task documentation | Before representing the archive as the complete original specification | Open | Recover the remainder if available; otherwise preserve and disclose the truncation. No historical execution times can be inferred from prompt restoration or Git dates. This does not reopen the implemented reliability work or block unrelated ingestion. | [Restored prompt](006.1-harden-ons-pipr-ingestion-reliability-and-release-validation.md), [documented limitation](data-architecture-and-dictionary.md#decisions-and-research-still-required) |
| ISS-019 | Evidence gap: original Task 006.8 prompt initially unavailable | Other | Stage-specific development journal reconstruction and task archive | Before claiming complete original-prompt archiving or full Task 006.8 compliance | Resolved | 20 November 2026: owner confirmed that only the amendment had previously been supplied and provided the complete original. Archived original verbatim before the amendment, compared both with supplied session messages, and checked combined requirements with the stage-specific amendment taking precedence. No missing instructions inferred. | [Original, amendment, resumption instructions and validation report](006.8-stage-specific-development-journals.md) |
| ISS-020 | Residual security exposure: retained PR/history after cleaned-branch migration | Other | HTTP metadata, committed audit evidence and milestone branch history | Before public release: remaining GitHub PR/history handling and owner security review; previous private-integration hold completed | Open | Current status after Tasks 009.5.6–009.5.8: original PUBLIC visibility and two unauthenticated historical-file HEAD checks confirmed exposure during Task 009.5. The owner refused public-exposure risk acceptance and subsequently contained access by making the repository private. Task 009.5.6 completed the owner-approved targeted atomic replacement of exactly five branches; independent remote/fresh-clone checks validated their cleaned SHAs and unchanged tip contents. Task 009.5.7 established a fresh development clone and recovered only non-sensitive work. Task 009.5.8 integrated Tasks 009.1–009.3 through PR #6/#7 after current tests/source audits. The earlier private merge hold is resolved, not a remaining integration blocker. ISS-020 remains Open for retained original history associated with PR #4/#5 and unverified cache/external-copy removal. Both affected original commit objects remained authenticated-accessible in Task 009.5.6; cookie validity, expiry and scope are unverified. Successful branch cleanup is not complete erasure from GitHub. No GitHub Support contact/remediation, publisher contact or session invalidation is evidenced. Historical decisions preserved: Task 007.2 introduced header allowlisting and sanitised current evidence; the later private-context owner acceptance closed the issue through risk acceptance, not verified expiry/removal, before the public finding caused reopening. That acceptance does not approve public release. | [Verbatim owner acceptance and resolution](007.2-harden-boe-http-metadata-and-validation-evidence.md#owner-resolution-instruction---21-november-2026-verbatim), [original assessment](007.2-harden-boe-http-metadata-and-validation-evidence.md#git-history-assessment-and-recommendation-iss-020), [safe validation evidence](../reports/data_audits/007.2/validation-evidence.json); [Task 009.5 owner hold and assessment](009.5-merge-ashe-earnings-and-umb-investigation.md#read-only-security-assessment-and-merge-hold---21-november-2026); [clean environment/branch validation](009.5.7-clean-development-environment-after-history-migration.md), [completed integration and current evidence](009.5.8-ashe-and-umb-clean-history-integration.md), [Task 013.1 narrative update](013.1-predictor-exclusions-and-security-status.md) |
| ISS-021 | Engineering validation failure: UMB representative audit compares count and rate records | Data Quality | Task 009.4 independent source reconciliation | Before Task 009.4 completion / review PR | Resolved | 22 Nov 2026: new audit omitted ITEM in its representative key and compared request-local pagination/sort fields. Full 51504 ITEM=2 records and 87-period coverage reconciled; no source discrepancy established. Owner required stop on any validation failure. Correct the routine audit comparison and complete offline rerun/final checks upon resumption; no methodology substitution needed. Resolution 22 Nov 2026: owner explicitly authorised audit correction and regression coverage. Corrected key includes ITEM, selects ITEM 2 with both 20100/20701 and excludes only request-local sort/pagination fields from equivalence while validating provenance separately. All 51504 primary observations, 87-period coverage and 592 independent latest-period rate/confidence cells pass; 23 audit regression tests and all 228 suite tests pass. Offline rerun preserves all 342 data files and original failure evidence; no source-data change/discrepancy. Routine engineering issue resolved; remaining project limitations stay open. | [Task 009.4 stop report](009.4-nomis-umb-unemployment-ingestion.md#resumption-report-and-validation-stop---22-november-2026); [failure evidence](../reports/data_audits/009.4/validation-failure.json); [Task 009.4 passing audit](../reports/data_audits/009.4/validation-evidence.json) |
| ISS-022 | Access prerequisite: approved non-personal ONS bot contact unavailable | Data Availability | Further automated ONS acquisition, including Task 010 old-version files | Before any further affected automated ONS download | Open | 22 Nov 2026: retained ONS fair-use policy and technical bot guidance require an identifying/contact header and prohibit personal details. Owner explicitly selected offline development and banned further automated ONS downloads pending a suitable approved project contact URL or organisation email. Nine verified files support current offline validation; five advertised superseded files remain unacquired. Obtain and approve a compliant contact before affected acquisition; do not invent it or substitute data. Does not block completed offline work or resolve historical availability. | [Verbatim owner instruction](010-ons-population-area-and-migration-ingestion.md#owner-offline-development-instruction---22-november-2026-verbatim); [pending source URLs/evidence](../reports/data_audits/010/source-investigation.json); [ONS bot guidance](https://developer.ons.gov.uk/bots/) |
| ISS-023 | Confirmed preprocessing defect: future-effective Bank Rate can be marked exact | Data Quality | Task 016 verified-cutoff eligibility and production mode | Before PR #23 merge / certifying production cutoff correctness | In Progress | 30 Nov 2026 Task 016.R: independent synthetic probe recorded cutoff 2015-05-20T12:00Z within an accepted 20-25 May window; Bank Rate announced 19 May but effective 23 May displaced the prior 0.5 rate with 0.75, marked exact, validation PASS. Selection checks effective date against window upper bound and does not use the recorded timestamp; exact gate repeats that insufficient check. No affected exact selection found in the existing approximate historical build. Remediate cutoff/effectivity certainty and add regression validation before merge; no methodology change or fix made in review. 30 Nov 2026 Task 016.1: implemented actual-cutoff/conservative-boundary Bank Rate eligibility and independent validation for exact and approximate selections at verified/recorded cutoffs; known later announcements cannot bypass the historical proxy path. Original 20-May case now selects 0.5; boundary/proxy/injected-selection regressions pass. Implementation validated in final 415-test suite and full-source build; focused independent re-review remains pending before issue closure/merge. | [Task 016.R R1](016.r-independent-data-integrity-review.md#r1-high---future-effective-bank-rate-can-enter-an-exact-selection); [failure probes](../reports/data_audits/016.r/failure_probes.py); [Task 016.1](016.1-remediate-data-integrity-review-findings.md); [focused evidence](../reports/data_audits/016.1/remediation-checks.json) |
| ISS-024 | Confirmed preprocessing defect: input table path can bypass manifest pins | Data Quality | Task 016 source loading / immutable provenance | Before PR #23 merge / claiming every consumed source file is pinned | In Progress | 30 Nov 2026 Task 016.R: synthetic ASHE table ../unregistered/observations.parquet loaded 987654 while loader hashed the registered bundle observations.parquet (20000) and did not hash the consumed file. Directory path is guarded, table path is not. Current approved inventory uses plain basenames; no evidence that the validated real build used an unpinned table. Restrict table resolution to registered bundle artifacts and hash the actual consumed path, with failure regression. No source or implementation modification in review. 30 Nov 2026 Task 016.1: configured/registered basenames and resolved containment are enforced; main and auxiliary tables are parsed from exactly the verified byte buffers. Original bypass now raises ContractError before parsing, normal inventory works, actual filesystem-link escape rejected. Implementation validated in final 415-test suite and full-source build; focused independent re-review remains pending before issue closure/merge. | [Task 016.R R2](016.r-independent-data-integrity-review.md#r2-medium---a-table-path-can-bypass-the-registered-source-checksum); [failure probes](../reports/data_audits/016.r/failure_probes.py); [Task 016.1](016.1-remediate-data-integrity-review-findings.md); [focused evidence](../reports/data_audits/016.1/remediation-checks.json) |

### Task 007 update - 21 November 2026

**Proceed with documented limitations.** ISS-004 and ISS-005 remain **Open**;
the following approved decisions resolve their ingestion-policy choices without
closing the remaining source-evidence and later feature-definition questions.

- **ISS-004:** Owner approved earliest retrievable recorded IUMZID4 values,
  including provisional first states, and complete available audit-history
  retention. Later revisions must not replace selected values. Implemented
  outputs preserve exact source updates, UTC retrievals and immutable snapshots,
  flag all first-release evidence as uncertified and mark pre-introduction
  backfill. The full-history XML produced 178 monthly observations and 336
  retained states; all current values reconcile with the official CSV. Original
  public-availability completeness and source timezone remain unverified.
  Required before exact PIT claims: corroborate these semantics and missing
  original/provisional events. No approval to infer availability from month labels.
- **ISS-005:** Owner accepts February 2019's transition without adjustment and
  retains the July 2018 expansion note. The -0.17pp estimate remains an illustrative
  August-September 2018 comparison, never a universal correction. Raw and derived
  metadata retain the published notes. Bank Rate is implemented as effective-date
  events; monthly/cutoff feature definitions and statistical treatment of the
  break remain deferred until owner-approved feature construction. A complete
  historical release calendar is still unverified.
- **ISS-014:** Operational forecast cutoff/timezone remains Open; it does not
  prevent recording source retrievals. Other source, LA and historical-document
  issues are unaffected. No new issue, source substitution or unresolved
  ingestion approval is introduced.

Evidence: [owner instructions and implementation report](007-boe-bank-rate-and-iumzid4-ingestion.md#implementation-report---21-november-2026),
[live checks](../reports/data_audits/007/validation-evidence.json),
[decision rationale journal](development-journal/01-data-ingestion.md#pre-task-007-discussions---owner-methodological-decisions-date-not-established).

### ISS-017 scope clarification - 8 November 2026

Independent review narrowed the original "source rights and ingestion scope"
entry without resolving it. Recurring approval for each ingestion task and
dataset-specific access/licence checks now sit explicitly in
[AGENTS.md](../AGENTS.md#project-issue-register-and-dependency-management).
The original [proposed-batches reference](data-architecture-and-dictionary.md#7-proposed-production-ingestion-batches)
remains governance context, not evidence of approval. The concrete third-party
rights gap remains ISS-017; ASHE access remains ISS-002 and local units-source
availability remains ISS-010. No access or licensing concern is dismissed, no ID
is replaced, and no issue status changes. Close ISS-017 only after the specific
source terms and necessary approval are evidenced; if no local extract can be
established, record that finding and any approved scope disposition rather than
treating an unrelated task approval as resolution.

## Lifecycle and decision record

- **Open:** identified but unresolved.
- **In Progress:** investigation or resolution is underway within an authorised task.
- **Resolved:** required action and validation are complete, including owner
  approval wherever required. Record the outcome, evidence and approval reference.
- **Deferred:** intentionally postponed, with an explicit future checkpoint in
  Required Before and the reason in Required Action / Decision. Never use
  deferral to bypass a current prerequisite.

Keep IDs stable and never delete or reuse resolved entries. Update the existing
row rather than creating overlapping issues. On resolution, add a short dated
resolution/approval note in the action cell (or a short note below this table if
needed) and link the detailed evidence. A proposal or attempted implementation
alone is not resolution. Routine engineering actions may be resolved within
authorised scope; material methodology, architecture, feature-definition and
data-substitution decisions require project-owner approval.

## Task 006.7 dependency review

**Proceed with documented limitations.** The register indexes ISS-001-ISS-018;
none requires a methodological choice to create this documentation. No issue
has been resolved or deferred by this task. In particular, potential Task 007
dependencies ISS-004 and ISS-005 require source-contract review, alongside the
recurring task-authorisation/dataset checks in AGENTS.md. ISS-017 concerns the
later planning-units source, not Task 007. Neither requires prior resolution of
unrelated LA/household issues.
This task does not start Task 007 or approve any ingestion batch.


### Task 009.5.7 recovery update - 21 November 2026

**ISS-020 remains Open.** The recovered row and Task 009.5 journal entry above describe the earlier public-exposure finding and owner hold at that time. Subsequently, the owner authorised Task 009.5.6's exact atomic replacement of five branches, accepted reliance on the verified restricted local backup without a separate offline copy, and confirmed the write freeze. That approved migration completed and remained private. PR #4/#5 still retain the original historical heads; authenticated access to the two affected original commit objects remained possible in Task 009.5.6. Cache erasure, external-copy removal and cookie validity/scope remain unverified; no Support/publisher contact or session invalidation occurred.

Task 009.5.7 establishes a fresh development clone and recovers only non-sensitive Task 009.5 work on a branch from cleaned main. It does not authorise Task 009.5 merges or public release. Successful local validation does not resolve ISS-020. Historical risk acceptance and later owner actions are retained as dated facts; public-release approval is separate. Other issue rows and approved methodology decisions are unchanged by this recovery; ASHE/UMB branch-specific updates remain on their unmerged branches for later reviewed reconciliation. See [Task 009.5.7](009.5.7-clean-development-environment-after-history-migration.md) and its [validation evidence](../reports/data_audits/009.5.7/recovery-validation.json).


### Task 009.5.8 integration update - 21 November 2026

The owner explicitly authorised private ASHE/UMB integration conditional on current validation. PR #6 and PR #7 completed after passing local suites/source audits; all three cleaned source heads are incorporated. ISS-001/ISS-002 carry their earlier approved ASHE definition/access resolutions, and ISS-006 carries its earlier approved UMB source/measure resolution; these are not new closures inferred from merge success. Combined ISS-003/004/011/012 findings preserve both datasets' evidence and remaining preprocessing/PIT/quality limitations. Other issue statuses are unchanged.

**ISS-020 remains Open.** This integration approval does not resolve retained PR #4/#5 history, certify cache or external-copy erasure, verify cookie expiry/scope, authorise Support/publisher contact or approve public visibility. The earlier Task 009.5 hold and private-context acceptance remain historical facts. Private integration has now completed under separate owner authority; the remaining security/public-release work requires separate approval. See [Task 009.5.8](009.5.8-ashe-and-umb-clean-history-integration.md) and [current validation](../reports/data_audits/009.5.8/final/).


### Task 013.1 owner scope decisions and security narrative - 21 November 2026

ISS-007 and ISS-008 are **Resolved for the current exclusion decisions only**. Household Growth and Student Population Share are excluded from current modelling scope; no replacement source, derived feature or new ingestion is approved. Original source findings and outstanding definition/geography/availability limitations are retained for possible future reconsideration, which requires new evidence and owner approval. Broader ISS-003/004/011/012 and other predictor issues remain unchanged and Open where applicable.

ISS-020 remains **Open**. Its current checkpoint is public-release security, following the validated five-branch cleanup, fresh environment and completed private ASHE/UMB integration. Earlier dated entries retain their original context; they do not reinstate the completed merge hold or imply Support remediation, cookie expiry or public-release approval.


### Task 011 applicability review - 22 November 2026

Proceed with documented source limitations. ISS-003/004/009/011/012 remain Open;
Task 011 retains native MHCLG values/geography and reports precision, imputation,
period and publication differences. It does not decide denominator timing or
reconcile different publications into a modelling input. ISS-020 remains Open.
ISS-022 remains Open for ONS acquisition only: checked GOV.UK terms/robots and
approved official MHCLG asset links establish no extension of that ONS-specific
contact restriction here. No ONS request, invented contact or access bypass was
used. The initial cross-table equality gate was a routine audit-design error,
not a reason to alter source values or close any issue; its original failure
evidence and diagnosed compatibility report are preserved in Task 011's audit.
No new overlapping issue or issue closure is required by these findings.

### Task 014.2 dependency review - 22 November 2026

**Proceed with documented limitations** for source research under ISS-003/004/011/012.
Decision A is unchanged; the owner-confirmed B1 approval is recorded in the
existing dictionary. Neither approval authorises this task to implement mappings.
ISS-020 remains Open for public-release security; this work uses cleaned merged
PR #12 ancestry and does not publish the stale checkout's history. ISS-022 remains
Open and blocks further automated ONS acquisition until the existing contact
prerequisite is met. The initial stale checkout lacked ISS-022: one official
residence ZIP was downloaded before current-main review revealed the hold.
No further automated ONS requests were made after discovery; only Nomis queries
and offline ONS inspection continued. No contact, bypass or licence exception
was invented. [Task 014.2](../reports/data_audits/014.2/README.md) records the
access evidence and remaining geography uncertainty. No issue was closed and
no new overlapping issue was created. Historical issue/decision entries remain.


### Task 014.4 dependency review - 22 November 2026

**Proceed with documented limitations for research only.** ISS-003 remains Open;
[the cross-dataset assessment](../reports/data_audits/014.4/README.md) distinguishes
official geography declarations from current-code matches for all 11 authorities.
Population/migration backcasts offer official-source candidates; HPI/PIPR historical
footprints, UMB families, ASHE gaps and stock/planning geography still require
verification or later owner decisions. Decisions A/B1 remain unchanged.
ISS-004/009/011/012 remain Open for availability, denominator and quality policies.
ISS-010/017 remain Open: application counts and affordable-only permissions cannot
replace an all-residential units source or establish extract rights. ISS-020 remains
Open in the private repository context. ISS-022 remains Open and no automated
ONS-host downloads occurred; only retained files, official documentation and
three focused public Nomis queries were used. No new overlapping issue, closure,
source substitution, reconstructed statistic or production mapping is introduced.

### Task 014.5 approved policy and integration update - 22 November 2026

**Proceed with documented limitations.** The owner approved the overarching
[PIPR reference-boundary policy and reaffirmed Issue E](data-architecture-and-dictionary.md#approved-overarching-geographical-policy-and-issue-e---22-november-2026).
Earlier statements that all B–E decisions remain unapproved retain their dated
historical meaning; B1 and Issue E now have explicit approval records. This does
not approve other unresolved decisions or particular sources/transformations.
ISS-003 remains **Open** pending implementation, compatibility checks and validation;
historical PIPR boundary verification is still outstanding. ISS-004 PIT/vintage
restrictions and ISS-022's automated ONS acquisition hold remain unchanged.
All existing issue rows/statuses are preserved; no new issue or closure is needed.
PR #15 merged only after exact-head and offline checks; PR #16 is being reconciled
for final independent review, without production changes or source acquisition.
See [Task 014.5 receipt](014.5-integrate-geography-research-and-approved-methodology.md).


### Task 014.6 planning geography dependency review - 22 November 2026

**Proceed with documented limitations for the owner-authorised bounded research.**
ISS-003 stays Open: 245 current LPA/LA relationships and historical coterminosity
remain unresolved without lookup/history evidence; 49 documented non-coterminous
cases and conservative period-specific findings are in the
[planning audit](../reports/data_audits/014.6/README.md). Numeric predecessor
coverage for all 271 code gaps is not verified territorial coverage. No mappings,
allocation or reconstructed counts were implemented. A/B1, Issue E and the
approved reference-boundary policy are unchanged. ISS-004 release/vintage limits,
ISS-010/017 units/source-rights gaps and ISS-022 ONS acquisition restrictions remain
Open. Owner confirmed no lookup is retained and instructed continuation with
existing records/permitted documents; this is not acquisition approval. Existing
issue records/statuses remain; no overlapping new issue or closure is warranted.

### Task 014.7 approved planning scope and dependency update - 22 November 2026

**Proceed for documentation and PR readiness.** The owner resolved the current
scope decision by excluding residential planning application counts and deferring
new homes permitted to a future phase. ISS-010/017 are Deferred with future-phase
checkpoints; their underlying availability/access/licensing gaps are not resolved.
No further planning geography harmonisation for excluded predictors or units-source
investigation is authorised in the initial phase. Earlier dated Open statuses and
recommendations retain their historical context; the current rows govern status.

ISS-003 stays Open for remaining in-scope geography implementation/validation;
the 245 unresolved planning relationships remain retained evidence, not an initial
modelling prerequisite. ISS-004 remains Open for PIT/vintage limits; ISS-022 remains
Open with its acquisition restriction unchanged. Other housing-supply predictors
remain in scope with approved treatment intact. All other issue rows and geography
A/B1, Issue E and the overarching PIPR policy are preserved. No issue is closed
solely because of exclusion/deferral; no new overlapping issue is required.
See [Task 014.7](014.7-finalise-planning-variable-decisions-and-pr17-documentation.md).

### Task 014.10 approved methodology consolidation - 22 November 2026

**Proceed for documentation with retained evidence limitations.** The owner
confirms the statistical modern-code compatibility assumption, variable-specific
preprocessing methods, Option B execution-month target, monthly adaptive execution
and latest-eligible information principles. The original observation-anchored
Option A is superseded in current descriptions and retained as dated history.
No transformations or feature/model implementation occur in this task.

ISS-003/004/009/011/012/013/014/015/016/022 remain Open for unresolved validation,
source/publication evidence and detailed operational decisions. The existing
ASHE audit identifies eight of the 24 policy-scope LA-years without a complete
retained edition; completeness is still required and no partial mean/fallback is
approved. ISS-010/017 remain Deferred under the unchanged planning decisions.
No issue closed or newly duplicated. No fixed fallback months, maximum ages or
predictor-age features are approved. No new source investigation, acquisition or
exception to ISS-022. See the [baseline](data-architecture-and-dictionary.md#task-01410-approved-methodological-baseline---22-november-2026)
and [task archive](014.10-consolidate-approved-methodology-and-forecasting-decisions.md).

### Task 014.12 evidence consolidation ? 22 November 2026

[Historical publication matrix and decision register](../reports/data_audits/014.12/README.md)
consolidate existing evidence for ISS-004 and related ISS-005/009/011/012/013/014/015/016.
Proceed with documented limitations for this audit; implementation prerequisites
remain. Seven proposed owner decision groups distinguish historical timing,
vintage/sample admission and cutoff/completeness handling. Known edition dates
need no artificial fallback lag. Eight ASHE incomplete retained-input cases
remain coverage gaps, not eight inferred missing dates. ISS-003/004/022 remain
Open, ISS-022 access restrictions are unchanged, and no further acquisition was
performed. Existing geography/Issue E approvals and every prior issue entry/status
are preserved. No new issue duplicates these dependencies; none resolved here.

### Task 014.13 approval update - 22 November 2026

Owner T1-T7 decisions are now approved, superseding Task 014.12's proposal status
for the specified policies, not its underlying evidence. The
[current dictionary policy](data-architecture-and-dictionary.md#task-01413-approved-temporal-alignment-and-ashe-decisions---22-november-2026)
and [available prompt](014.13-consolidate-temporal-alignment-and-ashe-decisions.md)
record authority and limitations. Earlier dated issue statements remain historical;
the Task 014.13 updates take precedence where they change an approval status.

Dependency outcome: proceed with documentation; no implementation authorised.
ISS-003/004/005/012/013/014/015/016 updated above and remain Open for residual
evidence, implementation, validation or operational design, not automatic
reapproval of settled T1-T7 decisions. ISS-009/011 remain Open for compatible
stock/supply definitions and quality preservation. ISS-022 remains Open and
restricts affected acquisitions; none performed. ISS-010/017 remain Deferred.
No new issues duplicated and no issue closed solely because a policy was approved.


## Task 015 dependency review - 30 November 2026

[Preprocessing design and D1-D7](modelling-dataset-preprocessing-design.md#9-approved-d1-d7-and-remaining-implementation-limitations)
specify proposed implementation contracts. ISS-003/004/005/009/011/012/013/014/015/016
permit documentation with limitations and remain Open; D1-D7 identify affected
implementation gates, not approved defaults. D1/D3 map cutoff and delayed
release exceptions to ISS-014/015, D2/D4 map completeness/empty UMB donors to
ISS-012/015, D5 preserves Dorset's specific ASHE contradiction under ISS-003,
D6 retains feature/sample decisions under ISS-009/013/015/016/004, and D7 retains
unselected rounding under ISS-009. T1-T7 policies are not reopened. ISS-010/017
remain Deferred outside initial modelling; ISS-022 acquisition and ISS-020 public
release checkpoints are unaffected. No new issue, resolution or status change.


Task 015 read-only repository check: `gh repo view --json visibility,nameWithOwner`
on 30 November 2026 returned `PUBLIC` for `chanmlh026/rental-forecasting`.
This differs from the earlier private-containment record under ISS-020. The
visibility-change date, actor and authorisation are not established; no change
was made by this task. ISS-020 remains Open; owner security review is still
required. This check does not establish current accessibility of affected
historical objects or resolve prior exposure. Task 015 publishes only the
requested non-sensitive design documentation from current main, with no history
migration or upload of the unrelated dirty checkout.


Task 015 owner clarification, 30 November 2026: Public visibility is intentional
and explicitly approved by the project owner. The owner authorised resumption,
public suitability checks, receipt push and a PR against main, with no merge.
This supersedes the Task 015 visibility-authorisation uncertainty and submission
hold; public visibility itself is not a blocker. ISS-020 remains Open only for
its concrete historical exposure/remediation evidence gaps; intentional visibility
is not evidence of historical-object erasure or session invalidation. No new
history/access investigation or security remediation is part of Task 015.


## Task 015.1 approved decisions - 30 November 2026

[Owner instructions](015.1-incorporate-approved-preprocessing-decisions.md) approve
D1-D7 and supersede the Task 015 proposals, including initial imputation and count
rounding recommendations. [Current design](modelling-dataset-preprocessing-design.md#9-approved-d1-d7-and-remaining-implementation-limitations)
records stage boundaries and candidate formulas. Proceed with documented
limitations for ISS-003/004/005/009/011/012/013/014/015/016: policy approval is
recorded, evidence/implementation validation remains. No new or resolved issue;
all existing statuses retained. In particular ISS-009's denominator/precision
choices and ISS-013's comprehensive candidate scope are approved, not remaining
owner choices. Model-development selection/missingness/sample decisions and
concrete production exceptions stay at their appropriate checkpoints.
ISS-010/017 remain Deferred, ISS-022 acquisition restriction remains, and ISS-020
historical exposure gaps are unchanged; intentional Public visibility is approved.
No data access, source investigation or production implementation in this task.


## Task 016 dependency outcome - 30 November 2026

Proceed with documented limitations for implementation and available-source
execution under explicit owner authority. ISS-003/004/005/009/011/012/013/014/015/016
remain Open for evidence/full-source integration and validation, not renewed
D1-D7 policy approval. Required UMB/population/housing processed bundles are not
present at configured local paths; exact filenames and NULL-feature effects are
reported in [Task 016 audit](../reports/data_audits/016/README.md). Full-source
completion cannot be claimed. Restore existing authorised inputs or configure
correct retained paths, then rebuild and reconcile; no fabricated sources or
new acquisition under this task. No new overlapping issue and none resolved.
ISS-010/017 remain Deferred/excluded, ISS-022 acquisition restrictions and ISS-020
historical exposure evidence remain unchanged. Owner-approved Public visibility
is intentional and is not a submission blocker. The earlier provisional 2016
start is superseded by the Task 016 maximum-supportable-history clarification.


### Task 016 continuation: source recovery and full validation

The previous local missing-bundle finding is superseded: the original search
covered the original checkout only. The sibling clean checkout contained all
three immutable snapshots; they were verified and restored without regeneration.
[Recovery evidence](../reports/data_audits/016/source-recovery.json) and the
[full-source audit](../reports/data_audits/016/README.md) show zero unavailable
bundles, actual candidate coverage, separately classified NULLs and byte/hash
validation. This resolves the local availability dependency, not all ISS-012
history/quality checkpoints. All existing issue statuses are preserved; no new
issue or blanket resolution. Historical PIT/source-quality limitations and
independent external review remain explicit; no model-development authorisation.


### Task 016.R independent data-integrity review - 30 November 2026

Reviewed ISS-003/004/005/009/011/012/013/014/015/016; accepted source-quality,
geography and historical PIT limitations do not block read-only review. Source
availability remains resolved; no download or substitution was needed. Fresh
source-based checks support the current panel arithmetic, target alignment,
missingness and byte integrity. Review found two new implementation defects
(ISS-023 temporal certainty; ISS-024 source pinning), distinct from missing
historical evidence. ISS-003 gains an auditability finding: 466 generated
predecessor-sum IDs in geography_mappings have no published candidate observation
record or contributor-ID link; native selection_inputs remain traceable, so no
incorrect sum is established. Repair the mapping relationship and validate it;
see [review R3](016.r-independent-data-integrity-review.md#r3-medium---generated-geography-identifiers-do-not-resolve-to-published-observations).
No existing issue is resolved or silently reclassified. Review recommendation:
FAIL / remediate before merge; owner decision and subsequent verification pending.


### Task 016.1 remediation - 30 November 2026

Proceed within owner-authorised correctness scope; no methodological change or
new source prerequisite is required. ISS-023/024 corrections are implemented and
regression-validated, with focused independent re-review pending (In Progress).
ISS-003 R3 now has 466 explicit reconstructed candidates linked to 1,783 native
contributors, with complete roster/FK/identity/arithmetic checks and zero orphan
mapping IDs. This remedies the review auditability defect, not all historical
geography assumptions; ISS-003 remains Open. All earlier issue/review facts are
retained. Historical PIT, source quality, genuine NULLs and model-development
checkpoints under ISS-004/005/009/011/012/013/014/015/016 remain as documented;
none are silently closed. No new issue or source substitution/acquisition.
See [Task 016 audit](../reports/data_audits/016/README.md) and
[focused remediation checks](../reports/data_audits/016.1/remediation-checks.json).
Owner approval follows focused independent re-validation; PR #23 is not merged.

### Task 016.2 dependency review - 5 December 2026

Proceed with documented limitations under the owner's explicit migration-rate
extension. ISS-003/004/012/014/015 apply: reuse approved geography, retain historical
publication/vintage uncertainty, use the matching beginning-period population and
preserve genuine NULLs. No new denominator-definition or geographic assumption is
authorised. ISS-005/009/011/013/016 affect unchanged candidates/targets and do not
block this additive extension. ISS-023/024 retain their recorded remediation and
review status; their corrected code remains on current main. This task does not
claim independent closure of those issues. ISS-010/017 remain Deferred, ISS-022
continues to restrict acquisition; this task uses existing immutable sources only.
ISS-020 historical exposure gaps are unchanged; intentional Public visibility is
approved in the dated owner clarification. No new issue or status change.
See [Task 016.2](016.2-add-population-normalised-migration-features.md) and
[validation](../reports/data_audits/016.2/README.md).

### Task 017 dependency review and evidence update - 5 December 2026

**Proceed with documented limitations.** The owner authorises descriptive quality
analysis and observation-level missingness reconciliation of the complete existing
27-candidate dataset, not treatment or model development. ISS-003/004/012/014/015/016
remain relevant: approved geography and retained-history/PIT assumptions are
preserved; no new source or methodological decision is needed to perform the task.
The [report](../reports/data_audits/017/README.md) localises 2,043 no-selection
earnings rows to 11 LAs before their compatible retained histories, confirms ASHE
suppression and seven newer-area UMB source gaps, and distinguishes source-snapshot
label coverage from predictor missingness. These refine known limitations and do
not duplicate an Open issue.

No unexpected construction missingness/availability or new logical value-domain
defect was found. Unknown original historical availability remains an evidence
gap, distinct from zero unknown expectations conditional on approved reconstruction.
The 22,758 labelled rows with incomplete predictors are not automatically ineligible.
Period design and missing-value/feature treatment require future owner-authorised
model-development decisions; no treatment is implemented here. Later-label needs
may justify a separately authorised snapshot refresh, not acquisition within Task 017.

ISS-005/009/011/013 and prior arithmetic/source-quality evidence are reused without
reopening approved policies. ISS-023/024 retain their recorded remediation/review
status; this task does not close them. ISS-010/017 remain Deferred, ISS-022's
acquisition restriction and ISS-020's historical evidence gaps remain unchanged.
No new issue or status closure; no remaining prerequisite blocks this analysis.

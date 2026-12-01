"""Independent arithmetic and adversarial integrity tests for Task 016."""
from dataclasses import replace
from datetime import date
from pathlib import Path
import json

import pandas as pd
import pytest

from features.modelling import FeatureBuilder
from processing.adapters import adapt, load_sources, SOURCES
from processing.build import assemble, build, execution_months
from processing.contracts import Observation, UNITS, ContractError, checksum
from processing.selection import Selector, make_ledger, reconstruct, resolve_equivalent_representations

ROOT = Path(__file__).resolve().parents[1]


def obs(measure="current_rent_gbp", key="2015-01-01", value=100, code="E06000001",
        bedroom=None, publication="2015-02-10", edition="a", **kw):
    monthly = measure in {"current_rent_gbp", "hpi_index", "house_price_gbp", "cpi_index"}
    start = key
    end = str(pd.Timestamp(key) + pd.offsets.MonthEnd())[:10] if monthly else key
    return Observation(
        f"{measure}-{code}-{key}-{edition}", edition, "fixture", measure, code, code,
        (1 if measure == "current_rent_gbp" else 0) if bedroom is None else bedroom,
        key, kw.pop("period_start", start), kw.pop("period_end", end), value,
        UNITS[measure], publication, original_certified=kw.pop("original_certified", True), first_release=kw.pop("first_release", True),
        vintage_order=publication or "", **kw)


def run(month="2015-05", verified=True, proxies=False):
    d = date.fromisoformat(month + "-01")
    entry = {month: dict(cutoff_lower=month + "-20", cutoff_upper_exclusive=month + "-21",
                         schedule_verified=verified, allow_retrospective=proxies,
                         evidence_refs=["synthetic release and MPC calendar fixture"])}
    return make_ledger([d], [], entry)[0]


def test_growth_arithmetic_and_missing_history_retained():
    rents = [obs(key=k, value=v) for k, v in [("2014-04-01", 80),
              ("2015-01-01", 100), ("2015-04-01", 120)]]
    b = FeatureBuilder(Selector(rents))
    assert b.derived("rent_growth_3m", "E06000001", 1, run())[0] == pytest.approx(20)
    assert b.derived("rent_growth_12m", "E06000001", 1, run())[0] == pytest.approx(50)
    tables, report = assemble(rents, {"E06000001": "fixture"}, start="2014-05", end="2015-05")
    assert report["months"] == 13
    assert len(tables["modelling_rows"]) == 39
    assert tables["modelling_rows"].rent_growth_12m.isna().any()
    assert execution_months(rents)[0] == date(2014, 5, 1)  # no fixed 2016 start


def test_execution_end_not_truncated_to_shortest_rental_release():
    rent = obs(publication="2015-02-10")
    later_source = obs("hpi_index", "2015-02-01", 110, publication="2015-04-10")
    assert execution_months([rent, later_source])[-1] == date(2015, 4, 1)


def test_annual_hpi_and_supply_reconcile_independently():
    values = [obs("earnings_gbp", "2014-04-05", 20000, period_start="2013-04-06"),
              obs("earnings_gbp", "2015-04-05", 21000, period_start="2014-04-06", edition="b"),
              obs("population", "2013-06-30", 1000), obs("population", "2014-06-30", 1100),
              obs("hpi_index", "2014-04-01", 100), obs("hpi_index", "2015-04-01", 125),
              obs("dwelling_stock", "2013-03-31", 10000),
              obs("dwelling_stock", "2014-03-31", 20000),
              obs("new_build_completions", "2014-03-31", 50.5, period_start="2013-04-01"),
              obs("net_additions", "2014-03-31", -10.5, period_start="2013-04-01")]
    b = FeatureBuilder(Selector(values))
    expected = {"earnings_growth": 5, "population_growth": 10, "hpi_growth_12m": 25,
                "completion_rate": .505, "net_additions_rate": -.105}
    for name, answer in expected.items():
        value, sid = b.derived(name, "E06000001", 0, run())
        assert value == pytest.approx(answer)
        assert len(b.selections[sid]["input_selection_ids"]) == 2
    # End-year stock of 20,000 cannot replace the beginning-year 10,000.
    stock_late = [replace(o, published_on="2016-01-01") if o.measure == "dwelling_stock"
                  and o.period_key == "2013-03-31" else o for o in values]
    assert FeatureBuilder(Selector(stock_late)).derived("completion_rate", "E06000001", 0, run())[0] is None


@pytest.mark.parametrize("denominator", [None, 0, -1])
def test_invalid_supply_denominator_retains_null(denominator):
    values = [obs("dwelling_stock", "2013-03-31", denominator),
              obs("new_build_completions", "2014-03-31", 50, period_start="2013-04-01")]
    assert FeatureBuilder(Selector(values)).derived("completion_rate", "E06000001", 0, run())[0] is None


def test_reused_stock_as_level_and_denominator_has_one_native_reference():
    stock = obs("dwelling_stock", "2013-03-31", 10000)
    b = FeatureBuilder(Selector([stock]))
    latest = b.base("dwelling_stock", "E06000001", 0, run())
    endpoint = b.base("dwelling_stock", "E06000001", 0, run(), "2013-03-31")
    assert latest[:2] == endpoint[:2]
    assert len(b.inputs) == 1


def test_edition_definition_mismatch_no_growth():
    a = obs("hpi_index", "2014-04-01", 100, definition="base2023")
    b = obs("hpi_index", "2015-04-01", 120, definition="base2015")
    assert FeatureBuilder(Selector([a, b])).derived("hpi_growth_12m", "E06000001", 0, run())[0] is None
    b = replace(b, definition="base2023", edition_id="different")
    assert FeatureBuilder(Selector([a, b])).derived("hpi_growth_12m", "E06000001", 0, run())[0] is None


def test_vintage_hierarchy_future_release_and_target_isolation():
    first = obs(value=100, publication="2015-02-10")
    revised = replace(first, observation_id="rev", edition_id="b", value=130,
                      first_release=False, original_certified=False, published_on="2015-03-10")
    future = replace(revised, observation_id="future", edition_id="c", value=999,
                     published_on="2016-01-01", period_key="2015-04-01", period_end="2015-04-30")
    b = FeatureBuilder(Selector([first, revised]))
    c = FeatureBuilder(Selector([first, revised, future]))
    assert b.base("current_rent_gbp", "E06000001", 1, run())[0] == 100
    assert c.base("current_rent_gbp", "E06000001", 1, run())[0] == 100
    label = obs(key="2016-05-01", value=200, publication="2016-06-10")
    f, _ = assemble([first, label], {"E06000001": "fixture"}, start="2015-05", end="2015-05")
    row = f["modelling_rows"].iloc[0]
    assert row.current_rent_gbp == 100 and row.future_rent_gbp == 200
    assert row.target_month == date(2016, 5, 1)
    assert pd.isna(f["modelling_rows"].iloc[1].future_rent_gbp)  # no label fill across bedrooms


def test_proxy_keeps_later_edition_and_unresolved_cutoff():
    later = obs(publication="2026-10-21", original_certified=False, first_release=False)
    r = make_ledger([date(2015, 2, 1)], [later])[0]
    assert r["cutoff_at"] is None and not r["schedule_verified"]
    b = FeatureBuilder(Selector([later]))
    value, sid, _ = b.base("current_rent_gbp", "E06000001", 1, r)
    assert value == 100 and b.selections[sid]["vintage_tier"] == "retrospective_proxy"
    assert b.selections[sid]["pit_status"] == "approximate"
    assert later.published_on == "2026-10-21"


def test_known_publications_bound_unresolved_run_without_inventing_timestamp():
    r = make_ledger([date(2015, 5, 1)], [obs(publication="2015-05-18")])[0]
    assert r["cutoff_lower"] == "2015-05-18"
    assert r["cutoff_at"] is None and not r["schedule_verified"]


@pytest.mark.parametrize("old_code,new_code", [
    ("E08000016", "E08000038"), ("E08000019", "E08000039"),
    ("E08000020", "E08000037"), ("E06000048", "E06000057"),
    ("E07000097", "E07000242"), ("E07000101", "E07000243")])
def test_all_approved_geography_aliases_preserve_values_and_originals(old_code, new_code):
    row = {**native_fixtures()["umb"][0], "gss_code": old_code}
    values, _, _ = adapt("umb", pd.DataFrame([row]), "u", {}, {})
    assert values[0].la_code == new_code and values[0].source_code == old_code
    assert values[0].value == 5


def test_real_population_two_geography_sheet_contract_no_double_count():
    native = native_fixtures()["population"][0]
    frame = pd.DataFrame([{**native, "source_sheet": "2021 Geography", "source_geography_vintage": "2021"},
                          {**native, "source_sheet": "2023 Geography", "source_geography_vintage": "2023"}])
    originals, _, _ = adapt("population", frame, "population", {}, {})
    candidates, audit = resolve_equivalent_representations(originals)
    assert len(originals) == 2 and len(candidates) == 1 and len(audit) == 1
    assert candidates[0].value == 1000
    assert audit[0]["canonical_geography_vintage"] == "2023"
    assert {audit[0]["canonical_observation_id"], audit[0]["equivalent_observation_id"]} == {o.observation_id for o in originals}
    with pytest.raises(ContractError, match="Conflicting"):
        resolve_equivalent_representations([originals[0], replace(originals[1], value=1001)])
    with pytest.raises(ContractError, match="Conflicting"):
        resolve_equivalent_representations([originals[0], replace(originals[1], source_code="E08000016")])


def test_known_future_original_never_becomes_historical_proxy():
    future = obs(publication="2016-01-01")
    r = make_ledger([date(2015, 2, 1)], [future])[0]
    assert FeatureBuilder(Selector([future])).base("current_rent_gbp", "E06000001", 1, r)[0] is None


def test_known_annual_period_release_constrains_even_retrospective_proxy():
    population = obs("population", "2025-06-30", 1000, publication="2026-07-29",
                     first_release=False, original_certified=False,
                     period_available_from="2026-07-29")
    early = make_ledger([date(2025, 7, 1)], [population])[0]
    released = make_ledger([date(2026, 7, 1)], [population])[0]
    selector = Selector([population])
    assert selector.select("population", "E06000001", 0, early)[0] is None
    assert selector.select("population", "E06000001", 0, released)[0] == population


def test_density_genuinely_missing_derivation_and_compatible_units():
    pop = obs("population", "2014-06-30", 1200, definition="mid_year:2023")
    area = obs("land_area", "2014-06-30", 12, definition="mid_year:2023")
    b = FeatureBuilder(Selector([pop, area]))
    value, sid, _ = b.base("population_density", "E06000001", 0, run())
    assert value == 100 and b.selections[sid]["transformation_method"] == "density_derived"
    future_density = obs("population_density", "2014-06-30", 999, publication="2016-01-01")
    assert FeatureBuilder(Selector([pop, area, future_density])).base("population_density", "E06000001", 0, run())[0] is None


def test_december_target_rollover_and_initial_missingness_no_imputation():
    rent = obs(key="2015-11-01", publication="2015-12-01")
    unemployment = obs("unemployment_rate", "2015-06-30", None,
                       period_start="2014-07-01", missing_reason="suppressed")
    tables, _ = assemble([rent, unemployment], {"E06000001": "fixture"}, start="2015-12", end="2015-12")
    assert set(tables["modelling_rows"].target_month) == {date(2016, 12, 1)}
    assert tables["modelling_rows"].unemployment_rate.isna().all()
    assert not tables["value_selections"].transformation_method.isin(["regional_mean", "predecessor_mean"]).any()


def test_somerset_overlap_and_population_contract_rejection():
    values = [obs("population", "2015-06-30", 1000, code=c, definition="wrong_contract")
              for c in ["E07000190", "E07000191"]]
    roster = [{"code": "E06000066", "predecessors": ["E07000190", "E07000191"]}]
    assert len(reconstruct(values, roster, {"E06000066": "fixture"})) == 2
    roster[0]["predecessors"] += ["E07000246"]
    with pytest.raises(ContractError, match="overlap"):
        reconstruct(values, roster, {"E06000066": "fixture"})


def test_bank_rate_same_month_announced_effective_and_ambiguous():
    prior = obs("bank_rate", "2015-01-01", .5, publication="2014-12-31", code="national")
    decision = obs("bank_rate", "2015-05-07", .75, publication="2015-05-07", code="national")
    future_effective = obs("bank_rate", "2015-05-25", 1, publication="2015-05-07", code="national")
    b = FeatureBuilder(Selector([prior, decision, future_effective]))
    assert b.base("bank_rate", "national", 0, run())[0] == .75
    unknown = replace(decision, published_on=None, original_certified=False)
    r = make_ledger([date(2015, 5, 1)], [unknown])[0]
    value, sid, _ = FeatureBuilder(Selector([prior, unknown])).base("bank_rate", "national", 0, r)
    assert value == .75  # same-month effective event, explicitly only an approximation
    assert run()["cutoff_lower"] == "2015-05-20"


def test_production_delay_authorisation_and_feature_mode_parity():
    entry = dict(cutoff_lower="2015-05-20", cutoff_upper_exclusive="2015-05-21",
                 schedule_verified=True, evidence_refs=["fixture"], rental_release_status="delayed")
    with pytest.raises(ContractError, match="authorisation"):
        make_ledger([date(2015, 5, 1)], [], {"2015-05": entry}, "production")
    entry["older_rent_authorisation"] = "owner instruction fixture"
    prod = make_ledger([date(2015, 5, 1)], [], {"2015-05": entry}, "production")[0]
    hist = make_ledger([date(2015, 5, 1)], [], {"2015-05": {**entry, "allow_retrospective": False}})[0]
    values = [obs()]
    for r in [hist, prod]:
        assert FeatureBuilder(Selector(values)).base("current_rent_gbp", "E06000001", 1, r)[0] == 100
    with pytest.raises(ContractError, match="outside month"):
        make_ledger([date(2015, 5, 1)], [], {"2015-05": {**entry, "cutoff_lower": "2015-06-01"}})


def test_complete_additive_rosters_and_no_medians_or_rate_sums():
    roster = [{"code": "E06000061", "predecessors": ["E07000150", "E07000152"]}]
    values = [obs("dwelling_stock", "2015-03-31", 100.25, code="E07000150"),
              obs("dwelling_stock", "2015-03-31", 200.5, code="E07000152")]
    result = reconstruct(values, roster, {"E06000061": "fixture"})
    assert result[-1].value == 300.75 and len(result[-1].input_ids) == 2
    assert len(reconstruct(values[:1], roster, {"E06000061": "fixture"})) == 1
    bad = [{"code": "E06000061", "predecessors": ["E07000150", "E07000150"]}]
    with pytest.raises(ContractError):
        reconstruct(values, bad, {"E06000061": "fixture"})
    medians = [replace(o, measure="earnings_gbp", unit="GBP/year") for o in values]
    assert len(reconstruct(medians, roster, {"E06000061": "fixture"})) == 2
    with pytest.raises(ContractError, match="Duplicate"):
        Selector([values[0], replace(values[0], observation_id="duplicate")])


def native_fixtures():
    """Explicit source-shaped synthetic records; no live statistical values."""
    code = "E06000001"
    return {
        "pipr": [dict(observation_month="2015-04", local_authority_code=code,
                      bedroom_count=1, average_monthly_rent_gbp=120,
                      source_release_date="2015-05-10", source_vintage_id="first")],
        "inflation": [dict(series_id=series, source_version_id="first", observation_month="2015-04",
                           value=value, source_release_date="2015-05-10", index_base_year="2015")
                      for series, value in [("D7G7", 2), ("L55O", 3), ("D7BT", 100), ("L522", 101)]],
        "hpi": [dict(area_code=code, observation_month="2015-03", average_price_gbp=150000,
                     house_price_index=100, index_base_month="2015-03", source_release_date="2015-05-10")],
        "bank_rate": [dict(effective_date="2015-05-07", rate_percent=.75, announced_on="2015-05-07")],
        "iumzid4": [dict(observation_month="2015-04", rate_percent=3.5,
                         source_updated_at="2015-05-08 12:00:00", event_order=1)],
        "ashe": [dict(source_code=code, source_row=8, observation_year=2014,
                      annual_gross_median_gbp=20000, source_edition_id="2014provisional",
                      source_release_date="2014-10-01", source_edition_status="provisional")],
        "umb": [dict(gss_code=code, period_code="2014-12", reference_period_start="2014-01-01",
                     reference_period_end="2014-12-31", item="2", measure="20100", value=5,
                     value_kind="numeric")],
        "population": [dict(source_code=code, edition_id="summary", measure=m, reference_year=2014,
                            value=v, unit=u, value_kind="numeric", source_geography_vintage="2023")
                       for m, v, u in [("population", 1000, "persons"),
                                       ("published_density", 100, "persons_per_square_kilometre"),
                                       ("internal_net", 10, "persons"), ("international_net", -2, "persons")]],
        "housing": [dict(source_code=code, edition_id="stock" if table == "125" else "flow",
                         table_id=table, measure=m, value=v, unit="dwellings", reference_date=ref,
                         period_start=start, period_end=end, value_kind="numeric")
                    for table, m, v, ref, start, end in [
                        ("125", "dwelling_stock_unrounded", 10000.5, "2013-03-31", "", ""),
                        ("123", "new_build_completions", 50.5, "", "2013-04-01", "2014-03-31"),
                        ("123", "net_additional_dwellings", -10.5, "", "2013-04-01", "2014-03-31")]]}


@pytest.mark.parametrize("dataset", sorted(SOURCES))
def test_each_native_schema_adapter(dataset):
    frame = pd.DataFrame(native_fixtures()[dataset])
    values, editions, rejected = adapt(dataset, frame, dataset, {}, {"E06000001": "fixture"})
    assert values and editions and not rejected
    for o in values:
        assert json.loads(o.metadata_json)["native_row"] >= 0
    with pytest.raises(ContractError, match="schema"):
        adapt(dataset, frame.drop(columns=list(frame.columns)[0]), dataset, {}, {})


def test_aliases_dorset_umb_missing_and_fiscal_precision():
    row = native_fixtures()["ashe"][0]
    values, _, rejected = adapt("ashe", pd.DataFrame([{**row, "source_code": "E06000059",
                                                      "observation_year": 2015}]), "a", {}, {})
    assert values[0].value is None and values[0].missing_reason == "invalid_geography"
    assert rejected[0]["reason"] == "known_incompatible_Dorset_ASHE"
    row = native_fixtures()["umb"][0]
    values, _, _ = adapt("umb", pd.DataFrame([{**row, "gss_code": "E08000016", "value": None,
                                              "value_kind": "suppressed"}]), "u", {}, {})
    assert values[0].la_code == "E08000038" and values[0].source_code == "E08000016"
    assert values[0].value is None and values[0].missing_reason == "suppressed"
    values, _, _ = adapt("housing", pd.DataFrame(native_fixtures()["housing"]), "h", {}, {})
    assert [v.value for v in values] == [10000.5, 50.5, -10.5]


def source_bundles(tmp_path):
    inventory = {"sources": {}}
    for dataset, records in native_fixtures().items():
        directory = tmp_path / "processed" / dataset
        directory.mkdir(parents=True)
        table = directory / "observations.parquet"
        pd.DataFrame(records).to_parquet(table, index=False)
        sums = {table.name: checksum(table)}
        if dataset == "pipr":
            manifest = {"processed_parquet_sha256": sums[table.name]}
        else:
            manifest = {"checksums": sums}
        (directory / "manifest.json").write_text(json.dumps(manifest))
        inventory["sources"][dataset] = [{"path": "processed/" + dataset}]
    path = tmp_path / "inventory.json"
    path.write_text(json.dumps(inventory))
    return path


def test_full_882_build_rebuild_immutable_and_missing_inputs(tmp_path):
    inventory = source_bundles(tmp_path)
    args = (tmp_path, inventory, ROOT / "configs/ons_lad_apr2025_v2.csv",
            ROOT / "reports/data_audits/014.3/predecessors.json")
    before = {str(p): checksum(p) for p in tmp_path.glob("processed/*/*") if p.is_file()}
    first, report = build(*args, start="2015-05", end="2015-05")
    assert report["rows"] == 882 and report["complete_all_source_dataset"]
    frame = pd.read_parquet(first / "modelling_rows.parquet")
    assert frame.current_rent_gbp.notna().sum() == 1
    assert frame.label_selection_id.isna().all()
    assert frame.la_name.notna().all()
    import pyarrow.parquet as pq
    assert str(pq.read_schema(first / "modelling_rows.parquet").field("latest_rent_month").type) == "date32[day]"
    hashes = {p.name: checksum(p) for p in first.iterdir()}
    second, _ = build(*args, start="2015-05", end="2015-05")
    assert first == second and hashes == {p.name: checksum(p) for p in second.iterdir()}
    assert before == {str(p): checksum(Path(p)) for p in before}
    (tmp_path / "processed/umb/observations.parquet").unlink()
    with pytest.raises(ContractError, match="unavailable"):
        build(*args, start="2015-05", end="2015-05", require_complete=True)
    assert hashes == {p.name: checksum(p) for p in first.iterdir()}
    (tmp_path / "processed/ashe/observations.parquet").write_bytes(b"corruption")
    with pytest.raises(ContractError, match="checksum"):
        build(*args, start="2015-05", end="2015-05")


def test_umb_period_revision_release_is_retained_not_certified_original(tmp_path):
    inventory = source_bundles(tmp_path)
    directory = tmp_path / "processed/umb"
    pd.DataFrame([dict(period_code="2014-12", source_revision_released_raw="2015-04-15 07:00:00",
                       source_annotations_json='{"CurrentRevisionVersion": 0}')]).to_parquet(directory / "periods.parquet", index=False)
    manifest = json.loads((directory / "manifest.json").read_text())
    manifest["checksums"]["periods.parquet"] = checksum(directory / "periods.parquet")
    (directory / "manifest.json").write_text(json.dumps(manifest))
    observations, _, _, missing, _ = load_sources(tmp_path, json.loads(inventory.read_text()), {})
    observation = next(o for o in observations if o.dataset == "umb")
    assert not missing and observation.published_on == "2015-04-15"
    assert not observation.original_certified and not observation.first_release
    assert "source_revision_released_raw" in observation.metadata_json

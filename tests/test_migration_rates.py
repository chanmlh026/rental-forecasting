"""Period, geography, vintage and regression checks for Task 016.2."""
from dataclasses import replace

import pandas as pd
import pytest

from features.modelling import FeatureBuilder
from processing.build import assemble
from processing.contracts import FEATURE_UNITS, MIGRATION_RATES
from processing.selection import Selector, reconstruct
from test_preprocessing import obs, run


CODE = "E06000001"


def inputs(measure="net_internal_migration", flow=-20, population=2000):
    common = dict(definition="mid_year:usual_residents", publication="2015-03-01")
    return [obs(measure, "2014-06-30", flow, period_start="2013-07-01", **common),
            obs("population", "2013-06-30", population, **common),
            obs("population", "2014-06-30", 999999, **common)]


@pytest.mark.parametrize("name,measure", MIGRATION_RATES.items())
@pytest.mark.parametrize("flow", [-20, 0, 30])
def test_beginning_population_units_and_original_counts(name, measure, flow):
    builder = FeatureBuilder(Selector(inputs(measure, flow)))
    value, sid = builder.derived(name, CODE, 0, run())
    assert value == pytest.approx(flow / 2)
    selection = builder.selections[sid]
    assert selection["pit_status"] == "exact"
    assert selection["unit"] == "persons/1000 residents/year"
    deps = [builder.selections[s] for s in selection["input_selection_ids"]]
    assert [s["period_key"] for s in deps] == ["2014-06-30", "2013-06-30"]
    assert builder.base(measure, CODE, 0, run())[0] == flow


@pytest.mark.parametrize("population,reason", [(0, "non_positive_beginning_population"),
    (-1, "non_positive_beginning_population"), (None, "missing_beginning_population")])
def test_invalid_population(population, reason):
    b = FeatureBuilder(Selector(inputs(population=population)))
    value, sid = b.derived(next(iter(MIGRATION_RATES)), CODE, 0, run())
    assert value is None and b.selections[sid]["missing_reason"] == reason


@pytest.mark.parametrize("changes,reason", [
    ({"period_start": "2013-01-01"}, "incorrect_migration_annual_period"),
    ({"definition": "incompatible_boundary"}, "incompatible_population_geography_or_definition"),
    ({"geography_method": "unsupported_mapping"}, "incompatible_population_geography_or_definition"),
])
def test_invalid_numerator_contract(changes, reason):
    values = inputs()
    values[0] = replace(values[0], **changes)
    b = FeatureBuilder(Selector(values))
    value, sid = b.derived(next(iter(MIGRATION_RATES)), CODE, 0, run())
    assert value is None and b.selections[sid]["missing_reason"] == reason


@pytest.mark.parametrize("changes,reason", [
    ({"period_start": "2013-06-01"}, "incorrect_population_reference_period"),
    ({"definition": "other_population"}, "incompatible_population_geography_or_definition"),
    ({"geography_method": "unsupported_mapping"}, "incompatible_population_geography_or_definition"),
    ({"period_key": "2012-06-30"}, "missing_or_ineligible_beginning_population"),
    ({"source_code": "E06000002", "la_code": "E06000002"}, "missing_or_ineligible_beginning_population"),
])
def test_invalid_denominator_contract(changes, reason):
    values = inputs()
    values[1] = replace(values[1], **changes)
    b = FeatureBuilder(Selector(values))
    value, sid = b.derived(next(iter(MIGRATION_RATES)), CODE, 0, run())
    assert value is None and b.selections[sid]["missing_reason"] == reason


@pytest.mark.parametrize("index", [0, 1])
def test_each_input_publication_and_proxy_classification(index):
    values = inputs()
    values[index] = replace(values[index], published_on="2016-01-01", first_release=False,
                            original_certified=False, edition_id="later")
    b = FeatureBuilder(Selector(values))
    name = next(iter(MIGRATION_RATES))
    assert b.derived(name, CODE, 0, run())[0] is None
    b = FeatureBuilder(Selector(values))
    value, sid = b.derived(name, CODE, 0, run(proxies=True))
    assert value == -10
    assert b.selections[sid]["pit_status"] == "approximate"
    assert b.selections[sid]["vintage_tier"] == "retrospective_proxy"
    # Known period-release floors also constrain historical proxies.
    values[index] = replace(values[index], period_available_from="2016-01-01")
    b = FeatureBuilder(Selector(values))
    assert b.derived(name, CODE, 0, run(proxies=True))[0] is None


def test_independent_earliest_eligible_editions_and_no_future_revision():
    values = inputs()
    prior = values[1]
    values[1] = replace(prior, first_release=False, edition_id="early", vintage_order="2015-01-01")
    values.append(replace(prior, observation_id="revision", edition_id="revision",
                          first_release=False, published_on="2016-01-01", value=100))
    b = FeatureBuilder(Selector(values))
    value, sid = b.derived(next(iter(MIGRATION_RATES)), CODE, 0, run())
    assert value == -10
    assert set(b.selections[sid]["edition_ids"]) == {"a", "early"}


@pytest.mark.parametrize("index", [0, 1])
def test_known_original_release_at_or_after_verified_cutoff_is_ineligible(index):
    values = inputs()
    values[index] = replace(values[index], published_on="2015-05-20")
    b = FeatureBuilder(Selector(values))
    assert b.derived(next(iter(MIGRATION_RATES)), CODE, 0, run())[0] is None


def test_approved_modern_code_compatibility_retains_different_native_vintages():
    values = inputs()
    values[0] = replace(values[0], metadata_json='{"source_geography_vintage":"2023"}')
    values[1] = replace(values[1], metadata_json='{"source_geography_vintage":"2021"}')
    b = FeatureBuilder(Selector(values))
    assert b.derived(next(iter(MIGRATION_RATES)), CODE, 0, run())[0] == -10


def test_approved_population_reconstruction_and_no_migration_aggregation():
    values = inputs()
    members = [replace(values[1], observation_id=c, source_code=c, la_code=c, value=1000)
               for c in ["E07000001", "E07000002"]]
    roster = [dict(code=CODE, predecessors=[o.la_code for o in members])]
    candidates = reconstruct([values[0], *members], roster, {CODE: "fixture"})
    b = FeatureBuilder(Selector(candidates))
    assert b.derived(next(iter(MIGRATION_RATES)), CODE, 0, run())[0] == -10
    flows = [replace(values[0], observation_id=c, source_code=c, la_code=c) for c in roster[0]["predecessors"]]
    assert not any(o.la_code == CODE for o in reconstruct(flows, roster, {CODE: "fixture"}))


def test_existing_panel_targets_and_all_25_candidates_unchanged(monkeypatch):
    import processing.build as module
    values = inputs() + inputs("net_international_migration", 30)[:1] + [obs()]
    cohort = {CODE: "fixture"}
    new, _ = assemble(values, cohort, start="2015-05", end="2015-05")
    original = {k: v for k, v in FEATURE_UNITS.items() if k not in MIGRATION_RATES}
    assert len(original) == 25 and len(FEATURE_UNITS) == 27
    monkeypatch.setattr(module, "FEATURE_UNITS", original)
    old, _ = assemble(values, cohort, start="2015-05", end="2015-05")
    pd.testing.assert_frame_equal(old["modelling_rows"], new["modelling_rows"].drop(columns=list(MIGRATION_RATES)))

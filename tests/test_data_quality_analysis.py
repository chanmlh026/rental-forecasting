"""Task 017 oracle independence, dependencies and reconciliation accounting."""
import importlib.util
import sys
from dataclasses import replace
from pathlib import Path

import pandas as pd
import pytest

SPEC = importlib.util.spec_from_file_location("task017_analysis", Path(__file__).resolve().parents[1] / "reports/data_audits/017/analyse.py")
analysis = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = analysis
SPEC.loader.exec_module(analysis)


def source(measure="population", key="2013-06-30", value=1000, **kwargs):
    values = dict(observation_id=measure + key, measure=measure, la_code="E06000001", bedroom=0,
        period_key=key, period_start=key, period_end=key, value=value, unit="persons", edition_id="a",
        published_on="2015-03-01", first_release=True, vintage_order="2015-03-01",
        definition="mid_year:usual_residents", missing_reason="none", geography_method="direct",
        period_available_from=None)
    values.update(kwargs)
    return analysis.Source(**values)


RUN = dict(cutoff_id="2015-05", execution_month="2015-05-01", cutoff_at=None,
    cutoff_lower="2015-05-20", cutoff_upper_exclusive="2015-05-21", schedule_verified=True,
    allow_retrospective=False)


@pytest.mark.parametrize("expected,actual,result", [(True, True, 0), (False, False, 1),
    (True, False, 2), (False, True, 3), (None, True, 4), (None, False, 4)])
def test_five_categories_account_for_each_cell(expected, actual, result):
    assert analysis.category(expected, actual) == analysis.CATEGORIES[result]


@pytest.mark.parametrize("name,measure", analysis.MIGRATION.items())
@pytest.mark.parametrize("pop,available", [(1000, True), (0, False), (-1, False), (None, False)])
def test_migration_beginning_denominator_independent_of_actual_model(name, measure, pop, available):
    sources = [source(measure, "2014-06-30", -10, period_start="2013-07-01"),
               source(value=pop), source(key="2014-06-30", value=2000)]
    oracle = analysis.Oracle(sources)
    e = oracle.expected(name, "E06000001", 0, RUN)
    assert e.available == available
    assert e.required_prior_period == "2013-06-30"
    # Changing the actual cell affects its category, never its expectation.
    assert analysis.category(e.available, not available) in analysis.CATEGORIES[2:4]


def test_growth_lookback_same_edition_and_suppression():
    current = source("current_rent_gbp", "2015-04-01", 100, bedroom=1,
                     period_end="2015-04-30", unit="GBP/month")
    old = replace(current, observation_id="old", period_key="2015-01-01",
                  period_start="2015-01-01", period_end="2015-01-31", edition_id="other")
    oracle = analysis.Oracle([current, old])
    assert not oracle.expected("rent_growth_3m", "E06000001", 1, RUN).available
    oracle = analysis.Oracle([current, replace(old, edition_id="a")])
    assert oracle.expected("rent_growth_3m", "E06000001", 1, RUN).available
    suppressed = source("earnings_gbp", "2014-04-05", None, missing_reason="suppressed", unit="GBP/year")
    assert analysis.Oracle([suppressed]).expected("earnings_gbp", "E06000001", 0, RUN).reason == "source_suppressed"


def test_temporal_gate_and_approved_proxy_are_distinct_from_exact_history():
    later = source(published_on="2016-01-01", first_release=False)
    oracle = analysis.Oracle([later])
    assert not oracle.expected("population", "E06000001", 0, RUN).available
    assert oracle.expected("population", "E06000001", 0, dict(RUN, cutoff_id="proxy", allow_retrospective=True)).available
    floor = replace(later, period_available_from="2016-01-01")
    assert not analysis.Oracle([floor]).expected("population", "E06000001", 0, dict(RUN, allow_retrospective=True)).available


def test_label_expectation_uses_exact_future_period_and_ignores_forecast_eligibility():
    target = source("current_rent_gbp", "2016-05-01", 200, bedroom=1,
                    period_end="2016-05-31", published_on="2016-06-01", unit="GBP/month")
    oracle = analysis.Oracle([target])
    assert oracle.expected("future_rent_gbp", "E06000001", 1, RUN).available
    assert not oracle.expected("current_rent_gbp", "E06000001", 1, RUN).available
    assert analysis.Oracle([]).expected("future_rent_gbp", "E06000001", 1, RUN).reason == "target_period_not_retained"


def test_summary_denominators_and_constant_values():
    result = analysis.summary(pd.DataFrame({"x": [None, 0., 2., 2.]}), {"x": "persons"})[0]
    assert result == dict(feature="x", unit="persons", total=4, non_missing=3, missing=1,
        missing_pct=25., distinct_non_missing=2, minimum=0., median=2., maximum=2., zero_count=1, zero_pct=25.)


def test_density_uses_only_genuine_absence_not_unreleased_observations():
    pop = source(); area = source("land_area", value=10, unit="km2")
    assert analysis.Oracle([pop, area]).expected("population_density", "E06000001", 0, RUN).available
    future = source("population_density", value=None, published_on="2016-01-01", unit="persons/km2")
    assert not analysis.Oracle([pop, area, future]).expected("population_density", "E06000001", 0, RUN).available


def test_supply_ratio_needs_beginning_fiscal_year_stock():
    flow = source("new_build_completions", "2014-03-31", 10,
                  period_start="2013-04-01", unit="dwellings")
    end_stock = source("dwelling_stock", "2014-03-31", 1000, unit="dwellings")
    assert not analysis.Oracle([flow, end_stock]).expected("completion_rate", "E06000001", 0, RUN).available
    start_stock = replace(end_stock, observation_id="start", period_key="2013-03-31",
                          period_start="2013-03-31", period_end="2013-03-31")
    assert analysis.Oracle([flow, start_stock]).expected("completion_rate", "E06000001", 0, RUN).available


def test_patterns_preserve_la_identity_calendars_and_bedroom_concentration():
    frame = pd.DataFrame([(c, c, b, m, None if b == m else 1.)
                          for c in ["A", "B"] for b in [1, 2, 3] for m in [1, 2]],
                         columns=["la_code", "la_name", "bedroom_category", "forecast_execution_month", "x"])
    evidence = pd.DataFrame(dict(field_name=["x"] * 12, actual_available=frame.x.notna(),
        expected_reason=["source_suppressed"] * 12, category=[analysis.CATEGORIES[1]] * 12,
        reference_period=["2014-04-05"] * 12, required_prior_period=[None] * 12))
    result = analysis.patterns(frame, "x", evidence)
    assert result["affected_las"] == result["partial_missing_las"] == 2
    assert result["complete_missing_las"] == 0 and result["bedroom_specific_la_months"] == 4
    assert len(result["execution_calendars"]) == 1
    assert {r["la_code"] for r in result["la_details"]} == {"A", "B"}

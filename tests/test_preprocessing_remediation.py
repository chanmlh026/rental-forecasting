"""Adversarial regressions for Task016.R findings; synthetic immutable fixtures."""
from dataclasses import replace
from datetime import date
import json
import os
from pathlib import Path
import subprocess

import pandas as pd
import pytest

from features.modelling import FeatureBuilder
from processing.adapters import adapt, load_sources
from processing.build import assemble, validate
from processing.contracts import ContractError, checksum
from processing.selection import Selector, make_ledger
from test_preprocessing import native_fixtures, obs, source_bundles


def production_run(cutoff="2015-05-20T12:00:00Z"):
    entry = dict(cutoff_lower="2015-05-20", cutoff_upper_exclusive="2015-05-25",
                 schedule_verified=True, rental_release_status="on_time", evidence_refs=["synthetic"])
    if cutoff is not None:
        entry["cutoff_at"] = cutoff
    return make_ledger([date(2015, 5, 1)], [], {"2015-05": entry}, "production")[0]


@pytest.mark.parametrize("cutoff,effective,announcement,expected", [
    ("2015-05-20T12:00:00Z", "2015-05-23", "2015-05-19", .5),
    ("2015-05-20T12:00:00Z", "2015-05-19", "2015-05-18", .75),
    ("2015-05-20T00:00:00Z", "2015-05-20", "2015-05-19", .75),
    ("2015-05-23T00:00:00Z", "2015-05-23", "2015-05-19", .75),
    ("2015-05-20T12:00:00Z", "2015-05-19", "2015-05-23", .5),
    ("2015-05-20T12:00:00Z", "2015-05-20", "2015-05-20", .5),
    (None, "2015-05-23", "2015-05-19", .5),
    (None, "2015-05-20", "2015-05-19", .75),
])
def test_bank_rate_announced_and_effective_at_actual_or_conservative_cutoff(cutoff, effective, announcement, expected):
    previous = obs("bank_rate", "2015-05-01", .5, code="national", publication="2015-04-30")
    new = obs("bank_rate", effective, .75, code="national", publication=announcement, edition="new")
    builder = FeatureBuilder(Selector([previous, new]))
    value, sid, _ = builder.base("bank_rate", "national", 0, production_run(cutoff))
    assert value == expected and builder.selections[sid]["pit_status"] == "exact"


def test_bank_unknown_month_window_retains_only_flagged_retrospective_approximation():
    event = obs("bank_rate", "2015-05-23", .75, code="national", publication=None,
                first_release=False, original_certified=False)
    run = make_ledger([date(2015, 5, 1)], [event])[0]
    builder = FeatureBuilder(Selector([event]))
    value, sid, _ = builder.base("bank_rate", "national", 0, run)
    assert value == .75
    assert builder.selections[sid]["pit_status"] == "approximate"
    assert builder.selections[sid]["vintage_tier"] == "retrospective_proxy"
    # A recorded instant cannot be bypassed by enabling historical proxies.
    run.update(cutoff_at="2015-05-20T12:00:00Z", cutoff_upper_exclusive="2015-05-25")
    assert FeatureBuilder(Selector([event])).base("bank_rate", "national", 0, run)[0] is None
    # Known later announcement cannot be bypassed by the historical proxy path.
    earlier_effective = replace(event, period_key="2015-05-19", period_start="2015-05-19",
                                period_end="2015-05-19", published_on="2015-05-23")
    assert FeatureBuilder(Selector([earlier_effective])).base("bank_rate", "national", 0, run)[0] is None


@pytest.mark.parametrize("timestamp", ["2015-05-20T12:00:00", "2015-05-19T23:59:59Z", "2015-05-25T00:00:00Z"])
def test_invalid_or_inconsistent_cutoff_instant_rejected(timestamp):
    with pytest.raises(ContractError, match="timestamp"):
        production_run(timestamp)


@pytest.mark.parametrize("pit_status", ["exact", "approximate"])
def test_validator_detects_injected_future_effectivity_without_running_selector(pit_status):
    code = "E06000001"
    old = obs("bank_rate", "2015-05-01", .5, code="national", publication="2015-04-30")
    future = obs("bank_rate", "2015-05-23", .75, code="national", publication="2015-05-19", edition="new")
    rent = obs(key="2015-04-01", publication="2015-05-10")
    run = production_run()
    tables, _ = assemble([rent, old, future], {code: "fixture"}, start="2015-05", end="2015-05",
                         ledger={"2015-05": run}, mode="production")
    selected = tables["value_selections"]
    sid = selected.loc[selected.measure == "bank_rate", "selection_id"].iloc[0]
    selected.loc[selected.selection_id == sid, "pit_status"] = pit_status
    # Inject a selection that claims exactness, bypassing both selector and builder.
    tables["selection_inputs"].loc[tables["selection_inputs"].selection_id == sid, "observation_id"] = future.observation_id
    with pytest.raises(ContractError, match="Future-effective"):
        validate(tables, {code: "fixture"})


@pytest.mark.parametrize("table", ["../unregistered/observations.parquet", "..\\unregistered\\observations.parquet",
                                   "/tmp/observations.parquet", "C:\\other\\observations.parquet",
                                   "C:observations.parquet", "observations.parquet:stream",
                                   "sub/observations.parquet", "", "."])
def test_table_absolute_traversal_and_stream_paths_rejected(tmp_path, table):
    inventory = json.loads(source_bundles(tmp_path).read_text())
    inventory["sources"]["ashe"][0]["table"] = table
    with pytest.raises(ContractError, match="basename"):
        load_sources(tmp_path, inventory, {})


def test_original_checksum_bypass_fails_before_reading_unregistered_table(tmp_path):
    inventory = json.loads(source_bundles(tmp_path).read_text())
    other = tmp_path / "processed/unregistered"
    other.mkdir()
    frame = pd.DataFrame(native_fixtures()["ashe"])
    frame["annual_gross_median_gbp"] = 987654.
    frame.to_parquet(other / "observations.parquet", index=False)
    inventory["sources"]["ashe"][0]["table"] = "../unregistered/observations.parquet"
    with pytest.raises(ContractError, match="basename"):
        load_sources(tmp_path, inventory, {})


def test_approved_tables_parse_the_same_bytes_that_were_verified(tmp_path, monkeypatch):
    inventory = json.loads(source_bundles(tmp_path).read_text())
    parsed = []
    read = pd.read_parquet
    def capture(stream, *args, **kwargs):
        assert hasattr(stream, "getvalue")
        parsed.append(stream.getvalue())
        return read(stream, *args, **kwargs)
    monkeypatch.setattr(pd, "read_parquet", capture)
    observations, _, _, missing, hashes = load_sources(tmp_path, inventory, {})
    assert not missing and len(parsed) == 9
    assert next(o.value for o in observations if o.measure == "earnings_gbp") == 20000
    assert all(checksum(tmp_path / name) == h for name, h in hashes.items())


def test_directory_symlink_or_windows_junction_cannot_escape_storage_root(tmp_path):
    root = tmp_path / "root"
    inventory = json.loads(source_bundles(root).read_text())
    target = tmp_path / "outside"
    target.mkdir()
    link = root / "linked-bundle"
    try:
        os.symlink(target, link, target_is_directory=True)
    except OSError:
        if os.name != "nt":
            raise
        # NTFS junctions exercise real filesystem resolution without symlink privilege.
        result = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], capture_output=True)
        assert result.returncode == 0, result.stderr
    inventory["sources"]["ashe"][0]["path"] = "linked-bundle"
    with pytest.raises(ContractError, match="resolves outside"):
        load_sources(root, inventory, {})


def reconstructed_fixture():
    code = "E06000061"
    rosters = [{"code": code, "predecessors": ["E07000150", "E07000152"]}]
    values = [obs(code=code),
              obs("dwelling_stock", "2014-03-31", 100.25, code="E07000150"),
              obs("dwelling_stock", "2014-03-31", 200.5, code="E07000152")]
    tables, _ = assemble(values, {code: "fixture"}, rosters, start="2015-05", end="2015-05")
    return tables, {code: "fixture"}, rosters


def test_reconstructed_candidate_links_complete_native_contributors():
    tables, cohort, rosters = reconstructed_fixture()
    c = tables["reconstructed_candidates"].iloc[0]
    assert c.value == 300.75 and c.record_kind == "reconstructed"
    native_ids = set(tables["observations"].observation_id)
    assert c.candidate_id not in native_ids
    links = tables["geography_mappings"].query("candidate_id == @c.candidate_id")
    assert len(links) == c.expected_contributor_count == 2
    assert set(links.original_code) == {"E07000150", "E07000152"}
    assert set(links.observation_id) <= native_ids
    validate(tables, cohort, rosters)


@pytest.mark.parametrize("damage", ["missing", "orphan_native", "orphan_candidate", "duplicate", "wrong_identity", "wrong_value"])
def test_geography_validator_rejects_incomplete_or_corrupt_relationships(damage):
    tables, cohort, rosters = reconstructed_fixture()
    links = tables["geography_mappings"]
    index = links.index[links.candidate_id.notna()][0]
    if damage == "missing":tables["geography_mappings"] = links.drop(index)
    elif damage == "orphan_native":links.loc[index, "observation_id"] = "missing-native"
    elif damage == "orphan_candidate":links.loc[index, "candidate_id"] = "missing-candidate"
    elif damage == "duplicate":
        duplicate = links.loc[[index]].copy();duplicate["mapping_id"] = "new-mapping"
        tables["geography_mappings"] = pd.concat([links, duplicate], ignore_index=True)
    elif damage == "wrong_identity":links.loc[index, "original_code"] = "E07000999"
    else:tables["reconstructed_candidates"].loc[0, "value"] = 999.
    with pytest.raises(ContractError):validate(tables, cohort, rosters)


def test_direct_and_alias_mappings_have_native_identity_without_generated_candidate():
    code = "E08000038"
    umb = {**native_fixtures()["umb"][0], "gss_code": "E08000016"}
    values, _, _ = adapt("umb", pd.DataFrame([umb]), "fixture", {}, {})
    tables, _ = assemble([obs(code=code), *values], {code: "Barnsley"}, start="2015-05", end="2015-05")
    assert tables["reconstructed_candidates"].empty
    mappings = tables["geography_mappings"]
    assert mappings.candidate_id.isna().all() and mappings.record_kind.eq("native").all()
    assert mappings.loc[mappings.original_code == "E08000016", "method"].tolist() == ["approved_code_alias"]
    validate(tables, {code: "Barnsley"})

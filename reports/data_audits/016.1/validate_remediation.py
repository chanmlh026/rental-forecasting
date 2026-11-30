"""Read-only remediation evidence; source arithmetic imports no pipeline functions.

The original failure probes intentionally invoke production logic. This is
implementation-agent validation, not focused independent-review sign-off.
"""
import argparse
from decimal import Decimal
import hashlib
import importlib.util
import json
import math
from pathlib import Path

import pandas as pd


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for body in iter(lambda: stream.read(1048576), b''): h.update(body)
    return h.hexdigest()


def validate(build, storage, previous):
    manifest = json.loads((build/'manifest.json').read_text(encoding='utf-8'))
    old_manifest = json.loads((previous/'manifest.json').read_text(encoding='utf-8'))
    assert manifest['identity']['input_hashes'] == old_manifest['identity']['input_hashes']
    for p, h in manifest['identity']['input_hashes'].items(): assert sha(storage/p) == h
    for p, h in manifest['checksums'].items(): assert sha(build/p) == h
    for p, h in manifest['identity']['source_code_hashes'].items(): assert sha(Path('src')/p) == h
    rows = pd.read_parquet(build/'modelling_rows.parquet')
    old = pd.read_parquet(previous/'modelling_rows.parquet')
    keys = ['la_code', 'bedroom_category', 'forecast_execution_month']
    assert rows[keys].equals(old[keys])
    assert len(rows) == 125244 and rows.groupby('forecast_execution_month').size().eq(882).all()
    assert not rows.duplicated(keys).any()
    assert ((pd.to_datetime(rows.forecast_execution_month)+pd.DateOffset(months=12)).dt.date == rows.target_month).all()
    differences = {}
    for c in rows.columns:
        equal = (rows[c] == old[c]).fillna(False) | (rows[c].isna() & old[c].isna())
        if not equal.all(): differences[c] = int((~equal).sum())
    units = manifest['feature_units']; assert len(units) == 25
    assert all(rows[c].notna().any() for c in units)
    assert units['completion_rate'] == units['net_additions_rate'] == '%'
    candidates = pd.read_parquet(build/'reconstructed_candidates.parquet').set_index('candidate_id')
    mappings = pd.read_parquet(build/'geography_mappings.parquet')
    originals = pd.read_parquet(build/'observations.parquet', columns=['observation_id'])
    ids = set(originals.observation_id)
    assert not set(candidates.index) & ids
    assert set(mappings.observation_id) <= ids
    assert mappings.mapping_id.is_unique
    assert not mappings.duplicated(['candidate_id', 'observation_id']).any()
    links = mappings[mappings.candidate_id.notna()]
    assert set(links.candidate_id) == set(candidates.index)
    old_geo = pd.read_parquet(previous/'geography_mappings.parquet')
    old_generated_ids = set(old_geo.loc[old_geo.method == 'predecessor_sum', 'observation_id'])
    assert set(candidates.index) == old_generated_ids
    native = pd.read_parquet(build/'observations.parquet', filters=[('observation_id', 'in', list(set(links.observation_id)))]).set_index('observation_id')
    rosters = {r['code']: r for r in json.loads(Path('reports/data_audits/014.3/predecessors.json').read_text(encoding='utf-8'))['authorities']}
    raw_cache = {}; native_values = {}; measures = {}
    for oid, row in native.iterrows():
        meta = json.loads(row.metadata_json)
        if meta['bundle_id'] not in raw_cache:
            raw_cache[meta['bundle_id']] = pd.read_parquet(storage/meta['bundle_id']/'observations.parquet', columns=['source_code','value','measure','unit','edition_id','period_start','period_end','reference_date'])
        raw = raw_cache[meta['bundle_id']].iloc[meta['native_row']]
        assert raw.source_code == row.source_code and raw.edition_id == meta['edition_id']
        assert raw.value == row.value and raw.unit == row.unit
        native_values[oid] = Decimal(str(raw.value))
    for cid, group in links.groupby('candidate_id'):
        c = candidates.loc[cid]; inputs = native.loc[group.observation_id]
        roster = rosters[c.la_code]
        expected = roster['before_2019'] if c.period_key < '2019-04-01' and 'before_2019' in roster else roster['predecessors']
        assert set(inputs.la_code) == set(expected) and len(group) == len(set(expected)) == c.expected_contributor_count
        assert group.record_kind.eq('reconstructed').all() and c.record_kind == 'reconstructed'
        assert c.method == 'predecessor_sum' and group.measure.eq(c.measure).all()
        for column in ['measure','unit','period_key','period_start','period_end','edition_id','definition']:
            assert inputs[column].eq(c[column]).all()
        expected_value = sum((native_values[oid] for oid in group.observation_id), Decimal(0))
        assert math.isclose(float(expected_value), c.value, rel_tol=1e-12, abs_tol=1e-9)
        measures[c.measure] = measures.get(c.measure, 0)+1
    selected = pd.read_parquet(build/'value_selections.parquet')
    assert not selected.transformation_method.isin(['predecessor_mean','regional_mean']).any()
    assert not selected.pit_status.eq('exact').any()  # unchanged unresolved historical schedules
    # Original review functions are preserved byte-for-byte, including their old-build locator.
    spec = importlib.util.spec_from_file_location('original_review', 'reports/data_audits/016.r/failure_probes.py')
    probe = importlib.util.module_from_spec(spec); spec.loader.exec_module(probe)
    temporal = probe.temporal_probe()
    assert temporal['actual_rate'] == temporal['expected_rate'] == .5
    # The preserved probe labels its fixed future fixture date as "selected";
    # keep that evidence but name it accurately in the remediation receipt.
    temporal['future_fixture_effective_date'] = temporal.pop('selected_effective_date')
    from processing.contracts import ContractError
    try: probe.pinning_probe()
    except ContractError as exc: path_probe = dict(status='rejected_safely', error=str(exc))
    else: raise AssertionError('Original source checksum bypass still reproduces')
    prior_geography = probe.mapping_probe()
    assert prior_geography['unresolvable_candidate_identifiers'] == 466
    # The same anti-join on corrected mappings must resolve entirely to native records.
    unresolved = int((~mappings.observation_id.isin(ids)).sum()); assert unresolved == 0
    unchanged, changed, added = [], [], []
    for path in sorted(build.iterdir()):
        if not (previous/path.name).exists(): added.append(path.name)
        elif sha(path) == sha(previous/path.name): unchanged.append(path.name)
        else: changed.append(path.name)
    for p, h in manifest['identity']['input_hashes'].items(): assert sha(storage/p) == h
    result = dict(status='PASS', review_status='Focused independent re-review pending; this is implementation validation',
                  build_id=manifest['build_id'], previous_build_id=old_manifest['build_id'],
                  rows=len(rows), months=int(rows.forecast_execution_month.nunique()), candidates=len(units),
                  numeric_or_row_classification_changes=differences,
                  unchanged_files=unchanged, changed_files=changed, added_files=added,
                  reconstructed_candidates=len(candidates), native_contributor_relationships=len(links),
                  native_contributors_checked=len(native), reconstructed_measures=measures,
                  corrected_unresolvable_geography_identifiers=unresolved,
                  original_probes=dict(temporal=temporal, source_pinning=path_probe,
                    old_build_geography_identifiers=prior_geography['unresolvable_candidate_identifiers'],
                    geography_note='Original hardcoded old-build probe retained; corrected-build anti-join and explicit candidate/native relationships validated separately.'),
                  active_inputs_unchanged=len(manifest['identity']['input_hashes']),
                  nulls={c:int(rows[c].isna().sum()) for c in [*units,'future_rent_gbp'] if rows[c].isna().any()},
                  classifications=selected.pit_status.value_counts().to_dict())
    return result


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build', type=Path, required=True)
    p.add_argument('--storage', type=Path, required=True)
    p.add_argument('--previous', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a=p.parse_args(); result=validate(a.build,a.storage,a.previous)
    a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ['original_probes','nulls']},indent=2))

"""Review-only reproductions. No build publication or real source writes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys

import pandas as pd

from processing.adapters import load_sources
from processing.build import assemble
from processing.contracts import Observation


def temporal_probe():
    previous = Observation('old', 'old', 'bank_rate', 'bank_rate', 'national',
                           'national', 0, '2015-05-01', '2015-05-01', '2015-05-01',
                           .5, '%', '2015-04-30', True, True)
    future = Observation('new', 'new', 'bank_rate', 'bank_rate', 'national',
                         'national', 0, '2015-05-23', '2015-05-23', '2015-05-23',
                         .75, '%', '2015-05-19', True, True)
    rent = Observation('r', 'r', 'pipr', 'current_rent_gbp', 'E06000001',
                       'E06000001', 1, '2015-04-01', '2015-04-01', '2015-04-30',
                       100., 'GBP/month', '2015-05-19', True, True)
    entry = dict(cutoff_lower='2015-05-20', cutoff_upper_exclusive='2015-05-25',
                 cutoff_at='2015-05-20T12:00:00Z', schedule_verified=True,
                 evidence_refs=['synthetic verified schedule'], rental_release_status='on_time')
    tables, report = assemble([previous, future, rent], {'E06000001': 'synthetic'},
                              start='2015-05', end='2015-05',
                              ledger={'2015-05': entry}, mode='production')
    result = tables['value_selections'].query("measure == 'bank_rate'").iloc[0]
    return dict(expected_rate=.5, actual_rate=result.value, pit_status=result.pit_status,
                validation=report['validation'], cutoff_at=entry['cutoff_at'],
                selected_effective_date=future.period_key)


def pinning_probe():
    # Existing synthetic source shapes are reused solely to exercise path handling.
    sys.path.insert(0, str(Path('tests').resolve()))
    from test_preprocessing import source_bundles
    with TemporaryDirectory(prefix='review016r-') as temporary:
        root = Path(temporary)
        inventory = json.loads(source_bundles(root).read_text(encoding='utf-8'))
        other = root / 'processed' / 'unregistered'
        other.mkdir()
        frame = pd.read_parquet(root / 'processed/ashe/observations.parquet')
        frame['annual_gross_median_gbp'] = 987654.
        frame.to_parquet(other / 'observations.parquet', index=False)
        inventory['sources']['ashe'][0]['table'] = '../unregistered/observations.parquet'
        observations, _, _, missing, hashes = load_sources(root, inventory, {})
        return dict(expected='Reject table outside registered bundle',
                    actual_earnings=[o.value for o in observations if o.measure == 'earnings_gbp'],
                    unregistered_file_hashed=any('unregistered' in p for p in hashes),
                    missing_inputs=missing)


def mapping_probe():
    build = Path('../../data/processed/modelling/build=dff84a7a02ef621e66ad5f45cde0e0c171033a305fa915842ae7064e66fdf6ef')
    mappings = pd.read_parquet(build / 'geography_mappings.parquet')
    ids = set(pd.read_parquet(build / 'observations.parquet', columns=['observation_id']).observation_id)
    orphan = mappings[~mappings.observation_id.isin(ids)]
    return dict(unresolvable_candidate_identifiers=len(orphan),
                methods=orphan.method.value_counts().to_dict(),
                example=orphan.head(1).to_dict('records'))


if __name__ == '__main__':
    result = dict(temporal=temporal_probe(), source_pinning=pinning_probe(), geography=mapping_probe())
    print(json.dumps(result, indent=2))
    Path('data/.staging/review016r-probes.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')

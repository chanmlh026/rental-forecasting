"""Read-only Task016.R checks, written afresh; no production or old audit imports."""
from pathlib import Path
from decimal import Decimal
import hashlib,json,math,calendar
from collections import Counter
import pandas as pd

ROOT=Path('../../data')
B=ROOT/'processed/modelling/build=dff84a7a02ef621e66ad5f45cde0e0c171033a305fa915842ae7064e66fdf6ef'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for c in iter(lambda:f.read(1048576),b''):h.update(c)
    return h.hexdigest()
def same(a,b):
    if pd.isna(a) or pd.isna(b): assert pd.isna(a) and pd.isna(b),(a,b)
    else: assert math.isclose(float(a),float(b),rel_tol=1e-11,abs_tol=1e-9),(a,b)
def lag(d,n):
    y,m=divmod(d.year*12+d.month-1-n,12)
    return pd.Timestamp(y,m+1,min(d.day,calendar.monthrange(y,m+1)[1]))
manifest=json.loads((B/'manifest.json').read_text(encoding='utf-8'))
receipt=json.loads(Path('reports/data_audits/016/validation-receipt.json').read_text(encoding='utf-8'))
for p,h in manifest['identity']['input_hashes'].items(): assert sha(ROOT/p)==h,p
for p,h in receipt['repeat_build']['output_hashes'].items(): assert sha(B/p)==h,p
for p,h in manifest['identity']['source_code_hashes'].items():assert sha(Path('src')/p)==h,p
f=pd.read_parquet(B/'modelling_rows.parquet')
s=pd.read_parquet(B/'value_selections.parquet').set_index('selection_id')
obs=pd.read_parquet(B/'observations.parquet').set_index('observation_id')
links=pd.read_parquet(B/'selection_inputs.parquet')
line=pd.read_parquet(B/'row_lineage.parquet')
runs=pd.read_parquet(B/'run_ledger.parquet').set_index('cutoff_id')
ref=pd.read_csv('configs/ons_lad_apr2025_v2.csv')
print('Reviewing pinned build, native rows and sampled arithmetic...',flush=True)
cohort=set(f.la_code)
assert cohort==set(ref.loc[ref.target_eligible.astype(str).str.lower().isin(['true','1']), 'gss_code'])
assert len(cohort)==294 and set(f.bedroom_category)=={1,2,3}
assert not f.duplicated(['la_code','bedroom_category','forecast_execution_month']).any()
assert f.groupby('forecast_execution_month').size().eq(882).all()
for _,g in f.groupby('forecast_execution_month'):assert set(zip(g.la_code,g.bedroom_category))=={(c,b) for c in cohort for b in (1,2,3)}
assert all(pd.Timestamp(t)==lag(pd.Timestamp(e),-12) for e,t in zip(f.forecast_execution_month,f.target_month))
assert not links.duplicated().any() and not line.duplicated(['la_code','bedroom_category','forecast_execution_month','field_name']).any()
assert set(line.selection_id)<=set(s.index) and set(links.observation_id)<=set(obs.index)
assert not s.transformation_method.isin(['regional_mean','predecessor_mean']).any()
assert not (s.pit_status=='exact').any() and not runs.schedule_verified.any() and runs.cutoff_at.isna().all()
inv=json.loads(Path('configs/preprocessing_sources.json').read_text(encoding='utf-8'))
native={}
for ds,entries in inv['sources'].items():
    for ent in entries: native[ent['path']]=pd.read_parquet(ROOT/ent['path']/ent.get('table','observations.parquet'))
columns={'current_rent_gbp':'average_monthly_rent_gbp','earnings_gbp':'annual_gross_median_gbp','bank_rate':'rate_percent','btl_rate':'rate_percent','house_price_gbp':'average_price_gbp','hpi_index':'house_price_index'}
rosters={r['code']:r for r in json.loads(Path('reports/data_audits/014.3/predecessors.json').read_text(encoding='utf-8'))['authorities']}
alias={'E08000016':'E08000038','E08000019':'E08000039','E08000020':'E08000037','E06000048':'E06000057','E07000097':'E07000242','E07000101':'E07000243'}
inputmap=links.groupby('selection_id',sort=False).observation_id.agg(list).to_dict()
native_cache={}; calc_cache={}; counts=Counter(); examples=[]
def original(oid):
    if oid in native_cache:return native_cache[oid]
    o=obs.loc[oid];meta=json.loads(o.metadata_json); raw=native[meta['bundle_id']].iloc[meta['native_row']]
    value=raw[columns.get(o.measure,'value')]
    invalid=o.measure=='earnings_gbp' and raw['source_code']=='E06000059' and 2015<=raw['observation_year']<=2017
    if invalid:value=None
    same(value,o.value)
    code=raw.get('local_authority_code',raw.get('area_code',raw.get('gss_code',raw.get('source_code','national'))))
    if o.dataset in {'bank_rate','iumzid4','inflation'}: code='national'
    assert code==o.source_code and alias.get(code,code)==o.la_code
    if o.dataset in {'pipr','hpi','inflation','iumzid4'}: assert str(raw['observation_month'])[:7]==o.period_key[:7]
    if o.dataset=='pipr': assert raw.bedroom_count==o.bedroom
    if o.dataset=='ashe': assert raw.reference_period_start==o.period_start and raw.reference_period_end==o.period_end
    if o.dataset=='hpi': assert o.definition=='all_property:'+str(raw.index_base_month)
    if o.dataset=='population': assert int(raw.reference_year)==int(o.period_key[:4])
    if o.dataset=='housing':
        assert str(raw.table_id) in {'123','125'}
        assert (raw.reference_date or raw.period_end)==o.period_key
    if o.dataset=='umb':assert raw.reference_period_start==o.period_start and raw.reference_period_end==o.period_end and raw.measure=='20100' and raw['item']=='2'
    counts['native_rows']+=1
    native_cache[oid]=(None if pd.isna(value) else Decimal(str(value)),o,raw)
    return native_cache[oid]
def calculate(sid):
    if sid in calc_cache:return calc_cache[sid]
    a=s.loc[sid]; ds=list(a.input_selection_ids)
    if ds:
        if len(ds)==1:
            assert pd.isna(a.value) and calculate(ds[0]) is None
            calc_cache[sid]=None;counts['missing_derived_single_dependency']+=1
            return None
        assert len(ds)==2,(sid,a.measure,ds)
        aa,bb=(s.loc[d] for d in ds); av,bv=(calculate(d) for d in ds)
        if a.transformation_method=='growth_rate':
            n={'rent_growth_3m':3,'rent_growth_12m':12,'earnings_growth':12,'population_growth':12,'hpi_growth_12m':12}[a.measure]
            if pd.notna(aa.period_key) and pd.notna(bb.period_key):
                assert pd.Timestamp(bb.period_key)==lag(pd.Timestamp(aa.period_key),n),(a.measure,aa.period_key,bb.period_key)
            else: assert pd.isna(a.value) and (av is None or bv is None)
            if a.measure in {'rent_growth_3m','rent_growth_12m','hpi_growth_12m'} and av is not None and bv is not None:assert set(aa.edition_ids)==set(bb.edition_ids)
            result=None if av is None or bv is None or bv<=0 else 100*(av/bv-1)
        elif a.transformation_method=='supply_ratio':
            assert aa.measure==('new_build_completions' if a.measure=='completion_rate' else 'net_additions')
            assert bb.measure=='dwelling_stock' and aa.la_code==bb.la_code==a.la_code
            raw_flow=original(inputmap[ds[0]][0])[1]
            assert pd.Timestamp(bb.period_key)==pd.Timestamp(raw_flow.period_start)-pd.Timedelta(days=1)
            assert raw_flow.period_start.endswith('04-01') and bb.period_key.endswith('03-31')
            result=None if av is None or bv is None or bv<=0 else 100*av/bv
        else:raise AssertionError(a.transformation_method)
        same(a.value,result);counts[a.transformation_method]+=1
    else:
        pairs=[original(x) for x in inputmap.get(sid,[])]
        if pairs:
            if a.transformation_method=='predecessor_sum':
                roster=rosters[a.la_code]
                expected=roster['before_2019'] if a.period_key<'2019-04-01' and 'before_2019' in roster else roster['predecessors']
                assert set(p[1].source_code for p in pairs)==set(expected) and len(pairs)==len(expected)
                assert len({(p[1].edition_id,p[1].period_start,p[1].period_end,p[1].unit,p[1].definition) for p in pairs})==1
                assert all(p[0] is not None for p in pairs)
                result=sum(p[0] for p in pairs)
                counts['additive_selections']+=1
            else:
                assert len(pairs)==1
                result=pairs[0][0]
            for value,o,raw in pairs:
                if a.transformation_method!='label':
                    run=runs.loc[a.cutoff_id]
                    assert o.period_end<run.cutoff_upper_exclusive
                    if pd.notna(o.period_available_from): assert o.period_available_from<run.cutoff_upper_exclusive
                    if pd.notna(o.published_on) and o.published_on>=run.cutoff_upper_exclusive: assert a.vintage_tier=='retrospective_proxy'
            same(a.value,result)
        else:
            assert pd.isna(a.value);result=None
        counts['base_selections']+=1
    calc_cache[sid]=result
    return result
months={'2015-02','2015-05','2016-02','2018-09','2019-04','2020-04','2021-04','2023-11','2024-07','2025-11','2026-07','2026-10','2026-11'}
codes=set(rosters)|set(alias.values())|{'E06000001'}
sample=f[f.cutoff_id.isin(months)&f.la_code.isin(codes)].copy()
sample_keys=set(zip(sample.la_code,sample.bedroom_category,sample.forecast_execution_month))
chosen=line[[k in sample_keys for k in zip(line.la_code,line.bedroom_category,line.forecast_execution_month)]]
wide=sample.set_index(['la_code','bedroom_category','forecast_execution_month'])
for l in chosen.itertuples():
    expected=calculate(l.selection_id)
    same(wide.loc[(l.la_code,l.bedroom_category,l.forecast_execution_month),l.field_name],expected)
    if l.field_name=='future_rent_gbp' and expected is not None:
        o=original(inputmap[l.selection_id][0])[1]
        assert pd.Timestamp(o.period_key)==pd.Timestamp(wide.loc[(l.la_code,l.bedroom_category,l.forecast_execution_month),'target_month'])
    counts['row_field_checks']+=1
# Independently select monthly input periods from native tables, not lineage.
pipr=native[inv['sources']['pipr'][0]['path']]
for row in sample.itertuples():
    date=pd.Timestamp(row.forecast_execution_month)
    rr=pipr[(pipr.local_authority_code==row.la_code)&(pipr.bedroom_count==row.bedroom_category)]
    available=rr[pd.to_datetime(rr.observation_month)<date]
    current=available.sort_values('observation_month').iloc[-1]
    same(row.current_rent_gbp,current.average_monthly_rent_gbp)
    for n,field in [(3,'rent_growth_3m'),(12,'rent_growth_12m')]:
        old=rr[pd.to_datetime(rr.observation_month)==lag(pd.Timestamp(current.observation_month),n)]
        expected=None if old.empty else 100*(Decimal(str(current.average_monthly_rent_gbp))/Decimal(str(old.iloc[0].average_monthly_rent_gbp))-1)
        same(getattr(row,field),expected)
    counts['independent_rent_selection_and_growth']+=1
bank=native[inv['sources']['bank_rate'][0]['path']]
btl=native[inv['sources']['iumzid4'][0]['path']]
for month,g in sample.groupby('cutoff_id'):
    date=pd.Timestamp(month+'-01'); upper=date+pd.offsets.MonthBegin()
    x=bank[pd.to_datetime(bank.effective_date)<upper].sort_values('effective_date').iloc[-1]
    y=btl[pd.to_datetime(btl.observation_month)<date].sort_values('observation_month').iloc[-1]
    same(g.iloc[0].bank_rate,x.rate_percent);same(g.iloc[0].btl_rate,y.rate_percent)
    counts['independent_bank_and_btl_months']+=1
for name in ['earnings_gbp','unemployment_rate']:
    missing=line[line.field_name==name].merge(s[['missing_reason','value']],left_on='selection_id',right_index=True)
    missing=missing[missing.value.isna()]
    for sid in missing.selection_id.drop_duplicates():calculate(sid)
    counts[name+'_all_null_row_checks']=len(missing)
# Reconcile every target directly to native source keys, including all NULLs.
targets=f[['la_code','bedroom_category','target_month','future_rent_gbp']].copy()
targets['target_month']=pd.to_datetime(targets.target_month)
target_values=targets.merge(pipr[['local_authority_code','bedroom_count','observation_month','average_monthly_rent_gbp']],left_on=['la_code','bedroom_category','target_month'],right_on=['local_authority_code','bedroom_count','observation_month'],how='left',validate='many_to_one')
assert ((target_values.future_rent_gbp==target_values.average_monthly_rent_gbp).fillna(False)|(target_values.future_rent_gbp.isna()&target_values.average_monthly_rent_gbp.isna())).all()
counts['all_target_values_checked']=len(target_values)
# Recheck all input/output bytes after the review; do not rerun the full build.
for p,h in manifest['identity']['input_hashes'].items(): assert sha(ROOT/p)==h,p
for p,h in receipt['repeat_build']['output_hashes'].items(): assert sha(B/p)==h,p
recovery=json.loads(Path('reports/data_audits/016/source-recovery.json').read_text(encoding='utf-8'))
for bundle in recovery['bundles']:
    for name,h in bundle['file_hashes'].items():
        assert sha(Path('../../../Rental Forecasting Clean/data')/bundle['path']/name)==h
        assert sha(ROOT/bundle['path']/name)==h
        counts['recovered_original_copy_hash_pairs']+=1
out={'review_head':'5a65779b9cdd2da135e6ea28467602dcd5a72864','build':B.name,'checks':dict(counts),'sample_rows':len(sample),'sample_months':sorted(months),'sample_codes':sorted(codes),'fields':sorted(set(chosen.field_name)),'hash_checks':{'inputs':len(manifest['identity']['input_hashes']),'outputs':len(receipt['repeat_build']['output_hashes'])},'rows':len(f),'months':f.forecast_execution_month.nunique(),'nulls':{c:int(f[c].isna().sum()) for c in f.columns if f[c].isna().any()}}
Path('data/.staging/review016r-results.json').write_text(json.dumps(out,indent=2,default=str)+'\n',encoding='utf-8')
print(json.dumps(out,indent=2,default=str),flush=True)

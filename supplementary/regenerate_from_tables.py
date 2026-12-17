"""Portable regeneration of the NEW descriptive SI tables/plots, not the full paper pipeline.

Inputs are four CSVs beside this script. No original local-drive path is read.
Run: python regenerate_from_tables.py
"""
from pathlib import Path
import sys, os, json, hashlib, runpy, platform
ROOT=Path(__file__).resolve().parent
if (ROOT/'vendor').exists(): sys.path.insert(0,str(ROOT/'vendor'))
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'plot_cache'))
import numpy as np
import pandas as pd
import importlib.metadata

p=pd.read_csv(ROOT/'province_tool_metrics.csv',encoding='utf-8-sig')
a=pd.read_csv(ROOT/'annual_stringency.csv',encoding='utf-8-sig')
b=pd.read_csv(ROOT/'breaks_verified.csv',encoding='utf-8-sig')
fig=pd.read_csv(ROOT/'plot_points.csv',encoding='utf-8-sig')
assert len(p)==420 and not p.duplicated(['province','tool']).any()
assert len(a)==3610 and not a.duplicated(['province','tool','year']).any()
assert len(b)==24 and b.retained_matched.sum()==22
assert p.mean_annual_stringency.notna().sum()==377
recomputed=a.groupby(['province','tool']).annual_mean_stringency.mean()
pv=p.set_index(['province','tool'])
score_error=float((recomputed-pv.mean_annual_stringency).abs().max())
assert score_error<1e-12
freq=a[a.year>=2007].groupby(['province','tool']).record_count.sum().reindex(pv.index,fill_value=0)
assert (freq==pv.frequency).all()
assert int(freq.sum())==9183
summary=[];baseline=[]
for group in ['National','East','Central','West','Low','Middle','High']:
    sub=p if group=='National' else p[(p.region==group)|(p.tier==group)]
    annual_sub=a[a.province.isin(sub.province)]
    for tool,rows in sub.groupby('tool',sort=False):
        r=rows.iloc[0]
        summary.append({'group':group,'tool':tool,'tool_cn':r.tool_cn,'tool_en':r.tool_en,'n_provinces_frequency':len(rows),'frequency_total':int(rows.frequency.sum()),'frequency_mean_per_province':rows.frequency.mean(),'frequency_mean_per_province_year_2007_2022':rows.frequency.mean()/16,'n_provinces_stringency':int(rows.mean_annual_stringency.notna().sum()),'stringency_equal_province_mean':rows.mean_annual_stringency.mean(),'main_period_stringency_equal_province_mean':rows.main_mean_annual_stringency.mean(),'total_observed_province_years':int(rows.observed_years.sum())})
    n=sub.province.nunique(); total=int(sub.frequency.sum())
    baseline.append({'group':group,'n_provinces':n,'n_tool_types':14,'n_province_tool_pairs':len(sub),'n_observed_province_tool_pairs_stringency':int(sub.mean_annual_stringency.notna().sum()),'frequency_total':total,'frequency_mean_per_province_tool':sub.frequency.mean(),'frequency_mean_portfolio_total_per_province':total/n,'frequency_mean_portfolio_per_province_year_2007_2022':total/n/16,'stringency_equal_observed_province_tool_mean':sub.mean_annual_stringency.mean(),'stringency_equal_province_then_observed_tool_mean':sub.groupby('province').mean_annual_stringency.mean().mean(),'stringency_equal_observed_province_tool_year_mean':annual_sub.annual_mean_stringency.mean(),'stringency_record_weighted_mean':np.average(annual_sub.annual_mean_stringency,weights=annual_sub.record_count)})
summary=pd.DataFrame(summary);baseline=pd.DataFrame(baseline)
comparison={}
for name,new,keys in [('summary_by_tool_and_group.csv',summary,['group','tool']),('baseline_options.csv',baseline,['group'])]:
    if (ROOT/name).exists():
        old=pd.read_csv(ROOT/name,encoding='utf-8-sig').set_index(keys).sort_index()
        fresh=new.set_index(keys).sort_index()
        cols=fresh.select_dtypes('number').columns
        comparison[name]=float((fresh[cols]-old[cols]).abs().max().max())
        assert comparison[name]<1e-11
    new.to_csv(ROOT/name,index=False,encoding='utf-8-sig')
wide=[]
for _,r in summary[summary.group=='National'].iterrows():
    row={'tool':r.tool,'tool_en':r.tool_en,'tool_cn':r.tool_cn}
    for g in ['National','East','Central','West']:
        v=summary[(summary.tool==r.tool)&(summary.group==g)].iloc[0]
        row[g+'_frequency']=v.frequency_mean_per_province;row[g+'_stringency']=v.stringency_equal_province_mean;row[g+'_stringency_n']=int(v.n_provinces_stringency)
    wide.append(row)
pd.DataFrame(wide).to_csv(ROOT/'summary_national_regional_wide.csv',index=False,encoding='utf-8-sig')
runpy.run_path(str(ROOT/'build_supplementary_figures.py'),run_name='__main__')
report={'scope':'New descriptive SI summaries and nine policy-frequency/stringency panels only; not full classification, scoring or causal effect estimation.','python':platform.python_version(),'versions':{name:importlib.metadata.version(name) for name in ['numpy','pandas','matplotlib','scipy','pillow']},'input_sha256':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['province_tool_metrics.csv','annual_stringency.csv','plot_points.csv','breaks_verified.csv']},'verified_annual_rows':len(a),'verified_province_tool_pairs':len(p),'observed_stringency_pairs':int(p.mean_annual_stringency.notna().sum()),'dated_main_occurrences':int(freq.sum()),'maximum_recomputed_stringency_difference':score_error,'summary_comparison_max_abs_difference':comparison,'unmatched_breaks':b[~b.retained_matched].to_dict(orient='records')}
(ROOT/'portable_reproduction_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'requirements-figures.txt').write_text('\n'.join(f'{name}=={version}' for name,version in report['versions'].items())+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))

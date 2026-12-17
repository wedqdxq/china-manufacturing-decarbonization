"""Summarize all preregistered model runs. Python standard library only.

Outputs source-data CSVs, one-to-one event matches and baseline QA. No source writes.
"""
from pathlib import Path
import csv, json, math, hashlib, statistics
from functools import lru_cache

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'summary'
OUT.mkdir(exist_ok=True)
SPECS=['baseline','alpha_0001','alpha_001','alpha_010','with_iis','no_province_trend','no_energy_intensity','no_gdp_squared']
REGIONS=['central','east','west']

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(name,rows,fields=None):
    if fields is None: fields=list(rows[0]) if rows else []
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def steps(p):
    out=[]
    for r in read(p):
        if r['direction']!='downward':continue
        r.update(year=int(r['break_year']),coefficient=float(r['coef']),magnitude=-100*math.expm1(float(r['coef'])))
        out.append(r)
    return out

def match_one_to_one(base,alt,tol):
    """Maximum cardinality then minimum total date distance, within each province.
    Sorted 1D dates allow an optimal monotone assignment; tie order is deterministic.
    """
    pairs=[]
    for province in sorted(set(r['province'] for r in base)):
        b=sorted([r for r in base if r['province']==province],key=lambda r:r['year'])
        a=sorted([r for r in alt if r['province']==province],key=lambda r:r['year'])
        @lru_cache(None)
        def dp(i,j):
            if i==len(b) or j==len(a):return (0,0,())
            candidates=[dp(i+1,j),dp(i,j+1)]
            distance=abs(b[i]['year']-a[j]['year'])
            if distance<=tol:
                n,d,p=dp(i+1,j+1);candidates.append((n+1,d+distance,((i,j),)+p))
            return min(candidates,key=lambda x:(-x[0],x[1],x[2]))
        pairs.extend((b[i],a[j]) for i,j in dp(0,0)[2])
    return pairs

# Meaningful matching invariants, including two baseline dates competing for one event.
_b=[dict(province='A',year=2000),dict(province='A',year=2002)]
_a=[dict(province='A',year=2001)]
assert len(match_one_to_one(_b,_a,1))==1
assert len(match_one_to_one(_b,_a,0))==0
assert len(match_one_to_one(_b,_b,0))==2
assert len(match_one_to_one(_b,[dict(province='B',year=2000)],2))==0

BASE={r:steps(ROOT/'results'/r/'baseline'/'steps.csv') for r in REGIONS}
qa=[]
for region in REGIONS:
    old=steps(ROOT/'historical_baseline'/f'{region}_steps.csv')
    new=BASE[region]
    oldkeys={(r['province'],r['year']) for r in old};newkeys={(r['province'],r['year']) for r in new}
    pairs=match_one_to_one(old,new,0)
    oldfit={(r['province'],r['year']):float(r['fitted']) for r in read(ROOT/'historical_baseline'/f'{region}_fitted.csv')}
    newfit={(r['province'],r['year']):float(r['fitted']) for r in read(ROOT/'results'/region/'baseline'/'fitted.csv')}
    oldall={r['term']:float(r['coef']) for r in read(ROOT/'historical_baseline'/f'{region}_steps.csv')}
    newall={r['term']:float(r['coef']) for r in read(ROOT/'results'/region/'baseline'/'steps.csv')}
    qa.append(dict(region=region,negative_steps_equal=oldkeys==newkeys,negative_steps=len(new),all_step_keys_equal=set(oldall)==set(newall),all_steps=len(newall),max_all_step_coefficient_difference=max(abs(oldall[k]-newall[k]) for k in oldall),max_coefficient_difference=max(abs(b['coefficient']-a['coefficient']) for b,a in pairs),fitted_keys_equal=set(oldfit)==set(newfit),max_fitted_difference=max(abs(oldfit[k]-newfit[k]) for k in oldfit)))
assert sum(len(v) for v in BASE.values())==24
assert all(r['negative_steps_equal'] and r['fitted_keys_equal'] and r['max_fitted_difference']<1e-10 for r in qa)
write('baseline_qa.csv',qa)

runs=[];eventrows=[];pairrows=[]
for p in sorted((ROOT/'results').glob('*/*/metadata.csv')):
    m=read(p)[0];region=m['region'];spec=m['spec'];excluded=m['excluded_province']
    if m['status']!='success':
        runs.append({**m,'denominator':len([r for r in BASE[region] if r['province']!=excluded]),'retained_exact':'','retained_pm1':'','retained_pm2':'','science_exists_pm2':'','matched_pm2_mean_abs_magnitude_diff_pp':'','matched_exact_mean_abs_magnitude_diff_pp':''});continue
    b=[r for r in BASE[region] if r['province']!=excluded];a=steps(p.parent/'steps.csv')
    per_tol={t:match_one_to_one(b,a,t) for t in [0,1,2]}
    for t,pp in per_tol.items():
        for br,ar in pp:
            pairrows.append(dict(run_id=m['run_id'],spec=spec,region=region,excluded_province=excluded,tolerance_years=t,province=br['province'],baseline_year=br['year'],alternative_year=ar['year'],baseline_magnitude_pp=br['magnitude'],alternative_magnitude_pp=ar['magnitude'],magnitude_diff_pp=ar['magnitude']-br['magnitude'],abs_magnitude_diff_pp=abs(ar['magnitude']-br['magnitude'])))
    erows=[]
    for br in b:
        e=dict(run_id=m['run_id'],spec=spec,region=region,excluded_province=excluded,province=br['province'],baseline_year=br['year'],baseline_magnitude_pp=br['magnitude'])
        for t,label in [(0,'exact'),(1,'pm1'),(2,'pm2')]:e['retained_'+label]=int(any(x is br for x,y in per_tol[t]))
        e['science_exists_pm2']=int(any(br['province']==ar['province'] and abs(br['year']-ar['year'])<=2 for ar in a))
        erows.append(e)
    eventrows.extend(erows)
    r=dict(m,denominator=len(b),retained_exact=len(per_tol[0]),retained_pm1=len(per_tol[1]),retained_pm2=len(per_tol[2]),science_exists_pm2=sum(e['science_exists_pm2'] for e in erows),matched_pm2_mean_abs_magnitude_diff_pp=statistics.mean(abs(x['magnitude']-y['magnitude']) for x,y in per_tol[2]) if per_tol[2] else '',matched_exact_mean_abs_magnitude_diff_pp=statistics.mean(abs(x['magnitude']-y['magnitude']) for x,y in per_tol[0]) if per_tol[0] else '')
    runs.append(r)
write('all_runs.csv',runs)
write('event_retention.csv',eventrows)
write('event_matches.csv',pairrows)

summary=[]
for spec in SPECS:
    rr=[r for r in runs if r['spec']==spec];valid=[r for r in rr if r['status']=='success']
    pairs=[r for r in pairrows if r['spec']==spec and r['tolerance_years']==2]
    exactpairs=[r for r in pairrows if r['spec']==spec and r['tolerance_years']==0]
    diffs=[r['abs_magnitude_diff_pp'] for r in pairs]
    rec=dict(spec=spec,successful_regions=len(valid),planned_regions=3,downward_steps=sum(int(r['negative_steps']) for r in valid),upward_steps=sum(int(r['positive_steps']) for r in valid),impulse_indicators=sum(int(r['impulse_indicators']) for r in valid),denominator=sum(r['denominator'] for r in valid),retained_exact=sum(r['retained_exact'] for r in valid),retained_pm1=sum(r['retained_pm1'] for r in valid),retained_pm2=sum(r['retained_pm2'] for r in valid),science_exists_pm2=sum(r['science_exists_pm2'] for r in valid),matched_pm2_mean_abs_magnitude_diff_pp=statistics.mean(diffs) if diffs else '',matched_pm2_median_abs_magnitude_diff_pp=statistics.median(diffs) if diffs else '',matched_pm2_max_abs_magnitude_diff_pp=max(diffs) if diffs else '',matched_exact_mean_abs_magnitude_diff_pp=statistics.mean(r['abs_magnitude_diff_pp'] for r in exactpairs) if exactpairs else '')
    summary.append(rec)
write('specification_summary.csv',summary)
loo=[r for r in runs if r['spec']=='leave_one_out'];write('loo_runs.csv',loo)
events=[]
for region,bb in BASE.items():
    for br in bb:
        ee=[r for r in eventrows if r['spec']=='leave_one_out' and r['region']==region and r['province']==br['province'] and r['baseline_year']==br['year']]
        rec=dict(region=region,province=br['province'],baseline_year=br['year'],baseline_magnitude_pp=br['magnitude'],eligible_deletion_runs=len(ee))
        for label in ['exact','pm1','pm2']:
            count=sum(r['retained_'+label] for r in ee);rec['retained_'+label]=count;rec['fraction_'+label]=count/len(ee) if ee else ''
        events.append(rec)
write('loo_event_retention.csv',events)
loo_summary=dict(successful_runs=sum(r['status']=='success' for r in loo),planned_runs=30)
for label in ['exact','pm1','pm2']:
    valid=[r for r in loo if r['status']=='success'];num=sum(r['retained_'+label] for r in valid);den=sum(r['denominator'] for r in valid)
    fractions=[r['retained_'+label]/r['denominator'] for r in valid]
    loo_summary.update({label+'_retained':num,label+'_denominator':den,label+'_pooled_fraction':num/den,label+'_mean_run_fraction':statistics.mean(fractions),label+'_min_run_fraction':min(fractions),label+'_max_run_fraction':max(fractions)})
loo_summary['events_retained_in_every_eligible_run_pm2']=sum(r['fraction_pm2']==1 for r in events)
loo_summary['events_never_retained_pm2']=sum(r['fraction_pm2']==0 for r in events)
(OUT/'loo_summary.json').write_text(json.dumps(loo_summary,ensure_ascii=False,indent=2),encoding='utf-8')
manifest=[]
for base in [ROOT/'inputs',ROOT/'historical_baseline']:
    for p in sorted(base.glob('*.csv')):manifest.append(dict(file=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size))
(OUT/'input_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
checks=dict(expected_fits=54,recorded_fits=len(runs),successful_fits=sum(r['status']=='success' for r in runs),baseline_steps=sum(len(v) for v in BASE.values()),matching_invariants_passed=True,matching='max-cardinality one-to-one, minimum total date distance',all_baseline_qa_passed=True)
(OUT/'checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print(json.dumps({'checks':checks,'specifications':summary,'leave_one_out':loo_summary},ensure_ascii=False,indent=2))

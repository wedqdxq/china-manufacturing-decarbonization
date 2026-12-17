"""Independent numerical QA, without refitting any model.

Checks retained-pair cardinalities against unrestricted exhaustive matching;
checks a separately completed full execution against the initial batch.
"""
from pathlib import Path
import csv,json,math
from functools import lru_cache

ROOT=Path(__file__).resolve().parent
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def neg(p):return [r for r in read(p) if r['direction']=='downward']
base={r:neg(ROOT/'results'/r/'baseline'/'steps.csv') for r in ['central','east','west']}
observed=read(ROOT/'summary'/'event_matches.csv')
validruns=read(ROOT/'summary'/'all_runs.csv')
checks=[]
for run in validruns:
    if run['status']!='success':continue
    region=run['region'];excluded=run['excluded_province']
    bb=[r for r in base[region] if r['province']!=excluded]
    aa=neg(ROOT/'results'/run['run_id']/'steps.csv')
    for tol in [0,1,2]:
        total_count=0;total_distance=0
        for prov in set(r['province'] for r in bb):
            b=tuple(int(r['break_year']) for r in bb if r['province']==prov)
            a=tuple(int(r['break_year']) for r in aa if r['province']==prov)
            # Exhaustive non-monotone assignment; does not reuse the sorted DP.
            @lru_cache(None)
            def brute(i,used):
                if i==len(b):return (0,0)
                cand=[brute(i+1,used)]
                for j,y in enumerate(a):
                    if not used&(1<<j) and abs(b[i]-y)<=tol:
                        n,d=brute(i+1,used|(1<<j));cand.append((n+1,d+abs(b[i]-y)))
                return min(cand,key=lambda x:(-x[0],x[1]))
            n,d=brute(0,0);total_count+=n;total_distance+=d
        selected=[r for r in observed if r['run_id']==run['run_id'] and int(r['tolerance_years'])==tol]
        assert len(selected)==total_count,(run['run_id'],tol)
        assert sum(abs(int(r['baseline_year'])-int(r['alternative_year'])) for r in selected)==total_distance
        assert len({(r['province'],r['baseline_year']) for r in selected})==len(selected)
        assert len({(r['province'],r['alternative_year']) for r in selected})==len(selected)
        checks.append(dict(run_id=run['run_id'],tolerance=tol,count=total_count,distance=total_distance))

repeat=[]
for run in validruns:
    dest=ROOT/'results_verified'/run['run_id'];first=ROOT/'results'/run['run_id']
    if not (dest/'metadata.csv').exists():raise RuntimeError('Full rerun still incomplete: '+run['run_id'])
    meta=read(dest/'metadata.csv')[0];assert meta['status']=='success'
    assert meta['formula']==run['formula']
    out=dict(run_id=run['run_id'],status=meta['status'])
    for file,key,nums in [('coefficients.csv','term',['coef','std.error','t-stat','p-value']),('fitted.csv',None,['observed','fitted'])]:
        a=read(first/file);b=read(dest/file)
        make_key=lambda r: r[key] if key else (r['province'],r['year'])
        aa={make_key(r):r for r in a};bb={make_key(r):r for r in b};assert set(aa)==set(bb)
        diffs=[]
        for k in aa:
            for nm in nums:
                av,bv=aa[k][nm],bb[k][nm]
                if av==bv:diffs.append(0.0)
                elif av and bv:diffs.append(abs(float(av)-float(bv)))
                else:raise AssertionError((run['run_id'],file,k,nm,av,bv))
        diff=max(diffs,default=0);assert diff<1e-10
        out[file.replace('.csv','')+'_max_absolute_difference']=diff
    repeat.append(out)
out=dict(independent_matching_checks=len(checks),matching_all_passed=True,full_repeat_fits=len(repeat),repeat_all_passed=True,max_repeat_coefficient_difference=max(r['coefficients_max_absolute_difference'] for r in repeat),max_repeat_fitted_difference=max(r['fitted_max_absolute_difference'] for r in repeat))
(ROOT/'summary'/'independent_qa.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
with (ROOT/'summary'/'repeat_comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(repeat[0]));w.writeheader();w.writerows(repeat)
print(json.dumps(out,indent=2))

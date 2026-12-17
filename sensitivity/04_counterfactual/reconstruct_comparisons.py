"""Compare three conditional fitted-component paths; no model is re-estimated.

Run from any directory: python reconstruct_comparisons.py
Inputs are the copied, locked model exports in inputs/. The event-specific
calculation follows Science v4 (10.5281/zenodo.12773811), functions.R line 207.
This independently written script does not copy the upstream R implementation.
"""
from pathlib import Path
import csv, json, math, hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

B=Path(__file__).resolve().parent
I=B/'inputs'; O=B/'results'; O.mkdir(exist_ok=True)
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(name,rows):
    with (O/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

fits=read(I/'saved_fitted.csv'); coef=read(I/'saved_coefficients.csv')
steps=[]
for r in coef:
    if r['term'].startswith('fesis') and float(r['coef'])<0:
        province,yr=r['term'][5:].rsplit('.',1)
        steps.append(dict(region=r['region'],province=province,break_year=int(yr),tau=float(r['coef'])))
lookup={(r['region'],r['province'],int(r['year'])):r for r in fits}
assert len(lookup)==690 and len(steps)==24
paths=[]; comparison=[]
for r in fits:
    t=int(r['year']); y=float(r['fitted'])
    st=[s for s in steps if (s['region'],s['province'])==(r['region'],r['province'])]
    active=[s for s in st if t>=s['break_year']]
    cumulative=y-math.fsum(s['tau'] for s in active)
    legacy=y-math.fsum(s['tau'] for s in active if t<=s['break_year']+5)
    visible=not st or t<=max(s['break_year'] for s in st)+2
    comparison.append(dict(region=r['region'],province=r['province'],year=t,observed_log=float(r['observed']),fitted_log=y,
                           permanent_cumulative_log=cumulative,legacy_finite_cumulative_log=legacy,legacy_visible=visible))
for s in steps:
    for t in range(s['break_year']-1,min(s['break_year']+5,2022)+1):
        r=lookup[(s['region'],s['province'],t)]; y=float(r['fitted'])
        removed=s['tau'] if t>=s['break_year'] else 0.0
        cf=y-removed
        assert abs((cf-y)+removed)<1e-12
        paths.append(dict(**s,year=t,fitted_log=y,event_specific_log=cf,removed_coefficient=removed,
                          event_reduction_percent=100*(-math.expm1(s['tau']))))
write('event_specific_paths.csv',paths);write('cumulative_paths.csv',comparison)
multis=[p for p in sorted({s['province'] for s in steps}) if sum(s['province']==p for s in steps)>1]
names={'海南省':'Hainan','青海省':'Qinghai','新疆维吾尔自治区':'Xinjiang','内蒙古自治区':'Inner Mongolia','辽宁省':'Liaoning','广东省':'Guangdong','湖北省':'Hubei','河南省':'Henan','黑龙江省':'Heilongjiang','江苏省':'Jiangsu','天津市':'Tianjin','山西省':'Shanxi','宁夏回族自治区':'Ningxia','浙江省':'Zhejiang'}
fig,axs=plt.subplots(len(multis),1,figsize=(7.1,2.35*len(multis)),squeeze=False)
colors=['#c0392b','#8e44ad','#d68910','#1e8449']
for ax,province in zip(axs[:,0],multis):
    rr=sorted([r for r in comparison if r['province']==province],key=lambda x:x['year'])
    ax.plot([r['year'] for r in rr],[r['fitted_log'] for r in rr],color='#333333',label='Fitted',lw=1.6)
    ax.plot([r['year'] for r in rr],[r['permanent_cumulative_log'] for r in rr],color='#2471a3',ls='--',label='All downward steps removed',lw=1.4)
    vis=[r for r in rr if r['legacy_visible']]
    ax.plot([r['year'] for r in vis],[r['legacy_finite_cumulative_log'] for r in vis],color='#27ae60',ls=':',label='Historical cumulative display',lw=1.6)
    for j,s in enumerate([s for s in steps if s['province']==province]):
        er=[r for r in paths if r['province']==province and r['break_year']==s['break_year']]
        ax.plot([r['year'] for r in er],[r['event_specific_log'] for r in er],color=colors[j%len(colors)],label=f"Remove {s['break_year']} step only",lw=1.3)
    ax.set_title(names.get(province,province),loc='left',fontsize=10,fontweight='bold')
    ax.set_ylabel('Log indicator',fontsize=9);ax.tick_params(labelsize=8);ax.spines[['top','right']].set_visible(False)
    ax.legend(fontsize=6.6,ncol=2,loc='best',frameon=False)
axs[-1,0].set_xlabel('Year',fontsize=9)
fig.tight_layout(h_pad=1.2);fig.savefig(O/'comparison_definitions.png',dpi=200);fig.savefig(O/'comparison_definitions.pdf');plt.close(fig)
different=[r for r in comparison if r['legacy_visible'] and abs(r['permanent_cumulative_log']-r['legacy_finite_cumulative_log'])>1e-10]
summary=dict(events=len(steps),provinces=len({s['province'] for s in steps}),event_path_rows=len(paths),multiple_break_provinces=multis,
             historical_vs_permanent_visible_differences=[dict(province=r['province'],year=r['year']) for r in different],
             invariants='All 24 event-specific paths equal fitted minus the selected coefficient after onset, and fitted in the pre-break joining year.',
             interpretation='These are different conditional model comparisons, not interchangeable robustness tests or no-policy causal estimates.',
             upstream='https://zenodo.org/records/12773811',
             source_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in I.glob('*.csv')})
(O/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False))

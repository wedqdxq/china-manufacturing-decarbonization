"""Frozen-design policy matching sensitivity; standard-library Python only.

Run: python -B run_matching_sensitivity.py [--output-dir results]
Inputs and output are local. Source data outside this folder are never written.
"""
from pathlib import Path
from collections import defaultdict
from itertools import combinations
import argparse, csv, hashlib, json, math, platform, statistics
import matching_core as m

ROOT = Path(__file__).resolve().parent
WINDOWS = [('B1', -1, 0), ('B2', -2, 0), ('B3', -3, 0), ('S2', -2, 2), ('S3', -3, 3)]
UNRESOLVED = ('内蒙古自治区', '资金支持_广泛', 2017)
TOOL_CODES = {'节能目标责任制':'RESP','产能控制':'CC','电价调控':'EP','限制化石燃料使用':'FFR','ETS':'ETS','专项资金_可再生能源':'RE','专项资金_节能':'ECF','专项资金_技术改造':'TR','专项资金_淘汰产能':'CP','专项资金_温室气体':'GGC','资金支持_产业':'IFS','资金支持_广泛':'BFS','绿色金融':'GF','税收支持':'TAX'}

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def ekey(row): return row['province'], row['tool'], row['year']
def jaccard(a,b): return len(a & b)/len(a | b) if a or b else None
def avg(x): return statistics.mean(x) if x else None
def write(path, rows):
    if rows:
        with path.open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output-dir',type=Path,default=ROOT/'results');a=p.parse_args()
    out=a.output_dir.resolve()
    if out==ROOT/'inputs':raise ValueError('Output cannot overwrite inputs')
    out.mkdir(parents=True,exist_ok=True)
    events=m.read_csv(ROOT/'inputs/events.csv'); breaks=m.read_csv(ROOT/'inputs/breaks.csv');historical=m.read_csv(ROOT/'inputs/historical.csv')
    with (ROOT/'inputs/ets_eligibility.csv').open(encoding='utf-8-sig',newline='') as f: ets_rows=list(csv.DictReader(f))
    ets={(r['province'],int(r['year'])):r for r in ets_rows}
    union=m.candidates(events,breaks,-3,3)
    assert {(r['province'],r['year']) for r in union if r['tool']=='ETS'}==set(ets), 'ETS adjudication must cover candidate universe exactly'
    assert len(ets)==len(ets_rows)
    assert len(events)==1004 and len(breaks)==24
    runs={}; all_decisions=[]
    for scenario in ('E0','E1'):
        for label,low,high in WINDOWS:
            cand=m.candidates(events,breaks,low,high);ret=[]
            for r in cand:
                if r['tool']=='ETS':
                    d=ets[(r['province'],r['year'])];keep=d['retain']=='1';reason=d['reason'];status='province_year_ETS_scope_checked'
                elif ekey(r)==UNRESOLVED:
                    keep=scenario=='E1';reason='unresolved event included without changing score' if keep else 'historical exclusion retained as sensitivity scenario, not a resolved eligibility judgment';status='unresolved_scenario'
                else:keep=True;reason='frozen classified event retained';status='frozen_event_not_independently_readjudicated'
                all_decisions.append({'scenario':scenario,'window':label,**r,'offset':r['year']-r['break_year'],'retain':int(keep),'eligibility_status':status,'reason':reason})
                if keep:ret.append(r)
            allocated=m.allocate(ret)
            runs[scenario,label]={'candidate':cand,'rows':allocated,'low':low,'high':high}
    b0=runs['E0','B2']['rows']
    historical_keys={m.key(r) for r in historical}
    removed=historical_keys-{m.key(r) for r in b0}
    assert removed=={('江苏省',2017,'ETS',2015)},'Only the newly identified Jiangsu ETS inconsistency may separate this scope-checked baseline from historical membership'
    assert not {m.key(r) for r in b0}-historical_keys
    for s in ('E0','E1'):
        for x,y in [('B1','B2'),('B2','B3'),('B2','S2'),('B3','S3'),('S2','S3')]:
            assert {m.key(r) for r in runs[s,x]['rows']} <= {m.key(r) for r in runs[s,y]['rows']}
    summaries=[]; episodes=[]; event_rows=[]; tool_rows=[]; pair_rows=[]
    for (s,label),run in runs.items():
        rows=run['rows'];base=runs[s,'B2']['rows'];basekeys={m.key(r) for r in base};keys={m.key(r) for r in rows}
        prs=[];maxerror=0;closed=0;pair_counts=defaultdict(int)
        for b in breaks:
            br=[r for r in rows if m.episode(r)==m.episode(b)];bb=[r for r in base if m.episode(r)==m.episode(b)]
            tools={r['tool'] for r in br};bt={r['tool'] for r in bb};jac=jaccard(tools,bt)
            total=math.fsum(r['allocation'] for r in br);err=total-b['magnitude'] if br else None
            if br:maxerror=max(maxerror,abs(err));closed+=int(abs(err)<1e-10)
            if jac is not None:prs.append(jac)
            for pair in combinations(sorted(tools),2):pair_counts[pair]+=1
            episodes.append({'scenario':s,'window':label,**b,'event_rows':len(br),'unique_tools':len(tools),'tool_codes':'|'.join(sorted(TOOL_CODES.get(t,t) for t in tools)),'baseline_event_rows':len(bb),'baseline_unique_tools':len(bt),'portfolio_jaccard':jac,'portfolio_unchanged':tools==bt,'sum_allocation':total if br else None,'closure_error':err,'newly_matched':not bb and bool(br),'lost_match':bool(bb) and not br,'post_break_rows':sum(r['year']>b['break_year'] for r in br)})
        for r in rows:event_rows.append({'scenario':s,'window':label,**r,'tool_code':TOOL_CODES.get(r['tool'],r['tool']),'abs_allocation':abs(r['allocation'])})
        for (t1,t2),count in sorted(pair_counts.items()):pair_rows.append({'scenario':s,'window':label,'tool1':t1,'tool2':t2,'tool_code1':TOOL_CODES.get(t1,t1),'tool_code2':TOOL_CODES.get(t2,t2),'break_cooccurrences':count})
        trs=[]
        for t in sorted({r['tool'] for r in rows}):
            tr=[r for r in rows if r['tool']==t];prov=defaultdict(list);ep=defaultdict(list)
            for r in tr:prov[r['province']].append(abs(r['allocation']));ep[m.episode(r)].append(abs(r['allocation']))
            prov_ep=defaultdict(list)
            for (province,year),v in ep.items():prov_ep[province].append(math.fsum(v))
            trs.append({'scenario':s,'window':label,'tool':t,'tool_code':TOOL_CODES.get(t,t),'event_rows':len(tr),'break_tool_incidences':len(ep),'provinces':len(prov),'event_mean_abs_pp':avg([abs(r['allocation']) for r in tr]),'province_equal_event_mean_abs_pp':avg([avg(v) for v in prov.values()]),'province_equal_episode_total_mean_abs_pp':avg([avg(v) for v in prov_ep.values()])})
        for r in trs:
            r['rank_event_convention']=1+sum(q['province_equal_event_mean_abs_pp']>r['province_equal_event_mean_abs_pp']+1e-12 for q in trs)
            r['rank_episode_total']=1+sum(q['province_equal_episode_total_mean_abs_pp']>r['province_equal_episode_total_mean_abs_pp']+1e-12 for q in trs)
        tool_rows.extend(trs)
        er=[r for r in episodes if r['scenario']==s and r['window']==label]
        summaries.append({'scenario':s,'window':label,'lower_offset':run['low'],'upper_offset':run['high'],'raw_candidate_rows':len(run['candidate']),'retained_event_rows':len(rows),'matched_breaks':closed,'provinces_with_match':len({r['province'] for r in rows}),'unique_tools':len(trs),'break_tool_incidences':sum(r['unique_tools'] for r in er),'ETS_rows_excluded':sum(r['tool']=='ETS' for r in run['candidate'])-sum(r['tool']=='ETS' for r in rows),'unresolved_rows_excluded':sum(ekey(r)==UNRESOLVED for r in run['candidate']) if s=='E0' else 0,'rows_added_vs_baseline':len(keys-basekeys),'rows_lost_vs_baseline':len(basekeys-keys),'event_key_jaccard':jaccard(keys,basekeys),'mean_episode_tool_jaccard':avg(prs),'jaccard_episode_denominator':len(prs),'identical_portfolios_among_24':sum(r['portfolio_unchanged'] for r in er),'newly_matched_breaks':sum(r['newly_matched'] for r in er),'lost_matched_breaks':sum(r['lost_match'] for r in er),'post_break_event_rows':sum(r['year']>r['break_year'] for r in rows),'max_abs_closure_error_pp':maxerror})
    # Historical denominator repair is not counted as a sensitivity perturbation.
    oldmap={m.key(r):r for r in historical}; histcmp=[]
    historical_closed=m.allocate([r for r in m.candidates(events,breaks,-2,0) if m.key(r) in oldmap])
    for r in historical_closed:
        h=oldmap[m.key(r)]['historical_allocation'];histcmp.append({**r,'historical_allocation':h,'change_pp':r['allocation']-h})
    hclosed={m.key(r):r for r in historical_closed};scope_cmp=[]
    b0map={m.key(r):r for r in b0}
    for k,h in hclosed.items():
        n=b0map.get(k);scope_cmp.append({**h,'scope_checked_allocation':n['allocation'] if n else None,'scope_allocation_change_pp':n['allocation']-h['allocation'] if n else None,'scope_retained':n is not None})
    outputs={'scenario_summary':summaries,'episode_comparison':episodes,'allocated_events':event_rows,'tool_allocation_summary':tool_rows,'cooccurrence_pairs':pair_rows,'candidate_decisions':all_decisions,'historical_denominator_comparison':histcmp,'ETS_scope_comparison':scope_cmp}
    for name,rows in outputs.items():write(out/(name+'.csv'),rows)
    checks={'frozen_events':len(events),'frozen_breaks':len(breaks),'baseline_membership_equals_historical':False,'baseline_scope_difference':'Jiangsu 2015 ETS matched to 2017 break excluded by the uniform operational ETS scope criterion; historical row unchanged','baseline_rows':len(b0),'baseline_breaks':len({m.episode(r) for r in b0}),'all_nested_windows_pass':True,'scenarios':len(summaries),'all_matched_allocations_close':all(r['max_abs_closure_error_pp']<1e-10 for r in summaries),'historical_denominator_changed_rows':sum(abs(r['change_pp'])>1e-8 for r in histcmp),'historical_denominator_max_change_pp':max(abs(r['change_pp']) for r in histcmp),'all_ETS_candidate_years_adjudicated':True,'eligibility_status_IM2017':'unresolved, bracketed by E0/E1; score unchanged'}
    manifest={'python':platform.python_version(),'implementation':'standard library; deterministic; no random sampling','design':'DESIGN.md','window_sign':'policy year minus break year, inclusive','scope':'new matching sensitivity conditional on frozen detected breaks and frozen policy scores; not new causal estimates','input_sha256':{p.name:sha(p) for p in sorted((ROOT/'inputs').glob('*'))},'code_sha256':{p.name:sha(p) for p in [ROOT/'run_matching_sensitivity.py',ROOT/'matching_core.py',ROOT/'DESIGN.md']},'output_sha256':{name+'.csv':sha(out/(name+'.csv')) for name in outputs},'checks':checks}
    (out/'run_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(checks,ensure_ascii=False,indent=2))
if __name__=='__main__':main()

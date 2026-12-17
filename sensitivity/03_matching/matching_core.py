"""Auditable matching diagnostic. Standard library only; no external writes.

This reconstructs arithmetic from saved outputs, not causal policy effects.
It does not choose which historical exclusions were scientifically justified.
"""
from collections import defaultdict
from pathlib import Path
import argparse, csv, hashlib, json, math, sys

KEY = ('province', 'break_year', 'tool', 'year')
def key(row): return tuple(row[k] for k in KEY)
def episode(row): return row['province'], row['break_year']
def read_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for field in ('year','break_year','adoption','tighten_1y','tighten_2y'):
            if field in row: row[field] = int(row[field])
        for field in ('intensity','magnitude','historical_allocation'):
            if field in row:
                row[field] = float(row[field])
                if not math.isfinite(row[field]): raise ValueError(f'Nonfinite {field}')
    return rows

def candidates(events, breaks, lower_lag=-2, upper_lag=0):
    if lower_lag > upper_lag: raise ValueError('Invalid window')
    if len({(e['province'],e['tool'],e['year']) for e in events}) != len(events):
        raise ValueError('Duplicate province/tool/year event')
    if len({episode(b) for b in breaks}) != len(breaks): raise ValueError('Duplicate break')
    by_province = defaultdict(list)
    for e in events:
        if e['intensity'] <= 0: raise ValueError('Intensity must be positive')
        by_province[e['province']].append(e)
    result = []
    for b in breaks:
        if b['magnitude'] >= 0: raise ValueError('Expected signed negative reduction')
        for e in by_province[b['province']]:
            if lower_lag <= e['year'] - b['break_year'] <= upper_lag:
                result.append({**e, 'break_year':b['break_year'], 'magnitude':b['magnitude']})
    return sorted(result, key=key)

def allocate(rows):
    """Allocate over the supplied event set; caller owns scientific selection.

    Multiple years of one tool remain multiple events in the denominator.
    Tool-level totals may be obtained by summing AFTER event-level allocation.
    """
    groups = defaultdict(list)
    if len({key(r) for r in rows}) != len(rows): raise ValueError('Duplicate matched event')
    for row in rows: groups[episode(row)].append(row)
    result = []
    for group in groups.values():
        magnitudes = {r['magnitude'] for r in group}
        if len(magnitudes) != 1: raise ValueError('Conflicting break magnitude')
        if any(not math.isfinite(r['intensity']) or r['intensity'] <= 0 for r in group):
            raise ValueError('Nonpositive or nonfinite intensity')
        denominator = math.fsum(r['intensity'] for r in group)
        out = [{**r, 'denominator':denominator, 'allocation':r['magnitude']*r['intensity']/denominator} for r in group]
        if not math.isclose(math.fsum(r['allocation'] for r in out), group[0]['magnitude'], rel_tol=1e-12, abs_tol=1e-10):
            raise ArithmeticError('Allocation failed closure')
        result.extend(out)
    return sorted(result, key=key)

def allocate_reviewed(rows, decisions):
    """Reject incomplete review instead of silently excluding unresolved events."""
    lookup = {key(d):d for d in decisions}
    if len(lookup) != len(decisions): raise ValueError('Duplicate decision')
    if set(lookup) != {key(r) for r in rows}: raise ValueError('Decision set must cover all candidates exactly')
    retained = []
    for r in rows:
        d = lookup[key(r)]
        if d.get('decision') not in ('retain','exclude') or not d.get('reason','').strip():
            raise ValueError('Every candidate requires explicit retain/exclude and reason')
        if d['decision'] == 'retain': retained.append(r)
    return allocate(retained)

def diagnose(events, breaks, historical):
    full = allocate(candidates(events, breaks))
    candidate_map = {key(r):r for r in full}
    historical_map = {key(r):r for r in historical}
    if len(historical_map) != len(historical): raise ValueError('Duplicate historical key')
    if set(historical_map) - set(candidate_map): raise ValueError('Historical row outside candidate set')
    comparisons = []
    for k, h in historical_map.items():
        c = candidate_map[k]
        if not math.isclose(c['intensity'],h['intensity'],abs_tol=1e-10,rel_tol=0):
            raise ValueError('Substantive intensity mismatch')
        comparisons.append({**dict(zip(KEY,k)), 'historical_allocation':h['historical_allocation'], 'full_candidate_allocation':c['allocation'], 'difference':h['historical_allocation']-c['allocation']})
    missing = [r for k,r in candidate_map.items() if k not in historical_map]
    closure = []
    for b in breaks:
        selected = [r for r in historical if episode(r) == episode(b)]
        total = math.fsum(r['historical_allocation'] for r in selected)
        closure.append({**b,'historical_rows':len(selected),'historical_total':total,'residual':total-b['magnitude'], 'closes':bool(selected) and math.isclose(total,b['magnitude'],abs_tol=1e-8,rel_tol=0)})
    summary = {'events':len(events),'breaks':len(breaks),'candidates':len(full),'historical_rows':len(historical),'missing_rows':len(missing),'matched_episodes':sum(r['historical_rows']>0 for r in closure),'nonclosing_matched_episodes':sum(r['historical_rows']>0 and not r['closes'] for r in closure),'max_arithmetic_difference':max(abs(r['difference']) for r in comparisons)}
    return summary, full, missing, comparisons, closure

def write_csv(path, rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        if rows:
            w = csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input-dir',type=Path,required=True)
    p.add_argument('--output-dir',type=Path,required=True)
    args = p.parse_args()
    if args.input_dir.resolve() == args.output_dir.resolve(): raise ValueError('Separate output directory required')
    args.output_dir.mkdir(parents=True,exist_ok=True)
    tables = [read_csv(args.input_dir/(name+'.csv')) for name in ('events','breaks','historical')]
    summary,full,missing,comparisons,closure = diagnose(*tables)
    for name,rows in [('all_candidates_diagnostic',full),('historical_exclusions_to_review',missing),('historical_arithmetic_comparison',comparisons),('historical_closure',closure)]:
        write_csv(args.output_dir/(name+'.csv'),rows)
    report = {'mode':'historical arithmetic diagnostic only; no exclusion approval or revised results', 'python':sys.version, 'inputs':{n:hashlib.sha256((args.input_dir/(n+'.csv')).read_bytes()).hexdigest() for n in ('events','breaks','historical')},'summary':summary}
    (args.output_dir/'run_manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False))

if __name__ == '__main__': main()

#!/usr/bin/env python3
"""Read-only evidence checker for Oopsy's 89-route experience matrix.

It rejects missing/duplicate/unknown routes, illegal status values, and claims
of observed native success without evidence. It never marks source inspection
as native testing or authorizes release.
"""
import argparse,csv,json
from pathlib import Path
STATUSES={'source-confirmed','native-confirmed','not-applicable','pending','gap'}
REQUIRED=('art_palette','interaction_animation','correct_feedback','retry_feedback','completion_feedback','music','educational_narration','replay','audio_cleanup')
def load_catalog(path):
    v=json.loads(Path(path).read_text());rows=v['routes']
    expected={}
    for row in rows:
        k=row['id']
        if not isinstance(k,str) or not k.strip() or k in expected:raise ValueError(f'invalid or duplicate catalogue route: {k}')
        if row['group'] not in ('original','premium'):raise ValueError(f'invalid route group: {k}')
        expected[k]=row['group']
    return expected
def check(catalog,matrix,require_counts=True):
    expected=load_catalog(catalog);errors=[];seen=set();totals={f:{s:0 for s in STATUSES} for f in REQUIRED}
    if require_counts and (sum(v=='original' for v in expected.values())!=26 or sum(v=='premium' for v in expected.values())!=63):errors.append('catalogue is not exactly 26 original + 63 premium routes')
    with Path(matrix).open(newline='',encoding='utf-8-sig') as f:
        reader=csv.DictReader(f)
        cols={'route_id','group','source_evidence','native_evidence','not_applicable_reason',*REQUIRED}
        missing=cols-set(reader.fieldnames or [])
        if missing:return {'errors':errors+['missing matrix columns: '+', '.join(sorted(missing))],'route_count':0,'native_complete':False}
        for row in reader:
            k=row['route_id'].strip()
            if k in seen:errors.append(f'duplicate matrix route: {k}');continue
            seen.add(k)
            if k not in expected:errors.append(f'unknown matrix route: {k}')
            elif row['group']!=expected[k]:errors.append(f'route group mismatch: {k}')
            for field in REQUIRED:
                s=row[field].strip().lower()
                if s not in STATUSES:errors.append(f'{k}/{field}: invalid status {s}');continue
                totals[field][s]+=1
                if s=='source-confirmed' and not row['source_evidence'].strip():errors.append(f'{k}/{field}: source evidence required')
                if s=='native-confirmed' and not row['native_evidence'].strip():errors.append(f'{k}/{field}: native evidence required')
                if s=='not-applicable' and not row['not_applicable_reason'].strip():errors.append(f'{k}/{field}: N/A rationale required')
                if s=='not-applicable' and field in ('art_palette','interaction_animation','completion_feedback','music','audio_cleanup'):errors.append(f'{k}/{field}: core experience may not be N/A')
    for k in sorted(set(expected)-seen):errors.append(f'missing route: {k}')
    native_complete=not errors and all(not (t['pending'] or t['gap'] or t['source-confirmed']) for t in totals.values())
    return {'scope':'Matrix schema and evidence-presence check only; native results need independent verification.','errors':errors,'route_count':len(seen),'expected_routes':len(expected),'native_complete':native_complete,'coverage':totals}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('catalogue');p.add_argument('matrix');p.add_argument('--report',required=True);a=p.parse_args()
    try:r=check(a.catalogue,a.matrix)
    except (ValueError,KeyError,OSError,csv.Error) as e:r={'errors':[str(e)],'native_complete':False}
    Path(a.report).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));return int(bool(r['errors']))
if __name__=='__main__':raise SystemExit(main())

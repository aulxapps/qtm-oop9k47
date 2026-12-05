#!/usr/bin/env python3
"""Compare exported candidate status ledgers without changing them.

A missing-only snapshot proves only the filenames still missing at that time.
Two full ledgers additionally expose status changes; optional sha256 columns permit
approved-hash preservation checks. Never assumes a candidate has been approved.
"""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
from collections import Counter
VALID={'missing','candidate','approved','pending'}
def load(path,scope):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    by={}
    for r in rows:
        name=r.get('file','').strip()
        if not name:raise ValueError('missing file name')
        if name in by:raise ValueError(f'duplicate file name: {name}')
        status=r.get('status','missing' if scope=='missing' else '').strip().lower()
        if status not in VALID:raise ValueError(f'unknown status: {status}')
        if scope=='missing' and status!='missing':raise ValueError('missing-only input has nonmissing record')
        by[name]={**r,'status':status}
    return by
def compare(old,new,scope='missing'):
    a=load(old,scope);b=load(new,scope)
    ma={k for k,v in a.items() if v['status']=='missing'};mb={k for k,v in b.items() if v['status']=='missing'}
    common=a.keys()&b.keys()
    removed=sorted(a.keys()-b.keys()) if scope=='full' else []
    added=sorted(b.keys()-a.keys()) if scope=='full' else []
    transitions=sorted([{'file':k,'before':a[k]['status'],'after':b[k]['status']} for k in common if a[k]['status']!=b[k]['status']],key=lambda r:r['file']) if scope=='full' else []
    approved_regressions=[];approved_hash_changes=[];hash_coverage=0
    if scope=='full':
        for k,v in a.items():
            if v['status']!='approved':continue
            if k not in b or b[k]['status']!='approved':approved_regressions.append(k);continue
            ah=v.get('sha256','');bh=b[k].get('sha256','')
            if ah and bh:
                hash_coverage+=1
                if ah!=bh:approved_hash_changes.append(k)
    by_game=Counter()
    for k in mb:
        for game in b[k].get('games','').split():by_game[game]+=1
    return {'scope':scope,'warning':'Missing-only comparisons do not prove approval or hash preservation.' if scope=='missing' else 'Approved hashes verified only where both ledgers supply sha256.',
      'before_missing':len(ma),'after_missing':len(mb),'no_longer_missing':sorted(ma-mb),'newly_missing':sorted(mb-ma),
      'still_missing_count':len(ma&mb),'remaining_by_game':dict(by_game.most_common()),'removed_from_full_catalogue':removed,'added_to_full_catalogue':added,
      'status_transitions':transitions,'approved_regressions':sorted(approved_regressions),'approved_hash_changes':sorted(approved_hash_changes),'approved_hash_comparisons':hash_coverage}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('before');p.add_argument('after');p.add_argument('--scope',choices=['missing','full'],default='missing');p.add_argument('--report',required=True);a=p.parse_args()
    r=compare(a.before,a.after,a.scope);Path(a.report).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:v for k,v in r.items() if k not in ('no_longer_missing','status_transitions')},indent=2))
    return int(bool(r['newly_missing'] or r['removed_from_full_catalogue'] or r['approved_regressions'] or r['approved_hash_changes']))
if __name__=='__main__':raise SystemExit(main())

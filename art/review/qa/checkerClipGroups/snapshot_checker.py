"""Snapshot of the flagship checker's behaviour: parsed spec for every game in the CSV, plus the full run() result on
real candidate sets. Used to prove the parser change leaves every existing game identical. Usage: snapshot.py <repo> <out.json>"""
import csv
import json
import os
import sys

repo, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(repo, 'scripts'))
import check_flagship_candidates as C  # noqa: E402

csvp = os.path.join(repo, 'art/handoff/flagship_assets.csv')
games = sorted({r['game'] for r in csv.DictReader(open(csvp, encoding='utf-8')) if r['kind'] == 'art'})
snap = {'spec': {}, 'runs': {}}
for g in games:
    try:
        snap['spec'][g] = C.load_spec(g, csvp)
    except Exception as x:  # noqa: BLE001
        snap['spec'][g] = f'ERROR {x.__class__.__name__}: {x}'
sets = {'ultimatePoopMachine': os.path.join(repo, 'art/review/flagships/ultimatePoopMachine'),
        'carWash': '/tmp/ck/sets/carWash', 'counting': '/tmp/ck/sets/counting', 'dinoNursery': '/tmp/ck/sets/dinoNursery',
        'dinoNursery (fit proposal)': '/tmp/ck/sets/dinoFit'}
for label, d in sets.items():
    g = label.split(' ')[0]
    r = C.run(d, g); r['folder'] = os.path.basename(d)
    snap['runs'][label] = r
json.dump(snap, open(out, 'w'), indent=1, sort_keys=True, default=str)
for label, r in snap['runs'].items():
    print(f"{label:28} supplied {r['supplied']:3} pass {len(r['ok']):3} fail {len(r['fails']):3} missing {len(r['missing']):3} notes {len(r['notes']):3} expected {r['expected']}")
print('games:', {g: (len(v) if isinstance(v, list) else v) for g, v in snap['spec'].items()})

#!/usr/bin/env python3
"""Dinosaur Nursery review supplement (documentation + offline evidence only; nothing adopted, approved or generated).

Supplements claude/dino-nursery-consolidated-qa @ 686dbdc and claude/dino-nursery-full-review-handoff @ 176f327 with
everything reviewed since: contact repairs, reversible face layers, cracked eggs, exact-anchor egg wobble, nest/tub
integration candidates. Reads every pinned ref with `git show` (offline after fetch) and:
  1. pins each ref to its full SHA and checks the remote head still points at it;
  2. separates production runtime art (premium/wonderverse) into approved vs bundled-but-pending;
  3. for every clip/asset set: cross-checks the folder manifest against the actual files (SHA-256), frame count and
     canvas, measures planted contact (lowest visible row / span / pixels, alpha > 8) in every frame, frame 00 = still;
  4. reads each recorded QA results.json / output and the recorded 14-window placement lines;
  5. runs the unchanged checker 8a38a65 on extracted copies of every latest strict and fit set;
  6. recomputes the spec-vs-fit canvas jump per character from pixels and compares it with handoff decision D1;
  7. expands the flagship sheet (2bc34b2, parsed with 8a38a65's own load_spec) into a remaining-art checklist.
Writes supplement.json and build_output.txt. Usage: python3 build_supplement.py <repo> <out_dir>"""
import contextlib
import csv
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
git = lambda *a: subprocess.check_output(['git', '-C', repo, *a], stderr=subprocess.DEVNULL)
show = lambda ref, p: git('show', f'{ref}:{p}')
sha = lambda b: hashlib.sha256(b).hexdigest()
lines = []
def say(s=''): print(s); lines.append(s)

REFS = {  # branch -> full SHA (pinned)
    'premium/wonderverse': '49326ac4a5487c8433b36b064008bad874e7e2ce',
    'claude/flagship-checker-clip-groups': '8a38a65cb542d9010216f4f0619c57b61772ff6e',
    'claude/handoff-flagship-spec-resolution': '2bc34b2d2492e654edcb88e4fcacd3a1f385b9d6',
    'claude/dino-nursery-consolidated-qa': '686dbdc7df63390106e68f1bdec113c5d2086d6b',
    'claude/dino-nursery-full-review-handoff': '176f3275ce6c1013dbda8b50a4437557cceceb39',
    'chatgpt/dino-eggs-tier1': 'a225b62f77f2e0c8bbcdab35161027c326a94cea',
    'claude/dino-eggs-opacity-balance-review': None,
    'claude/dino-egg-cracked-candidate': 'a1c23b28700df48c3eb0946f344c01648263c385',
    'claude/dino-egg-cracked-variants': '0ea3ec3bb5acacc7973cab811a3581f53925978d',
    'claude/dino-egg-wobble-candidate': 'edb03a18a41e10d7e5bc6450d608b24f9d2e913a',
    'chatgpt/dino-egg-wobble-exact-anchor-qa': '20cafd3fa9b160bac8334e4f5091d5fde574848d',
    'claude/dino-egg-wobble-exact-anchor': '9d20d0e131c298414901d6997039c8ef088dfd4c',
    'chatgpt/dino-nest-tier1': 'f576884281f4aaa5954cd946f8731ef0b39d3df6',
    'chatgpt/dino-nest-adaptive-sizing': 'b52af97',
    'claude/dino-nest-art-integration-candidate': 'f6ebc91',
    'chatgpt/dino-tub-tier1': '3a0bd8259206d0dd4d066a78c53be0eabac1b0c9',
    'claude/dino-tub-art-integration-candidate': '928b86c52b633660f33b6bb57337917895d54574',
    'claude/dino-nursery-candidate-01': 'dc287650ab5d014e9830c7788d1ac81285b3c5e2',
    'claude/dino-longneck-happy-exact-contact': '1ef66150ec9c2cda6918880078b224b06d392bf7',
    'claude/dino-longneck-happy-expression': 'df24787bd7e42398fac9dba378d273c6314e0007',
    'claude/dino-nursery-candidate-02': '065f90145f56dae0bac7ff77bf98de208e555a05',
    'claude/dino-nursery-candidate-03': 'c4c7d58a71c4cde4ad02adec782ce5bac45e5675',
    'claude/dino-trex-happy-exact-contact': '88e2513ee7a84e99a3b3e4e5a18b4081ea8f0d76',
    'claude/dino-trex-happy-expression': '713b25c658ff5088888b3e2c344fece966fdc993',
    'chatgpt/trex-expression-manifest-audit': 'df531f96ecb942246d970929fb42d65c252ae234',
    'claude/trex-expression-audit-hardening': '84b328877319fdec1e528145dae661239df24096',
    'claude/dino-nursery-candidate-04': '046ed101d116dea8ba3197258f519e120fa79d20',
    'claude/dino-nursery-candidate-05': '9eca9a954fbdeb942108973ebe6e947888961598',
    'claude/dino-trike-happy-exact-contact': 'ac487e364f36b851735d484862e77c0d386ea8f3',
    'claude/dino-trike-happy-expression': '84144ce6360739eee27ca7e556d1424b6e2279dd',
    'claude/dino-nursery-candidate-06': 'e0efe07b7aecac6e1936d37d7fb560d1596fb7be',
    'claude/dino-trike-eat-exact-contact': 'fb156cec641b3ce7953db70111c14427e3d3efce',
    'claude/fx-candidates-batch-1': None,
}
S = {'scope': 'documentation + offline evidence; nothing adopted, approved, merged or generated'}
remote = dict(reversed(l.split('\t')) for l in git('ls-remote', 'origin').decode().splitlines() if l)
pins, bad = {}, []
for br, want in REFS.items():
    have = remote.get(f'refs/heads/{br}')
    full = git('rev-parse', want).decode().strip() if want else have
    pins[br] = full
    if have != full: bad.append((br, have, full))
S['refs'] = pins
say(f'1. refs: {len(pins)} pinned; remote heads matching: {len(pins) - len(bad)}/{len(pins)}' + (f'  MISMATCH {bad}' if bad else ''))
P = lambda br: pins[br]

# 2. production runtime art
PROD = P('premium/wonderverse')
man = json.loads(show(PROD, 'art/manifest.json'))['games']['dinoNursery']
base = show(PROD, 'art/approved_baseline.json').decode()
tree = git('ls-tree', '-r', '--name-only', PROD).decode().split()
prod = []
for name, kind in man['assets']:
    files = [p for p in tree if p.startswith('PoopMachine/Art/') and os.path.splitext(os.path.basename(p))[0] == name]
    prod.append({'name': name, 'kind': kind, 'bundled': files, 'sha256': [sha(show(PROD, f)) for f in files],
                 'pending_approval': name in man['pendingApproval'], 'in_approved_baseline': name in base})
catalog = show(PROD, 'PoopMachine/Wonderverse/GameCatalog.swift').decode()
dev_only = 'id: "dinoNursery"' in catalog and 'inDevelopment: true' in catalog.split('id: "dinoNursery"', 1)[1].split('\n', 1)[0]
S['production'] = {'ref': PROD, 'assets': prod, 'dinoNursery_inDevelopment': dev_only}
appr = [a['name'] for a in prod if a['in_approved_baseline'] and not a['pending_approval']]
say(f"2. production {PROD[:7]}: {len(prod)} Dino Nursery runtime assets bundled; approved: {len(appr)}; pending approval: "
    f"{sum(a['pending_approval'] for a in prod)}; game inDevelopment (developer-only): {dev_only}")

# 3. sets
def contact(a):
    v = a[..., 3] > 8; ys = np.flatnonzero(v.any(axis=1)); b = int(ys[-1]); xs = np.flatnonzero(v[b]); return [b, int(xs[0]), int(xs[-1]), int(xs.size)]
def bbox(a):
    v = a[..., 3] > 8; ys = np.flatnonzero(v.any(axis=1)); xs = np.flatnonzero(v.any(axis=0)); return [int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1]
STILL = {c: f'PoopMachine/Art/Objects/obj_baby_{c}.png' for c in ('longneck', 'trex', 'triceratops')}
FLAG = 'art/review/flagships/dinoNursery'
def clipset(char, kind, stage, br, setname, folder):
    return dict(char=char, kind=kind, stage=stage, ref=br, set=setname, folder=folder, names=[f'baby_{char}_{kind}_{i:02d}.png' for i in range(8)], still=STILL[char])
SETS = []
for char, kind, stages in [
    ('longneck', 'happy', [('original', 'claude/dino-nursery-candidate-01', FLAG, 'art/review/proposals/baby_longneck_happy_fit'),
                           ('contact-repaired', 'claude/dino-longneck-happy-exact-contact', FLAG, 'art/review/proposals/baby_longneck_happy_fit'),
                           ('expression', 'claude/dino-longneck-happy-expression', 'art/review/proposals/baby_longneck_happy_expression/spec', 'art/review/proposals/baby_longneck_happy_expression/fit')]),
    ('longneck', 'eat', [('original', 'claude/dino-nursery-candidate-02', FLAG, 'art/review/proposals/baby_longneck_eat_fit')]),
    ('trex', 'happy', [('original', 'claude/dino-nursery-candidate-03', FLAG, 'art/review/proposals/baby_trex_happy_fit'),
                       ('contact-repaired', 'claude/dino-trex-happy-exact-contact', FLAG, 'art/review/proposals/baby_trex_happy_fit'),
                       ('expression', 'claude/dino-trex-happy-expression', 'art/review/proposals/baby_trex_happy_expression/spec', 'art/review/proposals/baby_trex_happy_expression/fit')]),
    ('trex', 'eat', [('original', 'claude/dino-nursery-candidate-04', FLAG, 'art/review/proposals/baby_trex_eat_fit')]),
    ('triceratops', 'happy', [('original', 'claude/dino-nursery-candidate-05', FLAG, 'art/review/proposals/baby_triceratops_happy_fit'),
                              ('contact-repaired', 'claude/dino-trike-happy-exact-contact', 'art/review/proposals/baby_triceratops_happy_exact_contact/spec', 'art/review/proposals/baby_triceratops_happy_exact_contact/fit'),
                              ('expression', 'claude/dino-trike-happy-expression', 'art/review/proposals/baby_triceratops_happy_expression/spec', 'art/review/proposals/baby_triceratops_happy_expression/fit')]),
    ('triceratops', 'eat', [('original', 'claude/dino-nursery-candidate-06', FLAG, 'art/review/proposals/baby_triceratops_eat_fit'),
                            ('contact-repaired', 'claude/dino-trike-eat-exact-contact', 'art/review/proposals/baby_triceratops_eat_exact_contact/spec', 'art/review/proposals/baby_triceratops_eat_exact_contact/fit')])]:
    for stage, br, sf, ff in stages:
        SETS += [clipset(char, kind, stage, br, 'spec', sf), clipset(char, kind, stage, br, 'fit', ff)]
for egg in ('spotty', 'stripy', 'dotty'):
    for stage, br in (('original', 'claude/dino-egg-wobble-candidate'), ('exact-anchor', 'claude/dino-egg-wobble-exact-anchor')):
        SETS.append(dict(char=f'egg_{egg}', kind='wobble', stage=stage, ref=br, set=egg, folder=f'art/review/proposals/dino_egg_wobble/{egg}',
                         names=[f'dino_egg_wobble_{i:02d}.png' for i in range(6)], still=None, still_ref=('chatgpt/dino-eggs-tier1', f'{FLAG}/dino_egg_{egg}.png')))
def manifest_map(ref, folder):
    try: m = json.loads(show(ref, f'{folder}/manifest.json'))
    except subprocess.CalledProcessError: return None
    return {e['file']: e['sha256'] for e in m.get('files', []) if 'file' in e and 'sha256' in e}
rows = []
for s in SETS:
    ref = P(s['ref']); bs = [show(ref, f"{s['folder']}/{n}") for n in s['names']]; A = [np.asarray(Image.open(io.BytesIO(b)).convert('RGBA')) for b in bs]
    mm = manifest_map(ref, s['folder'])
    still_b = show(ref, s['still']) if s['still'] else show(P(s['still_ref'][0]), s['still_ref'][1])
    c = [contact(a) for a in A]
    r = dict(char=s['char'], kind=s['kind'], stage=s['stage'], ref=s['ref'], sha=ref[:7], set=s['set'], folder=s['folder'],
             frames=len(bs), canvas=f'{A[0].shape[1]}x{A[0].shape[0]}', manifest_ok=bool(mm) and all(mm.get(n) == sha(b) for n, b in zip(s['names'], bs)),
             frame00_is_still=bs[0] == still_b, contact00=c[0], exact_contact_frames=f'{sum(x == c[0] for x in c[1:])}/{len(c) - 1}',
             frame_sha256={n: sha(b) for n, b in zip(s['names'], bs)})
    rows.append(r)
S['sets'] = rows
say(f'3. sets measured: {len(rows)}; manifests matching files: {sum(r["manifest_ok"] for r in rows)}/{len(rows)}')
for r in rows:
    say(f"   {r['char']:16} {r['kind']:6} {r['stage']:17} {r['set']:6} {r['sha']} {r['canvas']:8} manifest {'ok' if r['manifest_ok'] else 'MISMATCH'}"
        f" f00=still {str(r['frame00_is_still']):5} contact {r['contact00']} exact {r['exact_contact_frames']}")
# single assets
singles = [('dino_egg_spotty', 'chatgpt/dino-eggs-tier1', f'{FLAG}/dino_egg_spotty.png'), ('dino_egg_stripy', 'chatgpt/dino-eggs-tier1', f'{FLAG}/dino_egg_stripy.png'),
           ('dino_egg_dotty', 'chatgpt/dino-eggs-tier1', f'{FLAG}/dino_egg_dotty.png'), ('obj_egg_cracked (spotty)', 'claude/dino-egg-cracked-candidate', f'{FLAG}/obj_egg_cracked.png'),
           ('dino_egg_stripy_cracked', 'claude/dino-egg-cracked-variants', f'{FLAG}/dino_egg_stripy_cracked.png'), ('dino_egg_dotty_cracked', 'claude/dino-egg-cracked-variants', f'{FLAG}/dino_egg_dotty_cracked.png'),
           ('dino_nest', 'chatgpt/dino-nest-tier1', f'{FLAG}/dino_nest.png'), ('dino_nest (bundled in candidate)', 'claude/dino-nest-art-integration-candidate', 'PoopMachine/Art/Sprites/dino_nest.png'),
           ('dino_tub', 'chatgpt/dino-tub-tier1', f'{FLAG}/dino_tub.png'), ('dino_tub (bundled in candidate)', 'claude/dino-tub-art-integration-candidate', 'PoopMachine/Art/Sprites/dino_tub.png')]
S['single_assets'] = []
for name, br, p in singles:
    b = show(P(br), p); im = Image.open(io.BytesIO(b)); a = np.asarray(im.convert('RGBA')); bb = bbox(a)
    mm = manifest_map(P(br), os.path.dirname(p)) or {}
    S['single_assets'].append(dict(name=name, ref=br, sha=P(br)[:7], path=p, sha256=sha(b), size=list(im.size), margins=[bb[0], bb[1], im.size[0] - bb[2], im.size[1] - bb[3]],
                                   manifest=('ok' if mm.get(os.path.basename(p)) == sha(b) else 'n/a (bundled path)' if p.startswith('PoopMachine') else 'MISMATCH')))
say(f"   single assets: {len(S['single_assets'])}; manifest ok {sum(x['manifest'] == 'ok' for x in S['single_assets'])}, bundled-path copies "
    f"{sum(x['manifest'].startswith('n/a') for x in S['single_assets'])}; nest bundled copy == f576884 art: "
    f"{S['single_assets'][7]['sha256'] == S['single_assets'][6]['sha256']}; tub bundled copy == 3a0bd825 art: {S['single_assets'][9]['sha256'] == S['single_assets'][8]['sha256']}")

# 4. recorded QA results + placement lines
QA = [('claude/dino-longneck-happy-exact-contact', 'art/review/qa/dinoLongneckHappyExactContact/results.json'),
      ('claude/dino-longneck-happy-expression', 'art/review/qa/dinoLongneckHappyExpression/results.json'),
      ('claude/dino-trex-happy-exact-contact', 'art/review/qa/dinoTrexHappyExactContact/results.json'),
      ('claude/dino-trex-happy-expression', 'art/review/qa/dinoTrexHappyExpression/results.json'),
      ('claude/dino-trike-happy-exact-contact', 'art/review/qa/dinoTrikeHappyExactContact/results.json'),
      ('claude/dino-trike-happy-expression', 'art/review/qa/dinoTrikeHappyExpression/results.json'),
      ('claude/dino-trike-eat-exact-contact', 'art/review/qa/dinoTrikeEatExactContact/results.json'),
      ('claude/dino-egg-cracked-candidate', 'art/review/qa/dinoEggCracked/results.json'),
      ('claude/dino-egg-cracked-variants', 'art/review/qa/dinoEggCrackedVariants/results.json'),
      ('claude/dino-egg-wobble-exact-anchor', 'art/review/qa/dinoEggWobble/results.json'),
      ('claude/dino-egg-wobble-exact-anchor', 'art/review/qa/dinoEggWobbleExactAnchor/exact_anchor_result.json'),
      ('claude/dino-nest-art-integration-candidate', 'art/review/qa/dinoNestArtIntegration/results.json'),
      ('claude/dino-tub-art-integration-candidate', 'art/review/qa/dinoTubArtIntegration/results.json'),
      ('claude/dino-nursery-consolidated-qa', 'art/review/qa/dinoNurseryConsolidated/results.json')]
S['qa_results'] = []
for br, p in QA:
    j = json.loads(show(P(br), p)); ch = j.get('checks', {})
    n = len(ch) if isinstance(ch, dict) else None
    np_ = sum(1 for v in ch.values() if isinstance(v, dict) and v.get('pass') is True) if isinstance(ch, dict) else None
    S['qa_results'].append(dict(ref=br, sha=P(br)[:7], path=p, result=j.get('result', j.get('overall', '?')), checks=f'{np_}/{n}' if n else '-'))
say(f"4. recorded QA results: {len(S['qa_results'])}; result pass: {sum(str(x['result']).lower().startswith('pass') for x in S['qa_results'])}")
for x in S['qa_results']: say(f"   {x['sha']} {x['path'].split('/qa/')[1]:62} result {x['result']} checks {x['checks']}")
PLACE = [('longneck happy (repaired)', 'claude/dino-longneck-happy-exact-contact', 'art/review/qa/dinoLongneckHappy/qa_happy_output.txt'),
         ('longneck happy (expression)', 'claude/dino-longneck-happy-expression', 'art/review/qa/dinoLongneckHappyExpression/layouts/qa_happy_output.txt'),
         ('trex happy (repaired)', 'claude/dino-trex-happy-exact-contact', 'art/review/qa/dinoTrexHappy/qa_trex_happy_output.txt'),
         ('trex happy (expression)', 'claude/dino-trex-happy-expression', 'art/review/qa/dinoTrexHappyExpression/layouts/qa_trex_happy_output.txt'),
         ('trex eat (original)', 'claude/dino-nursery-candidate-04', 'art/review/qa/dinoTrexEat/qa_trex_eat_output.txt'),
         ('triceratops happy (repaired)', 'claude/dino-trike-happy-exact-contact', 'art/review/qa/dinoTrikeHappyExactContact/layouts/qa_trike_happy_output.txt'),
         ('triceratops happy (expression)', 'claude/dino-trike-happy-expression', 'art/review/qa/dinoTrikeHappyExpression/layouts/qa_trike_happy_output.txt'),
         ('triceratops eat (repaired)', 'claude/dino-trike-eat-exact-contact', 'art/review/qa/dinoTrikeEatExactContact/layouts/qa_trike_eat_output.txt')]
S['placement'] = []
for label, br, p in PLACE:
    t = show(P(br), p).decode(); pl = [l for l in t.splitlines() if l.startswith('placement:')]
    S['placement'].append(dict(clip=label, ref=br, sha=P(br)[:7], line=pl[0] if pl else None, result='pass' if 'RESULT: pass' in t else 'see file'))
cons = json.loads(show(P('claude/dino-nursery-consolidated-qa'), 'art/review/qa/dinoNurseryConsolidated/results.json'))
S['placement_consolidated_686dbdc'] = {k: v for k, v in cons.items() if 'place' in k.lower() or 'window' in k.lower()} or 'see results.json'
say(f"   14-window placement lines: {len(S['placement'])}; all 'on screen 14/14, inside safe area 14/14, overlap-free 14/14': "
    f"{all(x['line'] and 'on screen 14/14, inside safe area 14/14, overlap-free 14/14' in x['line'] for x in S['placement'])}; longneck eat / original sets: see 686dbdc")

# 5. unchanged checker on latest strict + fit sets
tmp = tempfile.mkdtemp(prefix='dsup_'); croot = os.path.join(tmp, 'c')
CK = P('claude/flagship-checker-clip-groups')
for p in ('scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'art/approved_baseline.json'):
    os.makedirs(os.path.dirname(os.path.join(croot, p)), exist_ok=True); open(os.path.join(croot, p), 'wb').write(show(CK, p))
cs = importlib.util.spec_from_file_location('cfc', os.path.join(croot, 'scripts/check_flagship_candidates.py')); CF = importlib.util.module_from_spec(cs); cs.loader.exec_module(CF)
LATEST = {('longneck', 'happy'): 'expression', ('longneck', 'eat'): 'original', ('trex', 'happy'): 'expression', ('trex', 'eat'): 'original',
          ('triceratops', 'happy'): 'expression', ('triceratops', 'eat'): 'contact-repaired'}
S['checker'] = []
for s in SETS:
    if s['kind'] == 'wobble' or LATEST.get((s['char'], s['kind'])) != s['stage']: continue
    d = os.path.join(tmp, f"{s['char']}_{s['kind']}_{s['set']}"); os.makedirs(d)
    entries = []
    for n in s['names']:
        b = show(P(s['ref']), f"{s['folder']}/{n}"); open(os.path.join(d, n), 'wb').write(b); entries.append({'file': n, 'sha256': sha(b), 'source': f"{s['ref']}:{s['folder']}"})
    json.dump({'files': entries}, open(os.path.join(d, 'manifest.json'), 'w'))
    cwd = os.getcwd(); os.chdir(croot)
    with contextlib.redirect_stdout(io.StringIO()): rc = CF.run(d, 'dinoNursery')
    os.chdir(cwd)
    S['checker'].append(dict(clip=f"{s['char']} {s['kind']}", stage=s['stage'], ref=s['ref'], set=s['set'], ok=len(rc['ok']), fails=len(rc['fails']),
                             first_fail=str(rc['fails'][0])[:110] if rc['fails'] else None))
say(f"5. unchanged checker 8a38a65 on {len(S['checker'])} latest sets (extracted copies, frames only):")
for x in S['checker']: say(f"   {x['clip']:18} {x['stage']:17} {x['set']:4} ok {x['ok']} fail {x['fails']}" + (f"  e.g. {x['first_fail']}" if x['first_fail'] else ''))

# 6. canvas jump (spec frame 00 shown in the still's node) per character
D1 = json.loads(show(P('claude/dino-nursery-full-review-handoff'), 'art/review/qa/dinoNurseryFullHandoff/decisions.json'))['decisions'][0]
S['canvas_jump'] = {}
for char in ('longneck', 'trex', 'triceratops'):
    st = np.asarray(Image.open(io.BytesIO(show(PROD, STILL[char]))).convert('RGBA')); sp = [r for r in SETS if r['char'] == char and r['kind'] == 'happy' and r['stage'] == 'original' and r['set'] == 'spec'][0]
    f0 = np.asarray(Image.open(io.BytesIO(show(P(sp['ref']), f"{sp['folder']}/{sp['names'][0]}"))).convert('RGBA'))
    bs_, bf = bbox(st), bbox(f0)
    w = 100 * (1 - ((bf[2] - bf[0]) / f0.shape[1]) / ((bs_[2] - bs_[0]) / st.shape[1])); h = 100 * (1 - ((bf[3] - bf[1]) / f0.shape[0]) / ((bs_[3] - bs_[1]) / st.shape[0]))
    S['canvas_jump'][char] = dict(still_canvas=f'{st.shape[1]}x{st.shape[0]}', spec_canvas=f'{f0.shape[1]}x{f0.shape[0]}', spec_narrower_pct=round(w, 2), spec_shorter_pct=round(h, 2), fit_pct=0.0)
say('6. canvas jump at clip start (spec frame 00 in the still\'s node; recomputed from pixels) vs handoff D1:')
for k, v in S['canvas_jump'].items(): say(f"   {k:12} still {v['still_canvas']:8} -> spec {v['spec_canvas']}: {v['spec_narrower_pct']}% narrower, {v['spec_shorter_pct']}% shorter; fit 0 %")
say(f"   D1 recorded: {D1['facts'][D1['facts'].index('{'):D1['facts'].index('}}') + 2]}")

# 7. remaining-art checklist against the flagship sheet
sheet = show(P('claude/handoff-flagship-spec-resolution'), 'art/handoff/flagship_assets.csv').decode()
rows_ = [r for r in csv.DictReader(io.StringIO(sheet)) if r['game'] == 'dinoNursery']
S['sheet_rows'] = [{k: r[k] for k in ('kind', 'path or key', 'pixels', 'animation clip (frames)')} for r in rows_]
S['sheet_conflict'] = 'baby row: pixels 760x900 but format says "same canvas as the stills" (stills are 764x900, 610x884, 689x848)'
spec_names = sorted({e['name'] for e in CF.load_spec('dinoNursery', os.path.join(croot, 'art/handoff/flagship_assets.csv'))})
S['sheet_expanded_names'] = spec_names
say(f"7. sheet (2bc34b2) dinoNursery rows: {len(rows_)}; names expanded by 8a38a65 load_spec: {len(spec_names)}; conflict noted: {S['sheet_conflict']}")
S['result'] = 'built'
json.dump(S, open(os.path.join(out, 'supplement.json'), 'w'), indent=1)
open(os.path.join(out, 'build_output.txt'), 'w').write('\n'.join(lines) + '\n')

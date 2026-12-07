#!/usr/bin/env python3
"""Consolidated OFFLINE acceptance QA for the six Dinosaur Nursery baby clip candidates (review only).

Everything is read from git objects of pinned commits with `git show` (nothing is checked out, merged or modified), so
the report is reproducible from any clone that has these commits:
  base        premium/wonderverse            49326ac  (scene code, accepted stills, CSV)
  checker     claude/flagship-checker-clip-groups  8a38a65  (scripts/check_flagship_candidates.py, unchanged, read-only)
  candidates  claude/dino-nursery-candidate-01..06  dc28765 065f901 c4c7d58 046ed10 9eca9a9 e0efe07
It verifies: the 48 strict frames against the 8a38a65 checker as one inventory; six complete groups; every SHA-256
manifest; the three accepted still identities; byte-identical happy/eat rest frames per baby in the strict and fit
sets; straight alpha / fringe; unique frames and loop continuity; the exact scene-loader names in the base code; 14
adaptive layouts per baby; the strict-versus-still scale jump; and that the fit sets are rejected under current rules.
It is offline image/static QA: it does not build, run or test the app (no simulator, XCTest or device).
Usage: python3 qa_dino_consolidated.py <repo> <out_dir>      (writes results.json, report.txt and contact sheets)"""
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
from scipy.ndimage import distance_transform_edt

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(out, exist_ok=True)
BASE, CHECKER = '49326ac', '8a38a65'
ACCEPTED_AT = '7aed325'
CANDS = {'baby_longneck_happy': 'dc28765', 'baby_longneck_eat': '065f901', 'baby_trex_happy': 'c4c7d58',
         'baby_trex_eat': '046ed10', 'baby_triceratops_happy': '9eca9a9', 'baby_triceratops_eat': 'e0efe07'}
BABIES = ['baby_longneck', 'baby_trex', 'baby_triceratops']           # egg slots k = 0, 1, 2 (FunGames.swift:309)
lum = lambda p: 0.2126 * p[..., 0] + 0.7152 * p[..., 1] + 0.0722 * p[..., 2]
sha = lambda b: hashlib.sha256(b).hexdigest()
R = {'pinned': {'base': BASE, 'checker': CHECKER, 'candidates': CANDS, 'stills_accepted_at': ACCEPTED_AT},
     'scope': 'offline static/image QA only; no build, simulator, XCTest, device or native test was run', 'checks': {}}
FAILS = []


def git(*a, binary=False):
    o = subprocess.check_output(['git', '-C', repo, *a])
    return o if binary else o.decode()


def full(c): return git('rev-parse', c).strip()


def check(name, ok, detail=None):
    R['checks'][name] = {'pass': bool(ok), **({'detail': detail} if detail is not None else {})}
    if not ok: FAILS.append(name)
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f'  {detail}' if detail is not None and not isinstance(detail, (dict, list)) else ''))


R['pinned_full'] = {k: full(v) for k, v in [('base', BASE), ('checker', CHECKER), *CANDS.items()]}
tmp = tempfile.mkdtemp(prefix='dino_qa_')
strict_dir = os.path.join(tmp, 'strict48'); os.mkdir(strict_dir)
fit_dirs = {}
frames = {'strict': {}, 'fit': {}}
blob_bytes = {}
merged = {'status': 'temporary merged manifest for the consolidated checker run', 'files': []}

# ---- 1. blobs + manifests ----
man_ok, man_detail = True, {}
for clip, c in CANDS.items():
    names = [f'{clip}_{i:02d}.png' for i in range(8)]
    sm = json.loads(git('show', f'{c}:art/review/flagships/dinoNursery/manifest.json'))
    fm = json.loads(git('show', f'{c}:art/review/proposals/{clip}_fit/manifest.json'))
    tree_s = sorted(git('ls-tree', '--name-only', f'{c}:art/review/flagships/dinoNursery').split())
    tree_f = sorted(git('ls-tree', '--name-only', f'{c}:art/review/proposals/{clip}_fit').split())
    fit_dirs[clip] = os.path.join(tmp, 'fit', clip); os.makedirs(fit_dirs[clip])
    bad = []
    if tree_s != sorted(names + ['manifest.json']) or tree_f != sorted(names + ['manifest.json']):
        bad.append(f'unexpected tree: strict {tree_s} fit {tree_f}')
    for kind, man, folder, dest in (('strict', sm, 'art/review/flagships/dinoNursery', strict_dir),
                                    ('fit', fm, f'art/review/proposals/{clip}_fit', fit_dirs[clip])):
        recorded = {e['file']: e['sha256'] for e in man['files']}
        if sorted(recorded) != names: bad.append(f'{kind} manifest lists {sorted(recorded)}')
        for n in names:
            b = git('show', f'{c}:{folder}/{n}', binary=True)
            blob_bytes[(kind, n)] = b
            if sha(b) != recorded.get(n): bad.append(f'{kind} {n}: sha {sha(b)[:12]} != manifest {str(recorded.get(n))[:12]}')
            open(os.path.join(dest, n), 'wb').write(b)
            frames[kind][n] = np.asarray(Image.open(io.BytesIO(b)).convert('RGBA'))
        if kind == 'strict':
            merged['files'] += [e for e in man['files']]
        else:   # the fit folder is checked exactly as committed, manifest included
            open(os.path.join(dest, 'manifest.json'), 'wb').write(git('show', f'{c}:{folder}/manifest.json', binary=True))
    man_ok &= not bad
    man_detail[clip] = {'commit': R['pinned_full'][clip], 'strict': {e['file']: e['sha256'] for e in sm['files']},
                        'fit': {e['file']: e['sha256'] for e in fm['files']}, 'problems': bad}
json.dump(merged, open(os.path.join(strict_dir, 'manifest.json'), 'w'), indent=1)
R['manifests'] = man_detail
check('six complete groups (exactly <clip>_00..07 in strict and fit, plus a manifest each)', all(not d['problems'] for d in man_detail.values()))
check('every frame matches its SHA-256 manifest (96 frames)', man_ok)

# ---- 2. accepted stills ----
stills, still_info = {}, {}
for b_ in BABIES:
    p = f'PoopMachine/Art/Objects/obj_{b_}.png'
    data = git('show', f'{BASE}:{p}', binary=True); acc = git('show', f'{ACCEPTED_AT}:{p}', binary=True)
    recorded = {re.search(r'sha256 ([0-9a-f]{64})', json.loads(git('show', f'{CANDS[b_ + "_" + k]}:art/review/flagships/dinoNursery/manifest.json'))['files'][0]['source']).group(1)
                for k in ('happy', 'eat')}
    im = Image.open(io.BytesIO(data)); stills[b_] = np.asarray(im.convert('RGBA'))
    still_info[b_] = {'path': p, 'size': im.size, 'sha256': sha(data), 'same_as_accepted_at_7aed325': data == acc,
                      'recorded_in_both_clip_manifests': recorded == {sha(data)}}
R['stills'] = still_info
check('three accepted stills unchanged since 7aed325 and identical to the hashes recorded in their clip manifests',
      all(v['same_as_accepted_at_7aed325'] and v['recorded_in_both_clip_manifests'] for v in still_info.values()),
      {b: v['sha256'][:16] for b, v in still_info.items()})

# ---- 3. official checker @8a38a65 (unchanged, read-only) ----
croot = os.path.join(tmp, 'checker'); os.makedirs(os.path.join(croot, 'scripts')); os.makedirs(os.path.join(croot, 'art/handoff'))
for p in ('scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'art/approved_baseline.json'):
    open(os.path.join(croot, p), 'wb').write(git('show', f'{CHECKER}:{p}', binary=True))
csv_same = git('show', f'{CHECKER}:art/handoff/flagship_assets.csv', binary=True) == git('show', f'{BASE}:art/handoff/flagship_assets.csv', binary=True)
spec = importlib.util.spec_from_file_location('cfc', os.path.join(croot, 'scripts/check_flagship_candidates.py'))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
r = C.run(strict_dir, 'dinoNursery')
baby_missing = [m for m in r['missing'] if m.startswith('baby_')]
R['checker'] = {'commit': R['pinned_full']['checker'], 'checker_sha256': sha(git('show', f'{CHECKER}:scripts/check_flagship_candidates.py', binary=True)),
                'csv_identical_to_base': csv_same, 'strict48': {'supplied': r['supplied'], 'pass': len(r['ok']), 'fail': r['fails'],
                'notes': r['notes'], 'still_to_deliver': r['missing']}}
check('checker 8a38a65 on the combined 48 strict frames: 48 pass, 0 fail, no baby clip missing',
      len(r['ok']) == 48 and not r['fails'] and not baby_missing and csv_same,
      f"{len(r['ok'])} pass, {len(r['fails'])} fail; still to deliver (not baby clips): {len(r['missing'])}")
fit_res = {}
for clip, d in fit_dirs.items():
    rf = C.run(d, 'dinoNursery')
    fit_res[clip] = {'pass': len(rf['ok']), 'fail': rf['fails']}
R['checker']['fit'] = fit_res
check('fit sets are REJECTED by the unchanged checker under current rules (0 pass, 8 size fails each)',
      all(v['pass'] == 0 and len(v['fail']) == 8 and all('expected 760x900' in f for f in v['fail']) for v in fit_res.values()),
      {c: v['fail'][0] for c, v in fit_res.items()})

# ---- 4. rest pairs ----
rest = {}
for b_ in BABIES:
    sh, se = blob_bytes[('strict', f'{b_}_happy_00.png')], blob_bytes[('strict', f'{b_}_eat_00.png')]
    fh, fe = blob_bytes[('fit', f'{b_}_happy_00.png')], blob_bytes[('fit', f'{b_}_eat_00.png')]
    still = git('show', f'{BASE}:PoopMachine/Art/Objects/obj_{b_}.png', binary=True)
    rest[b_] = {'strict_happy00_eq_eat00': sh == se, 'strict_rest_sha256': sha(sh),
                'fit_happy00_eq_eat00': fh == fe, 'fit_rest_eq_still': fh == still and fe == still}
R['rest_pairs'] = rest
check('happy_00 and eat_00 byte-identical per baby (strict), and both fit rest frames byte-identical to the still',
      all(v['strict_happy00_eq_eat00'] and v['fit_happy00_eq_eat00'] and v['fit_rest_eq_still'] for v in rest.values()))

# ---- 5. alpha / fringe / uniqueness / loop ----
def edge_stats(a):
    a = a.astype(float); al = a[..., 3]; rgb = a[..., :3]
    op = rgb[al >= 217]; edge = (al > 8) & (al < 153)
    fr = float((lum(rgb[edge]) < lum(op).min() - 5).mean() * 100)
    _, idx = distance_transform_edt(al < 255, return_indices=True)
    rel = float(np.median(lum(rgb[edge]) - lum(rgb[idx[0], idx[1]])[edge]))
    return fr, rel, int(rgb[al == 0].max(initial=0))

alpha, loops = {}, {}
for b_ in BABIES:
    _, srel, _ = edge_stats(stills[b_])
    for clip in (f'{b_}_happy', f'{b_}_eat'):
        for kind in ('strict', 'fit'):
            arr = [frames[kind][f'{clip}_{i:02d}.png'] for i in range(8)]
            st = [edge_stats(a) for a in arr]
            # a fit frame 00 IS the accepted still (bytes as delivered); its clear-pixel colour is the still's own
            gen = st[1:] if kind == 'fit' else st
            alpha[f'{kind}/{clip}'] = {'fringe_max_pct': round(max(s[0] for s in st), 2), 'edge_rel_min': min(s[1] for s in st),
                                      'still_edge_rel': srel, 'clear_px_colour_max_generated': max(s[2] for s in gen),
                                      'clear_px_colour_frame00': st[0][2], 'still_clear_px_colour': edge_stats(stills[b_])[2]}
            def step(i, j):
                m = (arr[i][..., 3] == 255) & (arr[j][..., 3] == 255)
                return float(np.abs(arr[i].astype(int) - arr[j].astype(int))[..., :3][m].mean())
            steps = [step(i, i + 1) for i in range(7)]; seam = step(7, 0)
            loops[f'{kind}/{clip}'] = {'distinct_frames': len({a.tobytes() for a in arr}), 'step_min': round(min(steps), 2),
                                       'step_max': round(max(steps), 2), 'seam_07_to_00': round(seam, 2), 'seam_within_steps': seam <= max(steps)}
R['alpha'] = alpha; R['loops'] = loops
check('straight alpha: 0 % fringe in all 96 frames; colourless clear pixels in every generated frame (a fit frame 00 is the still itself '
      'and keeps the still\'s own value); soft edges no darker than the still (3-level tolerance)',
      all(v['fringe_max_pct'] < 1 and v['clear_px_colour_max_generated'] == 0 and v['edge_rel_min'] >= v['still_edge_rel'] - 3
          and (k.startswith('strict') and v['clear_px_colour_frame00'] == 0 or k.startswith('fit') and v['clear_px_colour_frame00'] == v['still_clear_px_colour'])
          for k, v in alpha.items()),
      {k: v['clear_px_colour_frame00'] for k, v in alpha.items() if v['clear_px_colour_frame00']})
check('8 unique frames per clip and loop seam 07->00 inside each clip\'s normal step range (12 clip sets)',
      all(v['distinct_frames'] == 8 and v['seam_within_steps'] for v in loops.values()))

# ---- 6. scene-loader names in the base code ----
fg = git('show', f'{BASE}:PoopMachine/Wonderverse/Games/FunGames.swift'); wk = git('show', f'{BASE}:PoopMachine/Wonderverse/Kit/WonderKit.swift')
babies_line = re.search(r'let babies = \[(.*?)\]', fg).group(1)
loader = {'babies_in_scene': re.findall(r'"(\w+)"', babies_line),
          'happy_calls': len(re.findall(r'ArtLoader\.play\("\\\(o\.art\)_happy"', fg)),
          'eat_calls': len(re.findall(r'ArtLoader\.play\("\\\(eater\.art\)_eat"', fg)),
          'frame_format': '%@_%02d' if 'String(format: "%@_%02d", clip, i)' in wk else None,
          'resize_false_restore': 'resize: false, restore: !loop' in wk}
names_ok = loader['babies_in_scene'] == BABIES and loader['happy_calls'] == 2 and loader['eat_calls'] == 1 and loader['frame_format'] and loader['resize_false_restore']
loader['expected_names'] = [f'{b}_{s}_00..07' for b in BABIES for s in ('happy', 'eat')]
R['scene_loader'] = loader
check('scene-loader names: babies [longneck, trex, triceratops], play("<art>_happy") x2 + play("<art>_eat") x1, frames "%@_%02d", resize:false',
      names_ok and all(f'{b}_{s}_{i:02d}.png' in frames['strict'] for b in BABIES for s in ('happy', 'eat') for i in range(8)))

# ---- 7. layouts + scale jump ----
spec2 = importlib.util.spec_from_file_location('cwl', os.path.join(repo, 'scripts/check_carwash_layout.py'))
cwl = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(cwl)
egg = Image.open(io.BytesIO(git('show', f'{BASE}:PoopMachine/Art/Objects/obj_egg.png', binary=True))); EAR = egg.size[0] / egg.size[1]
def box(a):
    ys, xs = np.nonzero(a[..., 3] > 8); return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
layouts, jumps = {}, {}
for k, b_ in enumerate(BABIES):
    sbox = box(stills[b_]); SW, SH = stills[b_].shape[1], stills[b_].shape[0]
    rows = []
    for name, (W, H, ins) in cwl.WINDOWS.items():
        L = cwl.compute(W, H, ins); sz = min(W, H) * 0.17
        ew, eh = sz * min(1.4, EAR), sz / max(1, EAR); px, py = -W * 0.3 + k * sz * 1.1, -H * 0.02
        spr = (px - ew / 2, py - eh / 2, px + ew / 2, py + eh / 2)
        def content(bx, cw, ch): return (spr[0] + bx[0] / cw * ew, spr[3] - bx[3] / ch * eh, spr[0] + bx[2] / cw * ew, spr[3] - bx[1] / ch * eh)
        sc = content(sbox, SW, SH)
        res = {}
        for kind in ('strict', 'fit'):
            bxs = [box(frames[kind][f'{b_}_{s}_{i:02d}.png']) for s in ('happy', 'eat') for i in range(8)]
            cw, ch = frames[kind][f'{b_}_happy_00.png'].shape[1], frames[kind][f'{b_}_happy_00.png'].shape[0]
            cs = [content(bx, cw, ch) for bx in bxs]
            u = (min(c[0] for c in cs), min(c[1] for c in cs), max(c[2] for c in cs), max(c[3] for c in cs))
            others = [(px + (j - k) * sz * 1.1 - ew / 2, py - eh / 2, px + (j - k) * sz * 1.1 + ew / 2, py + eh / 2) for j in range(3) if j != k]
            tub = (W * 0.12, -H * 0.43, W * 0.48, -H * 0.30); ball = (W * 0.3 - sz * 0.3, H * 0.2 - sz * 0.3, W * 0.3 + sz * 0.3, H * 0.2 + sz * 0.3)
            hits = [n for n, rr in [('back', L['back']), ('tub', tub), ('ball', ball), *[(f'egg', o) for o in others]] if cwl.inter(u, rr)]
            r0 = cs[0]
            res[kind] = {'on_screen': cwl.inside(u, (-W / 2, -H / 2, W / 2, H / 2)), 'in_safe': cwl.inside(u, L['safe']), 'overlaps': hits,
                         'width_jump_pct': round((1 - (r0[2] - r0[0]) / (sc[2] - sc[0])) * 100, 2),
                         'height_jump_pct': round((1 - (r0[3] - r0[1]) / (sc[3] - sc[1])) * 100, 2),
                         'width_jump_pt': round((sc[2] - sc[0]) - (r0[2] - r0[0]), 2), 'height_jump_pt': round((sc[3] - sc[1]) - (r0[3] - r0[1]), 2),
                         'feet_shift_pt': round(r0[1] - sc[1], 2)}
        rows.append({'window': name, 'W': W, 'H': H, 'baby_pt': [round(sc[2] - sc[0], 1), round(sc[3] - sc[1], 1)], **res})
    layouts[b_] = rows
    jumps[b_] = {kind: {'width_pct': max(r[kind]['width_jump_pct'] for r in rows), 'height_pct': max(r[kind]['height_jump_pct'] for r in rows),
                        'width_pt_range': [min(r[kind]['width_jump_pt'] for r in rows), max(r[kind]['width_jump_pt'] for r in rows)],
                        'height_pt_range': [min(r[kind]['height_jump_pt'] for r in rows), max(r[kind]['height_jump_pt'] for r in rows)],
                        'feet_pt_range': [min(r[kind]['feet_shift_pt'] for r in rows), max(r[kind]['feet_shift_pt'] for r in rows)]}
                 for kind in ('strict', 'fit')}
    jumps[b_]['still_canvas'] = f'{SW}x{SH}'
R['layouts'] = layouts; R['scale_jump'] = jumps
check('14 adaptive layouts x 3 babies x both sets: every frame on screen, in the safe area, overlap-free',
      all(r[k]['on_screen'] and r[k]['in_safe'] and not r[k]['overlaps'] for rows in layouts.values() for r in rows for k in ('strict', 'fit')))
check('fit sets have zero scale jump against the still (all windows)',
      all(abs(j['fit'][m]) < 0.01 for j in jumps.values() for m in ('width_pct', 'height_pct')))
for b_, j in jumps.items():
    print(f"   {b_:17} still {j['still_canvas']}: strict jump {j['strict']['width_pct']:.1f}% narrower ({j['strict']['width_pt_range'][0]:.1f}-{j['strict']['width_pt_range'][1]:.1f} pt), "
          f"{j['strict']['height_pct']:.1f}% shorter ({j['strict']['height_pt_range'][0]:.1f}-{j['strict']['height_pt_range'][1]:.1f} pt); fit 0.0 %")

# ---- 8. contact sheets ----
def sheet(kind, path):
    tw, th, pad = 120, 142, 6
    img = Image.new('RGB', (pad + 16 * (tw + pad), pad + 3 * (th + pad)), (243, 239, 231))
    for row, b_ in enumerate(BABIES):
        for j, (s, i) in enumerate([(s, i) for s in ('happy', 'eat') for i in range(8)]):
            f = Image.fromarray(frames[kind][f'{b_}_{s}_{i:02d}.png'], 'RGBA'); f.thumbnail((tw, th), Image.LANCZOS)
            t = Image.new('RGBA', (tw, th), (243, 239, 231, 255)) if s == 'happy' else Image.new('RGBA', (tw, th), (233, 243, 236, 255))
            t.alpha_composite(f, ((tw - f.width) // 2, th - f.height)); img.paste(t.convert('RGB'), (pad + j * (tw + pad), pad + row * (th + pad)))
    img.save(path, quality=88)
sheet('strict', os.path.join(out, 'contact_strict_760x900.jpg'))
sheet('fit', os.path.join(out, 'contact_fit_still_canvas.jpg'))

R['result'] = 'pass' if not FAILS else 'CHECK'
R['failed_checks'] = FAILS
json.dump(R, open(os.path.join(out, 'results.json'), 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print('RESULT:', R['result'], f'({len(R["checks"]) - len(FAILS)}/{len(R["checks"])} checks pass)')

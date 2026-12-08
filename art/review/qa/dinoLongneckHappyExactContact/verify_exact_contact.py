#!/usr/bin/env python3
"""Exact-contact QA for the two baby_longneck_happy_00..07 review sets (spec 760x900 and fit 764x900), read-only.

Contact rule (as in art/review/qa/dinoEggWobbleExactAnchor/verify_exact_anchor.py): visible = alpha > 8; contact =
the visible pixels of the lowest visible row; every frame 01-07 must have frame 00's bottom row, contact span and
contact pixel count exactly. Also: frame 00 of each set byte-identical to dc28765 (fit frame 00 = the accepted still);
eight frames, no gap/extra; every hash matches the set's manifest; canvas/margins (spec 760x900 with a clear 24 px band;
fit 764x900, nothing outside the still's own 4 px box); deterministic rebuild; motion continuity vs dc28765 (largest
frame-to-frame mean colour step and the loop 07 -> 00 step within dc28765's range + 0.5); unchanged checker 8a38a65 on
both folders (the fit set's CSV failure is recorded, not hidden). Writes results.json and verify_output.txt.
Usage: python3 verify_exact_contact.py <repo> <out_dir>"""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
BASE, CHECKER, STILL_C = 'dc287650ab5d014e9830c7788d1ac81285b3c5e2', '8a38a65', '7aed325'
STILL = 'PoopMachine/Art/Objects/obj_baby_longneck.png'; GEN = 'art/review/qa/dinoLongneckHappy/make_happy.py'
SETS = {'spec': ('art/review/flagships/dinoNursery', (760, 900)), 'fit': ('art/review/proposals/baby_longneck_happy_fit', (764, 900))}
sha = lambda b: hashlib.sha256(b).hexdigest(); git = lambda *a: subprocess.check_output(['git', '-C', repo, *a])
lines, R, FAILS = [], {'scope': 'offline image/static QA; review-only, not bundled, no canvas adopted; no build or device'}, []
def say(s=''): print(s); lines.append(s)
def check(name, ok, detail=None):
    R.setdefault('checks', {})[name] = {'pass': bool(ok), **({'detail': detail} if detail is not None else {})}
    if not ok: FAILS.append(name)
    say(f"{'PASS' if ok else 'FAIL'}  {name}" + (f'  {detail}' if detail is not None else ''))
def contact(a):
    vis = a[..., 3] > 8; ys = np.nonzero(vis.any(axis=1))[0]; bot = int(ys.max()); xs = np.nonzero(vis[bot])[0]
    return bot, (int(xs.min()), int(xs.max())), int(len(xs))
def step(a, b):
    m = (a[..., 3] >= 240) & (b[..., 3] >= 240); return float(np.abs(a.astype(int) - b.astype(int))[..., :3][m].mean())
names = [f'baby_longneck_happy_{i:02d}.png' for i in range(8)]
still_b = open(os.path.join(repo, STILL), 'rb').read()
check('accepted production still unchanged (same bytes as at 7aed325 and dc28765)', still_b == git('show', f'{STILL_C}:{STILL}') == git('show', f'{BASE}:{STILL}'), sha(still_b))
regen = {}
with tempfile.TemporaryDirectory() as t:
    for k, (d, _) in SETS.items():
        o = os.path.join(t, k); subprocess.check_output([sys.executable, os.path.join(repo, GEN), os.path.join(repo, STILL), o, k])
        regen[k] = [open(os.path.join(o, n), 'rb').read() for n in names]
R['sets'] = {}
for k, (d, size) in SETS.items():
    say(f'-- {k} set: {d}')
    files = sorted(f for f in os.listdir(os.path.join(repo, d)) if f.startswith('baby_longneck_happy_'))
    bs = [open(os.path.join(repo, d, n), 'rb').read() for n in names]; arr = [np.asarray(Image.open(io.BytesIO(b)).convert('RGBA')) for b in bs]
    old = [np.asarray(Image.open(io.BytesIO(git('show', f'{BASE}:{d}/{n}'))).convert('RGBA')) for n in names]
    man = {f['file']: f['sha256'] for f in json.load(open(os.path.join(repo, d, 'manifest.json')))['files']}
    c = [contact(a) for a in arr]; c_old = [contact(a) for a in old]
    steps = [step(arr[i], arr[i + 1]) for i in range(7)]; loop = step(arr[7], arr[0])
    steps_old = [step(old[i], old[i + 1]) for i in range(7)]; loop_old = step(old[7], old[0])
    S = dict(frames={n: sha(b) for n, b in zip(names, bs)}, contact=[{'bottom_row': x[0], 'span': list(x[1]), 'pixels': x[2]} for x in c],
             contact_dc28765=[{'bottom_row': x[0], 'span': list(x[1]), 'pixels': x[2]} for x in c_old],
             steps=[round(x, 2) for x in steps], loop_07_00=round(loop, 2), steps_dc28765=[round(x, 2) for x in steps_old], loop_dc28765=round(loop_old, 2))
    R['sets'][k] = S
    check(f'{k}: exactly baby_longneck_happy_00..07, every SHA-256 matches the set manifest', files == names and all(man.get(n) == sha(b) for n, b in zip(names, bs)))
    check(f'{k}: frame 00 byte-identical to dc28765' + (' and to the accepted still' if k == 'fit' else ''),
          bs[0] == git('show', f'{BASE}:{d}/{names[0]}') and (k != 'fit' or bs[0] == still_b), sha(bs[0]))
    check(f'{k}: exact contact: frames 01-07 have frame 00 bottom row, span and pixel count',
          all(x == c[0] for x in c[1:]), f"frame 00 row {c[0][0]} span {c[0][1][0]}..{c[0][1][1]} px {c[0][2]}; dc28765 moving frames had pixels {[x[2] for x in c_old[1:]]}")
    if k == 'spec':
        band = max(max(a[:24, :, 3].max(), a[-24:, :, 3].max(), a[:, :24, 3].max(), a[:, -24:, 3].max()) for a in arr)
        check('spec: 760x900 RGBA, 24 px band fully clear in all 8 frames', all(a.shape == (900, 760, 4) for a in arr) and band == 0)
    else:
        bm = lambda a: max(a[:4, :, 3].max(), a[-4:, :, 3].max(), a[:, :4, 3].max(), a[:, -4:, 3].max())
        band = [int(bm(a)) for a in arr]; band_old = [int(bm(a)) for a in old]
        S['band_4px_alpha_max'] = band; S['band_4px_alpha_max_dc28765'] = band_old
        check('fit: 764x900 RGBA (the still\'s canvas); nothing visible (alpha > 8) in the still\'s 4 px band, and no band pixel above dc28765\'s level',
              all(a.shape == (900, 764, 4) for a in arr) and max(band) <= 8 and all(x <= y for x, y in zip(band, band_old)),
              f'faint band alpha max per frame {band} (dc28765 {band_old}; the still itself has {band[0]})')
    check(f'{k}: deterministic rebuild byte for byte', regen[k] == bs)
    check(f'{k}: motion continuity: steps and loop 07->00 within dc28765 range + 0.5 (same design, no pose reset)',
          max(steps) <= max(steps_old) + 0.5 and loop <= max(loop_old, max(steps_old)) + 0.5 and all(abs(a - b) <= 0.5 for a, b in zip(steps, steps_old)),
          f'steps {S["steps"]} vs {S["steps_dc28765"]}; loop {S["loop_07_00"]} vs {S["loop_dc28765"]}')
# unchanged checker on both folders
tmp = tempfile.mkdtemp(prefix='lhq_'); croot = os.path.join(tmp, 'c')
for p in ('scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'art/approved_baseline.json'):
    os.makedirs(os.path.dirname(os.path.join(croot, p)), exist_ok=True); open(os.path.join(croot, p), 'wb').write(git('show', f'{CHECKER}:{p}'))
spec = importlib.util.spec_from_file_location('cfc', os.path.join(croot, 'scripts/check_flagship_candidates.py')); CF = importlib.util.module_from_spec(spec); spec.loader.exec_module(CF)
R['checker_8a38a65'] = {}
for k, (d, _) in SETS.items():
    cwd = os.getcwd(); os.chdir(croot)
    with contextlib.redirect_stdout(io.StringIO()) as buf: rc = CF.run(os.path.join(repo, d), 'dinoNursery')
    os.chdir(cwd)
    ok = [str(x) for x in rc['ok'] if 'baby_longneck_happy' in str(x)]; fails = [str(x) for x in rc['fails'] if 'baby_longneck_happy' in str(x)]
    R['checker_8a38a65'][k] = {'longneck_happy_ok': ok, 'longneck_happy_fails': fails, 'all_ok': len(rc['ok']), 'all_fails': [str(x) for x in rc['fails']], 'stdout': buf.getvalue()}
    if k == 'spec':
        check('unchanged checker 8a38a65 on the spec folder: baby_longneck_happy_00..07 8 pass, 0 fail; no fail anywhere in the folder',
              len(ok) == 8 and not rc['fails'], f"folder ok {len(rc['ok'])}, fails {len(rc['fails'])}")
    else:
        check('unchanged checker 8a38a65 on the fit folder: all 8 frames rejected against the 760x900 / 24 px CSV rule (recorded; fit set is a proposal only)',
              len(fails) == 8 and not ok, fails[0][:160] if fails else 'no fails')
R['result'] = 'pass' if not FAILS else 'see failed checks'; R['failed_checks'] = FAILS
json.dump(R, open(os.path.join(out, 'results.json'), 'w'), indent=1)
open(os.path.join(out, 'verify_output.txt'), 'w').write('\n'.join(lines) + '\n')
print('RESULT:', R['result'], f"({len(R['checks']) - len(FAILS)}/{len(R['checks'])} checks pass)")

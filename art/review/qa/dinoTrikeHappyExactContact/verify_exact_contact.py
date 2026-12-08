#!/usr/bin/env python3
"""Independent QA for the baby_triceratops_happy exact-contact repair (review-only), read-only.

Repaired sets: art/review/proposals/baby_triceratops_happy_exact_contact/{spec,fit}. Originals (9eca9a9):
art/review/flagships/dinoNursery (spec, 760x900) and art/review/proposals/baby_triceratops_happy_fit (fit, 689x848).
Checks per set: exact inventory and manifest hashes (incl. original_sha256 against the original files in the tree);
originals, their generator and the accepted still byte-identical to 9eca9a9 / production; frame 00 byte copy (fit: the
accepted still); every frame's contact tuple (lowest visible row, span, pixel count; alpha > 8, measured from pixels) ==
frame 00's; every row above the correction boundary byte-identical to the original frame (so silhouette, alpha, scale,
palette and the moving design above the feet are unchanged); repaired rows only in the blend + contact band; canvas and
margin bands; deterministic rebuild; loop continuity vs the original; unchanged checker 8a38a65 on the repaired folders
(spec 8 pass; fit 8 rejected by the 760x900 rule, recorded). Contact is measured independently of repair_contact.py
(own code). Usage: python3 verify_exact_contact.py <repo> <out_dir>"""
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
ORIG, CHECKER, PROD = '9eca9a954fbdeb942108973ebe6e947888961598', '8a38a65', '49326ac'
STILL = 'PoopMachine/Art/Objects/obj_baby_triceratops.png'
REP = 'art/review/proposals/baby_triceratops_happy_exact_contact'; TOOL = 'art/review/qa/dinoTrikeHappyExactContact/repair_contact.py'
SETS = {'spec': ('art/review/flagships/dinoNursery', (900, 760), 24), 'fit': ('art/review/proposals/baby_triceratops_happy_fit', (848, 689), 4)}
NAMES = [f'baby_triceratops_happy_{i:02d}.png' for i in range(8)]
sha = lambda b: hashlib.sha256(b).hexdigest(); git = lambda *a: subprocess.check_output(['git', '-C', repo, *a])
rd = lambda p: open(os.path.join(repo, p), 'rb').read(); u8 = lambda b: np.asarray(Image.open(io.BytesIO(b)).convert('RGBA'))
lines, R, FAILS = [], {'scope': 'offline image/static QA; review-only repair, nothing adopted; no build or device'}, []
def say(s=''): print(s); lines.append(s)
def check(name, ok, detail=None):
    R.setdefault('checks', {})[name] = {'pass': bool(ok), **({'detail': detail} if detail is not None else {})}
    if not ok: FAILS.append(name)
    say(f"{'PASS' if ok else 'FAIL'}  {name}" + (f'  {detail}' if detail is not None else ''))
def contact(a):                                   # independent of repair_contact.py
    vis = a[..., 3] > 8; rows = np.flatnonzero(vis.any(axis=1)); bot = int(rows[-1]); xs = np.flatnonzero(vis[bot])
    return [bot, int(xs[0]), int(xs[-1]), int(xs.size)]
def step(a, b):
    m = (a[..., 3] >= 240) & (b[..., 3] >= 240); return float(np.abs(a.astype(int) - b.astype(int))[..., :3][m].mean())

refs = git('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin').decode().split()
dup = sorted({r for r in refs for p in git('ls-tree', '-r', '--name-only', r).decode().split() if 'triceratops' in p and ('exact' in p or 'contact' in p or 'expr' in p)})
R['inventory_other_branches'] = dup
check('inventory: no other triceratops contact-repair or expression work on any remote branch', not dup, f'{len(refs)} branches scanned')
untouched = [p for p in [STILL, 'art/review/qa/dinoTrikeHappy/make_trike_happy.py', 'art/review/qa/dinoTrikeHappy/qa_trike_happy.py'] +
             [f'{d}/{n}' for d, _, _ in SETS.values() for n in NAMES] + [f'{d}/manifest.json' for d, _, _ in SETS.values()]]
changed = [p for p in untouched if rd(p) != git('show', f'{ORIG}:{p}')]
check('originals untouched: candidate frames, manifests, generator, original QA and the still are byte-identical to 9eca9a9',
      not changed and rd(STILL) == git('show', f'{PROD}:{STILL}'), changed or f'{len(untouched)} files')
regen = {}
with tempfile.TemporaryDirectory() as t:
    for k, (d, _, _) in SETS.items():
        o = os.path.join(t, k); subprocess.check_output([sys.executable, os.path.join(repo, TOOL), os.path.join(repo, d), o])
        regen[k] = [open(os.path.join(o, n), 'rb').read() for n in NAMES]
R['sets'] = {}
for k, (d, shape, band) in SETS.items():
    say(f'-- {k} set')
    rdir = f'{REP}/{k}'
    found = sorted(f for f in os.listdir(os.path.join(repo, rdir)) if f != 'manifest.json')
    man = json.load(open(os.path.join(repo, rdir, 'manifest.json')))
    bs = [rd(f'{rdir}/{n}') for n in NAMES]; ob = [rd(f'{d}/{n}') for n in NAMES]
    P = [u8(b) for b in bs]; O = [u8(b) for b in ob]
    mh = {e['file']: e for e in man['files']}
    check(f'{k}: exactly frames 00..07; manifest sha256 match the files and original_sha256 match the original frames; repair tool hash pinned',
          found == NAMES and all(mh[n]['sha256'] == sha(b) and mh[n]['original_sha256'] == sha(o) for n, b, o in zip(NAMES, bs, ob)) and man['repair']['sha256'] == sha(rd(TOOL)))
    check(f'{k}: frame 00 byte copy of the original frame 00' + (' (= the accepted still)' if k == 'fit' else ''),
          bs[0] == ob[0] and (k != 'fit' or bs[0] == rd(STILL)), sha(bs[0]))
    before = [contact(o) for o in O]; after = [contact(p) for p in P]
    check(f'{k}: exact contact: every frame\'s (row, first x, last x, pixels) equals frame 00', all(c == after[0] for c in after),
          f'frame 00 {after[0]}; before (moving) {before[1:]}; after (moving) {after[1:]}')
    bot = after[0][0] + 1; top = bot - 10 - 14
    above = all(np.array_equal(P[i][:top], O[i][:top]) for i in range(8))
    rows_changed = sorted({int(y) for i in range(1, 8) for y in np.flatnonzero((P[i] != O[i]).any(axis=(1, 2)))})
    check(f'{k}: above the correction boundary (rows < {top}) every frame is byte-identical to the original; changes only in rows {top}..{shape[0] - 1}',
          above and (not rows_changed or rows_changed[0] >= top), f'changed rows {rows_changed[0] if rows_changed else "-"}..{rows_changed[-1] if rows_changed else "-"}; contact band rows >= {bot - 10}')
    sil = sum(int(((P[i][..., 3] > 8) != (O[i][..., 3] > 8)).sum()) for i in range(1, 8))
    if k == 'spec':
        bm = max(max(a[:band, :, 3].max(), a[-band:, :, 3].max(), a[:, :band, 3].max(), a[:, -band:, 3].max()) for a in P)
        canvas_ok = all(a.shape[:2] == shape for a in P) and bm == 0; det = f'760x900; 24 px band max alpha {bm}'
    else:
        bmf = lambda a: int(max(a[:band, :, 3].max(), a[-band:, :, 3].max(), a[:, :band, 3].max(), a[:, -band:, 3].max()))
        bmax = [bmf(a) for a in P]; bo = [bmf(a) for a in O]
        canvas_ok = all(a.shape[:2] == shape for a in P) and max(bmax) <= 8 and all(x <= max(y, bmax[0]) for x, y in zip(bmax, bo))
        det = f'689x848; 4 px band faint alpha max {bmax} (original {bo}; still {bmax[0]}), nothing visible (<= 8)'
    check(f'{k}: canvas and margin band kept ({det}); visible silhouette changes only inside the foot band ({sil} px across 7 frames)', canvas_ok)
    check(f'{k}: deterministic rebuild byte for byte', regen[k] == bs)
    st = [step(P[i], P[i + 1]) for i in range(7)]; so = [step(O[i], O[i + 1]) for i in range(7)]
    lp, lo = step(P[7], P[0]), step(O[7], O[0])
    check(f'{k}: loop continuity: each step within 0.5 of the original; loop 07 -> 00 no larger than the original + 0.5',
          all(abs(a - b) <= 0.5 for a, b in zip(st, so)) and lp <= lo + 0.5, f'steps {[round(x, 2) for x in st]} vs {[round(x, 2) for x in so]}; loop {lp:.2f} vs {lo:.2f}')
    R['sets'][k] = {'frames': {n: sha(b) for n, b in zip(NAMES, bs)}, 'contact_before': before, 'contact_after': after, 'boundary_row': top,
                    'silhouette_px_changed': sil, 'steps': st, 'steps_original': so, 'loop': lp, 'loop_original': lo}
tmp = tempfile.mkdtemp(prefix='trq_'); croot = os.path.join(tmp, 'c')
for p in ('scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'art/approved_baseline.json'):
    os.makedirs(os.path.dirname(os.path.join(croot, p)), exist_ok=True); open(os.path.join(croot, p), 'wb').write(git('show', f'{CHECKER}:{p}'))
cs = importlib.util.spec_from_file_location('cfc', os.path.join(croot, 'scripts/check_flagship_candidates.py')); CF = importlib.util.module_from_spec(cs); cs.loader.exec_module(CF)
R['checker_8a38a65'] = {}
for k in SETS:
    cwd = os.getcwd(); os.chdir(croot)
    with contextlib.redirect_stdout(io.StringIO()) as buf: rc = CF.run(os.path.join(repo, REP, k), 'dinoNursery')
    os.chdir(cwd)
    ok = [str(x) for x in rc['ok']]; fl = [str(x) for x in rc['fails']]
    R['checker_8a38a65'][k] = {'ok': ok, 'fails': fl, 'stdout': buf.getvalue()}
    if k == 'spec':
        check('unchanged checker 8a38a65 on the repaired spec folder: 8 pass, 0 fail', len([x for x in ok if 'baby_triceratops_happy' in x]) == 8 and not fl, f'ok {len(ok)}, fails {len(fl)}')
    else:
        check('unchanged checker 8a38a65 on the repaired fit folder: all 8 frames rejected by the 760x900 CSV rule (recorded; proposal only)',
              not ok and len([x for x in fl if 'baby_triceratops_happy' in x]) == 8, fl[0][:120] if fl else 'no fails')
R['result'] = 'pass' if not FAILS else 'see failed checks'; R['failed_checks'] = FAILS
json.dump(R, open(os.path.join(out, 'results.json'), 'w'), indent=1)
open(os.path.join(out, 'verify_output.txt'), 'w').write('\n'.join(lines) + '\n')
print('RESULT:', R['result'], f"({len(R['checks']) - len(FAILS)}/{len(R['checks'])} checks pass)")

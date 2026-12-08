#!/usr/bin/env python3
"""QA for the baby_triceratops_happy expression proposal (blink + tiny smile as separate face-only layers), read-only.

For each set (spec 760x900, fit 689x848): frames in art/review/proposals/baby_triceratops_happy_expression/<set>/, layers in
<set>_layers/:
  inventory: frames 00..07 and expr_01..07 exactly; every hash matches the set manifest;
  frame 00 byte-identical to the repaired set (ac487e3) and, for fit, to the accepted still;
  reversibility: frame i == repaired frame i + layer i (generator's 'over'), byte for byte; untouched pixels identical;
  alpha channel identical to the repaired frame in every frame (so canvas, margins and foot contact cannot change), and
  every layer pixel lies on fully opaque character pixels; exact contact rule re-checked;
  tracking: the shared mapping applied to the still reproduces each repaired frame byte for byte above the contact
  band (the layers use this mapping, so they move with the head);
  face-only layers: every layer pixel inside the warped face region (eye hulls + 10 px, smile corners r 16), itself inside
  the clip's untouched face radius (the T-rex QA's extra 'top 40 % of the character' line does not fit the
  triceratops, whose face sits below a tall frill; lowest layer row and area are reported);
  colours: lid pixels within 12 levels (mean) of the fur ring around them; lash/smile pixels use the sampled brow/mouth
  colours; no new pixel outside the accepted still's colour range (the established colours);
  deterministic rebuild; loop continuity (frame steps and 07 -> 00 vs the repaired set);
plus the unchanged checker 8a38a65 on both folders (fit-size rejection recorded). The original qa_happy.py is run
separately on the two proposal sets for the 14 adaptive layouts. Usage: python3 verify_expression.py <repo> <out_dir>"""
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
from scipy import ndimage as nd

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
BASE, CHECKER = 'ac487e364f36b851735d484862e77c0d386ea8f3', '8a38a65'
STILL = 'PoopMachine/Art/Objects/obj_baby_triceratops.png'; GEN = os.path.join(repo, 'art/review/qa/dinoTrikeHappyExpression/make_trike_expression.py')
PROP = 'art/review/proposals/baby_triceratops_happy_expression'
REPAIRED = {'spec': 'art/review/proposals/baby_triceratops_happy_exact_contact/spec', 'fit': 'art/review/proposals/baby_triceratops_happy_exact_contact/fit'}
sha = lambda b: hashlib.sha256(b).hexdigest(); git = lambda *a: subprocess.check_output(['git', '-C', repo, *a])
u8 = lambda b: np.asarray(Image.open(io.BytesIO(b)).convert('RGBA'))
lines, R, FAILS = [], {'scope': 'offline image/static QA; review-only proposal, nothing adopted; no build or device'}, []
def say(s=''): print(s); lines.append(s)
def check(name, ok, detail=None):
    R.setdefault('checks', {})[name] = {'pass': bool(ok), **({'detail': detail} if detail is not None else {})}
    if not ok: FAILS.append(name)
    say(f"{'PASS' if ok else 'FAIL'}  {name}" + (f'  {detail}' if detail is not None else ''))
def contact(a):
    vis = a[..., 3] > 8; bot = int(np.nonzero(vis.any(axis=1))[0].max()); xs = np.nonzero(vis[bot])[0]
    return bot, int(xs.min()), int(xs.max()), int(len(xs))
def step(a, b):
    m = (a[..., 3] >= 240) & (b[..., 3] >= 240); return float(np.abs(a.astype(int) - b.astype(int))[..., :3][m].mean())

refs = git('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin').decode().split()
other = sorted({f'{r}: {p}' for r in refs for p in git('ls-tree', '-r', '--name-only', r).decode().split()
                if 'tri' in p.lower() and 'cera' in p.lower() and any(k in p for k in ('blink', 'smile', 'xpression', 'expr_')) or 'TrikeHappyExpression' in p})
R['inventory_other_branches'] = other
check('inventory: no other triceratops blink/smile/expression work on any remote branch', not other, f'{len(refs)} branches scanned')
still_b = open(os.path.join(repo, STILL), 'rb').read()
check('accepted production still unchanged', still_b == git('show', f'{BASE}:{STILL}'), sha(still_b))
gspec = importlib.util.spec_from_file_location('mx', GEN)
regen = {}
with tempfile.TemporaryDirectory() as t:
    for k in REPAIRED:
        o = os.path.join(t, k); subprocess.check_output([sys.executable, GEN, repo, k, o])
        regen[k] = {**{f: open(os.path.join(o, f), 'rb').read() for f in [f'baby_triceratops_happy_{i:02d}.png' for i in range(8)]},
                    **{f'layers/expr_{i:02d}.png': open(os.path.join(o + '_layers', f'expr_{i:02d}.png'), 'rb').read() for i in range(1, 8)}}
R['sets'] = {}
for k, rep in REPAIRED.items():
    say(f'-- {k} set')
    sys.argv = [GEN, repo, k, '/dev/null']
    MX = importlib.util.module_from_spec(gspec); gspec.loader.exec_module(MX)          # helpers for this mode
    d = os.path.join(repo, PROP, k)
    names = [f'baby_triceratops_happy_{i:02d}.png' for i in range(8)]; lnames = [f'layers/expr_{i:02d}.png' for i in range(1, 8)]
    dl = d + '_layers'
    found = sorted([f for f in os.listdir(d) if f.endswith('.png')] + [f'layers/{f}' for f in os.listdir(dl) if f.endswith('.png')])
    man = {f['file']: f['sha256'] for f in json.load(open(os.path.join(d, 'manifest.json')))['files']}
    man.update({f"layers/{f['file']}": f['sha256'] for f in json.load(open(os.path.join(dl, 'manifest.json')))['files']})
    fb = {f: open(os.path.join(d if not f.startswith('layers/') else dl, f.split('/')[-1]), 'rb').read() for f in names + lnames}
    base_b = [git('show', f'{BASE}:{rep}/{n}') for n in names]
    check(f'{k}: exactly frames 00..07 + {k}_layers/expr_01..07; every SHA-256 matches its manifest', found == sorted(names + lnames) and all(man.get(f) == sha(b) for f, b in fb.items()))
    check(f'{k}: frame 00 byte-identical to the repaired set (ac487e3)' + (' and to the accepted still' if k == 'fit' else ''),
          fb[names[0]] == base_b[0] and (k != 'fit' or fb[names[0]] == still_b), sha(fb[names[0]]))
    P = [u8(fb[n]) for n in names]; B = [u8(b) for b in base_b]; L = [None] + [u8(fb[n]) for n in lnames]
    rev = all(np.array_equal(MX.composite(B[i], L[i]), P[i]) for i in range(1, 8))
    untouched = all(np.array_equal(P[i][L[i][..., 3] == 0], B[i][L[i][..., 3] == 0]) for i in range(1, 8))
    check(f'{k}: reversible: frame = repaired frame + its layer, byte for byte; pixels the layer does not touch are identical', rev and untouched)
    alpha_same = all(np.array_equal(P[i][..., 3], B[i][..., 3]) for i in range(8))
    on_opaque = all(((L[i][..., 3] == 0) | (B[i][..., 3] == 255)).all() for i in range(1, 8))
    c = [contact(p) for p in P]
    check(f'{k}: alpha channel identical to the repaired frames (canvas, margins, contact unchanged); layers only on opaque pixels; exact contact',
          alpha_same and on_opaque and all(x == c[0] for x in c), f'contact row {c[0][0]} span {c[0][1]}..{c[0][2]} px {c[0][3]}')
    sy_, sx_, W, H = MX.maps(1)
    S = np.asarray(Image.open(os.path.join(repo, STILL)).convert('RGBA')).astype(np.float64)
    bot = c[0][0] + 1; limit = bot - 10 - 14 - 1
    track = all(np.array_equal(MX.warp(S, i)[:limit], B[i][:limit]) for i in range(1, 8))
    check(f'{k}: tracking: the shared mapping applied to the still reproduces every repaired frame above the contact band (rows < {limit})', track)
    char = B[0][..., 3] > 8; ys = np.nonzero(char.any(axis=1))[0]; top40 = ys.min() + 0.4 * (ys.max() - ys.min())
    # face region in still coordinates: eye hulls + 10 px, smile-corner discs r 16; warped into each frame with the clip mapping
    F = np.zeros(S.shape[:2], bool)
    for em in MX.eyes.values(): F |= nd.binary_dilation(em, iterations=10)
    for x_, y_, _ in MX.MOUTH_CORNERS: F |= np.hypot(MX.xx - x_, MX.yy - y_) <= 16
    Fimg = np.zeros(S.shape); Fimg[F] = (255, 255, 255, 255)
    inside_face = []
    for i in range(1, 8):
        fm = nd.binary_dilation(MX.warp(Fimg, i)[..., 3] > 0, iterations=1)                # 1 px resampling tolerance
        inside_face.append(int(((L[i][..., 3] > 0) & ~fm).sum()))
    conf = [(int(np.nonzero((L[i][..., 3] > 0).any(axis=1))[0].max()), round(100 * float((L[i][..., 3] > 0).sum()) / char.sum(), 2)) for i in range(1, 8)]
    inside_r = float(np.hypot(*(np.argwhere(F)[:, ::-1] - np.array(MX.MT.HEAD)).T).max())
    check(f'{k}: face-only layers: every layer pixel inside the warped face region (eye hulls + 10 px, smile corners r 16), which lies inside the clip\'s untouched face radius ({MX.MT.FACE_R:.0f} px; region max {inside_r:.0f} px)',
          all(n_ == 0 for n_ in inside_face) and inside_r < MX.MT.FACE_R,
          f'pixels outside the face region per frame {inside_face}; (lowest layer row, % of character) {conf}; top-40 % row {top40:.0f}')
    # colour: lid pixels vs fur ring
    diffs = []
    for i in range(1, 8):
        lid = (L[i][..., 3] == 255) & (np.abs(L[i][..., :3].astype(int) - MX.LASH_RGB).sum(-1) > 60) & (np.abs(L[i][..., :3].astype(int) - MX.MOUTH_RGB).sum(-1) > 60)
        if lid.sum() < 50: continue
        ring = nd.binary_dilation(lid, iterations=8) & ~nd.binary_dilation(L[i][..., 3] > 0, iterations=2) & (P[i][..., 3] == 255) & (P[i][..., 0] > 200) & (P[i][..., 1] > 140) & (P[i][..., 2] < 130) & (P[i][..., 0].astype(int) - P[i][..., 2] > 110)
        diffs.append(round(float(np.abs(P[i][..., :3][lid].mean(0) - P[i][..., :3][ring].mean(0)).mean()), 2))
    rng = (S[..., :3][S[..., 3] == 255].min(0), S[..., :3][S[..., 3] == 255].max(0))           # the accepted still's colours
    in_range = all(((P[i][..., :3][L[i][..., 3] > 0] >= rng[0]) & (P[i][..., :3][L[i][..., 3] > 0] <= rng[1])).all() for i in range(1, 8))
    check(f'{k}: colours: eyelids within 12 levels (mean) of the surrounding fur; all new pixels inside the accepted still\'s colour range',
          diffs and max(diffs) <= 12 and in_range, f'lid vs ring mean diff per blink frame {diffs}; lash rgb {MX.LASH_RGB.round(1).tolist()}, smile rgb {MX.MOUTH_RGB.round(1).tolist()}')
    check(f'{k}: deterministic rebuild byte for byte (frames and layers)', all(regen[k][f] == fb[f] for f in fb))
    st = [step(P[i], P[i + 1]) for i in range(7)]; st0 = [step(B[i], B[i + 1]) for i in range(7)]
    lp, lp0 = step(P[7], P[0]), step(B[7], B[0])
    check(f'{k}: loop continuity: largest step within repaired max + 2.0; loop 07 -> 00 within repaired loop + 0.5 (no pose reset)',
          max(st) <= max(st0) + 2.0 and lp <= lp0 + 0.5, f'steps {[round(x, 2) for x in st]} vs {[round(x, 2) for x in st0]}; loop {lp:.2f} vs {lp0:.2f}')
    R['sets'][k] = {'frames': {n: sha(fb[n]) for n in names}, 'layers': {n: sha(fb[n]) for n in lnames}, 'contact': c[0], 'layer_extent': conf,
                    'lid_ring_diff': diffs, 'steps': st, 'loop': lp, 'steps_repaired': st0, 'loop_repaired': lp0}
# unchanged checker
tmp = tempfile.mkdtemp(prefix='tcx_'); croot = os.path.join(tmp, 'c')
for p in ('scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'art/approved_baseline.json'):
    os.makedirs(os.path.dirname(os.path.join(croot, p)), exist_ok=True); open(os.path.join(croot, p), 'wb').write(git('show', f'{CHECKER}:{p}'))
cs = importlib.util.spec_from_file_location('cfc', os.path.join(croot, 'scripts/check_flagship_candidates.py')); CF = importlib.util.module_from_spec(cs); cs.loader.exec_module(CF)
R['checker_8a38a65'] = {}
for k in REPAIRED:
    cwd = os.getcwd(); os.chdir(croot)
    with contextlib.redirect_stdout(io.StringIO()) as buf: rc = CF.run(os.path.join(repo, PROP, k), 'dinoNursery')
    os.chdir(cwd)
    R['checker_8a38a65'][k] = {'ok': [str(x) for x in rc['ok']], 'fails': [str(x) for x in rc['fails']], 'notes': [str(x) for x in rc.get('notes', [])], 'stdout': buf.getvalue()}
    okn = [x for x in R['checker_8a38a65'][k]['ok'] if 'baby_triceratops_happy' in x]; fl = R['checker_8a38a65'][k]['fails']
    if k == 'spec':
        check('unchanged checker 8a38a65 on the spec proposal folder: baby_triceratops_happy_00..07 8 pass, 0 fail', len(okn) == 8 and not fl, f"ok {len(rc['ok'])}, fails {len(fl)}")
    else:
        check('unchanged checker 8a38a65 on the fit proposal folder: all 8 frames rejected by the 760x900 CSV rule (recorded; proposal only)',
              not okn and len([x for x in fl if 'baby_triceratops_happy' in x]) == 8, fl[0][:120] if fl else 'no fails')
say('NOTE  <set>_layers/expr_01..07.png are not checker files (their names are not in flagship_assets.csv and the checker is not run on those folders): UNVALIDATED by the checker, validated only by this QA')
R['result'] = 'pass' if not FAILS else 'see failed checks'; R['failed_checks'] = FAILS
json.dump(R, open(os.path.join(out, 'results.json'), 'w'), indent=1, default=lambda x: x.tolist() if hasattr(x, 'tolist') else str(x))
open(os.path.join(out, 'verify_output.txt'), 'w').write('\n'.join(lines) + '\n')
print('RESULT:', R['result'], f"({len(R['checks']) - len(FAILS)}/{len(R['checks'])} checks pass)")

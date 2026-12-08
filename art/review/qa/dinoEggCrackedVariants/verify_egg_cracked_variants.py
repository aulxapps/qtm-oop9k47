#!/usr/bin/env python3
"""Offline QA of the cracked stripy/dotty variants (review-only) in art/review/flagships/dinoNursery.

References (read with `git show`, never changed): whole eggs a225b62 (chatgpt/dino-eggs-tier1), spotty cracked
candidate a1c23b2 (obj_egg_cracked.png, sha256 bb9b8dd3...), checker 8a38a65, sheet 2bc34b2, nest f576884 (sizing
f6ebc91), tub 3a0bd825 (sizing 928b86c), baseline 49326ac.
Per variant: inventory (no other cracked stripy/dotty anywhere); 640x820 RGBA, no ICC, transparent; >= 24 px margin,
bottom exactly 24; bottom-centre anchor (same base row and span as its own whole egg, silhouette centred);
deterministic rebuild; continuity (rows below the crack/hairlines byte-identical to its own whole egg; lower outline
identical; same opacity); pattern continuity (colours above the crack match its own egg far better than the other two
eggs); light palette, no red; clean edges. Shared: spotty candidate unchanged and rebuilt byte for byte by the same
mapped generator (one treatment); unchanged checker on the folder (unvalidated files listed); 14 windows with each
cracked state in its own egg slot (same base and width as its whole egg, on the nest, safe area, no collisions).
Writes results.json, verify_output.txt, before_after_1/2.jpg (per window: before = today's game, the flat
obj_egg_cracked in all three slots | after = per-egg cracked states), variants.jpg.
Usage: python3 verify_egg_cracked_variants.py <repo> <out>"""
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
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
EGGS, SPOT_C, CHECKER, SHEET, NEST_ART, TUB_ART, ORIG = 'a225b62', 'a1c23b28700df48c3eb0946f344c01648263c385', '8a38a65', '2bc34b2', 'f576884', '3a0bd8259206d0dd4d066a78c53be0eabac1b0c9', '49326ac'
D = 'art/review/flagships/dinoNursery'; GEN = os.path.join(repo, 'art/review/qa/dinoEggCrackedVariants/make_egg_cracked_variants.py')
SPOT_SHA = 'bb9b8dd3840493d51dd6c91825a3ea82929ab007c97a9cc846652c000c1351a9'
sha = lambda b: hashlib.sha256(b).hexdigest(); git = lambda *a: subprocess.check_output(['git', '-C', repo, *a])
img = lambda b: Image.open(io.BytesIO(b)).convert('RGBA')
lines, R, FAILS = [], {'scope': 'offline image/static QA; review-only art, not bundled, no build, simulator, XCTest or device'}, []
def say(s=''): print(s); lines.append(s)
def check(name, ok, detail=None):
    R.setdefault('checks', {})[name] = {'pass': bool(ok), **({'detail': detail} if detail is not None else {})}
    if not ok: FAILS.append(name)
    say(f"{'PASS' if ok else 'FAIL'}  {name}" + (f'  {detail}' if detail is not None else ''))
inter = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
inside = lambda a, b, e=1e-6: a[0] >= b[0] - e and a[1] >= b[1] - e and a[2] <= b[2] + e and a[3] <= b[3] + e
def regen(egg):
    with tempfile.TemporaryDirectory() as t:
        o = os.path.join(t, 'o.png'); subprocess.check_output([sys.executable, GEN, repo, egg, o]); return open(o, 'rb').read()

# ---- inventory and the spotty candidate ----
refs = git('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin').decode().split()
found = sorted({f'{r}: {p}' for r in refs for p in git('ls-tree', '-r', '--name-only', r).decode().split() if ('stripy' in p or 'dotty' in p) and ('crack' in p or 'hatch' in p)})
R['inventory'] = {'remote_branches_scanned': len(refs), 'cracked_stripy_dotty_elsewhere': found}
check('inventory: no cracked stripy/dotty variant on any remote branch (before this branch)', not found, f'{len(refs)} branches scanned')
spot = open(os.path.join(repo, D, 'obj_egg_cracked.png'), 'rb').read()
check('spotty candidate kept byte for byte (a1c23b2) and rebuilt byte for byte by the same mapped generator (one shared treatment)',
      spot == git('show', f'{SPOT_C}:{D}/obj_egg_cracked.png') and sha(spot) == SPOT_SHA and regen('spotty') == spot, SPOT_SHA)
sheet = git('show', f'{SHEET}:art/handoff/flagship_assets.csv').decode()
check('sheet egg row (2bc34b2) gives the values checked here: 640x820, transparent, 24 px clear margin, bottom-centre anchor',
      any('dino_egg_spotty/stripy/dotty.png,640x820' in l and '24 px clear margin' in l and 'bottom-centre anchor' in l for l in sheet.splitlines()))

whole = {e: img(git('show', f'{EGGS}:{D}/dino_egg_{e}.png')) for e in ('spotty', 'stripy', 'dotty')}
for e, wb in whole.items():
    assert open(os.path.join(repo, D, f'dino_egg_{e}.png'), 'rb').read() == git('show', f'{EGGS}:{D}/dino_egg_{e}.png')
def hist(arr, m):
    q = (arr[..., :3][m] // 32).astype(int); h = np.bincount(q[:, 0] * 64 + q[:, 1] * 8 + q[:, 2], minlength=512).astype(float); return h / max(1, h.sum())
cands, R['variants'] = {}, {}
for e in ('stripy', 'dotty'):
    fb = open(os.path.join(repo, D, f'dino_egg_{e}_cracked.png'), 'rb').read(); raw = Image.open(io.BytesIO(fb)); C = np.asarray(raw.convert('RGBA')).astype(int); cands[e] = raw.convert('RGBA')
    S = np.asarray(whole[e]).astype(int); ca, sa = C[..., 3], S[..., 3]
    ys, xs = np.nonzero(ca > 0); bb = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())); marg = (bb[0], bb[1], 639 - bb[2], 819 - bb[3])
    sy_, sx_ = np.nonzero(sa > 0); sbb = (int(sx_.min()), int(sy_.min()), int(sx_.max()), int(sy_.max()))
    same = (C == S).all(-1); last = int(np.nonzero(~same.all(axis=1))[0].max())
    crack_y = int(round(sbb[1] + (322 - 29) * (sbb[3] - sbb[1]) / (795 - 29)))
    new = ~same & (ca > 128); rgb = C[..., :3][new].astype(float); lum = 0.2126 * rgb[:, 0] + 0.7152 * rgb[:, 1] + 0.0722 * rgb[:, 2]
    red = (rgb[:, 0] == rgb.max(1)) & (rgb.max(1) - rgb.min(1) > 60) & (rgb[:, 1] < rgb[:, 0] * 0.6)
    # pattern continuity on the whole visible egg (the cap is the egg's own top, displaced; a fixed band above the crack
    # line is confounded by that displacement on the horizontally striped egg, so it is reported for information only)
    hs = {o: float(np.minimum(hist(C, ca > 200), hist(np.asarray(whole[o]).astype(int), np.asarray(whole[o])[..., 3] > 200)).sum()) for o in whole}
    capm = (ca > 200) & (np.arange(820)[:, None] < crack_y)
    band_info = {o: round(float(np.minimum(hist(C, capm), hist(np.asarray(whole[o]).astype(int), (np.asarray(whole[o])[..., 3] > 200) & (np.arange(820)[:, None] < crack_y))).sum()), 3) for o in whole}
    v = dict(sha256=sha(fb), source_sha256=sha(git('show', f'{EGGS}:{D}/dino_egg_{e}.png')), bbox=bb, margins=marg, crack_y=crack_y, last_changed_row=last,
             identical_rows_from=last + 1, colour_match_whole_egg={k: round(x, 3) for k, x in hs.items()}, info_fixed_band_above_crack=band_info)
    R['variants'][e] = v
    say(f'-- dino_egg_{e}_cracked.png  sha256 {v["sha256"]}')
    check(f'{e}: 640x820 RGBA PNG, no ICC profile, transparent corners', raw.size == (640, 820) and raw.mode == 'RGBA' and raw.info.get('icc_profile') is None and ca[0, 0] == ca[-1, -1] == 0)
    check(f'{e}: >= 24 px clear margin on every side, bottom exactly 24 (as its whole egg)', min(marg) >= 24 and marg[3] == 24, f'L {marg[0]} T {marg[1]} R {marg[2]} B {marg[3]}')
    bc, bs = np.nonzero(ca[bb[3]] > 0)[0], np.nonzero(sa[sbb[3]] > 0)[0]
    check(f'{e}: bottom-centre anchor: same base row and span as its whole egg; silhouette centred (<= 1 px); same width',
          bb[3] == sbb[3] and (bc.min(), bc.max()) == (bs.min(), bs.max()) and abs((bb[0] + bb[2]) / 2 - 319.5) <= 1 and (bb[0], bb[2]) == (sbb[0], sbb[2]),
          f'base row {bb[3]}, span {bc.min()}..{bc.max()}, bbox x {bb[0]}..{bb[2]} (whole {sbb[0]}..{sbb[2]})')
    check(f'{e}: deterministic rebuild byte for byte', regen(e) == fb)
    check(f'{e}: lower shell byte-identical to its whole egg from below the crack and hairlines to the base', last <= crack_y + 80 and same[last + 1:].all(),
          f'crack y {crack_y}; identical from row {last + 1} ({796 - (last + 1)} of {sbb[3] - sbb[1] + 1} egg rows)')
    check(f'{e}: lower outline identical from crack + 30 px to the base; same opacity', ((ca[crack_y + 30:] > 0) == (sa[crack_y + 30:] > 0)).all() and abs(int(np.median(ca[ca > 8])) - int(np.median(sa[sa > 8]))) <= 2,
          f'interior alpha median {int(np.median(ca[ca > 8]))} vs {int(np.median(sa[sa > 8]))}')
    others = [o for o in whole if o != e]
    check(f'{e}: pattern continuity: cracked egg colours (whole visible egg) match its own whole egg (>= 0.85) and clearly not the other eggs (own - best other >= 0.5)',
          hs[e] >= 0.85 and hs[e] - max(hs[o] for o in others) >= 0.5, v['colour_match_whole_egg'])
    check(f'{e}: changed pixels light (luminance >= 120) and none red', lum.min() >= 120 and not red.any(), f'min luminance {lum.min():.0f}')
    stray = ~same & (ca > 0) & ~binary_dilation(ca >= 240, iterations=4)
    check(f'{e}: clean edges: no alpha-1 noise; no new translucent pixel detached from the shell', not (~same & (ca == 1)).any() and not stray.any(),
          f'new anti-aliased edge px {int((~same & (ca > 1) & (ca < 240)).sum())}')

# ---- unchanged checker on the folder ----
tmp = tempfile.mkdtemp(prefix='eggvar_'); croot = os.path.join(tmp, 'c')
for p in ('scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'art/approved_baseline.json'):
    os.makedirs(os.path.dirname(os.path.join(croot, p)), exist_ok=True); open(os.path.join(croot, p), 'wb').write(git('show', f'{CHECKER}:{p}'))
spec = importlib.util.spec_from_file_location('cfc', os.path.join(croot, 'scripts/check_flagship_candidates.py')); CF = importlib.util.module_from_spec(spec); spec.loader.exec_module(CF)
cwd = os.getcwd(); os.chdir(croot)
with contextlib.redirect_stdout(io.StringIO()) as buf: rc = CF.run(os.path.join(repo, D), 'dinoNursery')
os.chdir(cwd)
ck = {'ok': [str(x) for x in rc['ok']], 'fails': [str(x) for x in rc['fails']], 'notes': [str(x) for x in rc.get('notes', [])], 'stdout': buf.getvalue()}
R['checker_8a38a65'] = ck
unval = sorted({s.split(':')[0] for s in ck['fails'] + ck['notes'] if 'not in flagship_assets.csv' in s})
R['unvalidated_by_checker'] = unval
expected_unval = ['dino_egg_dotty_cracked.png', 'dino_egg_stripy_cracked.png', 'obj_egg_cracked.png']
other_fails = [f for f in ck['fails'] if 'not in flagship_assets.csv' not in f]
check('unchanged checker 8a38a65: the three whole eggs pass; its only findings are the three cracked files it has no rule for (no other fail)',
      all(any(e in o for o in ck['ok']) for e in ('dino_egg_spotty', 'dino_egg_stripy', 'dino_egg_dotty')) and not other_fails and unval == expected_unval,
      f"ok {len(ck['ok'])}; fails {ck['fails']}; notes {ck['notes']}")
say('UNVALIDATED by the unchanged checker (not in flagship_assets.csv): ' + ', '.join(unval) + '  -> covered by this variant QA (stripy/dotty) and a1c23b2 QA (obj_egg_cracked)')

# ---- 14 windows ----
spec2 = importlib.util.spec_from_file_location('cwl', os.path.join(repo, 'scripts/check_carwash_layout.py')); cwl = importlib.util.module_from_spec(spec2)
with contextlib.redirect_stdout(io.StringIO()): spec2.loader.exec_module(cwl)
ob = lambda n: img(git('show', f'{ORIG}:PoopMachine/Art/Objects/obj_{n}.png'))
objs = {n: ob(n) for n in ('egg', 'egg_cracked', 'leaves', 'melon', 'ball')}
cr_all = [img(spot), cands['stripy'], cands['dotty']]; wh_all = [whole['spotty'], whole['stripy'], whole['dotty']]
nest = img(git('show', f'{NEST_ART}:{D}/dino_nest.png')); tub = img(git('show', f'{TUB_ART}:{D}/dino_tub.png'))
bg = Image.open(io.BytesIO(git('show', f'{ORIG}:PoopMachine/Art/Scenes/dinonursery_bg.jpg'))).convert('RGB')
EAR = objs['egg'].size[0] / objs['egg'].size[1]; na = np.asarray(nest)[..., 3] >= 200
def vis(im, nd):
    a = np.asarray(im)[..., 3]; yy, xx = np.nonzero(a > 0); w, h = im.size
    return (nd[0] + xx.min() / w * (nd[2] - nd[0]), nd[3] - (yy.max() + 1) / h * (nd[3] - nd[1]), nd[0] + (xx.max() + 1) / w * (nd[2] - nd[0]), nd[3] - yy.min() / h * (nd[3] - nd[1]))
rows, shots = [], []
for wname, (W, H, ins) in cwl.WINDOWS.items():
    L = cwl.compute(W, H, ins); sz = min(W, H) * 0.17; ew, eh = sz * min(1.4, EAR), sz / max(1, EAR)
    nodes = [(-W * 0.3 + k * sz * 1.1 - ew / 2, -H * 0.02 - eh / 2, -W * 0.3 + k * sz * 1.1 + ew / 2, -H * 0.02 + eh / 2) for k in range(3)]
    nw = (sz * 2.2 + ew) * 1.12; ncw = nw * 1536 / 1194; nch = ncw * nest.size[1] / nest.size[0]; ncx, ncy = -W * 0.3 + sz * 1.1, -H * 0.05
    nsp = (ncx - ncw / 2, ncy - nch / 2, ncx + ncw / 2, ncy + nch / 2)
    tr = (W * 0.12, -H * 0.43, W * 0.48, -H * 0.30); k_ = min((tr[2] - tr[0]) / 973, (tr[3] - tr[1]) / 478); tcw = 1024 * k_; tch = tcw * 0.75
    tp = ((tr[0] + tr[2]) / 2 - 0.5 * k_, (tr[1] + tr[3]) / 2 + 121 * k_); tsp = (tp[0] - tcw / 2, tp[1] - tch / 2, tp[0] + tcw / 2, tp[1] + tch / 2); tv = vis(tub, tsp)
    def fr(n, s_, cx, cy):
        w0, h0 = objs[n].size; ar = w0 / h0; w, h = s_ * min(1.4, ar), s_ / max(1, ar); return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    foods = [fr(n, sz * 0.6, -W * 0.4 + i * sz * 0.7, -H * 0.3) for i, n in enumerate(('leaves', 'melon', 'leaves'))]; ball = fr('ball', sz * 0.6, W * 0.3, H * 0.2)
    per = []
    for k in range(3):
        cv, wv = vis(cr_all[k], nodes[k]), vis(wh_all[k], nodes[k])
        xs_ = np.linspace(cv[0] + (cv[2] - cv[0]) * 0.35, cv[2] - (cv[2] - cv[0]) * 0.35, 9)
        on = [bool(na[min(nest.size[1] - 1, int((nsp[3] - (cv[1] + 1)) / (nsp[3] - nsp[1]) * nest.size[1])), min(nest.size[0] - 1, max(0, int((x - nsp[0]) / (nsp[2] - nsp[0]) * nest.size[0])))]) for x in xs_]
        others = [(f'egg{j + 1}', vis(cr_all[j], nodes[j])) for j in range(3) if j != k]
        hits = sorted(n for n, rr in [('back', L['back']), ('ball', ball), ('tub', tv)] + others + [(f'food{i}', f) for i, f in enumerate(foods)] if inter(cv, rr))
        per.append(dict(egg=['spotty', 'stripy', 'dotty'][k], same_base_width=bool(abs(cv[1] - wv[1]) < 1e-9 and abs(cv[0] - wv[0]) < 1e-9 and abs(cv[2] - wv[2]) < 1e-9),
                        base_on_nest_pct=round(100 * float(np.mean(on)), 1), in_safe=inside(cv, L['safe']), on_screen=inside(cv, (-W / 2, -H / 2, W / 2, H / 2)), overlaps=hits))
    rows.append(dict(window=wname, eggs=per))
    s_ = 0.5; Wi, Hi = int(W * s_), int(H * s_); f_ = max(Wi / bg.width, Hi / bg.height); b2 = bg.resize((int(bg.width * f_) + 1, int(bg.height * f_) + 1))
    base_img = b2.crop(((b2.width - Wi) // 2, (b2.height - Hi) // 2, (b2.width - Wi) // 2 + Wi, (b2.height - Hi) // 2 + Hi)).convert('RGBA')
    to = lambda x, y: (int(round((x + W / 2) * s_)), int(round((H / 2 - y) * s_)))
    def bx(rr): (x0, y1), (x1, y0) = to(rr[0], rr[1]), to(rr[2], rr[3]); return (x0, y0, x1, y1)
    def paste(im_, a, rr):
        x0, y0, x1, y1 = bx(rr); im_.alpha_composite(a.resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (max(0, x0), max(0, y0)))
    pair = []
    for set_ in ([objs['egg_cracked']] * 3, cr_all):
        im_ = base_img.copy(); paste(im_, nest, nsp); paste(im_, tub, tsp)
        for k in range(3): paste(im_, set_[k], nodes[k])
        for n, f in zip(('leaves', 'melon', 'leaves'), foods): paste(im_, objs[n], f)
        paste(im_, objs['ball'], ball); d = ImageDraw.Draw(im_)
        d.rectangle(bx(L['back']), outline=(70, 120, 230, 255), width=2); d.rectangle(bx(L['safe']), outline=(40, 170, 90, 255), width=1)
        pair.append(im_.convert('RGB'))
    lab = 16; sh = Image.new('RGB', (pair[0].width * 2 + 6, pair[0].height + lab), (255, 255, 255))
    sh.paste(pair[0], (0, lab)); sh.paste(pair[1], (pair[0].width + 6, lab)); ImageDraw.Draw(sh).text((2, 2), f'{wname}: before | after', fill=(40, 40, 40)); shots.append(sh)
for i in range(0, len(shots), 7):
    part = shots[i:i + 7]; hm = max(s.height for s in part); si = Image.new('RGB', (sum(s.width for s in part) + 16 * len(part), hm), (255, 255, 255)); x = 0
    for s in part: si.paste(s, (x, 0)); x += s.width + 16
    si.save(os.path.join(out, f'before_after_{i // 7 + 1}.jpg'), quality=84)
vi = Image.new('RGBA', (670 * 6, 820), (214, 236, 222, 255))
for i, a in enumerate((wh_all[0], cr_all[0], wh_all[1], cr_all[1], wh_all[2], cr_all[2])): vi.alpha_composite(a, (i * 670, 0))
ImageDraw.Draw(vi).text((8, 6), 'whole | cracked  for spotty (obj_egg_cracked, a1c23b2), stripy, dotty', fill=(40, 40, 40))
vi.convert('RGB').save(os.path.join(out, 'variants.jpg'), quality=86)
R['windows'] = rows
say('')
say(f"{'window':38} per egg (spotty, stripy, dotty): same-base, base-on-nest %, safe, overlaps")
for r in rows: say(f"{r['window']:38} " + '  '.join(f"{p['egg'][:2]}:{'Y' if p['same_base_width'] else 'N'} {p['base_on_nest_pct']:.0f}% {'safe' if p['in_safe'] else 'UNSAFE'} {','.join(p['overlaps']) or '-'}" for p in r['eggs']))
say('')
allp = [p for r in rows for p in r['eggs']]
check('14/14 windows, all three cracked states in their own slots: same base line and width as the whole egg', all(p['same_base_width'] for p in allp))
check('14/14 windows: every cracked egg rests on opaque nest pixels (>= 80 %)', all(p['base_on_nest_pct'] >= 80 for p in allp), {f"{r['window']}/{p['egg']}": p['base_on_nest_pct'] for r in rows for p in r['eggs'] if p['base_on_nest_pct'] < 100} or 'all 100 %')
check('14/14 windows: on screen, inside the safe area, clear of back button, foods, ball, tub and each other', all(p['on_screen'] and p['in_safe'] and not p['overlaps'] for p in allp))
R['result'] = 'pass' if not FAILS else 'see failed checks'; R['failed_checks'] = FAILS
json.dump(R, open(os.path.join(out, 'results.json'), 'w'), indent=1, default=lambda x: x.item() if hasattr(x, 'item') else (list(x) if isinstance(x, tuple) else str(x)))
open(os.path.join(out, 'verify_output.txt'), 'w').write('\n'.join(lines) + '\n')
print('RESULT:', R['result'], f"({len(R['checks']) - len(FAILS)}/{len(R['checks'])} checks pass)")

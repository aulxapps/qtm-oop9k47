#!/usr/bin/env python3
"""Offline QA of the premium cracked-egg candidate art/review/flagships/dinoNursery/obj_egg_cracked.png.

References (read with `git show`, never changed):
  eggs      a225b62  chatgpt/dino-eggs-tier1: dino_egg_spotty/stripy/dotty.png (premium whole state; the counterpart)
  checker   8a38a65  flagship candidate checker (unchanged, run read-only from a temp folder)
  sheet     2bc34b2  art/handoff/flagship_assets.csv (exact flagship hand-off spec)
  nest      f576884 / f6ebc91 (art / canvas-aware sizing), tub 3a0bd825 / 928b86c (art / aspect-fit), baseline 49326ac
Checks: inventory (one version of the flat pair on every branch; no premium cracked state elsewhere); the sheet's row
values (640x820 sRGB RGBA, >= 24 px clear margin, bottom-centre anchor, base row equal to the counterpart);
determinism (the generator reproduces the file byte for byte); continuity with the counterpart (lower shell pixels
identical outside the crack band and hairlines; identical silhouette below the crack; same base and anchor);
palette (new pixels light: no black, dark blue, dark grey, dark brown or red); clean edges; the unchanged checker on
the folder; 14 adaptive windows with the game's egg sizing: the cracked state shown in place of an egg keeps that egg's
footprint, sits on the nest, inside the safe area and clear of the back button, foods, ball, tub and the other eggs.
Writes results.json, verify_output.txt, before_after_1/2.jpg (per window: before = today's bundled flat
obj_egg_cracked in the first egg slot | after = this candidate), pair.jpg. Usage: python3 verify_egg_cracked.py <repo> <out>"""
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

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
EGGS, CHECKER, SHEET, NEST_ART, TUB_ART, ORIG = 'a225b62', '8a38a65', '2bc34b2', 'f576884', '3a0bd8259206d0dd4d066a78c53be0eabac1b0c9', '49326ac'
D = 'art/review/flagships/dinoNursery'; Q = os.path.join(repo, 'art/review/qa/dinoEggCracked')
sha = lambda b: hashlib.sha256(b).hexdigest()
git = lambda *a: subprocess.check_output(['git', '-C', repo, *a])
lines, R, FAILS = [], {'scope': 'offline image/static QA; review-only art, not bundled, no build, simulator, XCTest or device'}, []
def say(s=''): print(s); lines.append(s)
def check(name, ok, detail=None):
    R.setdefault('checks', {})[name] = {'pass': bool(ok), **({'detail': detail} if detail is not None else {})}
    if not ok: FAILS.append(name)
    say(f"{'PASS' if ok else 'FAIL'}  {name}" + (f'  {detail}' if detail is not None else ''))
inter = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
inside = lambda a, b, e=1e-6: a[0] >= b[0] - e and a[1] >= b[1] - e and a[2] <= b[2] + e and a[3] <= b[3] + e
img = lambda b: Image.open(io.BytesIO(b)).convert('RGBA')

# ---- inventory ----
refs = git('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin').decode().split()
seen = {}
for r in refs:
    for ln in git('ls-tree', '-r', r).decode().splitlines():
        meta, path = ln.split('\t', 1)
        if os.path.basename(path) in ('obj_egg.png', 'obj_egg_cracked.png') or 'egg_cracked' in path or 'cracked' in os.path.basename(path):
            seen.setdefault(path, set()).add(meta.split()[2])
R['inventory'] = {'remote_branches_scanned': len(refs), 'files': {p: sorted(v) for p, v in seen.items()}}
check('inventory: every remote branch has one version of each flat pair file and no other premium cracked state',
      all(len(v) == 1 for v in seen.values()) and not any('flagships' in p or 'proposals' in p for p in seen if p != f'{D}/obj_egg_cracked.png'),
      f"{len(refs)} branches; files: {sorted(seen)}")

# ---- spec ----
cand_b = open(os.path.join(repo, D, 'obj_egg_cracked.png'), 'rb').read(); cand = img(cand_b); raw = Image.open(io.BytesIO(cand_b))
spot_b = git('show', f'{EGGS}:{D}/dino_egg_spotty.png'); spot = img(spot_b)
check('counterpart in this folder is the verified a225b62 dino_egg_spotty.png (unchanged)', open(os.path.join(repo, D, 'dino_egg_spotty.png'), 'rb').read() == spot_b, sha(spot_b))
sheet = git('show', f'{SHEET}:art/handoff/flagship_assets.csv').decode()
row = [l for l in sheet.splitlines() if 'obj_egg_cracked.png (exists)' in l]
check('flagship sheet row (2bc34b2): obj_egg_cracked is the reused cracked stage of the 640x820, transparent, 24 px margin, bottom-centre egg row',
      len(row) == 1 and '640x820' in row[0] and '24 px clear margin' in row[0] and 'bottom-centre anchor' in row[0] and 'cracked stage reused' in row[0])
C = np.asarray(cand).astype(int); S = np.asarray(spot).astype(int); ca, sa = C[..., 3], S[..., 3]
ys, xs = np.nonzero(ca > 0); bb = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
marg = (bb[0], bb[1], 639 - bb[2], 819 - bb[3])
check('640x820 RGBA PNG, no non-sRGB ICC profile, transparent corners', raw.size == (640, 820) and raw.mode == 'RGBA' and raw.info.get('icc_profile') is None and ca[0, 0] == ca[-1, -1] == 0, raw.mode)
check('trimmed with >= 24 px clear margin on every side (bottom exactly 24, like the counterpart)', min(marg) >= 24 and marg[3] == 24, f'L {marg[0]} T {marg[1]} R {marg[2]} B {marg[3]}')
bot_c = np.nonzero(ca[bb[3]] > 0)[0]; sb = np.nonzero(sa.max(axis=1) > 0)[0].max(); bot_s = np.nonzero(sa[sb] > 0)[0]
check('bottom-centre anchor: same base row and base span as the counterpart, silhouette centred on the canvas (<= 1 px)',
      bb[3] == sb and bot_c.min() == bot_s.min() and bot_c.max() == bot_s.max() and abs((bb[0] + bb[2]) / 2 - 319.5) <= 1,
      f'base row {bb[3]}, span {bot_c.min()}..{bot_c.max()} (counterpart {bot_s.min()}..{bot_s.max()}), bbox centre {(bb[0] + bb[2]) / 2}')
with tempfile.TemporaryDirectory() as t:
    sp = os.path.join(t, 's.png'); open(sp, 'wb').write(spot_b); op = os.path.join(t, 'o.png')
    subprocess.check_output([sys.executable, os.path.join(Q, 'make_egg_cracked.py'), sp, op]); regen = open(op, 'rb').read()
check('deterministic: the generator rebuilds the candidate byte for byte from the counterpart', regen == cand_b, sha(cand_b))

# ---- continuity ----
Y0 = 322; same = (C == S).all(-1)
rows_diff = np.nonzero(~same.all(axis=1))[0]; last = int(rows_diff.max())
R['continuity'] = {'crack_line_y': Y0, 'last_changed_row': last, 'identical_rows_from': last + 1, 'identical_share_of_egg_height': round((796 - (last + 1)) / (796 - 29), 3)}
check('continuity: every row below the crack and hairlines is byte-identical to the counterpart (lower shell unchanged)',
      last <= Y0 + 80 and same[last + 1:].all(), f'identical from row {last + 1} to the base ({(796 - (last + 1))} of 767 egg rows)')
check('continuity: lower outline identical (same covered pixels in every row from the crack line + 30 px to the base)', ((ca[Y0 + 30:] > 0) == (sa[Y0 + 30:] > 0)).all())
check('opacity matches the counterpart (interior alpha median equal)', int(np.median(ca[ca > 8])) == int(np.median(sa[sa > 8])) or abs(int(np.median(ca[ca > 8])) - int(np.median(sa[sa > 8]))) <= 2,
      f'{int(np.median(ca[ca > 8]))} vs {int(np.median(sa[sa > 8]))}')
# palette of pixels the generator added (where the candidate differs from the counterpart and is visible)
new = ~same & (ca > 128)
rgb = C[..., :3][new].astype(float); lum = 0.2126 * rgb[:, 0] + 0.7152 * rgb[:, 1] + 0.0722 * rgb[:, 2]
mx, mn = rgb.max(1), rgb.min(1); hue_red = (rgb[:, 0] == mx) & (mx - mn > 60) & (rgb[:, 1] < rgb[:, 0] * 0.6)
check('palette: changed pixels stay light (luminance >= 120; no black, dark blue/grey/brown) and none are red',
      lum.min() >= 120 and not hue_red.any(), f'min luminance {lum.min():.0f}, red px {int(hue_red.sum())}')
from scipy.ndimage import binary_dilation  # noqa: E402
solid = binary_dilation(ca == 255, iterations=3) if (ca == 255).any() else binary_dilation(ca >= 250, iterations=3)
noise = ~same & (ca == 1); aa = ~same & (ca > 1) & (ca < 240)
stray = ~same & (ca > 0) & ~binary_dilation(ca >= 240, iterations=4)
check('clean edges: no alpha-1 noise; every new translucent pixel is edge anti-aliasing within 4 px of solid shell (none detached)',
      not noise.any() and not stray.any(), f'alpha-1 px {int(noise.sum())}, new anti-aliased edge px {int(aa.sum())}, detached px {int(stray.sum())}')

# ---- unchanged checker on the folder ----
tmp = tempfile.mkdtemp(prefix='eggcr_'); croot = os.path.join(tmp, 'c')
for p in ('scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'art/approved_baseline.json'):
    os.makedirs(os.path.dirname(os.path.join(croot, p)), exist_ok=True); open(os.path.join(croot, p), 'wb').write(git('show', f'{CHECKER}:{p}'))
spec = importlib.util.spec_from_file_location('cfc', os.path.join(croot, 'scripts/check_flagship_candidates.py')); CF = importlib.util.module_from_spec(spec); spec.loader.exec_module(CF)
cwd = os.getcwd(); os.chdir(croot)
with contextlib.redirect_stdout(io.StringIO()) as buf: rc = CF.run(os.path.join(repo, D), 'dinoNursery')
os.chdir(cwd)
R['checker_8a38a65'] = {'ok': [str(x) for x in rc['ok']], 'fails': [str(x) for x in rc['fails']], 'notes': [str(x) for x in rc.get('notes', [])], 'stdout': buf.getvalue()}
ok_names = ' '.join(R['checker_8a38a65']['ok'])
check('unchanged checker 8a38a65 on the folder: 0 fails; the three eggs pass', not rc['fails'] and all(e in ok_names for e in ('dino_egg_spotty', 'dino_egg_stripy', 'dino_egg_dotty')),
      f"ok {len(rc['ok'])}, fails {len(rc['fails'])}")
gap = [n for n in R['checker_8a38a65']['notes'] if 'obj_egg_cracked' in n] or [l for l in buf.getvalue().splitlines() if 'obj_egg_cracked' in l]
R['checker_gap'] = gap
say(f"NOTE  checker 8a38a65 has no rule for obj_egg_cracked (sheet marks it '(exists)'): {gap or 'not reported'}; the sheet's row values are checked above instead")

# ---- 14 windows: before (bundled flat cracked) | after (candidate) in the first egg slot ----
spec2 = importlib.util.spec_from_file_location('cwl', os.path.join(repo, 'scripts/check_carwash_layout.py')); cwl = importlib.util.module_from_spec(spec2)
with contextlib.redirect_stdout(io.StringIO()): spec2.loader.exec_module(cwl)
o = lambda n: img(git('show', f'{ORIG}:PoopMachine/Art/Objects/obj_{n}.png'))
objs = {n: o(n) for n in ('egg', 'egg_cracked', 'leaves', 'melon', 'ball')}
eggs = [img(git('show', f'{EGGS}:{D}/dino_egg_{k}.png')) for k in ('spotty', 'stripy', 'dotty')]
nest = img(git('show', f'{NEST_ART}:{D}/dino_nest.png')); tub = img(git('show', f'{TUB_ART}:{D}/dino_tub.png'))
bg = Image.open(io.BytesIO(git('show', f'{ORIG}:PoopMachine/Art/Scenes/dinonursery_bg.jpg'))).convert('RGB')
EAR = objs['egg'].size[0] / objs['egg'].size[1]
na = np.asarray(nest)[..., 3] >= 200
def vis_rect(im, node):
    a = np.asarray(im)[..., 3]; yy, xx = np.nonzero(a > 0); w, h = im.size
    return (node[0] + xx.min() / w * (node[2] - node[0]), node[3] - (yy.max() + 1) / h * (node[3] - node[1]),
            node[0] + (xx.max() + 1) / w * (node[2] - node[0]), node[3] - yy.min() / h * (node[3] - node[1]))
rows, shots = [], []
for wname, (W, H, ins) in cwl.WINDOWS.items():
    L = cwl.compute(W, H, ins); sz = min(W, H) * 0.17; ew, eh = sz * min(1.4, EAR), sz / max(1, EAR)
    nodes = [(-W * 0.3 + k * sz * 1.1 - ew / 2, -H * 0.02 - eh / 2, -W * 0.3 + k * sz * 1.1 + ew / 2, -H * 0.02 + eh / 2) for k in range(3)]
    nw = (sz * 2.2 + ew) * 1.12; ncw = nw * 1536 / 1194; nch = ncw * nest.size[1] / nest.size[0]; ncx, ncy = -W * 0.3 + sz * 1.1, -H * 0.05
    nest_spr = (ncx - ncw / 2, ncy - nch / 2, ncx + ncw / 2, ncy + nch / 2)
    tr = (W * 0.12, -H * 0.43, W * 0.48, -H * 0.30); k_ = min((tr[2] - tr[0]) / 973, (tr[3] - tr[1]) / 478); tcw = 1024 * k_; tch = tcw * 768 / 1024
    tpos = ((tr[0] + tr[2]) / 2 - 0.5 * k_, (tr[1] + tr[3]) / 2 + 121 * k_); tub_spr = (tpos[0] - tcw / 2, tpos[1] - tch / 2, tpos[0] + tcw / 2, tpos[1] + tch / 2)
    tub_vis = vis_rect(tub, tub_spr)
    def fr(n, s_, cx, cy):
        w0, h0 = objs[n].size; ar = w0 / h0; w, h = s_ * min(1.4, ar), s_ / max(1, ar); return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    foods = [fr(n, sz * 0.6, -W * 0.4 + i * sz * 0.7, -H * 0.3) for i, n in enumerate(('leaves', 'melon', 'leaves'))]; ball = fr('ball', sz * 0.6, W * 0.3, H * 0.2)
    cv = vis_rect(cand, nodes[0]); wv = vis_rect(eggs[0], nodes[0])
    # base support: sample the cracked egg's bottom edge on opaque nest pixels
    base_y = cv[1]; xs_ = np.linspace(cv[0] + (cv[2] - cv[0]) * 0.35, cv[2] - (cv[2] - cv[0]) * 0.35, 9)
    on = [bool(na[min(nest.size[1] - 1, int((nest_spr[3] - (base_y + 1)) / (nest_spr[3] - nest_spr[1]) * nest.size[1])), min(nest.size[0] - 1, max(0, int((x - nest_spr[0]) / (nest_spr[2] - nest_spr[0]) * nest.size[0])))]) for x in xs_]
    hits = sorted(n for n, rr in [('back', L['back']), ('ball', ball), ('tub', tub_vis), ('egg2', vis_rect(eggs[1], nodes[1])), ('egg3', vis_rect(eggs[2], nodes[2]))] + [(f'food{i}', f) for i, f in enumerate(foods)] if inter(cv, rr))
    rows.append(dict(window=wname, egg_node_pt=[round(ew, 1), round(eh, 1)], cracked_visible_pt=[round(cv[2] - cv[0], 1), round(cv[3] - cv[1], 1)],
                     same_base_and_width_as_whole=bool(abs(cv[1] - wv[1]) < 1e-9 and abs(cv[0] - wv[0]) < 1e-9 and abs(cv[2] - wv[2]) < 1e-9),
                     base_on_nest_pct=round(100 * float(np.mean(on)), 1), in_safe=inside(cv, L['safe']), on_screen=inside(cv, (-W / 2, -H / 2, W / 2, H / 2)), overlaps=hits))
    s_ = 0.5; Wi, Hi = int(W * s_), int(H * s_); f_ = max(Wi / bg.width, Hi / bg.height); b2 = bg.resize((int(bg.width * f_) + 1, int(bg.height * f_) + 1))
    base_img = b2.crop(((b2.width - Wi) // 2, (b2.height - Hi) // 2, (b2.width - Wi) // 2 + Wi, (b2.height - Hi) // 2 + Hi)).convert('RGBA')
    to = lambda x, y: (int(round((x + W / 2) * s_)), int(round((H / 2 - y) * s_)))
    def box(rr): (x0, y1), (x1, y0) = to(rr[0], rr[1]), to(rr[2], rr[3]); return (x0, y0, x1, y1)
    def paste(im_, a, rr):
        x0, y0, x1, y1 = box(rr); im_.alpha_composite(a.resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (max(0, x0), max(0, y0)))
    pair = []
    for first in (objs['egg_cracked'], cand):
        im_ = base_img.copy(); paste(im_, nest, nest_spr); paste(im_, tub, tub_spr)
        for k, nd in enumerate(nodes): paste(im_, first if k == 0 else eggs[k], nd)
        for n, f in zip(('leaves', 'melon', 'leaves'), foods): paste(im_, objs[n], f)
        paste(im_, objs['ball'], ball); d = ImageDraw.Draw(im_)
        d.rectangle(box(L['back']), outline=(70, 120, 230, 255), width=2); d.rectangle(box(L['safe']), outline=(40, 170, 90, 255), width=1)
        d.rectangle(box(cv if first is cand else vis_rect(first, nodes[0])), outline=(220, 40, 200, 255), width=1)
        pair.append(im_.convert('RGB'))
    lab = 16; sh = Image.new('RGB', (pair[0].width * 2 + 6, pair[0].height + lab), (255, 255, 255))
    sh.paste(pair[0], (0, lab)); sh.paste(pair[1], (pair[0].width + 6, lab)); ImageDraw.Draw(sh).text((2, 2), f'{wname}: before | after', fill=(40, 40, 40)); shots.append(sh)
for i in range(0, len(shots), 7):
    part = shots[i:i + 7]; hm = max(s.height for s in part); sheet_im = Image.new('RGB', (sum(s.width for s in part) + 16 * len(part), hm), (255, 255, 255)); x = 0
    for s in part: sheet_im.paste(s, (x, 0)); x += s.width + 16
    sheet_im.save(os.path.join(out, f'before_after_{i // 7 + 1}.jpg'), quality=84)
pair_im = Image.new('RGBA', (640 * 3 + 60, 820), (214, 236, 222, 255))
for i, a in enumerate((spot, cand, objs['egg_cracked'].resize((640, 820), Image.LANCZOS))): pair_im.alpha_composite(a, (i * 670, 0))
ImageDraw.Draw(pair_im).text((8, 6), 'counterpart dino_egg_spotty | candidate obj_egg_cracked | today\'s bundled flat obj_egg_cracked (as the game squeezes it)', fill=(40, 40, 40))
pair_im.convert('RGB').save(os.path.join(out, 'pair.jpg'), quality=88)
R['windows'] = rows
say('')
say(f"{'window':38} {'egg node pt':>12} {'cracked visible pt':>18} same-base base-on-nest% safe overlaps")
for r in rows: say(f"{r['window']:38} {r['egg_node_pt'][0]:5.1f}x{r['egg_node_pt'][1]:<6.1f} {r['cracked_visible_pt'][0]:8.1f}x{r['cracked_visible_pt'][1]:<9.1f} {str(r['same_base_and_width_as_whole']):9} {r['base_on_nest_pct']:12} {str(r['in_safe']):5} {','.join(r['overlaps']) or '-'}")
say('')
check('swap continuity in 14/14: the cracked state keeps the whole egg\'s base line and width in the same egg node', all(r['same_base_and_width_as_whole'] for r in rows))
check('alignment with the nest in 14/14: the cracked egg\'s base rests on opaque nest pixels (>= 80 % of samples)', all(r['base_on_nest_pct'] >= 80 for r in rows), {r['window']: r['base_on_nest_pct'] for r in rows if r['base_on_nest_pct'] < 100} or 'all 100 %')
check('separation in 14/14: on screen, inside the safe area, clear of back button, foods, ball, tub and the other two eggs', all(r['on_screen'] and r['in_safe'] and not r['overlaps'] for r in rows),
      {r['window']: r['overlaps'] for r in rows if r['overlaps'] or not r['in_safe']} or 'all clear')
R['result'] = 'pass' if not FAILS else 'see failed checks'; R['failed_checks'] = FAILS
json.dump(R, open(os.path.join(out, 'results.json'), 'w'), indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x))
open(os.path.join(out, 'verify_output.txt'), 'w').write('\n'.join(lines) + '\n')
print('RESULT:', R['result'], f"({len(R['checks']) - len(FAILS)}/{len(R['checks'])} checks pass)")

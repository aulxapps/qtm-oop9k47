#!/usr/bin/env python3
"""Read-only review of the code-only candidate chatgpt/dino-nest-adaptive-sizing @ b52af97 (Dinosaur Nursery nest sizing).

Reads everything with `git show` from pinned commits; changes nothing:
  candidate  b52af97  (one file: PoopMachine/Wonderverse/Games/FunGames.swift)
  base       49326ac  premium/wonderverse
  proposal   9071e6f  claude/dino-nest-adaptive-fit-review (measured proposal this candidate implements)
  nest art   f576884  dino_nest.png (1536x512; visible shell 1194x464, centred)
  eggs       46bd3ea  balanced, opaque egg candidates (visible shells inside 640x820 sprites)
  checker    8a38a65  (unchanged, read-only)
It verifies the identities and hashes, asserts the exact Swift formulas of the candidate, and re-derives its geometry in
the 14 adaptive windows of scripts/check_carwash_layout.py:
  * the fallback ellipse (centre = egg-row centre, width = 1.12 x the egg row measured on FULL egg SPRITE bounds,
    height = width / (1194/464), y = -0.05H, 6 pt white stroke = 3 pt outside), against the eggs' VISIBLE SHELLS:
    each egg's base must sit inside the ellipse at the egg's own x (an ellipse is narrower away from its centre line);
  * bounds including the stroke: on screen, inside the safe area, clear of back button, tub, foods, ball;
  * nest ART (not loaded by the candidate) drawn later as a sprite: (A) naive size = the ellipse size, (B) correct size
    = ellipse width x 1536/1194, canvas aspect 3.0 (so the VISIBLE shell equals the ellipse); coverage of the egg row for both.
Writes results.json, review_output.txt and review_layouts_1/2.jpg. Offline static/image QA only (no build, simulator, device).
Usage: python3 review_nest_sizing.py <repo> <out_dir>"""
import hashlib
import importlib.util
import io
import json
import math
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(out, exist_ok=True)
CAND, BASE, PROP, NEST, EGGS_C, CHECKER = 'b52af97', '49326ac', '9071e6f', 'f576884', '46bd3ea', '8a38a65'
EGGS = ['spotty', 'stripy', 'dotty']
FG = 'PoopMachine/Wonderverse/Games/FunGames.swift'
sha = lambda b: hashlib.sha256(b).hexdigest()
git = lambda *a: subprocess.check_output(['git', '-C', repo, *a])
lines, R, FAILS = [], {'scope': 'read-only offline review; no app change, build, simulator or device'}, []
def say(s=''): print(s); lines.append(s)
def check(name, ok, detail=None):
    R.setdefault('checks', {})[name] = {'pass': bool(ok), **({'detail': detail} if detail is not None else {})}
    if not ok: FAILS.append(name)
    say(f"{'PASS' if ok else 'FAIL'}  {name}" + (f'  {detail}' if detail is not None else ''))

# ---- 1. identity ----
full = {k: git('rev-parse', v).decode().strip() for k, v in (('candidate', CAND), ('base', BASE), ('proposal', PROP), ('nest', NEST), ('eggs', EGGS_C), ('checker', CHECKER))}
R['pinned'] = full
parent = git('log', '-1', '--format=%P', CAND).decode().split()
changed = git('diff', '--name-only', BASE, CAND).decode().split()
subject = git('log', '-1', '--format=%s', CAND).decode().strip()
check('candidate identity: b52af97 is a single-parent child of premium/wonderverse 49326ac, changes exactly one file (FunGames.swift), commit says [skip ci]',
      parent == [full['base']] and changed == [FG] and '[skip ci]' in subject, {'parent': parent[0][:7] if parent else None, 'changed': changed, 'subject': subject})
src = git('show', f'{CAND}:{FG}').decode()
expect = ['let eggSize = min(W, H) * 0.17', 'let eggWidth = eggSize * min(1.4, eggAspect)', 'let eggRowWidth = eggSize * 2.2 + eggWidth',
          'let eggRowCenterX = -W * 0.3 + eggSize * 1.1', 'let nestWidth = eggRowWidth * 1.12', 'let nestAspect: CGFloat = 1194.0 / 464.0',
          'SKShapeNode(ellipseOf: CGSize(width: nestWidth, height: nestWidth / nestAspect))', 'nest.lineWidth = 6',
          'nest.position = CGPoint(x: eggRowCenterX, y: -H * 0.05)', 'PlayObject.texture(word: "egg", art: "🥚").size()']
check('candidate formulas present exactly as modelled here', all(e in src for e in expect), [e for e in expect if e not in src] or 'all 10 found')
loads_nest_art = bool(re.search(r'dino_nest', src))
check('scope: the candidate sizes the drawn FALLBACK ellipse only; it does not load the dino_nest art', not loads_nest_art)
# hashes of art / checker, and the candidate changed no art
art = {'nest_f576884': sha(git('show', f'{NEST}:art/review/flagships/dinoNursery/dino_nest.png')),
       'nest_manifest': json.loads(git('show', f'{NEST}:art/review/flagships/dinoNursery/manifest.json'))['files'][0]['sha256'],
       'eggs_46bd3ea': {e: sha(git('show', f'{EGGS_C}:art/review/proposals/dino_eggs_opacity_balance/stills/dino_egg_{e}.png')) for e in EGGS},
       'obj_egg_base': sha(git('show', f'{BASE}:PoopMachine/Art/Objects/obj_egg.png')), 'obj_egg_candidate': sha(git('show', f'{CAND}:PoopMachine/Art/Objects/obj_egg.png')),
       'checker_8a38a65': sha(git('show', f'{CHECKER}:scripts/check_flagship_candidates.py'))}
R['hashes'] = art
check('hashes: nest matches its manifest (d42a234f…), obj_egg identical in base and candidate, checker 449136a5…',
      art['nest_f576884'] == art['nest_manifest'] and art['obj_egg_base'] == art['obj_egg_candidate'] and art['checker_8a38a65'].startswith('449136a5'),
      {'nest': art['nest_f576884'][:16], 'obj_egg': art['obj_egg_base'][:16], 'checker': art['checker_8a38a65'][:16]})
tmp = tempfile.mkdtemp(prefix='nestrev_'); croot = os.path.join(tmp, 'checker')
for p in ('scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'art/approved_baseline.json'):
    os.makedirs(os.path.dirname(os.path.join(croot, p)), exist_ok=True); open(os.path.join(croot, p), 'wb').write(git('show', f'{CHECKER}:{p}'))
spec = importlib.util.spec_from_file_location('cfc', os.path.join(croot, 'scripts/check_flagship_candidates.py'))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
d = os.path.join(tmp, 'nest'); os.mkdir(d)
open(os.path.join(d, 'dino_nest.png'), 'wb').write(git('show', f'{NEST}:art/review/flagships/dinoNursery/dino_nest.png'))
open(os.path.join(d, 'manifest.json'), 'wb').write(git('show', f'{NEST}:art/review/flagships/dinoNursery/manifest.json'))
rc = C.run(d, 'dinoNursery'); check('unchanged checker 8a38a65 on the nest art: 1 pass, 0 fail', len(rc['ok']) == 1 and not rc['fails'])

# ---- 2. geometry ----
nest = Image.open(io.BytesIO(git('show', f'{NEST}:art/review/flagships/dinoNursery/dino_nest.png'))).convert('RGBA')
na = np.asarray(nest)[..., 3]; ys, xs = np.nonzero(na > 8); NB = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
egg_im = {e: Image.open(io.BytesIO(git('show', f'{EGGS_C}:art/review/proposals/dino_eggs_opacity_balance/stills/dino_egg_{e}.png'))).convert('RGBA') for e in EGGS}
shell = {}
for e, im in egg_im.items():
    a = np.asarray(im)[..., 3]; yy, xx = np.nonzero(a > 8); bot = yy.max()
    base_cols = np.nonzero((a[bot - 8:bot + 1] > 8).any(axis=0))[0]
    shell[e] = dict(l=xx.min(), r=xx.max() + 1, t=yy.min(), b=bot + 1, base_l=base_cols.min(), base_r=base_cols.max() + 1)
EAR = Image.open(io.BytesIO(git('show', f'{BASE}:PoopMachine/Art/Objects/obj_egg.png'))).size; EAR = EAR[0] / EAR[1]
spec2 = importlib.util.spec_from_file_location('cwl', os.path.join(repo, 'scripts/check_carwash_layout.py'))
cwl = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(cwl)
foods_im = {n: Image.open(io.BytesIO(git('show', f'{BASE}:PoopMachine/Art/Objects/obj_{n}.png'))).convert('RGBA') for n in ('leaves', 'melon', 'ball')}
bg = Image.open(io.BytesIO(git('show', f'{BASE}:PoopMachine/Art/Scenes/dinonursery_bg.jpg'))).convert('RGB')
prop = json.loads(git('show', f'{PROP}:art/review/qa/dinoNestAdaptiveFit/results.json'))
prop_by = {w['window']: w for w in prop['windows']}
ASPECT = 1194.0 / 464.0; STROKE = 3.0
rows, shots = [], []
for name, (W, H, ins) in cwl.WINDOWS.items():
    L = cwl.compute(W, H, ins)
    egg_size = min(W, H) * 0.17; ew, eh = egg_size * min(1.4, EAR), egg_size / max(1, EAR)
    sprite_row = egg_size * 2.2 + ew; cx = -W * 0.3 + egg_size * 1.1
    nw = sprite_row * 1.12; nh = nw / ASPECT; cy = -H * 0.05
    a_, b_ = nw / 2, nh / 2
    ell = (cx - a_, cy - b_, cx + a_, cy + b_); ell_s = (ell[0] - STROKE, ell[1] - STROKE, ell[2] + STROKE, ell[3] + STROKE)
    slots = [(-W * 0.3 + k * egg_size * 1.1 - ew / 2, -H * 0.02 - eh / 2, -W * 0.3 + k * egg_size * 1.1 + ew / 2, -H * 0.02 + eh / 2) for k in range(3)]
    sh = [(s[0] + shell[e]['l'] / 640 * ew, s[3] - shell[e]['b'] / 820 * eh, s[0] + shell[e]['r'] / 640 * ew, s[3] - shell[e]['t'] / 820 * eh) for s, e in zip(slots, EGGS)]
    shell_row = max(x[2] for x in sh) - min(x[0] for x in sh)
    inside = lambda x, y: ((x - cx) / a_) ** 2 + ((y - cy) / b_) ** 2 <= 1
    support = []
    for s, e, x in zip(slots, EGGS, sh):
        y_base = x[1]
        bl = s[0] + shell[e]['base_l'] / 640 * ew; br = s[0] + shell[e]['base_r'] / 640 * ew
        pts = np.linspace(bl, br, 21)
        support.append({'egg': e, 'base_centre_inside': inside((bl + br) / 2, y_base), 'base_width_inside_pct': round(float(np.mean([inside(p, y_base) for p in pts]) * 100), 1)})
    tub = (W * 0.12, -H * 0.43, W * 0.48, -H * 0.30)
    foods = []
    for i, n in enumerate(('leaves', 'melon', 'leaves')):
        o = foods_im[n]; ar = o.size[0] / o.size[1]; w_, h_ = egg_size * 0.6 * min(1.4, ar), egg_size * 0.6 / max(1, ar)
        foods.append((n, (-W * 0.4 + i * egg_size * 0.7 - w_ / 2, -H * 0.3 - h_ / 2, -W * 0.4 + i * egg_size * 0.7 + w_ / 2, -H * 0.3 + h_ / 2)))
    o = foods_im['ball']; ar = o.size[0] / o.size[1]; w_, h_ = egg_size * 0.6 * min(1.4, ar), egg_size * 0.6 / max(1, ar)
    ball = (W * 0.3 - w_ / 2, H * 0.2 - h_ / 2, W * 0.3 + w_ / 2, H * 0.2 + h_ / 2)
    hits = sorted(n for n, r_ in [('back', L['back']), ('tub', tub), ('ball', ball), *[(f'food:{n}', f) for n, f in foods]] if cwl.inter(ell_s, r_))
    # nest art as a sprite: (A) naive = ellipse size; (B) correct = ellipse width x 1536/1194 at canvas aspect 3.0
    canvas_w = nw * nest.size[0] / (NB[2] - NB[0])
    vis_A = nw * (NB[2] - NB[0]) / nest.size[0]; distort_A = (nw / nh) / (nest.size[0] / nest.size[1])
    vis_B = canvas_w * (NB[2] - NB[0]) / nest.size[0]
    rowL, rowR = min(x[0] for x in sh), max(x[2] for x in sh)
    pr = prop_by[name]
    row = {'window': name, 'W': W, 'H': H, 'egg_sprite_row_pt': round(sprite_row, 1), 'egg_shell_row_pt': round(shell_row, 1),
           'candidate_nest_pt': [round(nw, 1), round(nh, 1)], 'proposal_nest_pt': pr['proposal_nest_pt'],
           'candidate_vs_proposal_width_pct': round((nw / pr['proposal_nest_pt'][0] - 1) * 100, 1),
           'overhang_vs_shell_row': round(nw / shell_row, 3),
           'support': support, 'on_screen': cwl.inside(ell_s, (-W / 2, -H / 2, W / 2, H / 2)), 'in_safe': cwl.inside(ell_s, L['safe']), 'overlaps': hits,
           'art_A_naive_visible_width_pt': round(vis_A, 1), 'art_A_covers_shell_row': (cx - vis_A / 2 <= rowL) and (cx + vis_A / 2 >= rowR),
           'art_A_horizontal_distortion': round(distort_A, 3),
           'art_B_sprite_pt': [round(canvas_w, 1), round(canvas_w / (nest.size[0] / nest.size[1]), 1)], 'art_B_visible_width_pt': round(vis_B, 1),
           'art_B_covers_shell_row': (cx - vis_B / 2 <= rowL) and (cx + vis_B / 2 >= rowR)}
    rows.append(row)
    # render: candidate fallback ellipse (left) | nest art drawn correctly (B) (right); balanced eggs; controls outlined
    k = 0.5; Wi, Hi = int(W * k), int(H * k)
    s_ = max(Wi / bg.width, Hi / bg.height); bb = bg.resize((int(bg.width * s_) + 1, int(bg.height * s_) + 1))
    base_img = bb.crop(((bb.width - Wi) // 2, (bb.height - Hi) // 2, (bb.width - Wi) // 2 + Wi, (bb.height - Hi) // 2 + Hi)).convert('RGBA')
    to = lambda x, y: (int(round((x + W / 2) * k)), int(round((H / 2 - y) * k)))
    def rect(r_): (x0, y1), (x1, y0) = to(r_[0], r_[1]), to(r_[2], r_[3]); return (x0, y0, x1, y1)
    pair = []
    for mode in ('fallback', 'art'):
        img = base_img.copy(); dd = ImageDraw.Draw(img)
        if mode == 'fallback':
            dd.ellipse(rect(ell), fill=(237, 209, 158, 255), outline=(255, 255, 255, 255), width=max(1, int(6 * k)))
        else:
            spr = (cx - canvas_w / 2, cy - canvas_w / 3.0 / 2, cx + canvas_w / 2, cy + canvas_w / 3.0 / 2)
            x0, y0, x1, y1 = rect(spr); img.alpha_composite(nest.resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
        for s, e in zip(slots, EGGS):
            x0, y0, x1, y1 = rect(s); img.alpha_composite(egg_im[e].resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
        for n, f in foods:
            x0, y0, x1, y1 = rect(f); img.alpha_composite(foods_im[n].resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
        x0, y0, x1, y1 = rect(ball); img.alpha_composite(foods_im['ball'].resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
        dd = ImageDraw.Draw(img); dd.rectangle(rect(L['back']), outline=(90, 140, 230, 255), width=2)
        dd.rounded_rectangle(rect(tub), radius=6, outline=(120, 170, 220, 255), width=1)
        pair.append(img.convert('RGB'))
    shp = Image.new('RGB', (pair[0].width * 2 + 6, pair[0].height), (255, 255, 255)); shp.paste(pair[0], (0, 0)); shp.paste(pair[1], (pair[0].width + 6, 0))
    shots.append(shp)
for i in range(0, len(shots), 7):
    part = shots[i:i + 7]; hmax = max(s.height for s in part)
    shx = Image.new('RGB', (sum(s.width for s in part) + 16 * len(part), hmax), (255, 255, 255)); x = 0
    for s in part: shx.paste(s, (x, 0)); x += s.width + 16
    shx.save(os.path.join(out, f'review_layouts_{i // 7 + 1}.jpg'), quality=84)
R['windows'] = rows
n = len(rows)
say('')
say(f"{'window':38} {'sprite row':>10} {'shell row':>9} {'nest (cand)':>13} {'vs 9071e6f':>10} {'bases on nest':>13} {'safe':>5} {'overlaps':>8} | art naive vis  covers | art correct vis covers")
for r_ in rows:
    sup = '/'.join(f"{s['base_width_inside_pct']:.0f}" for s in r_['support'])
    say(f"{r_['window']:38} {r_['egg_sprite_row_pt']:10.1f} {r_['egg_shell_row_pt']:9.1f} {r_['candidate_nest_pt'][0]:6.1f}x{r_['candidate_nest_pt'][1]:<6.1f} "
        f"{r_['candidate_vs_proposal_width_pct']:+9.1f}% {sup:>13} {str(r_['in_safe']):>5} {(','.join(r_['overlaps']) or '-'):>8} | {r_['art_A_naive_visible_width_pt']:9.1f}  {str(r_['art_A_covers_shell_row']):5} | "
        f"{r_['art_B_visible_width_pt']:10.1f}  {str(r_['art_B_covers_shell_row']):5}")
say('')
check('fallback ellipse: every egg base centre sits inside the ellipse in all 14 windows',
      all(s['base_centre_inside'] for r_ in rows for s in r_['support']))
check('fallback ellipse: each egg base fully on the ellipse (100 % of base width) in all 14 windows',
      all(s['base_width_inside_pct'] == 100 for r_ in rows for s in r_['support']),
      {r_['window']: [s['base_width_inside_pct'] for s in r_['support']] for r_ in rows if any(s['base_width_inside_pct'] < 100 for s in r_['support'])} or 'all 100 %')
check('fallback ellipse incl. 3 pt stroke: on screen and inside the safe area in 14/14; clear of back button, tub, foods and ball in 14/14',
      all(r_['on_screen'] and r_['in_safe'] and not r_['overlaps'] for r_ in rows),
      {r_['window']: r_['overlaps'] for r_ in rows if r_['overlaps']} or 'none')
check('sizing basis: candidate measures the egg row on full SPRITE bounds (transparent margins included); nest = 1.12 x sprite row = '
      f"{min(r_['overhang_vs_shell_row'] for r_ in rows):.3f}-{max(r_['overhang_vs_shell_row'] for r_ in rows):.3f} x the visible SHELL row; "
      f"{min(r_['candidate_vs_proposal_width_pct'] for r_ in rows):+.1f}..{max(r_['candidate_vs_proposal_width_pct'] for r_ in rows):+.1f} % vs the 9071e6f proposal (1.12 x shell row): acceptable, a slightly larger overhang",
      all(r_['overhang_vs_shell_row'] >= 1.12 for r_ in rows))
check('integration pitfall, NOT a defect of b52af97 (it draws no art): if the nest art were later drawn at the ellipse size '
      '(SKSpriteNode size = nestWidth x nestWidth/nestAspect) it would cover the egg row in 0/14 windows; documented as a requirement',
      (not loads_nest_art) and not any(r_['art_A_covers_shell_row'] for r_ in rows),
      f"covers {sum(r_['art_A_covers_shell_row'] for r_ in rows)}/{n}; visible width only {(NB[2]-NB[0])/nest.size[0]*100:.1f} % of the ellipse and the art squashed to "
      f"{rows[0]['art_A_horizontal_distortion']:.3f}x its width (canvas 3.0:1 drawn into a 2.573:1 box)")
check('nest ART drawn correctly (sprite width = nestWidth x 1536/1194, canvas aspect 3.0, centred): visible nest equals the ellipse and covers the egg row in 14/14',
      all(r_['art_B_covers_shell_row'] for r_ in rows), f"covers {sum(r_['art_B_covers_shell_row'] for r_ in rows)}/{n}")
R['result'] = 'pass' if not FAILS else 'see failed checks'; R['failed_checks'] = FAILS
json.dump(R, open(os.path.join(out, 'results.json'), 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
open(os.path.join(out, 'review_output.txt'), 'w').write('\n'.join(lines) + '\n')
print('RESULT:', R['result'], f"({len(R['checks']) - len(FAILS)}/{len(R['checks'])} checks pass)")

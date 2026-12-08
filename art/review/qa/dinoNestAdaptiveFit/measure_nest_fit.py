#!/usr/bin/env python3
"""Measured review PROPOSAL: can a wider nest image fix the 'nest narrower than the egg row' issue? (no asset made)

Reads with `git show` from pinned commits (nothing is changed):
  base  premium/wonderverse 49326ac     scene geometry (FunGames.swift:287 nest ellipse, eggs, foods, tub), dinonursery_bg
  nest  chatgpt/dino-nest-tier1 f576884 dino_nest.png (1536x512 RGBA, 24 px margin; content 1194x464, aspect 2.573)
  eggs  claude/dino-eggs-opacity-balance-review 46bd3ea  opaque, size-balanced egg candidates
  checker claude/flagship-checker-clip-groups 8a38a65 (unchanged, read-only)
In the 14 adaptive windows of scripts/check_carwash_layout.py it measures:
  A. today's geometry: the nest texture aspect-fitted (never stretched) into the rect the scene draws today
     (centre (-0.1W, -0.05H), 0.6W x 0.1H). Coverage of the three-egg row is computed for the current nest and for
     hypothetical spec-compliant wider nests: whole 1536x512 canvas (3.0), full trimmed width at the current height
     (1488/464 = 3.21), and flatter variants (3.5, 4.0), against the aspect each window actually needs;
  B. a sizing proposal (code change, documentation only): the UNCHANGED current nest, centred under the egg row and
     sized to the row width x 1.12 (height from its own aspect, never stretched), vertical position as today.
     Checks: covers the row, on screen, inside the safe area, clear of the back button, foods, ball and tub.
Writes results.json, measure_output.txt, contact_before_after.jpg, layouts_1.jpg / layouts_2.jpg.
Offline static/image evidence only: no build, simulator, XCTest or device.
Usage: python3 measure_nest_fit.py <repo> <out_dir>"""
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

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(out, exist_ok=True)
BASE, NEST, EGGS_C, CHECKER = '49326ac', 'f576884', '46bd3ea', '8a38a65'
EGGS = ['spotty', 'stripy', 'dotty']
OVERHANG = 1.12           # proposal: nest content width = egg row width x 1.12
CANDIDATE_ASPECTS = {'current nest (content 1194x464)': 2.573, 'whole 1536x512 canvas (texture fit)': 3.0,
                     'full trimmed width at current height (1488x464)': 1488 / 464, 'flatter 3.5': 3.5, 'flatter 4.0': 4.0}
sha = lambda b: hashlib.sha256(b).hexdigest()
git = lambda *a: subprocess.check_output(['git', '-C', repo, *a])
lines = []
def say(s=''): print(s); lines.append(s)

nest_b = git('show', f'{NEST}:art/review/flagships/dinoNursery/dino_nest.png')
nest = Image.open(io.BytesIO(nest_b)).convert('RGBA'); na = np.asarray(nest)[..., 3]
ys, xs = np.nonzero(na > 8); nbox = (int(xs.min()), int(ys.min()), int(xs.max() + 1), int(ys.max() + 1))
NASP = (nbox[2] - nbox[0]) / (nbox[3] - nbox[1])
egg_b = {e: git('show', f'{EGGS_C}:art/review/proposals/dino_eggs_opacity_balance/stills/dino_egg_{e}.png') for e in EGGS}
egg_im = {e: Image.open(io.BytesIO(b)).convert('RGBA') for e, b in egg_b.items()}
egg_x = {}
for e, im in egg_im.items():
    a = np.asarray(im)[..., 3]; ys_, xs_ = np.nonzero(a > 8); egg_x[e] = (xs_.min(), xs_.max() + 1, ys_.min(), ys_.max() + 1)
R = {'scope': 'offline measured proposal; no asset delivered, no code/CSV/checker change; no build, simulator or device',
     'pinned': {k: git('rev-parse', v).decode().strip() for k, v in (('base', BASE), ('nest', NEST), ('eggs', EGGS_C), ('checker', CHECKER))},
     'nest': {'sha256': sha(nest_b), 'size': nest.size, 'content_box': nbox, 'content_aspect': round(NASP, 3)},
     'eggs_sha256': {e: sha(b) for e, b in egg_b.items()}}
say(f"nest f576884 sha256 {sha(nest_b)}; canvas {nest.size}; content {nbox[2]-nbox[0]}x{nbox[3]-nbox[1]} (aspect {NASP:.3f}); margins "
    f"{nbox[0]},{nbox[1]},{nest.size[0]-nbox[2]},{nest.size[1]-nbox[3]}")

# unchanged checker on the existing nest (as committed, with its manifest)
tmp = tempfile.mkdtemp(prefix='nestfit_'); croot = os.path.join(tmp, 'checker')
for p in ('scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'art/approved_baseline.json'):
    os.makedirs(os.path.dirname(os.path.join(croot, p)), exist_ok=True); open(os.path.join(croot, p), 'wb').write(git('show', f'{CHECKER}:{p}'))
spec = importlib.util.spec_from_file_location('cfc', os.path.join(croot, 'scripts/check_flagship_candidates.py'))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
d = os.path.join(tmp, 'nest'); os.mkdir(d)
open(os.path.join(d, 'dino_nest.png'), 'wb').write(nest_b)
open(os.path.join(d, 'manifest.json'), 'wb').write(git('show', f'{NEST}:art/review/flagships/dinoNursery/manifest.json'))
r = C.run(d, 'dinoNursery')
nest_spec = [e for e in C.load_spec('dinoNursery', os.path.join(croot, 'art/handoff/flagship_assets.csv')) if e['name'] == 'dino_nest'][0]
R['checker'] = {'commit': R['pinned']['checker'], 'nest_pass': r['ok'], 'nest_fail': r['fails'], 'nest_spec': {'size': nest_spec['size'], 'path': nest_spec['path']}}
say(f"checker 8a38a65 (unchanged) on the existing nest: {len(r['ok'])} pass, {len(r['fails'])} fail; spec canvas {tuple(nest_spec['size'])}, 24 px trimmed margin")
max_content_aspect = (nest_spec['size'][0] - 48) / (nbox[3] - nbox[1])
R['spec_limits'] = {'canvas_aspect': nest_spec['size'][0] / nest_spec['size'][1], 'max_content_aspect_at_current_height': round(max_content_aspect, 3)}

spec2 = importlib.util.spec_from_file_location('cwl', os.path.join(repo, 'scripts/check_carwash_layout.py'))
cwl = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(cwl)
EAR = Image.open(io.BytesIO(git('show', f'{BASE}:PoopMachine/Art/Objects/obj_egg.png'))).size; EAR = EAR[0] / EAR[1]
foods_im = {n: Image.open(io.BytesIO(git('show', f'{BASE}:PoopMachine/Art/Objects/obj_{n}.png'))).convert('RGBA') for n in ('leaves', 'melon', 'ball')}
bg = Image.open(io.BytesIO(git('show', f'{BASE}:PoopMachine/Art/Scenes/dinonursery_bg.jpg'))).convert('RGB')
rows, shots = [], []
for name, (W, H, ins) in cwl.WINDOWS.items():
    L = cwl.compute(W, H, ins); sz = min(W, H) * 0.17
    ew, eh = sz * min(1.4, EAR), sz / max(1, EAR)
    slots = [(-W * 0.3 + k * sz * 1.1 - ew / 2, -H * 0.02 - eh / 2, -W * 0.3 + k * sz * 1.1 + ew / 2, -H * 0.02 + eh / 2) for k in range(3)]
    ec = [(s[0] + egg_x[e][0] / 640 * ew, s[3] - egg_x[e][3] / 820 * eh, s[0] + egg_x[e][1] / 640 * ew, s[3] - egg_x[e][2] / 820 * eh) for s, e in zip(slots, EGGS)]
    rowL, rowR = min(c[0] for c in ec), max(c[2] for c in ec); row_w = rowR - rowL; eggs_bottom = min(c[1] for c in ec)
    nx, ny, rw, rh = -W * 0.1, -H * 0.05, W * 0.6, H * 0.1
    need_aspect = 2 * max(nx - rowL, rowR - nx) / rh
    fits_rect = 2 * max(nx - rowL, rowR - nx) <= rw
    cov = {}
    for label, a in CANDIDATE_ASPECTS.items():
        w = min(rw, rh * a); cov[label] = (nx - w / 2 <= rowL) and (nx + w / 2 >= rowR)
    # today: current nest content aspect-fitted in the drawn rect (as the handoff measured)
    tw = min(rw, rh * NASP); th = tw / NASP
    today = (nx - tw / 2, ny - rh / 2, nx + tw / 2, ny - rh / 2 + th)
    # proposal: unchanged nest, centred under the egg row, width = row x OVERHANG, vertical centre as today
    pw = row_w * OVERHANG; ph = pw / NASP; pcx = (rowL + rowR) / 2
    prop = (pcx - pw / 2, ny - ph / 2, pcx + pw / 2, ny + ph / 2)
    foods = []
    for i, n in enumerate(('leaves', 'melon', 'leaves')):
        o = foods_im[n]; ar = o.size[0] / o.size[1]; w_, h_ = sz * 0.6 * min(1.4, ar), sz * 0.6 / max(1, ar)
        foods.append((n, (-W * 0.4 + i * sz * 0.7 - w_ / 2, -H * 0.3 - h_ / 2, -W * 0.4 + i * sz * 0.7 + w_ / 2, -H * 0.3 + h_ / 2)))
    o = foods_im['ball']; ar = o.size[0] / o.size[1]; w_, h_ = sz * 0.6 * min(1.4, ar), sz * 0.6 / max(1, ar)
    ball = (W * 0.3 - w_ / 2, H * 0.2 - h_ / 2, W * 0.3 + w_ / 2, H * 0.2 + h_ / 2)
    tub = (W * 0.12, -H * 0.43, W * 0.48, -H * 0.30)
    def hits(rr): return sorted(n for n, x in [('back', L['back']), ('tub', tub), ('ball', ball), *[(f'food:{n}', f) for n, f in foods]] if cwl.inter(rr, x))
    row = {'window': name, 'W': W, 'H': H, 'egg_row_pt': round(row_w, 1), 'drawn_rect_pt': [round(rw, 1), round(rh, 1)],
           'aspect_needed_in_drawn_rect': round(need_aspect, 2), 'row_fits_drawn_rect_width': fits_rect,
           'coverage_in_drawn_rect': cov,
           'today_nest_pt': [round(today[2] - today[0], 1), round(today[3] - today[1], 1)], 'today_covers_row': cov['current nest (content 1194x464)'],
           'proposal_nest_pt': [round(pw, 1), round(ph, 1)], 'proposal_covers_row': prop[0] <= rowL and prop[2] >= rowR,
           'proposal_on_screen': cwl.inside(prop, (-W / 2, -H / 2, W / 2, H / 2)), 'proposal_in_safe': cwl.inside(prop, L['safe']),
           'proposal_overlaps': hits(prop), 'eggs_rest_in_nest': prop[1] <= eggs_bottom <= prop[3],
           'proposal_height_share_of_window_pct': round(ph / H * 100, 1)}
    rows.append(row)
    # render: left = today (drawn-rect fit), right = proposal; balanced eggs on top; controls outlined
    k = 0.5; Wi, Hi = int(W * k), int(H * k)
    s_ = max(Wi / bg.width, Hi / bg.height); bb = bg.resize((int(bg.width * s_) + 1, int(bg.height * s_) + 1))
    base_img = bb.crop(((bb.width - Wi) // 2, (bb.height - Hi) // 2, (bb.width - Wi) // 2 + Wi, (bb.height - Hi) // 2 + Hi)).convert('RGBA')
    to = lambda x, y: (int((x + W / 2) * k), int((H / 2 - y) * k))
    def rect(rr): (x0, y1), (x1, y0) = to(rr[0], rr[1]), to(rr[2], rr[3]); return (x0, y0, x1, y1)
    pair = []
    for nr in (today, prop):
        img = base_img.copy()
        x0, y0, x1, y1 = rect(nr); img.alpha_composite(nest.crop(nbox).resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
        for s, e in zip(slots, EGGS):
            x0, y0, x1, y1 = rect(s); img.alpha_composite(egg_im[e].resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
        for n, f in foods:
            x0, y0, x1, y1 = rect(f); img.alpha_composite(foods_im[n].resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
        x0, y0, x1, y1 = rect(ball); img.alpha_composite(foods_im['ball'].resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
        dd = ImageDraw.Draw(img); dd.rectangle(rect(L['back']), outline=(90, 140, 230, 255), width=2)
        dd.ellipse(rect((nx - rw / 2, ny - rh / 2, nx + rw / 2, ny + rh / 2)), outline=(200, 150, 80, 255), width=1)
        dd.rounded_rectangle(rect(tub), radius=6, outline=(120, 170, 220, 255), width=1)
        pair.append(img.convert('RGB'))
    sh = Image.new('RGB', (pair[0].width * 2 + 6, pair[0].height), (255, 255, 255)); sh.paste(pair[0], (0, 0)); sh.paste(pair[1], (pair[0].width + 6, 0))
    shots.append(sh)
for i in range(0, len(shots), 7):
    part = shots[i:i + 7]; hmax = max(s.height for s in part)
    sh = Image.new('RGB', (sum(s.width for s in part) + 16 * len(part), hmax), (255, 255, 255)); x = 0
    for s in part: sh.paste(s, (x, 0)); x += s.width + 16
    sh.save(os.path.join(out, f'layouts_{i // 7 + 1}.jpg'), quality=84)

# contact: the nest (unchanged) with the balanced eggs, today-fit vs proposal, on one landscape window and one portrait window
sel = [s for s, r_ in zip(shots, rows) if r_['window'] in ('iPhone 17 Pro landscape', 'iPhone 17 Pro portrait', 'iPad 13" landscape')]
hmax = max(s.height for s in sel); con = Image.new('RGB', (sum(s.width for s in sel) + 16 * len(sel), hmax), (255, 255, 255)); x = 0
for s in sel: con.paste(s, (x, 0)); x += s.width + 16
con.save(os.path.join(out, 'contact_before_after.jpg'), quality=86)

R['windows'] = rows
n = len(rows)
summ = {label: int(sum(r_['coverage_in_drawn_rect'][label] for r_ in rows)) for label in CANDIDATE_ASPECTS}
uncoverable = [r_['window'] for r_ in rows if r_['aspect_needed_in_drawn_rect'] > R['spec_limits']['max_content_aspect_at_current_height']]
uncoverable_flat = [r_['window'] for r_ in rows if r_['aspect_needed_in_drawn_rect'] > max(CANDIDATE_ASPECTS.values())]
R['summary'] = {
    'today_covers_row': int(sum(r_['today_covers_row'] for r_ in rows)),
    'coverage_in_drawn_rect_by_nest_aspect': summ,
    'aspect_needed_range': [min(r_['aspect_needed_in_drawn_rect'] for r_ in rows), max(r_['aspect_needed_in_drawn_rect'] for r_ in rows)],
    'windows_not_coverable_at_current_proportions (aspect > 3.21)': uncoverable,
    'windows_not_coverable_even_at_aspect_4.0': uncoverable_flat,
    'proposal': {'covers_row': int(sum(r_['proposal_covers_row'] for r_ in rows)), 'on_screen': int(sum(r_['proposal_on_screen'] for r_ in rows)),
                 'in_safe': int(sum(r_['proposal_in_safe'] for r_ in rows)), 'overlap_free': int(sum(not r_['proposal_overlaps'] for r_ in rows)),
                 'eggs_rest_in_nest': int(sum(r_['eggs_rest_in_nest'] for r_ in rows)),
                 'overlaps': {r_['window']: r_['proposal_overlaps'] for r_ in rows if r_['proposal_overlaps']}}}
say('')
say(f"{'window':38} {'row pt':>7} {'aspect needed':>13}  today  3.0  3.21  3.5  4.0 | proposal nest pt   covers safe overlaps")
for r_ in rows:
    c = r_['coverage_in_drawn_rect']; v = list(c.values())
    say(f"{r_['window']:38} {r_['egg_row_pt']:7.1f} {r_['aspect_needed_in_drawn_rect']:13.2f}  {'yes' if v[0] else ' no':>5} {'yes' if v[1] else ' no':>4} {'yes' if v[2] else ' no':>5} "
        f"{'yes' if v[3] else ' no':>4} {'yes' if v[4] else ' no':>4} | {r_['proposal_nest_pt'][0]:6.1f}x{r_['proposal_nest_pt'][1]:<6.1f}  {str(r_['proposal_covers_row']):5} "
        f"{str(r_['proposal_in_safe']):5} {r_['proposal_overlaps'] or '-'}")
say('')
say(f"Drawn-rect fit (no code change): the nest needs aspect {R['summary']['aspect_needed_range'][0]}-{R['summary']['aspect_needed_range'][1]}; coverage by nest aspect: {summ}")
say(f"Spec limit: canvas 1536x512 (aspect 3.0); full trimmed width at the current height gives at most {R['spec_limits']['max_content_aspect_at_current_height']}. "
    f"Windows no spec-valid nest at the current proportions can cover in the drawn rect: {len(uncoverable)}/{n} {uncoverable}; "
    f"not even a flattened 4.0:1 nest: {len(uncoverable_flat)}/{n} {uncoverable_flat} (they need {min(r_['aspect_needed_in_drawn_rect'] for r_ in rows if r_['window'] in uncoverable_flat)}-"
    f"{max(r_['aspect_needed_in_drawn_rect'] for r_ in rows)}:1)")
say(f"Sizing proposal (unchanged nest, sized to the egg row x {OVERHANG}): covers {R['summary']['proposal']['covers_row']}/{n}, on screen {R['summary']['proposal']['on_screen']}/{n}, "
    f"in safe area {R['summary']['proposal']['in_safe']}/{n}, overlap-free {R['summary']['proposal']['overlap_free']}/{n}, eggs rest in it {R['summary']['proposal']['eggs_rest_in_nest']}/{n}; "
    f"overlaps: {R['summary']['proposal']['overlaps'] or 'none'}")
json.dump(R, open(os.path.join(out, 'results.json'), 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
open(os.path.join(out, 'measure_output.txt'), 'w').write('\n'.join(lines) + '\n')

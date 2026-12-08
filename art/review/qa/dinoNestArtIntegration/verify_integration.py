#!/usr/bin/env python3
"""Offline verification of the Dinosaur Nursery nest-art integration candidate (branch claude/dino-nest-art-integration-candidate).

Reads the candidate's working tree (or a commit via `git show` when <rev> is given) and pinned references:
  sizing base  b52af97  chatgpt/dino-nest-adaptive-sizing (verified fallback ellipse; read-only QA 5e4dc97)
  nest art     f576884  dino_nest.png (1536x512, visible shell 1194x464 centred), must be bundled byte-identical
  eggs         46bd3ea  balanced egg candidates (only to measure where the eggs' bases are; not bundled here)
  checker      8a38a65  flagship candidate checker (unchanged, read-only)
Checks:
  1. the bundled PoopMachine/Art/Sprites/dino_nest.png is byte-identical to f576884; the unchanged checker passes it;
  2. the Swift change: texture branch (ArtLoader.texture("dino_nest"), canvas width = nestWidth x 1536/1194, height
     from the texture's own aspect, same centre and z) and an else branch that is byte-for-byte the b52af97 ellipse;
  3. in the 14 adaptive windows of scripts/check_carwash_layout.py, with the sprite modelled exactly as coded:
     the VISIBLE nest shell (from the PNG's own alpha) equals the ellipse within 0.5 pt and shares its centre (anchor);
     every egg's base points land on OPAQUE nest pixels; the visible nest is on screen, inside the safe area and clear
     of the back button, tub, foods and ball; the texture is never stretched (sprite aspect = texture aspect);
  4. fallback (texture unavailable): the else branch reproduces b52af97 exactly, so the 5e4dc97 results apply unchanged.
Writes results.json, verify_output.txt and layouts_1/2.jpg (art | fallback per window). Offline only: no build, simulator,
XCTest or device. Usage: python3 verify_integration.py <repo> <out_dir>"""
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
SIZING, NEST_C, EGGS_C, CHECKER, BASE = 'b52af97', 'f576884', '46bd3ea', '8a38a65', '49326ac'
FG = 'PoopMachine/Wonderverse/Games/FunGames.swift'
EGGS = ['spotty', 'stripy', 'dotty']
sha = lambda b: hashlib.sha256(b).hexdigest()
git = lambda *a: subprocess.check_output(['git', '-C', repo, *a])
lines, R, FAILS = [], {'scope': 'offline static/image verification; no build, simulator, XCTest or device'}, []
def say(s=''): print(s); lines.append(s)
def check(name, ok, detail=None):
    R.setdefault('checks', {})[name] = {'pass': bool(ok), **({'detail': detail} if detail is not None else {})}
    if not ok: FAILS.append(name)
    say(f"{'PASS' if ok else 'FAIL'}  {name}" + (f'  {detail}' if detail is not None else ''))

# ---- 1. bundled art ----
bundled = open(os.path.join(repo, 'PoopMachine/Art/Sprites/dino_nest.png'), 'rb').read()
ref = git('show', f'{NEST_C}:art/review/flagships/dinoNursery/dino_nest.png')
check('bundled PoopMachine/Art/Sprites/dino_nest.png is byte-identical to the reviewed f576884 art', bundled == ref, sha(bundled))
others = [p for p in subprocess.check_output(['git', '-C', repo, 'ls-files', '--others', '--cached', 'PoopMachine']).decode().split() if os.path.basename(p).split('.')[0] == 'dino_nest']
check('exactly one bundle file is named dino_nest (ArtLoader finds pictures by name only)', others == ['PoopMachine/Art/Sprites/dino_nest.png'], others)
tmp = tempfile.mkdtemp(prefix='nestint_'); croot = os.path.join(tmp, 'checker')
for p in ('scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'art/approved_baseline.json'):
    os.makedirs(os.path.dirname(os.path.join(croot, p)), exist_ok=True); open(os.path.join(croot, p), 'wb').write(git('show', f'{CHECKER}:{p}'))
spec = importlib.util.spec_from_file_location('cfc', os.path.join(croot, 'scripts/check_flagship_candidates.py'))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
d = os.path.join(tmp, 'nest'); os.mkdir(d)
open(os.path.join(d, 'dino_nest.png'), 'wb').write(bundled)
open(os.path.join(d, 'manifest.json'), 'wb').write(git('show', f'{NEST_C}:art/review/flagships/dinoNursery/manifest.json'))
rc = C.run(d, 'dinoNursery')
spec_path = [e for e in C.load_spec('dinoNursery', os.path.join(croot, 'art/handoff/flagship_assets.csv')) if e['name'] == 'dino_nest'][0]['path']
check('unchanged checker 8a38a65 on the bundled nest: 1 pass, 0 fail; CSV target path is PoopMachine/Art/Sprites/dino_nest.png',
      len(rc['ok']) == 1 and not rc['fails'] and spec_path == 'PoopMachine/Art/Sprites/dino_nest.png', spec_path)

# ---- 2. Swift ----
src = open(os.path.join(repo, FG)).read()
base_src = git('show', f'{SIZING}:{FG}').decode()
need = ['let nestWidth = eggRowWidth * 1.12', 'let nestAspect: CGFloat = 1194.0 / 464.0', 'let nestCenter = CGPoint(x: eggRowCenterX, y: -H * 0.05)',
        'if let art = ArtLoader.texture("dino_nest"), art.size().width > 0 {', 'let canvasWidth = nestWidth * 1536.0 / 1194.0',
        'let nest = SKSpriteNode(texture: art, size: CGSize(width: canvasWidth, height: canvasWidth * art.size().height / art.size().width))',
        'nest.position = nestCenter; nest.zPosition = -5; addChild(nest)']
check('texture branch present exactly as modelled (canvas-compensated width, height from the texture aspect, same centre and z)',
      all(n in src for n in need), [n for n in need if n not in src] or 'all found')
fb_line = 'let nest = SKShapeNode(ellipseOf: CGSize(width: nestWidth, height: nestWidth / nestAspect)); nest.fillColor = UIColor(red: 0.93, green: 0.82, blue: 0.62, alpha: 1); nest.strokeColor = .white; nest.lineWidth = 6'
check('fallback branch: the b52af97 ellipse (same size, colours, 6 pt white stroke), same centre and z, used when the texture is unavailable',
      fb_line in base_src and fb_line in src and src.index('} else {') < src.index(fb_line) and 'nest.position = nestCenter; nest.zPosition = -5; addChild(nest)' in src.split('} else {', 1)[1][:400])
diffstat = git('diff', '--stat', SIZING, '--', FG).decode().strip().splitlines()
R['swift_diff_vs_b52af97'] = git('diff', SIZING, '--', FG).decode()
loader = git('show', f'{BASE}:PoopMachine/Wonderverse/Kit/WonderKit.swift').decode()
check('ArtLoader.texture returns nil when no bundle file exists (Bundle.main.path(...) ?? UIImage(named:) -> guard ... else { return nil })',
      'guard let img = image(name) else { return nil }' in loader and 'Bundle.main.path(forResource: name, ofType: ext)' in loader)

# ---- 3. geometry ----
nest = Image.open(io.BytesIO(bundled)).convert('RGBA'); NW, NH = nest.size
na = np.asarray(nest)[..., 3]; ys, xs = np.nonzero(na > 8); SB = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
opaque = na >= 200
egg_im = {e: Image.open(io.BytesIO(git('show', f'{EGGS_C}:art/review/proposals/dino_eggs_opacity_balance/stills/dino_egg_{e}.png'))).convert('RGBA') for e in EGGS}
shell = {}
for e, im in egg_im.items():
    a = np.asarray(im)[..., 3]; yy, xx = np.nonzero(a > 8); bot = yy.max(); cols = np.nonzero((a[bot - 8:bot + 1] > 8).any(axis=0))[0]
    shell[e] = (cols.min(), cols.max() + 1, bot + 1, xx.min(), xx.max() + 1, yy.min())
EAR = Image.open(io.BytesIO(git('show', f'{BASE}:PoopMachine/Art/Objects/obj_egg.png'))).size; EAR = EAR[0] / EAR[1]
spec2 = importlib.util.spec_from_file_location('cwl', os.path.join(repo, 'scripts/check_carwash_layout.py'))
cwl = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(cwl)
foods_im = {n: Image.open(io.BytesIO(git('show', f'{BASE}:PoopMachine/Art/Objects/obj_{n}.png'))).convert('RGBA') for n in ('leaves', 'melon', 'ball')}
bg = Image.open(io.BytesIO(git('show', f'{BASE}:PoopMachine/Art/Scenes/dinonursery_bg.jpg'))).convert('RGB')
ASPECT = 1194.0 / 464.0
rows, shots = [], []
for name, (W, H, ins) in cwl.WINDOWS.items():
    L = cwl.compute(W, H, ins)
    es = min(W, H) * 0.17; ew, eh = es * min(1.4, EAR), es / max(1, EAR)
    cx, cy = -W * 0.3 + es * 1.1, -H * 0.05
    nest_w = (es * 2.2 + ew) * 1.12
    cw = nest_w * 1536.0 / 1194.0; ch = cw * NH / NW                     # exactly as coded
    spr = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    px = lambda u: spr[0] + u / NW * cw; py = lambda v: spr[3] - v / NH * ch   # texture px -> scene pt (y up)
    vis = (px(SB[0]), py(SB[3]), px(SB[2]), py(SB[1]))
    ell = (cx - nest_w / 2, cy - nest_w / ASPECT / 2, cx + nest_w / 2, cy + nest_w / ASPECT / 2)
    vis_err = max(abs(a_ - b_) for a_, b_ in zip(vis, ell))
    centre_err = max(abs((vis[0] + vis[2]) / 2 - cx), abs((vis[1] + vis[3]) / 2 - cy))
    slots = [(-W * 0.3 + k * es * 1.1 - ew / 2, -H * 0.02 - eh / 2, -W * 0.3 + k * es * 1.1 + ew / 2, -H * 0.02 + eh / 2) for k in range(3)]
    on_nest = []
    for s, e in zip(slots, EGGS):
        bl, br, bb_ = s[0] + shell[e][0] / 640 * ew, s[0] + shell[e][1] / 640 * ew, s[3] - shell[e][2] / 820 * eh
        hits = []
        for x in np.linspace(bl, br, 15):
            u = (x - spr[0]) / cw * NW; v = (spr[3] - bb_) / ch * NH
            hits.append(0 <= int(u) < NW and 0 <= int(v) < NH and bool(opaque[int(v), int(u)]))
        on_nest.append(round(float(np.mean(hits)) * 100, 1))
    tub = (W * 0.12, -H * 0.43, W * 0.48, -H * 0.30)
    foods = []
    for i, n in enumerate(('leaves', 'melon', 'leaves')):
        o = foods_im[n]; ar = o.size[0] / o.size[1]; w_, h_ = es * 0.6 * min(1.4, ar), es * 0.6 / max(1, ar)
        foods.append((n, (-W * 0.4 + i * es * 0.7 - w_ / 2, -H * 0.3 - h_ / 2, -W * 0.4 + i * es * 0.7 + w_ / 2, -H * 0.3 + h_ / 2)))
    o = foods_im['ball']; ar = o.size[0] / o.size[1]; w_, h_ = es * 0.6 * min(1.4, ar), es * 0.6 / max(1, ar)
    ball = (W * 0.3 - w_ / 2, H * 0.2 - h_ / 2, W * 0.3 + w_ / 2, H * 0.2 + h_ / 2)
    overl = sorted(n for n, r_ in [('back', L['back']), ('tub', tub), ('ball', ball), *[(f'food:{n}', f) for n, f in foods]] if cwl.inter(vis, r_))
    row = {'window': name, 'sprite_pt': [round(cw, 1), round(ch, 1)], 'visible_shell_pt': [round(vis[2] - vis[0], 1), round(vis[3] - vis[1], 1)],
           'fallback_ellipse_pt': [round(ell[2] - ell[0], 1), round(ell[3] - ell[1], 1)], 'visible_vs_ellipse_max_err_pt': round(vis_err, 3),
           'anchor_centre_err_pt': round(centre_err, 3), 'egg_base_on_opaque_nest_pct': on_nest,
           'stretch': round((cw / ch) / (NW / NH), 6), 'on_screen': cwl.inside(vis, (-W / 2, -H / 2, W / 2, H / 2)), 'in_safe': cwl.inside(vis, L['safe']), 'overlaps': overl}
    rows.append(row)
    k_ = 0.5; Wi, Hi = int(W * k_), int(H * k_)
    s_ = max(Wi / bg.width, Hi / bg.height); bbg = bg.resize((int(bg.width * s_) + 1, int(bg.height * s_) + 1))
    base_img = bbg.crop(((bbg.width - Wi) // 2, (bbg.height - Hi) // 2, (bbg.width - Wi) // 2 + Wi, (bbg.height - Hi) // 2 + Hi)).convert('RGBA')
    to = lambda x, y: (int(round((x + W / 2) * k_)), int(round((H / 2 - y) * k_)))
    def rect(r_): (x0, y1), (x1, y0) = to(r_[0], r_[1]), to(r_[2], r_[3]); return (x0, y0, x1, y1)
    pair = []
    for mode in ('art', 'fallback'):
        img = base_img.copy(); dd = ImageDraw.Draw(img)
        if mode == 'art':
            x0, y0, x1, y1 = rect(spr); img.alpha_composite(nest.resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
        else:
            dd.ellipse(rect(ell), fill=(237, 209, 158, 255), outline=(255, 255, 255, 255), width=max(1, int(6 * k_)))
        for s, e in zip(slots, EGGS):
            x0, y0, x1, y1 = rect(s); img.alpha_composite(egg_im[e].resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
        for n, f in foods:
            x0, y0, x1, y1 = rect(f); img.alpha_composite(foods_im[n].resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
        x0, y0, x1, y1 = rect(ball); img.alpha_composite(foods_im['ball'].resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
        dd = ImageDraw.Draw(img); dd.rectangle(rect(L['back']), outline=(90, 140, 230, 255), width=2); dd.rounded_rectangle(rect(tub), radius=6, outline=(120, 170, 220, 255), width=1)
        pair.append(img.convert('RGB'))
    shp = Image.new('RGB', (pair[0].width * 2 + 6, pair[0].height), (255, 255, 255)); shp.paste(pair[0], (0, 0)); shp.paste(pair[1], (pair[0].width + 6, 0)); shots.append(shp)
for i in range(0, len(shots), 7):
    part = shots[i:i + 7]; hmax = max(s.height for s in part)
    shx = Image.new('RGB', (sum(s.width for s in part) + 16 * len(part), hmax), (255, 255, 255)); x = 0
    for s in part: shx.paste(s, (x, 0)); x += s.width + 16
    shx.save(os.path.join(out, f'layouts_{i // 7 + 1}.jpg'), quality=84)
R['windows'] = rows
say('')
say(f"{'window':38} {'sprite (canvas) pt':>18} {'visible shell pt':>16} {'ellipse pt':>13} {'err':>5} {'egg bases on opaque nest %':>27} safe overlaps")
for r_ in rows:
    say(f"{r_['window']:38} {r_['sprite_pt'][0]:8.1f}x{r_['sprite_pt'][1]:<8.1f} {r_['visible_shell_pt'][0]:7.1f}x{r_['visible_shell_pt'][1]:<7.1f} "
        f"{r_['fallback_ellipse_pt'][0]:6.1f}x{r_['fallback_ellipse_pt'][1]:<6.1f} {r_['visible_vs_ellipse_max_err_pt']:5.2f} {str(r_['egg_base_on_opaque_nest_pct']):>27} "
        f"{str(r_['in_safe']):5} {','.join(r_['overlaps']) or '-'}")
say('')
check('visible nest shell equals the verified fallback ellipse (within 0.5 pt) and shares its centre (anchor within 0.5 pt) in 14/14',
      all(r_['visible_vs_ellipse_max_err_pt'] <= 0.5 and r_['anchor_centre_err_pt'] <= 0.5 for r_ in rows),
      f"max error {max(r_['visible_vs_ellipse_max_err_pt'] for r_ in rows)} pt, centre {max(r_['anchor_centre_err_pt'] for r_ in rows)} pt")
check('never stretched: sprite aspect equals the texture aspect (1536:512) in 14/14', all(abs(r_['stretch'] - 1) < 1e-9 for r_ in rows))
check('every egg base lands on opaque nest pixels in 14/14 windows (>= 80 % of each base width)',
      all(min(r_['egg_base_on_opaque_nest_pct']) >= 80 for r_ in rows), {r_['window']: r_['egg_base_on_opaque_nest_pct'] for r_ in rows if min(r_['egg_base_on_opaque_nest_pct']) < 100} or 'all 100 %')
check('visible nest on screen and inside the safe area in 14/14; clear of back button, tub, foods and ball in 14/14',
      all(r_['on_screen'] and r_['in_safe'] and not r_['overlaps'] for r_ in rows))
fb = json.loads(git('show', '5e4dc97:art/review/qa/dinoNestSizingReview/results.json'))
check('fallback (texture unavailable) = b52af97 geometry, verified at 5e4dc97: all egg bases on the ellipse, safe and overlap-free in 14/14',
      fb['result'] == 'pass' and all(w['in_safe'] and not w['overlaps'] and all(s['base_width_inside_pct'] == 100 for s in w['support']) for w in fb['windows']))
R['result'] = 'pass' if not FAILS else 'see failed checks'; R['failed_checks'] = FAILS
json.dump(R, open(os.path.join(out, 'results.json'), 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
open(os.path.join(out, 'verify_output.txt'), 'w').write('\n'.join(lines) + '\n')
print('RESULT:', R['result'], f"({len(R['checks']) - len(FAILS)}/{len(R['checks'])} checks pass)")

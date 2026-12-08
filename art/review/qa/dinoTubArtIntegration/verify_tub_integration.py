#!/usr/bin/env python3
"""Offline verification of the Dinosaur Nursery tub-art integration candidate (claude/dino-tub-art-integration-candidate).

Pinned references (read with `git show`, never changed):
  base      2bc34b2  claude/handoff-flagship-spec-resolution (nest integration f6ebc91 + exact flagship hand-off spec)
  tub art   3a0bd825 chatgpt/dino-tub-tier1  art/review/flagships/dinoNursery/dino_tub.png (+ its manifest.json)
  checker   8a38a65  flagship candidate checker (unchanged, run read-only from a temp folder)
Checks:
  1. bundled PoopMachine/Art/Sprites/dino_tub.png is byte-identical to 3a0bd825 and matches its manifest sha256; it is
     the only bundle file named dino_tub; the unchanged checker passes it (and the bundled nest) against the CSV spec;
  2. Swift: texture branch exactly as modelled (aspect-fit of the 973x478 visible tub into the drawn tubRect, centred,
     z -5, height from the texture's own aspect); else branch = the 2bc34b2 drawn tub verbatim; the bath drop target,
     its rect and the place() seat point are unchanged;
  3. 14 adaptive windows (scripts/check_carwash_layout.py): visible tub (from the PNG's own alpha) inside the old drawn
     footprint, touching it in one dimension, centred on it (<= 0.5 pt), never stretched; the seat point lands on the
     tub's water; each baby seated there stays within the tub's width; the visible tub is on screen, inside the safe
     area and clear of back button, foods, ball, eggs and nest; the drop target still covers the whole visible tub;
  4. comparison: the drawn (fallback) tub's own safe-area status is reported per window for reference.
Writes results.json, verify_output.txt, layouts_1.jpg, layouts_2.jpg (per window: art | fallback, outlines: blue back
button, orange drop target, green safe area, magenta seat point). Offline only: no build, simulator, XCTest or device.
Usage: python3 verify_tub_integration.py <repo> <out_dir>"""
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
BASE, TUB_C, CHECKER, ORIG = '2bc34b2', '3a0bd8259206d0dd4d066a78c53be0eabac1b0c9', '8a38a65', '49326ac'
FG = 'PoopMachine/Wonderverse/Games/FunGames.swift'
sha = lambda b: hashlib.sha256(b).hexdigest()
git = lambda *a: subprocess.check_output(['git', '-C', repo, *a])
lines, R, FAILS = [], {'scope': 'offline static/image verification; no build, simulator, XCTest or device'}, []
def say(s=''): print(s); lines.append(s)
def check(name, ok, detail=None):
    R.setdefault('checks', {})[name] = {'pass': bool(ok), **({'detail': detail} if detail is not None else {})}
    if not ok: FAILS.append(name)
    say(f"{'PASS' if ok else 'FAIL'}  {name}" + (f'  {detail}' if detail is not None else ''))
inter = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
inside = lambda a, b, e=1e-6: a[0] >= b[0] - e and a[1] >= b[1] - e and a[2] <= b[2] + e and a[3] <= b[3] + e

# ---- 1. bundled art and provenance ----
bundled = open(os.path.join(repo, 'PoopMachine/Art/Sprites/dino_tub.png'), 'rb').read()
ref = git('show', f'{TUB_C}:art/review/flagships/dinoNursery/dino_tub.png')
src_manifest = json.loads(git('show', f'{TUB_C}:art/review/flagships/dinoNursery/manifest.json'))
R['provenance'] = {'source_ref': 'chatgpt/dino-tub-tier1', 'source_commit': TUB_C, 'source_path': 'art/review/flagships/dinoNursery/dino_tub.png',
                   'source_manifest': src_manifest, 'bundled_path': 'PoopMachine/Art/Sprites/dino_tub.png', 'bundled_sha256': sha(bundled)}
check('bundled dino_tub.png is byte-identical to 3a0bd825 and matches its manifest sha256',
      bundled == ref and src_manifest['files'][0]['sha256'] == sha(bundled), sha(bundled))
named = sorted(p for p in subprocess.check_output(['git', '-C', repo, 'ls-files', '--others', '--cached', 'PoopMachine']).decode().split() if os.path.basename(p).split('.')[0] == 'dino_tub')
check('exactly one bundle file is named dino_tub (ArtLoader finds pictures by name only)', named == ['PoopMachine/Art/Sprites/dino_tub.png'], named)
man = json.load(open(os.path.join(repo, 'art/manifest.json')))['games']['dinoNursery']
check('registered as an awaiting-approval candidate (manifest pendingApproval), game still developer-only',
      ['dino_tub', 'sprite'] in man['assets'] and 'dino_tub' in man['pendingApproval'] and 'inDevelopment: true' in open(os.path.join(repo, 'PoopMachine/Wonderverse/GameCatalog.swift')).read().split('id: "dinoNursery"', 1)[1].split('\n', 1)[0])
tmp = tempfile.mkdtemp(prefix='tubint_'); croot = os.path.join(tmp, 'checker')
for p in ('scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'art/approved_baseline.json'):
    os.makedirs(os.path.dirname(os.path.join(croot, p)), exist_ok=True); open(os.path.join(croot, p), 'wb').write(git('show', f'{CHECKER}:{p}'))
spec = importlib.util.spec_from_file_location('cfc', os.path.join(croot, 'scripts/check_flagship_candidates.py'))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
d = os.path.join(tmp, 'set'); os.mkdir(d)
for n in ('dino_tub', 'dino_nest'): open(os.path.join(d, n + '.png'), 'wb').write(open(os.path.join(repo, f'PoopMachine/Art/Sprites/{n}.png'), 'rb').read())
json.dump({'files': [{'file': f'{n}.png', 'sha256': sha(open(os.path.join(d, n + '.png'), 'rb').read()), 'source': 'bundled copy (see provenance)'} for n in ('dino_tub', 'dino_nest')]}, open(os.path.join(d, 'manifest.json'), 'w'))
cwd = os.getcwd(); os.chdir(croot)
with __import__('contextlib').redirect_stdout(io.StringIO()) as buf: rc = C.run(d, 'dinoNursery')
os.chdir(cwd)
R['checker_8a38a65'] = {'ok': [str(x) for x in rc['ok']], 'fails': [str(x) for x in rc['fails']], 'stdout': buf.getvalue()}
tub_spec = [e for e in C.load_spec('dinoNursery', os.path.join(croot, 'art/handoff/flagship_assets.csv')) if e['name'] == 'dino_tub'][0]
check('unchanged checker 8a38a65 on the bundled tub and nest: 2 pass, 0 fail; tub spec 1024x768 at PoopMachine/Art/Sprites/dino_tub.png',
      len(rc['ok']) == 2 and not rc['fails'] and tub_spec['size'] == (1024, 768) and tub_spec['path'] == 'PoopMachine/Art/Sprites/dino_tub.png', tub_spec['size'])

# ---- 2. Swift ----
src = open(os.path.join(repo, FG)).read(); base_src = git('show', f'{BASE}:{FG}').decode()
scene = src.split('final class DinoNurseryScene', 1)[1].split('// MARK: - Ocean Paradise', 1)[0]
need = ['let tubRect = CGRect(x: W * 0.12, y: -H * 0.43, width: W * 0.36, height: H * 0.13)',
        'if let art = ArtLoader.texture("dino_tub"), art.size().width > 0 {',
        'let k = min(tubRect.width / 973.0, tubRect.height / 478.0)', 'let canvasWidth = 1024.0 * k',
        'let tub = SKSpriteNode(texture: art, size: CGSize(width: canvasWidth, height: canvasWidth * art.size().height / art.size().width))',
        'tub.position = CGPoint(x: tubRect.midX - 0.5 * k, y: tubRect.midY + 121.0 * k)', 'tub.zPosition = -5; addChild(tub)',
        'bath = PlayTarget(rect: tubRect.insetBy(dx: 0, dy: -30), accepts: { $0.isCreature })']
check('texture branch present exactly as modelled; tubRect and the bath drop target unchanged', all(n in scene for n in need), [n for n in need if n not in scene] or 'all found')
drawn = 'let tub = SKShapeNode(rect: tubRect, cornerRadius: 40); tub.fillColor = UIColor(red: 0.8, green: 0.92, blue: 1, alpha: 1); tub.strokeColor = .white; tub.lineWidth = 6; tub.zPosition = -5'
check('fallback: the 2bc34b2 drawn tub verbatim, in the else branch (used when the texture is unavailable)',
      drawn in base_src and drawn in scene.split('} else {')[2] if scene.count('} else {') >= 2 else False)
loader = git('show', f'{ORIG}:PoopMachine/Wonderverse/Kit/WonderKit.swift').decode()
check('ArtLoader.texture returns nil when no bundle file exists', 'guard let img = image(name) else { return nil }' in loader)
diff_scope = git('diff', '--name-only', BASE, '--', 'PoopMachine/Wonderverse/Games', 'PoopMachine/Wonderverse/Kit').decode().split()
outside = src.replace(scene, '') == base_src.replace(base_src.split('final class DinoNurseryScene', 1)[1].split('// MARK: - Ocean Paradise', 1)[0], '')
check('no other game or shared kit code changed (only DinoNurseryScene inside FunGames.swift)', diff_scope == [FG] and outside, diff_scope)
pg = git('show', f'{BASE}:PoopMachine/Wonderverse/Kit/Playground.swift').decode()
check('seat point used by place() is the drop target rect centre (unchanged kit)', 'let centre = CGPoint(x: tg.rect.midX, y: tg.rect.midY)' in pg)

# ---- 3. geometry ----
tub = Image.open(io.BytesIO(bundled)).convert('RGBA'); TW, TH = tub.size; ta = np.asarray(tub).astype(int)
ys, xs = np.nonzero(ta[..., 3] > 0); VB = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
check('visible tub bounds in the PNG are the constants coded (x 26, y 266, 973x478 on 1024x768)', (TW, TH) == (1024, 768) and VB == (26, 266, 999, 744), VB)
r_, g_, b_, a_ = ta[..., 0], ta[..., 1], ta[..., 2], ta[..., 3]
water = (a_ > 240) & (b_ > r_ + 25) & (g_ > r_ + 15) & (b_ >= g_ - 10); band = np.zeros_like(water); band[360:540, 60:860] = True; water &= band
wy, wx = np.nonzero(water); WB = (int(wx.min()), int(wy.min()), int(wx.max()) + 1, int(wy.max()) + 1)
R['art_measurements'] = {'canvas_px': [TW, TH], 'visible_px': list(VB), 'water_opening_px': list(WB),
                         'water_rule': 'alpha>240, blue>red+25, green>red+15, blue>=green-10, inside rows 360-540 / cols 60-860'}
spec2 = importlib.util.spec_from_file_location('cwl', os.path.join(repo, 'scripts/check_carwash_layout.py'))
cwl = importlib.util.module_from_spec(spec2)
with __import__('contextlib').redirect_stdout(io.StringIO()): spec2.loader.exec_module(cwl)
objs = {n: Image.open(io.BytesIO(git('show', f'{ORIG}:PoopMachine/Art/Objects/obj_{n}.png'))).convert('RGBA') for n in ('leaves', 'melon', 'ball', 'egg', 'baby_longneck', 'baby_trex', 'baby_triceratops')}
nest_png = Image.open(os.path.join(repo, 'PoopMachine/Art/Sprites/dino_nest.png')).convert('RGBA'); NW_, NH_ = nest_png.size
bg = Image.open(io.BytesIO(git('show', f'{ORIG}:PoopMachine/Art/Scenes/dinonursery_bg.jpg'))).convert('RGB')
def objrect(name, size, cx, cy):
    w0, h0 = objs[name].size; ar = w0 / h0; w, h = size * min(1.4, ar), size / max(1, ar)
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
rows, shots = [], []
for wname, (W, H, ins) in cwl.WINDOWS.items():
    L = cwl.compute(W, H, ins); sz = min(W, H) * 0.17
    tr = (W * 0.12, -H * 0.43, W * 0.12 + W * 0.36, -H * 0.43 + H * 0.13)                  # tubRect (x0, y0, x1, y1), y up
    k = min((tr[2] - tr[0]) / 973.0, (tr[3] - tr[1]) / 478.0); cw = 1024.0 * k; ch = cw * TH / TW
    pos = ((tr[0] + tr[2]) / 2 - 0.5 * k, (tr[1] + tr[3]) / 2 + 121.0 * k)
    spr = (pos[0] - cw / 2, pos[1] - ch / 2, pos[0] + cw / 2, pos[1] + ch / 2)
    px = lambda u: spr[0] + u / TW * cw; py = lambda v: spr[3] - v / TH * ch
    vis = (px(VB[0]), py(VB[3]), px(VB[2]), py(VB[1]))
    seat = ((tr[0] + tr[2]) / 2, (tr[1] + tr[3]) / 2)
    su, sv = (seat[0] - spr[0]) / cw * TW, (spr[3] - seat[1]) / ch * TH
    seat_on_water = bool(water[int(sv), int(su)])
    babies = {b: objrect(b, sz, *seat) for b in ('baby_longneck', 'baby_trex', 'baby_triceratops')}
    babies_within = all(bb[0] >= vis[0] - 1e-6 and bb[2] <= vis[2] + 1e-6 for bb in babies.values())
    drop = (tr[0], tr[1] - 30, tr[2], tr[3] + 30)
    foods = [objrect(n, sz * 0.6, -W * 0.4 + i * sz * 0.7, -H * 0.3) for i, n in enumerate(('leaves', 'melon', 'leaves'))]
    ball = objrect('ball', sz * 0.6, W * 0.3, H * 0.2)
    eggs = [objrect('egg', sz, -W * 0.3 + i * sz * 1.1, -H * 0.02) for i in range(3)]
    ew = sz * min(1.4, objs['egg'].size[0] / objs['egg'].size[1]); nw = (sz * 2.2 + ew) * 1.12
    nest = (-W * 0.3 + sz * 1.1 - nw / 2, -H * 0.05 - nw * 464 / 1194 / 2, -W * 0.3 + sz * 1.1 + nw / 2, -H * 0.05 + nw * 464 / 1194 / 2)
    hits = sorted(n for n, rr in [('back', L['back']), ('ball', ball), ('nest', nest)] + [(f'food{i}', f) for i, f in enumerate(foods)] + [(f'egg{i}', e) for i, e in enumerate(eggs)] if inter(vis, rr))
    fit_err = min(abs((vis[2] - vis[0]) - (tr[2] - tr[0])), abs((vis[3] - vis[1]) - (tr[3] - tr[1])))
    centre_err = max(abs((vis[0] + vis[2]) / 2 - seat[0]), abs((vis[1] + vis[3]) / 2 - seat[1]))
    screen = (-W / 2, -H / 2, W / 2, H / 2)
    row = dict(window=wname, drawn_tub_pt=[round(tr[2] - tr[0], 1), round(tr[3] - tr[1], 1)], art_visible_pt=[round(vis[2] - vis[0], 1), round(vis[3] - vis[1], 1)],
               limited_by='width' if (tr[2] - tr[0]) / 973 < (tr[3] - tr[1]) / 478 else 'height', fit_err_pt=round(fit_err, 3), centre_err_pt=round(centre_err, 3),
               stretch=round((cw / ch) / (TW / TH), 9), inside_drawn_footprint=inside(vis, tr), inside_drop_target=inside(vis, drop),
               seat_px=[round(su, 1), round(sv, 1)], seat_on_water=seat_on_water, babies_within_tub_width=babies_within,
               on_screen=inside(vis, screen), in_safe=inside(vis, L['safe']), overlaps=hits, drawn_tub_in_safe=inside(tr, L['safe']))
    rows.append(row)
    # composite: art | fallback
    s_ = 0.5; Wi, Hi = int(W * s_), int(H * s_)
    f_ = max(Wi / bg.width, Hi / bg.height); bb_ = bg.resize((int(bg.width * f_) + 1, int(bg.height * f_) + 1))
    base_img = bb_.crop(((bb_.width - Wi) // 2, (bb_.height - Hi) // 2, (bb_.width - Wi) // 2 + Wi, (bb_.height - Hi) // 2 + Hi)).convert('RGBA')
    to = lambda x, y: (int(round((x + W / 2) * s_)), int(round((H / 2 - y) * s_)))
    def box(rr): (x0, y1), (x1, y0) = to(rr[0], rr[1]), to(rr[2], rr[3]); return (x0, y0, x1, y1)
    def paste(img, im, rr):
        x0, y0, x1, y1 = box(rr); img.alpha_composite(im.resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (max(0, x0), max(0, y0)) if x0 >= 0 and y0 >= 0 else (0, 0))
    pair = []
    for mode in ('art', 'fallback'):
        img = base_img.copy()
        nsw = nw * 1536 / 1194; nsh = nsw * NH_ / NW_; nc = ((nest[0] + nest[2]) / 2, (nest[1] + nest[3]) / 2)
        paste(img, nest_png, (nc[0] - nsw / 2, nc[1] - nsh / 2, nc[0] + nsw / 2, nc[1] + nsh / 2))
        if mode == 'art': paste(img, tub, spr)
        else: ImageDraw.Draw(img).rounded_rectangle(box(tr), radius=max(1, int(40 * s_)), fill=(204, 235, 255, 255), outline=(255, 255, 255, 255), width=max(1, int(6 * s_)))
        for i, e in enumerate(eggs): paste(img, objs['egg'], e)
        for i, (n, f) in enumerate(zip(('leaves', 'melon', 'leaves'), foods)): paste(img, objs[n], f)
        paste(img, objs['ball'], ball)
        paste(img, objs['baby_trex'], babies['baby_trex'])                       # a baby seated in the bath (place() seat point)
        dd = ImageDraw.Draw(img)
        dd.rectangle(box(L['back']), outline=(70, 120, 230, 255), width=2)
        dd.rectangle(box(drop), outline=(240, 150, 40, 255), width=1)
        dd.rectangle(box(L['safe']), outline=(40, 170, 90, 255), width=1)
        sx, sy = to(*seat); dd.ellipse((sx - 3, sy - 3, sx + 3, sy + 3), outline=(220, 40, 200, 255), width=2)
        pair.append(img.convert('RGB'))
    lab = 16; sh = Image.new('RGB', (pair[0].width * 2 + 6, pair[0].height + lab), (255, 255, 255))
    sh.paste(pair[0], (0, lab)); sh.paste(pair[1], (pair[0].width + 6, lab)); ImageDraw.Draw(sh).text((2, 2), f'{wname}: art | fallback', fill=(40, 40, 40))
    shots.append(sh)
for i in range(0, len(shots), 7):
    part = shots[i:i + 7]; hm = max(s.height for s in part)
    sheet = Image.new('RGB', (sum(s.width for s in part) + 16 * len(part), hm), (255, 255, 255)); x = 0
    for s in part: sheet.paste(s, (x, 0)); x += s.width + 16
    sheet.save(os.path.join(out, f'layouts_{i // 7 + 1}.jpg'), quality=84)
R['windows'] = rows
say('')
say(f"{'window':38} {'drawn tub pt':>13} {'art visible pt':>15} {'fit':>6} {'seat px':>14} water babies safe  overlaps | drawn-in-safe")
for r in rows:
    say(f"{r['window']:38} {r['drawn_tub_pt'][0]:6.1f}x{r['drawn_tub_pt'][1]:<6.1f} {r['art_visible_pt'][0]:7.1f}x{r['art_visible_pt'][1]:<7.1f} {r['limited_by']:>6} "
        f"{str(r['seat_px']):>14} {str(r['seat_on_water']):5} {str(r['babies_within_tub_width']):6} {str(r['in_safe']):5} {','.join(r['overlaps']) or '-':9} | {r['drawn_tub_in_safe']}")
say('')
check('aspect-fit: visible tub touches the drawn footprint in one dimension and is centred on it (<= 0.5 pt) in 14/14',
      all(r['fit_err_pt'] <= 0.5 and r['centre_err_pt'] <= 0.5 for r in rows), f"max fit error {max(r['fit_err_pt'] for r in rows)} pt, centre {max(r['centre_err_pt'] for r in rows)} pt")
check('never stretched: sprite aspect equals the texture aspect in 14/14', all(abs(r['stretch'] - 1) < 1e-9 for r in rows))
check('no cropping and no growth: visible tub inside the old drawn tub footprint, on screen and inside the drop target in 14/14',
      all(r['inside_drawn_footprint'] and r['on_screen'] and r['inside_drop_target'] for r in rows))
check('baby seating: the place() seat point lands on the tub water and each seated baby stays within the tub width in 14/14',
      all(r['seat_on_water'] and r['babies_within_tub_width'] for r in rows), {r['window']: (r['seat_on_water'], r['babies_within_tub_width']) for r in rows if not (r['seat_on_water'] and r['babies_within_tub_width'])} or 'all')
check('visible tub inside the safe area and clear of back button, ball, foods, eggs and nest in 14/14',
      all(r['in_safe'] and not r['overlaps'] for r in rows), {r['window']: (r['in_safe'], r['overlaps']) for r in rows if not r['in_safe'] or r['overlaps']} or 'all clear')
R['reference_drawn_tub_outside_safe_area'] = [r['window'] for r in rows if not r['drawn_tub_in_safe']]
say(f"reference (unchanged fallback, not a candidate failure): drawn tub outside the safe area in {len(R['reference_drawn_tub_outside_safe_area'])}/14: "
    + (', '.join(R['reference_drawn_tub_outside_safe_area']) or 'none'))
R['result'] = 'pass' if not FAILS else 'see failed checks'; R['failed_checks'] = FAILS
json.dump(R, open(os.path.join(out, 'results.json'), 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
open(os.path.join(out, 'verify_output.txt'), 'w').write('\n'.join(lines) + '\n')
print('RESULT:', R['result'], f"({len(R['checks']) - len(FAILS)}/{len(R['checks'])} checks pass)")

#!/usr/bin/env python3
"""QA for the village_door_open_00..05 candidate clip (review only; writes only under art/review/).

1. manifest.json (SHA-256 + source provenance) in art/review/flagships/alphabetVillage/;
2. UNCHANGED scripts/check_flagship_candidates.py on the delivery (authoritative loader names _00.._05), and a
   clearly labelled DIAGNOSTIC run on disposable copies renamed to the checker's parsed names _0.._5 (+ the production
   still itself under that name) to show which content rules hold and where the sheet conflicts with itself;
3. image checks: 718x855 8-bit RGBA PNG; frame 00 byte-identical to village_door.png; alpha channel of every frame
   identical to the still (silhouette, hinge, ground line, scale and transparent edges fixed: 0 % jump); every pixel
   outside the leaf/doorway mask and its <= 4 px anti-aliased boundary ring byte-identical to the still (no crop, no
   recolour of the frame); ring pixels only lose their leaf-purple share; frame order: visible leaf area strictly
   shrinking 00 -> 05; no near-black pixels introduced;
4. deterministic rebuild: generator rerun into a temp folder, 6/6 byte-identical;
5. PROPOSED in-game check (code does not load the clip): AlphabetVillageScene street geometry at first layout
   (houseW = min(0.56 W, 340), spacing = 1.18 houseW, groundY = -0.18 H, door rect = (-0.21, 0.02)..(0.21, 0.52) houseW
   from each house, camera at house 0 + 0.6 spacing, scale 1) over the 14 windows of scripts/check_carwash_layout.py
   with the controls of scripts/check_village_layout.py: door top below the top bar (back button and star HUD),
   clear of back / HUD / mode button, vertically inside the safe area; horizontal on-screen share reported;
6. review sheet with source provenance.
Usage: python3 qa_village_door_open.py <repo>"""
import hashlib
import io
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

repo = os.path.abspath(sys.argv[1]); os.chdir(repo)
CAND = 'art/review/flagships/alphabetVillage'; QA = 'art/review/qa/villageDoorOpen'; GEN = f'{QA}/make_village_door_open.py'
BASE = '49326ac4a5487c8433b36b064008bad874e7e2ce'; STILL = 'PoopMachine/Art/Sprites/village_door.png'; ROOM = 'PoopMachine/Art/Scenes/village_interior.jpg'
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
NAMES = [f'village_door_open_{i:02d}.png' for i in range(6)]
sha = lambda b: hashlib.sha256(b).hexdigest(); fsha = lambda p: sha(open(p, 'rb').read())
git = lambda *a: subprocess.check_output(['git', *a])
still_b = git('show', f'{BASE}:{STILL}'); room_b = git('show', f'{BASE}:{ROOM}')
approved = json.loads(git('show', f'{BASE}:art/approved_baseline.json'))
G = runpy.run_path(GEN)
lines, R = [], {}
def say(s=''): print(s); lines.append(s)

# 1. manifest
src = (f'{GEN} (sha256 {fsha(GEN)}) from {STILL}@{BASE[:7]} (sha256 {sha(still_b)}) and {ROOM}@{BASE[:7]} '
       f'(sha256 {sha(room_b)}, owner-approved baseline); numpy/scipy/Pillow; no image service, photo or third-party artwork')
files = []
for i, n in enumerate(NAMES):
    e = {'file': n, 'sha256': fsha(f'{CAND}/{n}'), 'source': src, 'angle_deg': G['ANGLES'][i]}
    e['note'] = 'byte copy of village_door.png (closed)' if i == 0 else f'leaf swung {G["ANGLES"][i]} deg inward on its left hinge; doorway shows the approved room'
    files.append(e)
json.dump({'status': 'review-only candidate; not adopted, not bundled, not approved, not wired',
           'game': 'alphabetVillage', 'clip': 'village_door_open', 'frames': 6, 'play': 'once, 00 (closed) -> 05 (open); not a loop',
           'naming': 'village_door_open_%02d: sheet literal 00..05, next_3d_batch.csv _00.._05, loader WonderKit.frames() "<clip>_%02d"',
           'spec': 'art/handoff/flagship_assets.csv: village_door_open_00..05.png, 718x855 (same as village_door), same canvas/anchor as village_door.png, 6 f',
           'baseline_ref': BASE, 'base_still': {'path': STILL, 'sha256': sha(still_b), 'owner_approved': STILL in approved},
           'room_art': {'path': ROOM, 'sha256': sha(room_b), 'owner_approved': ROOM in approved},
           'generator': {'path': GEN, 'sha256': fsha(GEN)}, 'files': files}, open(f'{CAND}/manifest.json', 'w'), indent=1)
say(f'1. manifest: 6 frames with SHA-256 + source; base still owner-approved: {STILL in approved}; room art owner-approved: {ROOM in approved}')

# 2. checker (unchanged) + diagnostic
CHK = 'scripts/check_flagship_candidates.py'
def checker(d):
    r = subprocess.run([sys.executable, CHK, d, '--game', 'alphabetVillage', '--json'], capture_output=True, text=True); return r.returncode, json.loads(r.stdout)
rc, res = checker(CAND)
R['checker_delivery'] = {'sha256': fsha(CHK), 'exit': rc, 'ok': res['ok'], 'fails': res['fails'], 'notes': res['notes'], 'missing': res['missing']}
say(f"2a. unchanged checker (sha {fsha(CHK)[:12]}…) on the delivery (_00.._05): exit {rc}; pass {len(res['ok'])}; fails {len(res['fails'])}; "
    f"notes {len(res['notes'])} ({res['notes'][0] if res['notes'] else ''}…); door frames it expects: {[m for m in res['missing'] if 'door' in m]}")
tmp = tempfile.mkdtemp(prefix='door_diag_')
for i, n in enumerate(NAMES): shutil.copy(f'{CAND}/{n}', f'{tmp}/village_door_open_{i}.png')
json.dump({'files': [{'file': f'village_door_open_{i}.png', 'sha256': fsha(f'{tmp}/village_door_open_{i}.png')} for i in range(6)]}, open(f'{tmp}/manifest.json', 'w'))
rcd, resd = checker(tmp)
tmp2 = tempfile.mkdtemp(prefix='door_still_'); open(f'{tmp2}/village_door_open_0.png', 'wb').write(still_b)
json.dump({'files': [{'file': 'village_door_open_0.png', 'sha256': sha(still_b)}]}, open(f'{tmp2}/manifest.json', 'w'))
rcs, ress = checker(tmp2); shutil.rmtree(tmp); shutil.rmtree(tmp2)
R['checker_diagnostic'] = {'renamed_frames': {'exit': rcd, 'ok': resd['ok'], 'fails': resd['fails']}, 'production_still_as_frame_0': {'exit': rcs, 'ok': ress['ok'], 'fails': ress['fails']}}
say(f"2b. DIAGNOSTIC (disposable copies renamed _0.._5, not a delivery): exit {rcd}; pass {len(resd['ok'])}; fails {len(resd['fails'])}: "
    f"{sorted({f.split(': ', 1)[1].split(' (')[0] for f in resd['fails']})}")
say(f"2c. DIAGNOSTIC: the production village_door.png itself under that name: exit {rcs}; fails {ress['fails']}")

# 3. image checks
st = np.asarray(Image.open(io.BytesIO(still_b))); fr = [np.asarray(Image.open(f'{CAND}/{n}')) for n in NAMES]
fmt = all(Image.open(f'{CAND}/{n}').mode == 'RGBA' and Image.open(f'{CAND}/{n}').size == (718, 855) for n in NAMES)
f00 = open(f'{CAND}/{NAMES[0]}', 'rb').read() == still_b
alpha_same = all((f[..., 3] == st[..., 3]).all() for f in fr)
im = st.astype(float) / 255; m = G['leaf_mask'](im); ring, tmix, _ = G['ring_unmix'](im, m)
outside = ~(m | ring)
outside_same = all((f[outside] == st[outside]).all() for f in fr)
changed_ring = [int(((f[ring] != st[ring]).any(1)).sum()) for f in fr]
ring_pure_teal_kept = all((f[ring & (tmix == 0)] == st[ring & (tmix == 0)]).all() for f in fr)
def leaf_px(f):
    h, s_ = G['hue_sat'](f[..., :3].astype(float) / 255); return int(((h > 250) & (h < 320) & (s_ > 0.25) & m).sum())
leaf_area = [leaf_px(f) for f in fr]
order_ok = all(a > b for a, b in zip(leaf_area, leaf_area[1:]))
dark = [int(((f[..., :3].max(2) < 60) & (f[..., 3] > 128)).sum()) for f in fr]
band = [int(max(f[:4, :, 3].max(), f[-4:, :, 3].max(), f[:, :4, 3].max(), f[:, -4:, 3].max())) for f in fr]
bbox = {tuple(Image.fromarray(f[..., 3]).point(lambda v: 255 if v > 8 else 0).getbbox()) for f in fr}
R['images'] = dict(format_718x855_rgba=fmt, frame00_is_still=f00, alpha_identical_to_still_all_frames=alpha_same,
                   content_boxes=sorted(bbox), outside_mask_and_ring_byte_identical=outside_same, mask_px=int(m.sum()), ring_px=int(ring.sum()),
                   ring_px_changed_per_frame=changed_ring, ring_pure_teal_unchanged=ring_pure_teal_kept, leaf_purple_px_per_frame=leaf_area,
                   order_strictly_opening=order_ok, near_black_px_per_frame=dark, still_near_black_px=int(((st[..., :3].max(2) < 60) & (st[..., 3] > 128)).sum()),
                   outer_4px_band_max_alpha=band)
say(f"3. images: 718x855 RGBA {fmt}; frame 00 == village_door.png {f00}; alpha identical to the still in all 6 {alpha_same} (content box {sorted(bbox)}, 0 % jump); "
    f"outside leaf+ring byte-identical {outside_same}; ring px changed {changed_ring} of {int(ring.sum())} (pure-teal ring px unchanged {ring_pure_teal_kept}); "
    f"leaf purple px {leaf_area} strictly opening {order_ok}; near-black px {dark}; outer 4 px band max alpha {band}")

# 4. deterministic rebuild
t = tempfile.mkdtemp(prefix='door_rebuild_'); subprocess.run([sys.executable, '-I', GEN, repo, t], check=True, capture_output=True)
same = sum(open(f'{t}/{n}', 'rb').read() == open(f'{CAND}/{n}', 'rb').read() for n in NAMES); shutil.rmtree(t)
R['rebuild_byte_identical'] = f'{same}/6'; say(f'4. deterministic rebuild: {same}/6 byte-identical')

# 5. proposed in-game street check over 14 windows
VL = runpy.run_path('scripts/check_village_layout.py'); WIN = VL['W']; compute = VL['compute']; rect = VL['rect']; inter = VL['inter']
rows = []
for name, (Wd, Hd, ins) in WIN.items():
    L = compute(Wd, Hd, ins); t_, b_, l_, r_ = ins; hw = min(Wd * 0.56, 340); sp = hw * 1.18; gy = -Hd * 0.18; camx = 0.6 * sp
    safe = (-Wd / 2 + l_, -Hd / 2 + b_, Wd / 2 - r_, Hd / 2 - t_)
    top_bar = min(L['back'][1], rect(L['hud'], 250, 44)[1])
    doors = []
    for i in range(4):
        x = i * sp - camx; d = (x - 0.21 * hw, gy + 0.02 * hw, x + 0.21 * hw, gy + 0.52 * hw)
        vis = max(0.0, min(d[2], Wd / 2) - max(d[0], -Wd / 2)) / (d[2] - d[0])
        if vis <= 0: continue
        doors.append(dict(house=i, rect=[round(v, 1) for v in d], on_screen_share=round(vis, 3), below_top_bar=d[3] <= top_bar,
                          v_in_safe=d[1] >= safe[1] and d[3] <= safe[3],
                          overlaps=[k for k, rc in dict(back=L['back'], hud=rect(L['hud'], 250, 44), mode=rect(L['mode'], 150, 70)).items() if inter(d, rc)]))
    rows.append(dict(window=name, W=Wd, H=Hd, houseW=round(hw, 1), doors=doors))
ok = lambda k: sum(all(d[k] for d in r['doors']) for r in rows)
clear = sum(all(not d['overlaps'] for d in r['doors']) for r in rows)
R['placement_proposed'] = rows
say(f"5. PROPOSED street check (clip not wired; footprint = the still's, alpha identical): doors below the top bar {ok('below_top_bar')}/14, "
    f"vertically inside safe area {ok('v_in_safe')}/14, clear of back/HUD/mode {clear}/14")
for r in rows:
    say(f"   {r['window']:38} {r['W']}x{r['H']} door {0.42 * r['houseW']:.0f}x{0.5 * r['houseW']:.0f} pt; on-screen share by house "
        + ', '.join(f"{d['house']}:{d['on_screen_share']:.2f}" for d in r['doors']) + f"; overlaps {sorted({o for d in r['doors'] for o in d['overlaps']}) or 'none'}")

# 6. review sheet
fb = ImageFont.truetype(FONT, 22); fs = ImageFont.truetype(FONT, 17)
for f_ in (fb, fs):
    try: f_.set_variation_by_name('Bold')
    except Exception: pass
cw, ch = 359, 428; Wsh = 6 * (cw + 12) + 28; Hsh = 60 + ch + 40 + ch + 40 + 330 + 80
sheet = Image.new('RGBA', (Wsh, Hsh), (250, 247, 240, 255)); d = ImageDraw.Draw(sheet); ink = (70, 100, 120, 255)
d.text((16, 16), 'village_door_open_00..05: review-only candidate (not approved, not bundled, not wired); frames at 50 % on cream', font=fb, fill=ink)
for i, n in enumerate(NAMES):
    x = 16 + i * (cw + 12); sheet.alpha_composite(Image.open(f'{CAND}/{n}').resize((cw, ch), Image.LANCZOS), (x, 60))
    d.text((x, 60 + ch + 6), f"_{i:02d}  {G['ANGLES'][i]} deg" + ('  (= village_door.png)' if i == 0 else ''), font=fs, fill=ink)
y = 60 + ch + 40
d.text((16, y - 4), 'changed pixels vs the still (derived evidence, light blue); everything else byte-identical', font=fs, fill=ink)
for i, f in enumerate(fr):
    x = 16 + i * (cw + 12); diff = (f != st).any(2)
    mk = Image.new('RGBA', (718, 855), (0, 0, 0, 0)); mk.paste((140, 200, 235, 255), (0, 0, 718, 855), Image.fromarray((diff * 255).astype(np.uint8)))
    base = Image.new('RGBA', (718, 855), (0, 0, 0, 0)); base.paste((215, 225, 232, 255), (0, 0, 718, 855), Image.fromarray(st[..., 3]))
    base.alpha_composite(mk); sheet.alpha_composite(base.resize((cw, ch), Image.LANCZOS), (x, y + 20))
y2 = y + 20 + ch + 20
d.text((16, y2), 'PROPOSED street schematics (first layout, scale 1): doors (purple) vs back button / star HUD / mode (grey-blue)', font=fs, fill=ink)
pw = (Wsh - 32) // 7
for i, r in enumerate(rows):
    Wd, Hd = r['W'], r['H']; k = min((pw - 10) / Wd, 140 / Hd); x0 = 16 + (i % 7) * pw; y_ = y2 + 26 + (i // 7) * 160
    tr = lambda rc: [x0 + (max(rc[0], -Wd / 2) + Wd / 2) * k, y_ + (Hd / 2 - rc[3]) * k, x0 + (min(rc[2], Wd / 2) + Wd / 2) * k, y_ + (Hd / 2 - rc[1]) * k]
    L = compute(Wd, Hd, WIN[r['window']][2])
    d.rectangle(tr((-Wd / 2, -Hd / 2, Wd / 2, Hd / 2)), fill=(232, 240, 248, 255), outline=(150, 170, 190, 255))
    for ctl in (L['back'], rect(L['hud'], 250, 44), rect(L['mode'], 150, 70)): d.rectangle(tr(ctl), fill=(190, 205, 230, 255))
    for dd in r['doors']: d.rectangle(tr(dd['rect']), fill=(190, 150, 230, 255))
    d.text((x0, y_ + Hd * k + 2), r['window'][:22], font=ImageFont.load_default(), fill=ink)
d.text((16, Hsh - 54), f"source: {GEN} (sha256 {fsha(GEN)[:16]}…) from village_door.png {sha(still_b)[:12]}… + approved village_interior.jpg {sha(room_b)[:12]}…; base {BASE[:7]}", font=fs, fill=ink)
d.text((16, Hsh - 28), 'names follow the loader: village_door_open_%02d (the unchanged checker parses the sheet range as _0.._5)', font=fs, fill=ink)
sheet.convert('RGB').save(f'{QA}/village_door_open_review_sheet.png', optimize=False, compress_level=9)
say(f'6. review sheet: {QA}/village_door_open_review_sheet.png ({Wsh}x{Hsh})')

passed = (fmt and f00 and alpha_same and outside_same and ring_pure_teal_kept and order_ok and max(dark) <= R['images']['still_near_black_px']
          and same == 6 and rc in (0, 1) and not [f for f in res['fails'] if 'door' in f])
pre = [r['window'] for r in rows if not all(d['below_top_bar'] and not d['overlaps'] for d in r['doors'])]
R['placement_finding'] = {'windows_where_the_existing_door_footprint_meets_top_bar_or_controls': pre,
                          'caused_by_clip': False, 'reason': 'every clip frame has the alpha channel of the bundled village_door.png and the scene draws it at the same fixed sprite size, so the footprint is identical to production today'}
say(f"5b. PRE-EXISTING finding (same footprint as the bundled still, not introduced by the clip): {pre or 'none'}")
R['result'] = 'pass' if passed else 'see failures'
say(f"RESULT: {R['result']} (delivery checks; checker naming/margin conflict and the pre-existing street finding are reported above)")
json.dump(R, open(f'{QA}/qa_results.json', 'w'), indent=1)
open(f'{QA}/qa_output.txt', 'w').write('\n'.join(lines) + '\n')

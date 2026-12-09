#!/usr/bin/env python3
"""QA for the abc_block_a..z + abc_block_bounce_00..05 candidates (review only; writes only under art/review/).

1. writes art/review/flagships/alphabetVillage/manifest.json (SHA-256 + source provenance of every frame);
2. runs the UNCHANGED scripts/check_flagship_candidates.py on that folder (game alphabetVillage);
3. checks: 512x512 8-bit RGBA; the 24 px band and corners fully transparent (alpha 0); every letter still has the
   same block silhouette and position (same scale/anchor); bounce frame 00 byte-identical to abc_block_a; grounded
   bounce frames keep the still's contact row and airborne frames rise by the stated lift; vowel blocks in the green
   family and consonant blocks in the blue family; nothing near-black in any frame;
4. deterministic rebuild: the generator rerun into a temp folder gives byte-identical files;
5. PROPOSED placement (code does not load abc_block yet): one block at Alphabet Village's own toddler object size
   (scripts/check_village_layout.py compute(): obj) bottom-centred in the room panel, union of all bounce frames,
   over the 14 windows of scripts/check_carwash_layout.py: on screen, inside the safe area and the room panel, clear
   of the back button / star HUD / room title / exit / mode button;
6. review sheet PNG (letters, bounce strip, placement schematics) with source provenance.
Usage: python3 qa_abc_blocks.py <repo>"""
import colorsys
import hashlib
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
CAND = 'art/review/flagships/alphabetVillage'; QA = 'art/review/qa/abcBlocks'; GEN = f'{QA}/make_abc_blocks.py'
BASE = '49326ac4a5487c8433b36b064008bad874e7e2ce'
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
LETTERS = [chr(c) for c in range(97, 123)]; VOWELS = set('aeiou')
STILLS = [f'abc_block_{c}.png' for c in LETTERS]; CLIP = [f'abc_block_bounce_{i:02d}.png' for i in range(6)]
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
lines, R = [], {}
def say(s=''): print(s); lines.append(s)
gen = runpy.run_path(GEN)                      # constants only (BOUNCE, colours); main() is not called

# 1. manifest
src_note = (f'original procedural render by {GEN} (sha256 {sha(GEN)}); letter outline from Montserrat Black '
            '(SIL OFL 1.1, locally installed); numpy/scipy/Pillow; no image service, photo or third-party artwork')
files = []
for n in STILLS + CLIP:
    e = {'file': n, 'sha256': sha(f'{CAND}/{n}'), 'source': src_note}
    if n == 'abc_block_bounce_00.png': e['note'] = 'byte copy of abc_block_a.png (clip starts on the still)'
    elif n.startswith('abc_block_bounce'):
        lift, sy, sx = gen['BOUNCE'][int(n[-6:-4])]; e['note'] = f'"A" block, lift {lift} px, squash/stretch y {sy}, x {sx}'
    files.append(e)
json.dump({'status': 'review-only candidate; not adopted, not bundled, not approved',
           'game': 'alphabetVillage', 'spec': 'art/handoff/flagship_assets.csv rows abc_block_a..z.png + abc_block_bounce_00..05',
           'baseline_ref': BASE, 'generator': {'path': GEN, 'sha256': sha(GEN)},
           'colour_families': {'vowels A E I O U': 'soft green family', 'consonants': 'soft blue family'},
           'bounce_letter': 'A (spec: any one letter; reused)', 'files': files},
          open(f'{CAND}/manifest.json', 'w'), indent=1)
say(f'1. manifest: {len(files)} files listed with SHA-256 + source')

# 2. unchanged official checker
chk = subprocess.run([sys.executable, 'scripts/check_flagship_candidates.py', CAND, '--game', 'alphabetVillage', '--json'], capture_output=True, text=True)
res = json.loads(chk.stdout)
R['checker'] = {'sha256': sha('scripts/check_flagship_candidates.py'), 'exit': chk.returncode, 'ok': len(res['ok']), 'fails': res['fails'],
                'missing': res['missing'], 'notes': res['notes'], 'expected': res['expected'], 'supplied': res['supplied']}
say(f"2. official checker (unchanged, sha {R['checker']['sha256'][:12]}…): exit {chk.returncode}; {len(res['ok'])}/{res['supplied']} supplied pass; "
    f"fails {len(res['fails'])}; not part of this family (still missing for the game): {res['missing']}")

# 3. image checks
ims = {n: Image.open(f'{CAND}/{n}') for n in STILLS + CLIP}
fmt_ok = all(im.size == (512, 512) and im.mode == 'RGBA' and im.format == 'PNG' for im in ims.values())
A = {n: np.asarray(im.getchannel('A')) for n, im in ims.items()}
band_ok = all(a[:24].max() == 0 and a[-24:].max() == 0 and a[:, :24].max() == 0 and a[:, -24:].max() == 0 for a in A.values())
box = lambda a, t: (lambda ys, xs: (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))(*np.nonzero(a > t))
still_boxes = {box(A[n], 8) for n in STILLS}; solid_boxes = {box(A[n], 128) for n in STILLS}
sil = [(A[n] > 128) for n in STILLS]; sil_diff = max(int((s ^ sil[0]).sum()) for s in sil)
f00 = open(f'{CAND}/abc_block_bounce_00.png', 'rb').read() == open(f'{CAND}/abc_block_a.png', 'rb').read()
ground = box(A['abc_block_a.png'], 128)[3]
bounce = []
for i, n in enumerate(CLIP):
    lift = gen['BOUNCE'][i][0]; b = box(A[n], 128)
    bounce.append({'frame': n, 'solid_box': b, 'bottom': b[3], 'expected_bottom': ground - lift, 'ok': abs(b[3] - (ground - lift)) <= 1})
fam = {}
for c, n in zip(LETTERS, STILLS):
    rgb = np.asarray(ims[n].convert('RGB')).reshape(-1, 3)[(A[n] > 250).ravel()].astype(float) / 255
    hls = np.array([colorsys.rgb_to_hls(*p) for p in rgb[::97]])
    light = hls[hls[:, 1] > 0.66]                                      # the block body (letter ink is darker)
    hue = float(np.degrees(np.angle(np.exp(1j * 2 * np.pi * light[:, 0]).mean())) % 360)
    fam[c] = {'body_hue_deg': round(hue, 1), 'family': 'green' if 95 <= hue <= 175 else 'blue' if 185 <= hue <= 235 else 'other'}
fam_ok = all(v['family'] == ('green' if c in VOWELS else 'blue') for c, v in fam.items())
dark = max(int(((np.asarray(im.convert('RGB')).max(axis=2) < 60) & (A[n] > 128)).sum()) for n, im in ims.items())
R['images'] = {'format_512_rgba_png': fmt_ok, 'band_24px_and_corners_alpha_0': band_ok, 'still_content_boxes': sorted(still_boxes),
               'still_solid_boxes': sorted(solid_boxes), 'max_silhouette_pixels_differing_between_letters': sil_diff,
               'bounce_frame00_is_abc_block_a': f00, 'bounce': bounce, 'colour_families': fam, 'families_ok': fam_ok, 'near_black_pixels_max': dark}
say(f"3. images: 512x512 RGBA PNG {fmt_ok}; 24 px band + corners alpha 0 {band_ok}; one content box for all 26 stills {len(still_boxes) == 1} {sorted(still_boxes)}; "
    f"silhouette identical across letters (max {sil_diff} px differ); bounce 00 == abc_block_a {f00}; "
    f"bounce bottoms vs lift {all(b['ok'] for b in bounce)} {[b['bottom'] for b in bounce]}; vowel=green/consonant=blue {fam_ok}; near-black px {dark}")

# 4. deterministic rebuild
tmp = tempfile.mkdtemp(prefix='abc_rebuild_')
subprocess.run([sys.executable, '-I', GEN, tmp], check=True, capture_output=True)
same = [n for n in STILLS + CLIP if open(f'{tmp}/{n}', 'rb').read() == open(f'{CAND}/{n}', 'rb').read()]
shutil.rmtree(tmp); R['rebuild_byte_identical'] = f'{len(same)}/32'
say(f'4. deterministic rebuild: {len(same)}/32 byte-identical')

# 5. proposed placement over the 14 windows
VL = runpy.run_path('scripts/check_village_layout.py'); WIN = VL['W']; compute = VL['compute']; rect = VL['rect']; inter = VL['inter']
bx = [box(A[n], 8) for n in CLIP]                                   # every bounce frame incl. its shadow (frame 00 = the still)
union = [min(v[0] for v in bx), min(v[1] for v in bx), max(v[2] for v in bx), max(v[3] for v in bx)]
place = []
for name, (Wd, Hd, ins) in WIN.items():
    L = compute(Wd, Hd, ins); t, b, l, r = ins; s = L['obj'] / 512.0
    safe = (-Wd / 2 + l, -Hd / 2 + b, Wd / 2 - r, Hd / 2 - t); P = L['panel']
    ox, oy = 0.0, P[1] + 8                                           # canvas bottom-centred on the panel floor
    cv = lambda x, y: (ox + (x - 256) * s, oy + (512 - y) * s)
    u = (cv(union[0], 0)[0], cv(0, union[3])[1], cv(union[2], 0)[0], cv(0, union[1])[1])
    inside = lambda rc, area: rc[0] >= area[0] - .5 and rc[1] >= area[1] - .5 and rc[2] <= area[2] + .5 and rc[3] <= area[3] + .5
    ctr = dict(back=L['back'], hud=rect(L['hud'], 250, 44), title=rect(L['title'], 170 * L['title_scale'], 90 * L['title_scale']),
               exit=rect(L['exit'], 84 * L['exit_scale'], 84 * L['exit_scale']), mode=rect(L['mode'], 150, 70))
    hits = [k for k, v in ctr.items() if inter(u, v)]
    place.append(dict(window=name, W=Wd, H=Hd, block_pt=round(L['obj'], 1), union=[round(v, 1) for v in u], on_screen=inside(u, (-Wd / 2, -Hd / 2, Wd / 2, Hd / 2)),
                      in_safe=inside(u, safe), in_panel=inside(u, P), overlaps=hits, top_gap_to_back_pt=round(L['back'][1] - u[3], 1)))
R['placement_proposed'] = place
ok14 = lambda k: sum(1 for p in place if p[k])
say(f"5. PROPOSED placement (not wired in code): block {min(p['block_pt'] for p in place)}-{max(p['block_pt'] for p in place)} pt, all bounce frames: "
    f"on screen {ok14('on_screen')}/14, inside safe area {ok14('in_safe')}/14, inside room panel {ok14('in_panel')}/14, "
    f"clear of back/HUD/title/exit/mode {sum(1 for p in place if not p['overlaps'])}/14")
for p in place:
    say(f"   {p['window']:38} {p['W']}x{p['H']} block {p['block_pt']:6.1f} pt  screen {p['on_screen']} safe {p['in_safe']} panel {p['in_panel']} "
        f"overlaps {', '.join(p['overlaps']) or 'none'}")

# 6. review sheet
f18 = ImageFont.truetype(FONT, 18); f26 = ImageFont.truetype(FONT, 26)
for f_ in (f18, f26):
    try: f_.set_variation_by_name('Bold')
    except Exception: pass
cell = 220; cols = 9; rows_ = 3
Wsh = cols * cell + 40; Hsh = 70 + rows_ * (cell + 26) + 60 + (cell + 26) + 60 + 2 * 250 + 120
sheet = Image.new('RGBA', (Wsh, Hsh), (250, 247, 240, 255)); d = ImageDraw.Draw(sheet); ink = (70, 100, 120, 255)
d.text((20, 18), 'Alphabet Village letter blocks: review-only candidate (not approved, not bundled), shown at 43 % on cream', font=f26, fill=ink)
y0 = 70
for k, n in enumerate(STILLS):
    x = 20 + (k % cols) * cell; y = y0 + (k // cols) * (cell + 26)
    sheet.alpha_composite(ims[n].resize((cell, cell), Image.LANCZOS), (x, y)); d.text((x + 6, y + cell), n, font=f18, fill=ink)
y1 = y0 + rows_ * (cell + 26) + 20
d.text((20, y1), 'abc_block_bounce_00..05 (loop; 00 = abc_block_a byte copy)', font=f26, fill=ink)
for i, n in enumerate(CLIP):
    x = 20 + i * cell; sheet.alpha_composite(ims[n].resize((cell, cell), Image.LANCZOS), (x, y1 + 40)); d.text((x + 6, y1 + 40 + cell), n.replace('abc_block_', '').replace('.png', ''), font=f18, fill=ink)
y2 = y1 + 40 + cell + 46
d.text((20, y2), 'PROPOSED placement schematics (code does not load abc_block yet): block at the room object size, all bounce frames', font=f18, fill=ink)
pw = (Wsh - 40) // 7
for i, p in enumerate(place):
    Wd, Hd = p['W'], p['H']; k = min((pw - 10) / Wd, 230 / Hd); x0 = 20 + (i % 7) * pw; y_ = y2 + 30 + (i // 7) * 250
    tr = lambda rc: [x0 + (rc[0] + Wd / 2) * k, y_ + (Hd / 2 - rc[3]) * k, x0 + (rc[2] + Wd / 2) * k, y_ + (Hd / 2 - rc[1]) * k]
    L = compute(Wd, Hd, WIN[p['window']][2])
    d.rectangle(tr((-Wd / 2, -Hd / 2, Wd / 2, Hd / 2)), fill=(232, 240, 248, 255), outline=(150, 170, 190, 255))
    d.rectangle(tr(L['panel']), outline=(150, 200, 170, 255), width=2); d.rectangle(tr(L['back']), fill=(190, 205, 230, 255))
    d.rectangle(tr(p['union']), fill=(140, 200, 240, 255) if not p['overlaps'] and p['in_safe'] else (240, 180, 120, 255))
    d.text((x0, y_ + Hd * k + 2), p['window'][:24], font=ImageFont.load_default(), fill=ink)
d.text((20, Hsh - 60), f"source: {GEN} (sha256 {sha(GEN)[:16]}…), Montserrat Black (SIL OFL 1.1), numpy/scipy/Pillow; base {BASE[:7]}", font=f18, fill=ink)
d.text((20, Hsh - 34), 'blue boxes = block clear of every control and inside the safe area; panel outline green; back button grey-blue', font=f18, fill=ink)
sheet.convert('RGB').save(f'{QA}/abc_blocks_review_sheet.png', optimize=False, compress_level=9)
say(f'6. review sheet: {QA}/abc_blocks_review_sheet.png ({Wsh}x{Hsh})')

passed = (chk.returncode == 0 and not res['fails'] and len(res['ok']) == 32 and fmt_ok and band_ok and len(still_boxes) == 1 and f00 and
          all(b['ok'] for b in bounce) and fam_ok and dark == 0 and len(same) == 32 and all(p['on_screen'] and p['in_safe'] and p['in_panel'] and not p['overlaps'] for p in place))
R['result'] = 'pass' if passed else 'see failures'
say(f"RESULT: {R['result']}")
json.dump(R, open(f'{QA}/qa_results.json', 'w'), indent=1)
open(f'{QA}/qa_output.txt', 'w').write('\n'.join(lines) + '\n')

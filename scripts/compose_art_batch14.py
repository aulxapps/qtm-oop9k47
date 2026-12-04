#!/usr/bin/env python3
"""Artwork batch 14: the two missing Car Wash vehicles as CANDIDATES: vehicle_2 (a little ute) and vehicle_3 (a
little bus), to section B1 of art/specs/alphabet-village-and-car-wash-remaining-art.md: 1536×1024 on flat mint, side
view facing right, both wheels round and fully visible with gold hubs and dark tyres, tyre bottoms on row 910, one
clear body colour, glass, lights, face and trim in other colours. vehicle_0 and vehicle_1 are approved art and are
not touched. Drawn here with Pillow/numpy; no generation service, no downloads, no third-party art, no text.
Writes art/review/batch14/<name>.png, then `--record` (after art/tools/process_incoming.py) writes provenance.
Hub centres and baseline are in art/specs/vehicle_hints.json. Usage: python3 scripts/compose_art_batch14.py [--record]"""
import os, sys, json, hashlib
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, new_mask, solid, toy, shape, ell, rr, poly
from compose_art_batch2 import MINT
OUT = os.path.join(B.ROOT, 'art/review/batch14'); W, H = 1536, 1024
GLASS = (112, 200, 245); TYRE = (52, 42, 50); HUBS = [(420, 780), (1100, 780)]; R = 130; BASE = 910
UTE = (181, 154, 233); BUS = (255, 214, 130)   # a soft butter yellow: the pipeline's body-colour search does not reach a stronger yellow
PALE = mix(PAL['lavender'], PAL['ivory'], 0.62)   # the bus's trim: cream would be read as a paler body yellow and repainted with it
def body(img, colour, draw, depth=30): shape(img, colour, draw, depth=depth, light=0.35, shade=0.3, shade_colour=tuple(round(c * 0.8) for c in colour))   # shading stays in the body's own hue, so the paint tool finds all of it
def trim(img, draw, depth=10, colour=None): shape(img, colour or PAL['cream'], draw, depth=depth, shade=0.22, shade_colour=PAL['peach'] if colour is None else PAL['lavender'])
def glass(img, draw):
    shape(img, GLASS, draw, depth=12, light=0.5, shade=0.2, shade_colour=(84, 170, 225))
def wheels(img):
    for cx, cy in HUBS:
        m, d = new_mask(W, H); ell(d, cx, cy, R, R); img.alpha_composite(solid(m, TYRE))                                # a flat dark tyre, exactly round
        shape(img, PAL['golden'], lambda d: ell(d, cx, cy, 66, 66), depth=16, shade=0.25, shade_colour=PAL['amber'])
        for dx, dy in ((0, -30), (30, 0), (0, 30), (-30, 0)): shape(img, PAL['amber'], lambda d: ell(d, cx + dx, cy + dy, 9, 9), depth=2, shade=0.2)
def face(img, x, y):
    m, d = new_mask(W, H); ell(d, x, y, 22, 26); img.alpha_composite(solid(m, TYRE)); m, d = new_mask(W, H); ell(d, x + 7, y - 9, 7, 7); img.alpha_composite(solid(m, PAL['white']))
    m, d = new_mask(W, H); d.arc(P(x - 4, y + 22, x + 76, y + 82), 20, 150, fill=255, width=9 * S); img.alpha_composite(solid(m, TYRE)); shape(img, (255, 170, 176), lambda d: ell(d, x - 34, y + 58, 26, 18), depth=4, shade=0.0)
def lights(img, front, rear, ring=None):
    shape(img, ring or PAL['cream'], lambda d: ell(d, front[0], front[1], 40, 54), depth=6, shade=0.2); shape(img, (255, 196, 60), lambda d: ell(d, front[0], front[1], 30, 44), depth=8, shade=0.2, shade_colour=PAL['amber'])
    shape(img, (236, 84, 76), lambda d: rr(d, rear[0] - 20, rear[1] - 44, rear[0] + 20, rear[1] + 44, 18), depth=8, shade=0.25)
def ute():
    img = Image.new('RGBA', (W * S, H * S), MINT + (255,))
    trim(img, lambda d: (rr(d, 124, 700, 200, 806, 28), rr(d, 1336, 700, 1412, 806, 28)), 12)                           # bumpers
    body(img, UTE, lambda d: rr(d, 150, 480, 720, 800, 46)); body(img, UTE, lambda d: rr(d, 640, 270, 1070, 800, 100)); body(img, UTE, lambda d: rr(d, 960, 500, 1390, 800, 90))   # tray, cab, bonnet
    body(img, UTE, lambda d: rr(d, 136, 450, 716, 520, 30), 14); glass(img, lambda d: rr(d, 716, 336, 1010, 520, 56))
    trim(img, lambda d: rr(d, 836, 590, 930, 624, 14), 6); trim(img, lambda d: rr(d, 220, 640, 620, 672, 14), 6)
    lights(img, (1366, 610), (156, 610)); face(img, 1210, 600); wheels(img); B.OUT = OUT; B.finish(img, W, H, 'vehicle_2')
def bus():
    img = Image.new('RGBA', (W * S, H * S), MINT + (255,))
    trim(img, lambda d: (rr(d, 124, 700, 200, 806, 28), rr(d, 1336, 700, 1412, 806, 28)), 12, PALE)
    body(img, BUS, lambda d: rr(d, 150, 210, 1390, 800, 120), 40)
    for x in (230, 450, 670): glass(img, lambda d: rr(d, x, 300, x + 180, 480, 40))
    glass(img, lambda d: rr(d, 1000, 290, 1300, 500, 60)); trim(img, lambda d: rr(d, 150, 548, 980, 592, 18), 6, PALE); trim(img, lambda d: rr(d, 880, 286, 950, 494, 22), 6, PALE)   # stripe, door pillar
    lights(img, (1366, 620), (156, 620), PALE); face(img, 1200, 566); wheels(img); B.OUT = OUT; B.finish(img, W, H, 'vehicle_3')
NAMES = {'vehicle_2': 'a little ute, lavender body', 'vehicle_3': 'a little bus, butter-yellow body'}
def record():
    sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest(); R_ = lambda p: os.path.join(B.ROOT, p); mp = R_('art/manifest.json'); m = json.load(open(mp)); prov = {}
    for n, what in NAMES.items():
        layers = {s: f'PoopMachine/Art/Vehicles/{n}{s}' for s in ('_body.png', '_wheel.png', '_paint.png', '.json')}
        prov[n] = dict(game='carWash', source_sha256=sha(os.path.join(OUT, n + '.png')), bundled=layers['_body.png'], bundled_sha256=sha(R_(layers['_body.png'])), bundled_bytes=os.path.getsize(R_(layers['_body.png'])),
                       layers={p: sha(R_(p)) for p in layers.values()}, made_from=f'drawn entirely in the script ({what}); layers cut by art/tools/process_incoming.py with the hubs and baseline in art/specs/vehicle_hints.json')
        pend = m['games']['carWash'].setdefault('pendingApproval', [])
        if n not in pend: pend.append(n)
    open(mp, 'w').write(json.dumps(m, indent=1, ensure_ascii=False) + '\n')
    json.dump(dict(batch='batch14', script='scripts/compose_art_batch14.py', status='candidate, not owner-approved', files=prov), open(os.path.join(OUT, 'provenance.json'), 'w'), indent=1)
    md = ['# Artwork batch14: provenance', '', 'Status: **candidates, not owner-approved** (`pendingApproval` in `art/manifest.json`); Car Wash stays behind the developer switch. `vehicle_0` and `vehicle_1` are approved art and were not touched.', '',
          'Both sources were produced by `python3 scripts/compose_art_batch14.py` (Pillow + numpy, deterministic). No generation service, no downloads, no third-party art, no text.', '', '| File | Source PNG sha256 | Layer | Layer sha256 |', '|---|---|---|---|']
    md += [f"| `{n}` | `{p['source_sha256'][:16]}…` | `{l}` | `{h[:16]}…` |" for n, p in prov.items() for l, h in p['layers'].items()]
    md += ['', 'Reversing: `git rm PoopMachine/Art/Vehicles/vehicle_2* PoopMachine/Art/Vehicles/vehicle_3*`, remove both names from `pendingApproval` and their entries from `art/specs/vehicle_hints.json`; the game then uses two vehicles as before.', '', 'Review: `contact_sheet.png` in this folder.']
    open(os.path.join(OUT, 'PROVENANCE.md'), 'w').write('\n'.join(md) + '\n')
    sheet = Image.new('RGB', (1560, 1090), PAL['ivory']); d = ImageDraw.Draw(sheet); d.text((12, 12), 'Artwork batch 14 - CANDIDATES, not owner-approved - top: sources on mint; bottom: body with wheel wells, paintable area, wheel', fill=PAL['purple'])
    for i, n in enumerate(NAMES):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((760, 510)); sheet.paste(im, (10 + i * 775, 40)); x = 10 + i * 775
        for s, w_ in (('_body.png', 360), ('_paint.png', 250), ('_wheel.png', 110)):
            im = Image.open(R_(f'PoopMachine/Art/Vehicles/{n}{s}')).convert('RGBA'); bg = Image.new('RGBA', im.size, PAL['lavender'] + (255,)); bg.alpha_composite(im); bg.thumbnail((w_, 400)); sheet.paste(bg.convert('RGB'), (x, 570)); x += w_ + 12
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('recorded', len(prov), 'vehicles for batch14')
if __name__ == '__main__':
    if '--record' in sys.argv: record()
    else: ute(); bus()

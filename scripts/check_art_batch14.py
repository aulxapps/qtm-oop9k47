"""Artwork batch 14 (Car Wash vehicle_2 and vehicle_3, candidates) against section B1 of the Car Wash brief and the
layer set the game loads. Vehicles are layer sets, so this does not go through artcheck. Exports FAILS for check_logic."""
import os, sys, json, hashlib, re
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
FAILS = []
def check(c, m):
    if not c: FAILS.append('art batch14: ' + m)
R = lambda p: os.path.join(G.ROOT, p); sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest(); MINT = np.array([0x8E, 0xD5, 0xA8])
prov = json.load(open(R('art/review/batch14/provenance.json')))['files']; man = json.load(open(R('art/manifest.json')))['games']['carWash']; hints = json.load(open(R('art/specs/vehicle_hints.json'))); base = json.load(open(R('art/approved_baseline.json')))
check(set(prov) == {'vehicle_2', 'vehicle_3'}, 'only vehicle_2 and vehicle_3 belong to this batch'); check(re.search(r'id: "carWash".*inDevelopment: true', G.read('PoopMachine/Wonderverse/GameCatalog.swift')) is not None, 'carWash must stay developer-only')
facts = {}
for n, p in prov.items():
    src = R(f'art/review/batch14/{n}.png'); check(sha(src) == p['source_sha256'], f'{n}: source differs from its recorded hash')
    for path, h in p['layers'].items(): check(os.path.exists(R(path)) and sha(R(path)) == h, f'{n}: {path} differs from its recorded hash'); check(path not in base or base[path] == h, f'{n}: {path} differs from its approved hash')
    check(n in man.get('pendingApproval', []) or p['bundled'] in base if 'bundled' in p else n in man.get('pendingApproval', []) or all(x in base for x in p['layers']), f'{n}: must be awaiting approval or owner-approved')
    im = Image.open(src); a = np.asarray(im.convert('RGB')).astype(int); check(im.size == (1536, 1024) and im.mode == 'RGB', f'{n}: source must be 1536×1024 RGB'); check(np.abs(a[:4].reshape(-1, 3) - MINT).max() <= 4, f'{n}: backdrop is not the flat mint')
    non = np.abs(a - MINT).max(axis=2) > 12; ys, xs = np.where(non); x0, x1, bottom = int(xs.min()), int(xs.max()), int(ys.max())
    check(100 <= x0 <= 160 and 1370 <= x1 <= 1430, f'{n}: should span about x 130–1400 (spans {x0}–{x1})'); check(900 <= bottom <= 925, f'{n}: tyre bottoms must be near rows 900–925 (row {bottom})')
    dark = a.sum(axis=2) < 200; m = json.load(open(R(f'PoopMachine/Art/Vehicles/{n}.json'))); w = m['wheels']; check(len(w) == 2 and abs(w[0]['r'] - w[1]['r']) <= 1 and abs(w[0]['y'] - w[1]['y']) <= 1, f'{n}: two equal wheels on one level line expected ({w})')
    for (hx, hy) in hints[n]['hubs']:
        row, col = np.where(dark[hy])[0], np.where(dark[:, hx])[0]; row = row[(row > hx - 200) & (row < hx + 200)]
        check(abs((row.max() - row.min()) - (col.max() - col.min())) <= 2, f'{n}: tyre at {hx},{hy} is not round'); check(abs(col.max() - hints[n]['baseline']) <= 2, f'{n}: tyre at {hx} does not rest on row {hints[n]["baseline"]}')
        check(a[hy, hx, 0] > 200 and a[hy, hx, 2] < 140, f'{n}: hub at {hx},{hy} is not gold')
    check(m['ground_y'] + 5 == m['size'][1], f'{n}: ground line is not the bottom of the body layer'); check(0.15 <= m['paint_fraction'] <= 0.40, f'{n}: paintable area {m["paint_fraction"]:.0%} is not a plausible body')
    body, paint, wheel = (Image.open(R(f'PoopMachine/Art/Vehicles/{n}{s}.png')) for s in ('_body', '_paint', '_wheel')); check(body.size == paint.size == tuple(m['size']) and body.mode == paint.mode == 'RGBA', f'{n}: body and paint layers must be the same RGBA box')
    check(wheel.size[0] == wheel.size[1] and abs(wheel.size[0] / 2 - w[1]['r']) <= 3, f'{n}: wheel sprite must be a square of the tyre size')
    pa = np.asarray(paint)[..., 3] > 128; rgb = np.asarray(body)[..., :3].astype(int)[pa]; glassy = ((rgb[:, 2] > rgb[:, 0] + 60) & (rgb[:, 2] > 200)).mean(); check(glassy < 0.01, f'{n}: the paintable area includes glass ({glassy:.1%})')
    facts[n] = dict(span=(x0, x1), tyre_bottom=bottom, r=w[0]['r'], paint=m['paint_fraction'])
check(all(os.path.exists(R(f)) and sha(R(f)) == h for f, h in base.items() if 'Vehicles/' in f), 'an approved vehicle file (vehicle_0, vehicle_1) changed')
print(f'Art batch 14: 2 candidate vehicles, sources and 8 layers match provenance, both awaiting approval, carWash developer-only; {facts}; approved vehicle_0 and vehicle_1 unchanged')

#!/usr/bin/env python3
"""Offline QA for the three Dinosaur Nursery egg wobble candidate clips (read-only; nothing is changed).

Checks, per egg group in art/review/proposals/dino_egg_wobble/<egg>/:
  1. official checker scripts/check_flagship_candidates.py from exact commit 8a38a65 (unchanged, read-only, with its
     own CSV) run on each subfolder, plus a run that shows its naming limitation;
  2. direct six-frame checks: exactly dino_egg_wobble_00..05 + manifest; every SHA-256 matches; 640x820 RGBA;
     24 px band fully clear (alpha 0); bottom-centre anchor (bottom row and base centre); straight alpha (no fringe,
     colourless clear pixels, edges no darker than the source still); 6 unique frames; smooth loop (05 -> 00 and
     00 -> 01 inside the clip's step range);
  3. source fidelity: frame 00 byte-identical to the a225b62 still whose hash the a225b62 manifest records; palette
     distance of every frame to its still;
  4. scene loading status read from the base code (49326ac);
  5. placement of every frame in the 14 adaptive windows of scripts/check_carwash_layout.py at the egg's own slot.
Offline image/static QA only: no build, simulator, XCTest or device.
Usage: python3 qa_egg_wobble.py <repo> <out_dir>"""
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(out, exist_ok=True)
EGGS = ['spotty', 'stripy', 'dotty']                                  # egg slots k = 0, 1, 2 (FunGames.swift:311)
ROOT = os.path.join(repo, 'art/review/proposals/dino_egg_wobble')
SRC, CHECKER, BASE = 'a225b62', '8a38a65', '49326ac'
W, H, M = 640, 820, 24
lum = lambda p: 0.2126 * p[..., 0] + 0.7152 * p[..., 1] + 0.0722 * p[..., 2]
sha = lambda b: hashlib.sha256(b).hexdigest()
git = lambda *a: subprocess.check_output(['git', '-C', repo, *a])
R = {'scope': 'offline static/image QA only; no build, simulator, XCTest, device or native test', 'pinned': {'source': SRC, 'checker': CHECKER, 'base': BASE}, 'checks': {}}
FAILS = []


def check(name, ok, detail=None):
    R['checks'][name] = {'pass': bool(ok), **({'detail': detail} if detail is not None else {})}
    if not ok: FAILS.append(name)
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f'  {detail}' if detail is not None and not isinstance(detail, (dict, list)) else ''))


def edge_stats(a):
    a = a.astype(float); al = a[..., 3]; rgb = a[..., :3]
    op = rgb[al >= 217]; edge = (al > 8) & (al < 153)
    fr = float((lum(rgb[edge]) < lum(op).min() - 5).mean() * 100)
    # reference = nearest pixel with alpha >= 240: these egg stills are slightly translucent (interior alpha 250-254,
    # no pixel at 255), so 'nearest fully opaque pixel' would be meaningless; same rule for stills and frames
    _, idx = distance_transform_edt(al < 240, return_indices=True)
    rel = float(np.median(lum(rgb[edge]) - lum(rgb[idx[0], idx[1]])[edge]))
    return fr, rel, int(rgb[al == 0].max(initial=0))


def hist(a):
    op = a[..., 3] >= 240
    return np.histogramdd(a[op][:, :3] // 32, bins=(8, 8, 8), range=((0, 8),) * 3)[0].ravel() / op.sum()


# ---- official checker (unchanged, read-only) ----
tmp = tempfile.mkdtemp(prefix='eggqa_'); croot = os.path.join(tmp, 'checker')
for p in ('scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'art/approved_baseline.json'):
    os.makedirs(os.path.dirname(os.path.join(croot, p)), exist_ok=True); open(os.path.join(croot, p), 'wb').write(git('show', f'{CHECKER}:{p}'))
spec = importlib.util.spec_from_file_location('cfc', os.path.join(croot, 'scripts/check_flagship_candidates.py'))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
dino_spec = [e for e in C.load_spec('dinoNursery', os.path.join(croot, 'art/handoff/flagship_assets.csv')) if e['name'].startswith('dino_egg_wobble')]
R['checker'] = {'commit': git('rev-parse', CHECKER).decode().strip(), 'sha256': sha(git('show', f'{CHECKER}:scripts/check_flagship_candidates.py')),
                'csv_identical_to_base': git('show', f'{CHECKER}:art/handoff/flagship_assets.csv') == git('show', f'{BASE}:art/handoff/flagship_assets.csv'),
                'expects': [(e['name'], list(e['size'])) for e in dino_spec], 'groups': {}}
for egg in EGGS:
    r = C.run(os.path.join(ROOT, egg), 'dinoNursery')
    R['checker']['groups'][egg] = {'pass': r['ok'], 'fail': r['fails'], 'notes': r['notes']}
check('checker 8a38a65 (unchanged) on each egg subfolder: 6 pass, 0 fail',
      all(len(v['pass']) == 6 and not v['fail'] for v in R['checker']['groups'].values()) and R['checker']['csv_identical_to_base'],
      {e: f"{len(v['pass'])} pass, {len(v['fail'])} fail" for e, v in R['checker']['groups'].items()})
# naming limitation, demonstrated: all three groups in one folder collide; per-egg names are unknown to the CSV
d = os.path.join(tmp, 'collide'); os.mkdir(d)
for egg in EGGS:
    for i in range(6):
        open(os.path.join(d, f'dino_egg_{egg}_wobble_{i:02d}.png'), 'wb').write(open(os.path.join(ROOT, egg, f'dino_egg_wobble_{i:02d}.png'), 'rb').read())
rr = C.run(d, 'dinoNursery')
R['checker']['naming_limitation'] = {
    'csv_expects': 'one clip dino_egg_wobble_00..05 (6 frames) on the egg canvas; "(6 f per egg)" is not expressible',
    'same_folder_collision': 'three eggs share the file names dino_egg_wobble_00..05, so only one egg fits per folder',
    'proposed_names_in_one_folder': {'pass': len(rr['ok']), 'fail': len(rr['fails']), 'first_fail': rr['fails'][:1]}}
not_in_csv = [f for f in rr['fails'] if 'not in flagship_assets.csv' in f]
R['checker']['naming_limitation']['not_in_csv_rejections'] = len(not_in_csv)
check('checker naming limitation documented: the 18 proposed per-egg names are not in the CSV and are rejected (fail closed)',
      len(rr['ok']) == 0 and len(not_in_csv) == 18,
      f"proposed names in one folder: {len(rr['ok'])} pass, {len(not_in_csv)} rejected as not in the CSV (+{len(rr['fails']) - len(not_in_csv)} for the demo folder's missing manifest)")

# ---- direct per-group checks ----
src_man = {e['file']: e['sha256'] for e in json.loads(git('show', f'{SRC}:art/review/flagships/dinoNursery/manifest.json'))['files']}
groups, frames = {}, {}
for egg in EGGS:
    g = {}
    still_b = git('show', f'{SRC}:art/review/flagships/dinoNursery/dino_egg_{egg}.png'); still = np.asarray(Image.open(io.BytesIO(still_b)).convert('RGBA'))
    names = sorted(os.listdir(os.path.join(ROOT, egg)))
    g['exact_files'] = names == sorted([f'dino_egg_wobble_{i:02d}.png' for i in range(6)] + ['manifest.json'])
    man = json.load(open(os.path.join(ROOT, egg, 'manifest.json')))
    bs = [open(os.path.join(ROOT, egg, f'dino_egg_wobble_{i:02d}.png'), 'rb').read() for i in range(6)]
    g['hashes_match_manifest'] = [f['sha256'] for f in man['files']] == [sha(b) for b in bs]
    g['source_still_sha256'] = sha(still_b); g['source_in_a225b62_manifest'] = src_man.get(f'dino_egg_{egg}.png') == sha(still_b)
    g['frame00_is_still'] = bs[0] == still_b
    arr = [np.asarray(Image.open(io.BytesIO(b)).convert('RGBA')) for b in bs]; frames[egg] = arr
    ims = [Image.open(io.BytesIO(b)) for b in bs]
    g['size_mode'] = all(im.size == (W, H) and im.mode == 'RGBA' for im in ims)
    g['margin_band_alpha_max'] = int(max(max(a[:M, :, 3].max(), a[-M:, :, 3].max(), a[:, :M, 3].max(), a[:, -M:, 3].max()) for a in arr))
    rows = []
    for a in arr:
        al = a[..., 3] > 8; ys, xs = np.nonzero(al); bot = ys.max()
        base = np.nonzero(al[bot - 20:bot + 1].any(axis=0))[0]
        rows.append((int(bot), float((base.min() + base.max()) / 2)))
    g['bottom_rows'] = [r[0] for r in rows]; g['base_centre_x'] = [round(r[1], 1) for r in rows]
    g['anchor_ok'] = all(abs(r[0] - rows[0][0]) <= 3 and abs(r[1] - rows[0][1]) <= 2 for r in rows) and abs(rows[0][1] - (W - 1) / 2) <= 0.03 * W and H - 1 - rows[0][0] == M
    st = [edge_stats(a) for a in arr]; s_fr, s_rel, s_clear = edge_stats(still)
    g['fringe_pct'] = [round(s[0], 2) for s in st]; g['still_fringe_pct'] = round(s_fr, 2)
    g['edge_rel'] = [round(s[1], 1) for s in st]; g['still_edge_rel'] = round(s_rel, 1)
    g['clear_px_colour_max'] = max(s[2] for s in st)
    g['alpha_ok'] = max(s[0] for s in st[1:]) <= max(1.0, s_fr + 0.2) and min(s[1] for s in st) >= s_rel - 3 and g['clear_px_colour_max'] == 0
    def step(i, j):
        m = (arr[i][..., 3] >= 240) & (arr[j][..., 3] >= 240)
        return float(np.abs(arr[i].astype(int) - arr[j].astype(int))[..., :3][m].mean())
    steps = [step(i, i + 1) for i in range(5)]; seam = step(5, 0)
    g['distinct_frames'] = len({a.tobytes() for a in arr})
    g['steps'] = [round(s, 2) for s in steps]; g['seam_05_to_00'] = round(seam, 2)
    g['loop_ok'] = g['distinct_frames'] == 6 and seam <= max(steps)
    hs = hist(still); g['palette_distance'] = [round(0.5 * float(np.abs(hist(a) - hs).sum()), 3) for a in arr]
    groups[egg] = g
R['groups'] = groups
R['source_stills_translucency'] = 'the a225b62 egg stills have interior alpha 250-254 (no pixel at 255): slightly translucent; a property of the source stills, reproduced unchanged in every frame'
check('each group: exactly dino_egg_wobble_00..05 + manifest, every SHA-256 matches its manifest',
      all(g['exact_files'] and g['hashes_match_manifest'] for g in groups.values()))
check('source: frame 00 byte-identical to the a225b62 still whose hash the a225b62 manifest records',
      all(g['frame00_is_still'] and g['source_in_a225b62_manifest'] for g in groups.values()),
      {e: g['source_still_sha256'][:16] for e, g in groups.items()})
check('640x820 RGBA; 24 px band fully clear (alpha 0) in all 18 frames', all(g['size_mode'] and g['margin_band_alpha_max'] == 0 for g in groups.values()))
check('bottom-centre anchor: base row and base centre steady (bottom within 3 px, centre within 2 px), still bottom on the 24 px line',
      all(g['anchor_ok'] for g in groups.values()), {e: (g['bottom_rows'], g['base_centre_x']) for e, g in groups.items()})
check('straight alpha: no new fringe, colourless clear pixels, edges no darker than the still (3-level tolerance)',
      all(g['alpha_ok'] for g in groups.values()), {e: (g['fringe_pct'], g['edge_rel']) for e, g in groups.items()})
check('6 unique frames per egg; loop seam 05->00 inside the clip step range', all(g['loop_ok'] for g in groups.values()),
      {e: (g['steps'], g['seam_05_to_00']) for e, g in groups.items()})
check('palette distance to the still below 0.05 in every frame', all(max(g['palette_distance']) < 0.05 for g in groups.values()),
      {e: g['palette_distance'] for e, g in groups.items()})

# ---- scene loading status (base code) ----
fg = git('show', f'{BASE}:PoopMachine/Wonderverse/Games/FunGames.swift').decode()
pg = git('show', f'{BASE}:PoopMachine/Wonderverse/Kit/Playground.swift').decode()
allswift = git('grep', '-n', 'wobble', BASE, '--', 'PoopMachine').decode()
R['scene_loading'] = {
    'egg_stills_loaded': bool(re.search(r'ArtLoader\.texture\(\["dino_egg_spotty", "dino_egg_stripy", "dino_egg_dotty"\]\[k\]\)', fg)),
    'egg_tap_is_coded_rotation': '.rotate(toAngle: 0.25, duration: 0.06), .rotate(toAngle: -0.25, duration: 0.08)' in pg,
    'egg_wobble_clip_played': ('dino_egg' in allswift and 'wobble' in allswift and 'dino_egg_wobble' in allswift),
    'swift_wobble_references': [l for l in allswift.splitlines()]}
check('scene loading status read from base code: egg stills loaded; egg tap = coded rotation; no egg wobble clip is played',
      R['scene_loading']['egg_stills_loaded'] and R['scene_loading']['egg_tap_is_coded_rotation'] and not R['scene_loading']['egg_wobble_clip_played'])

# ---- placement in 14 windows ----
spec2 = importlib.util.spec_from_file_location('cwl', os.path.join(repo, 'scripts/check_carwash_layout.py'))
cwl = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(cwl)
egg_img = Image.open(io.BytesIO(git('show', f'{BASE}:PoopMachine/Art/Objects/obj_egg.png'))); EAR = egg_img.size[0] / egg_img.size[1]
lay = {}
for k, egg in enumerate(EGGS):
    rows = []
    for name, (Wn, Hn, ins) in cwl.WINDOWS.items():
        L = cwl.compute(Wn, Hn, ins); sz = min(Wn, Hn) * 0.17
        ew, eh = sz * min(1.4, EAR), sz / max(1, EAR); px, py = -Wn * 0.3 + k * sz * 1.1, -Hn * 0.02
        spr = (px - ew / 2, py - eh / 2, px + ew / 2, py + eh / 2)
        boxes = []
        for a in frames[egg]:
            ys, xs = np.nonzero(a[..., 3] > 8)
            boxes.append((spr[0] + xs.min() / W * ew, spr[3] - (ys.max() + 1) / H * eh, spr[0] + (xs.max() + 1) / W * ew, spr[3] - ys.min() / H * eh))
        u = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
        others = [(px + (j - k) * sz * 1.1 - ew / 2, py - eh / 2, px + (j - k) * sz * 1.1 + ew / 2, py + eh / 2) for j in range(3) if j != k]
        tub = (Wn * 0.12, -Hn * 0.43, Wn * 0.48, -Hn * 0.30); ball = (Wn * 0.3 - sz * 0.3, Hn * 0.2 - sz * 0.3, Wn * 0.3 + sz * 0.3, Hn * 0.2 + sz * 0.3)
        foods = [(-Wn * 0.4 + i * sz * 0.7 - sz * 0.3, -Hn * 0.3 - sz * 0.3, -Wn * 0.4 + i * sz * 0.7 + sz * 0.3, -Hn * 0.3 + sz * 0.3) for i in range(3)]
        hits = [n for n, r_ in [('back', L['back']), ('tub', tub), ('ball', ball), *[('egg', o) for o in others], *[('food', f) for f in foods]] if cwl.inter(u, r_)]
        rows.append({'window': name, 'egg_pt': [round(ew, 1), round(eh, 1)], 'on_screen': cwl.inside(u, (-Wn / 2, -Hn / 2, Wn / 2, Hn / 2)),
                     'in_safe': cwl.inside(u, L['safe']), 'overlaps': hits})
    lay[egg] = rows
R['placement'] = lay
check('14 adaptive windows x 3 eggs: every frame on screen, in the safe area, overlap-free at its own egg slot',
      all(r['on_screen'] and r['in_safe'] and not r['overlaps'] for rows in lay.values() for r in rows),
      {e: f"{sum(1 for r in rows if r['on_screen'] and r['in_safe'] and not r['overlaps'])}/14" for e, rows in lay.items()})

R['result'] = 'pass' if not FAILS else 'CHECK'; R['failed_checks'] = FAILS
json.dump(R, open(os.path.join(out, 'results.json'), 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print('RESULT:', R['result'], f'({len(R["checks"]) - len(FAILS)}/{len(R["checks"])} checks pass)')

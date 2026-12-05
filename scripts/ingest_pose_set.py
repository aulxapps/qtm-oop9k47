#!/usr/bin/env python3
"""Guarded, all-or-nothing intake of a supplied character POSE SET (e.g. the six My Little Dragon poses):
    python3 scripts/ingest_pose_set.py <character> <game id> <batch> <pose>=<file> [<pose>=<file> ...] [--inspect]
Each pose must be a 1024×1536 picture on the flat mint backdrop (#8ED5A8, the same drift allowance as
ingest_generated.py) with one subject, no near-black areas, a 40 px clear margin, feet on the shared foot line
(row 1440 ± 12) and the body centred (feet centre within ± 80 px of the middle). Every check runs on every pose
BEFORE anything is written: if one pose fails, nothing changes. The set is then cut with the same mint keying as
art/tools/process_incoming.py, but with ONE shared box for all poses (a centred column from the top of the tallest
pose to just under the foot line), so the app's CharacterNode (which fits every pose to the same height, anchored at
the bottom centre) shows them at one scale on one foot line, like the approved Panda set. Originals are kept
untouched in art/review/<batch>/source/; the cut poses go to PoopMachine/Art/Sprites (never the approved character
folder) and are recorded as pendingApproval by scripts/art_record.py.
--inspect checks only and changes nothing."""
import os, sys, json, shutil, hashlib, importlib.util
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('pi', os.path.join(ROOT, 'art/tools/process_incoming.py')); PI = importlib.util.module_from_spec(spec); spec.loader.exec_module(PI)
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import ingest_generated as IG
SIZE = (1024, 1536); FOOT = 1440; FOOT_TOL = 12; CENTRE_TOL = 80; MARGIN = 40; MAX_H = 900

def measure(path):
    """Problems and facts for one pose; nothing is written."""
    bad, facts = IG.inspect(path); im = Image.open(path)
    bad = [b for b in bad if not b.startswith('not square')]  # the pose canvas is checked exactly below instead
    if im.size != SIZE: bad.append(f'canvas is {im.size[0]}×{im.size[1]}, not 1024×1536')
    fg, a = PI.key_out(np.asarray(im.convert('RGB'))); m = a > 0.5
    if not m.any(): return bad + ['no subject found'], facts, None
    import cv2
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    big = st[1:, 4].max() if n > 1 else 0
    if n > 2 and (st[1:, 4] >= 0.02 * big).sum() > 1: bad.append('the subject is in more than one piece')
    ys, xs = np.where(m); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    if min(x0, y0, im.size[0] - 1 - x1, im.size[1] - 1 - y1) < MARGIN: bad.append(f'subject closer than {MARGIN} px to the edge')
    if abs(y1 - FOOT) > FOOT_TOL: bad.append(f'feet on row {y1}, not on the shared foot line {FOOT} ± {FOOT_TOL}')
    feet = xs[ys > y1 - 60]; cx = float((feet.min() + feet.max()) / 2)
    if abs(cx - im.size[0] / 2) > CENTRE_TOL: bad.append(f'feet centred at x {cx:.0f}, not within ± {CENTRE_TOL} of {im.size[0] // 2}')
    facts.update(box=(int(x0), int(y0), int(x1), int(y1)), feet_centre=round(cx))
    return bad, facts, (fg, a)

if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if x != '--inspect']; inspect_only = '--inspect' in sys.argv
    character, game, batch, pairs = args[0], args[1], args[2], dict(p.split('=', 1) for p in args[3:])
    poses = list(pairs); results = {}; failed = False
    for p in poses:
        bad, facts, cut = measure(pairs[p]); results[p] = (facts, cut)
        print(f'{character}_{p}: {facts}', 'OK' if not bad else 'FAILS: ' + '; '.join(bad)); failed |= bool(bad)
    if failed: print('REFUSED, nothing changed: every pose of the set must pass.'); sys.exit(1)
    if inspect_only: print('would be accepted as one set'); sys.exit(0)
    manifest = json.load(open(os.path.join(ROOT, 'art/manifest.json')))['games']
    names = {a[0] for a in manifest[game]['assets']}
    assert all(f'{character}_{p}' in names for p in poses), 'every pose must be on the game\'s art list'
    B = os.path.join(ROOT, 'art/review', batch); os.makedirs(os.path.join(B, 'source'), exist_ok=True)
    targets = [os.path.join(ROOT, 'PoopMachine/Art/Sprites', f'{character}_{p}.png') for p in poses]
    assert not any(os.path.exists(t) for t in targets), 'a pose already exists; remove the earlier candidate first'
    # one shared box: a column centred on the canvas, from the top of the tallest pose to just under the foot line
    top = min(r[0]['box'][1] for r in results.values()) - 8; bottom = max(r[0]['box'][3] for r in results.values()) + 8
    half = max(max(SIZE[0] // 2 - r[0]['box'][0], r[0]['box'][2] - SIZE[0] // 2) for r in results.values()) + 8
    box = (SIZE[0] // 2 - half, top, SIZE[0] // 2 + half, bottom)
    for p in poses:
        shutil.copy(pairs[p], os.path.join(B, 'source', f'{character}_{p}.png')); shutil.copy(pairs[p], os.path.join(B, f'{character}_{p}.png'))
        fg, a = results[p][1]; rgba = np.dstack([fg, (a * 255).astype(np.uint8)])[box[1]:box[3], box[0]:box[2]]
        PI.save_png(rgba, os.path.join(ROOT, 'PoopMachine/Art/Sprites', f'{character}_{p}.png'), max_side=MAX_H)
    json.dump(dict(character=character, game=game, box=box, foot_line=FOOT, poses=poses,
                   sources={p: hashlib.sha256(open(pairs[p], 'rb').read()).hexdigest() for p in poses}), open(os.path.join(B, 'pose_set.json'), 'w'), indent=1)
    print(f'accepted the {character} set ({len(poses)} poses) with one shared box {box}; now record it with scripts/art_record.py {batch}')

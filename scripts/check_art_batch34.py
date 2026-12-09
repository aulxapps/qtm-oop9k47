"""Artwork batch 34 (the My Little Dragon six-pose set): kept originals match their hashes, every pose is pending under
every game that shows it, and the six cut poses share one canvas, one foot line and one centre (CharacterNode fits
each pose to the same height anchored at the bottom centre, so a shared box means a shared scale). The alpha of each
cut must match a fresh mint key of its original (IoU ≥ 0.95). Exports FAILS for scripts/check_logic.py."""
import os, sys, json, hashlib, importlib.util
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from compose_art_batch34 import SHA
FAILS = []
def check(c, m):
    if not c: FAILS.append('art batch 34: ' + m)
spec = importlib.util.spec_from_file_location('pi34', os.path.join(ROOT, 'art/tools/process_incoming.py')); PI = importlib.util.module_from_spec(spec); spec.loader.exec_module(PI)
B = os.path.join(ROOT, 'art/review/batch34'); ps = json.load(open(os.path.join(B, 'pose_set.json'))); box = ps['box']
games = json.load(open(os.path.join(ROOT, 'art/manifest.json')))['games']
sizes = set(); feet = []
for n, h in SHA.items():
    src = os.path.join(B, 'source', n + '.png'); cut = os.path.join(ROOT, 'PoopMachine/Art/Sprites', n + '.png')
    check(hashlib.sha256(open(src, 'rb').read()).hexdigest() == h, f'{n}: kept original changed')
    check(os.path.exists(cut), f'{n}: not bundled'); 
    if not os.path.exists(cut): continue
    for g, v in games.items():
        if any(a[0] == n for a in v['assets']): check(n in v.get('pendingApproval', []) or n in __import__('approved').NAMES, f'{n}: neither pending nor owner-approved in {g}')
    im = Image.open(cut); sizes.add(im.size); a = np.asarray(im)[..., 3] > 127
    ys, xs = np.where(a); feet.append(ys.max() / im.size[1])
    f = xs[ys > ys.max() - 30]; check(abs((f.min() + f.max()) / 2 / im.size[0] - 0.5) < 0.06, f'{n}: feet not centred')
    _, ka = PI.key_out(np.asarray(Image.open(src).convert('RGB')))
    ref = Image.fromarray(((ka > 0.5) * 255).astype(np.uint8)[box[1]:box[3], box[0]:box[2]]).resize(im.size, Image.BILINEAR)
    r = np.asarray(ref) > 127; iou = (r & a).sum() / max(1, (r | a).sum())
    check(iou >= 0.95, f'{n}: alpha IoU {iou:.3f} < 0.95 against its original')
check(len(sizes) == 1, f'poses differ in canvas size {sizes}')
check(feet and max(feet) - min(feet) < 0.01, f'foot lines differ {[round(x, 3) for x in feet]}')
print(f'Art batch 34: {len(SHA)} dragon poses, canvas {sizes}, ' + ('OK' if not FAILS else f'{len(FAILS)} problems'))

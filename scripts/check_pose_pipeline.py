"""Self-test of the pose cut-out path in art/tools/process_incoming.py, using the approved alligator source and a
synthetic "blink" made from it. Writes only to a temp folder (nothing is bundled). Exports FAILS."""
import os, runpy, tempfile, shutil, json, numpy as np
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
def check(c, m):
    if not c: FAILS.append('pose pipeline: ' + m)
cwd = os.getcwd(); os.chdir(ROOT)
try:
    ns = runpy.run_path(os.path.join(ROOT, 'art/tools/process_incoming.py'), run_name='pose_selftest')
    tmp = tempfile.mkdtemp(); inc = os.path.join(tmp, 'incoming'); art = os.path.join(tmp, 'Art'); os.makedirs(inc)
    logs = []
    ns['process_object'].__globals__.update(ART=art, INCOMING=inc, log=logs.append, OBJ_HINTS=os.path.join(tmp, 'hints.json'))
    base = Image.open(os.path.join(ROOT, 'art/incoming/obj_alligator.png')).convert('RGB')
    base.save(os.path.join(inc, 'obj_alligator.png'))
    # where the measured mouth anchor sits on the 1024 source canvas
    fg, a = ns['key_out'](np.asarray(base)); rgba, (x0, y0) = ns['trim'](np.dstack([fg, (a * 255).astype(np.uint8)]))
    anchor = json.load(open(os.path.join(ROOT, 'PoopMachine/Art/Objects/object_anchors.json')))['alligator']['mouth']
    MOUTH_PX = (round(x0 + anchor[0] * rgba.shape[1]), round(y0 + anchor[1] * rgba.shape[0]))
    json.dump({'alligator': {'mouth_px': list(MOUTH_PX)}}, open(os.path.join(tmp, 'hints.json'), 'w'))
    ns['process_object'](os.path.join(inc, 'obj_alligator.png'), 'obj_alligator', base)
    b = Image.open(os.path.join(art, 'Objects/obj_alligator.png'))
    bundled = Image.open(os.path.join(ROOT, 'PoopMachine/Art/Objects/obj_alligator.png'))
    check(b.size == bundled.size, f'base re-cut {b.size} differs from the bundled art {bundled.size}')
    back = json.load(open(os.path.join(art, 'Objects/object_anchors.json')))['alligator']['mouth']
    check(abs(back[0] - anchor[0]) < .005 and abs(back[1] - anchor[1]) < .005, f'mouth pixel hint → anchor {back} != {anchor}')
    # synthetic blink: paint over a small patch inside the head (silhouette unchanged)
    al = rgba[..., 3] == 255                                           # a patch well inside the body: silhouette unchanged
    ys, xs = np.where(al); cy, cx = int(np.median(ys)), int(np.median(xs))
    check(al[cy - 22:cy + 22, cx - 22:cx + 22].all(), 'test patch is not inside the subject')
    pose = base.copy(); ImageDraw.Draw(pose).ellipse([x0 + cx - 18, y0 + cy - 18, x0 + cx + 18, y0 + cy + 18], fill=(60, 190, 160))
    pose.save(os.path.join(tmp, 'obj_alligator_blink.png'))          # sent from another folder: base found in incoming
    ns['process_object'](os.path.join(tmp, 'obj_alligator_blink.png'), 'obj_alligator_blink', pose)
    q = Image.open(os.path.join(art, 'Objects/obj_alligator_blink.png'))
    check(q.size == b.size, f'pose {q.size} is not the same size as its base {b.size}')
    da = np.abs(np.asarray(q)[..., 3].astype(int) - np.asarray(b)[..., 3].astype(int))
    check((da > 40).mean() < .002, 'pose silhouette is not registered with the base')
    check(not any('⚠️' in l or '❌' in l for l in logs), f'unexpected warnings: {[l for l in logs if "⚠️" in l or "❌" in l]}')
    # a pose that sticks out of the base outline is flagged, and a pose without its base is refused
    wide = base.copy(); ImageDraw.Draw(wide).rectangle([20, 40, 200, 160], fill=(230, 120, 90)); logs.clear()
    ns['process_object'](os.path.join(tmp, 'obj_alligator_open.png'), 'obj_alligator_open', wide)
    check(any('outside the base' in l for l in logs), 'a pose outside the base outline was not flagged')
    logs.clear(); ns['process_object'](os.path.join(tmp, 'obj_zebra_blink.png'), 'obj_zebra_blink', base)
    check(any('❌' in l for l in logs) and not os.path.exists(os.path.join(art, 'Objects/obj_zebra_blink.png')), 'a pose without its base was accepted')
    print(f'Pose pipeline: base and pose cut to the same {b.size[0]}×{b.size[1]} box and registered; mouth pixel {MOUTH_PX} on the 1024 canvas ↔ '
          f'anchor {anchor}; out-of-outline pose flagged; pose without base refused (temp folder only)')
    shutil.rmtree(tmp)
finally:
    os.chdir(cwd)

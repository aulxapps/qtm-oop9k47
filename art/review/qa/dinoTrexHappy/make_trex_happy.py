#!/usr/bin/env python3
"""baby_trex_happy_00..07: the Dinosaur Nursery baby T-rex's happy reaction clip (review-only candidate).

DinoNurseryScene plays it on the hatched T-rex (ArtLoader.play("baby_trex_happy"), 12 fps, once, then the still is
restored) on hatch and after a bath, so the clip must show the SAME character as the accepted still
PoopMachine/Art/Objects/obj_baby_trex.png (accepted at 7aed325). Nothing is redrawn: every frame is a deterministic,
feet-anchored mesh warp of that still (the file is only read). Gentle, toddler-safe motion (0.67 s at 12 fps) and a
complete loop (frame 07 flows into frame 00):
  happy bounce  - a soft crouch and rebound of the whole body about the feet (never taller than the rest pose);
  small nod     - the big head dips a few px (only above the shoulders);
  tail wiggle   - the curled tail in front of the feet sways left and right (a soft local region; the face is untouched).
The head fills the still almost edge to edge, so the motion is vertical or local: no frame needs more room than the
rest pose, which keeps both canvases valid.
Maths as in claude/dino-nursery-candidate-01/02: premultiplied float RGBA, 2x supersampled cubic resampling, box
downsample, straight (un-premultiplied) RGB export, fully clear pixels set to 0. numpy/scipy/Pillow only;
deterministic (identical bytes every run).

Exact contact (revision, branch claude/dino-trex-happy-exact-contact, base c4c7d58; technique of the longneck repair
1ef6615): frames 01-07 keep their own set's frame 00 bottom row, contact span and contact pixel count exactly (alpha > 8
rule). The tail sway fades to zero over the lowest FEET_TAIL of the height (the tail tip stays planted while the curl
wiggles), and the lowest CONTACT rows are frame 00's own pixels, cross-faded into the warp over BLEND rows above them.
Frame 00 of each set is produced exactly as before.

Two canvases:
  spec  (default, the candidate): 760x900, 24 px clear margin, bottom-centre (art/handoff/flagship_assets.csv).
  fit   (PROPOSAL only): the accepted still's own 610x884 / 4 px canvas at scale 1.0; frame 00 is byte-identical
        to the still, so there is no jump. Fails the CSV rule by design.
Usage: python3 make_trex_happy.py <still_png> <out_dir> [spec|fit]"""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

SS = 2
CONTACT, BLEND = 10, 14               # rows held as frame 00's own pixels; cross-fade rows above them
FEET_TAIL = 0.06                       # fraction of the height over which the tail sway fades in from the feet
TAIL = (270.0, 810.0, 110.0, 50.0)       # tail region in the still's pixels: centre x, centre y, sigma x, sigma y
# per frame: y scale about the feet (bounce), head nod in px (positive = lower), tail shift in px (positive = right)
FRAMES = [(1.000, 0, 0), (0.950, 2, 8), (0.990, 6, 14), (1.000, 12, 0),
          (0.965, 8, -12), (0.995, 2, -14), (0.975, 6, -4), (0.995, 2, 4)]


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def build(still_path, mode):
    src = Image.open(still_path).convert('RGBA')
    s = np.asarray(src).astype(np.float64)
    al = s[..., 3] / 255
    pm = np.dstack([s[..., :3] * al[..., None], al * 255])            # premultiplied
    ys, xs = np.nonzero(s[..., 3] > 8)
    l, t, r, b = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1        # content box, exclusive right/bottom
    scx = (l + r) / 2
    if mode == 'spec':
        W, H, M = 760, 900, 24
        s0 = min((W - 2 * M - 4) / (r - l), (H - 2 * M - 4) / (b - t))   # 2 px inside the margin (cubic spread)
        cx, feet = W / 2, H - M - 2
    else:
        W, H = src.size
        s0, cx, feet = 1.0, scx, b                                     # identical placement to the still
    Hc = (b - t) * s0
    tx, ty = cx + (TAIL[0] - scx) * s0, feet - (b - TAIL[1]) * s0       # tail centre on the rest canvas
    sgx, sgy = TAIL[2] * s0, TAIL[3] * s0
    oy, ox = np.mgrid[0:H * SS, 0:W * SS].astype(np.float64)
    oy = (oy + 0.5) / SS; ox = (ox + 0.5) / SS
    frames = []
    for i, (sy, B, D) in enumerate(FRAMES):
        if mode == 'fit' and i == 0:
            frames.append(src.copy()); continue                         # rest pose = the accepted still, bytes as is
        k = (feet - oy) / Hc                                           # 0 at the feet, 1 at the crown (rest pose)
        head = smoothstep(0.45, 0.62, k)                               # above the shoulders
        yr = feet - (feet - oy) / sy - B * head
        tail = np.exp(-(((ox - tx) / sgx) ** 2 + ((yr - ty) / sgy) ** 2) / 2)
        if i:
            tail = tail * smoothstep(0.0, FEET_TAIL, k)                  # revision: tail tip planted at the feet
        xr = ox - D * tail
        sy_ = (yr - feet) / s0 + b - 0.5
        sx_ = (xr - cx) / s0 + scx - 0.5
        ch = [map_coordinates(pm[..., c], [sy_, sx_], order=3, mode='constant', cval=0.0) for c in range(4)]
        a = np.clip(ch[3], 0, 255)
        rgb = np.dstack([np.clip(ch[c], 0, a) for c in range(3)])
        sm = np.dstack([rgb, a]).reshape(H, SS, W, SS, 4).mean(axis=(1, 3))
        alpha = sm[..., 3]
        out_rgb = np.where(alpha[..., None] > 1e-3, sm[..., :3] / np.maximum(alpha[..., None], 1e-3) * 255, 0)
        out = np.dstack([out_rgb, alpha]).round().clip(0, 255).astype(np.uint8)
        out[out[..., 3] == 0, :3] = 0
        if i:                                                          # revision: exact contact with this set's frame 00
            f0 = np.asarray(frames[0]).astype(np.float64)
            p0 = np.dstack([f0[..., :3] * f0[..., 3:4] / 255, f0[..., 3]])
            po = np.dstack([out[..., :3] * out[..., 3:4].astype(np.float64) / 255, out[..., 3].astype(np.float64)])
            bot = int(np.nonzero((f0[..., 3] > 8).any(axis=1))[0].max()) + 1      # exclusive bottom of frame 00
            yy = np.arange(H)[:, None, None] + 0.5
            tt = smoothstep(bot - CONTACT - BLEND, bot - CONTACT, yy)
            mix = po * (1 - tt) + p0 * tt
            a2 = mix[..., 3]
            rgb2 = np.where(a2[..., None] > 1e-3, mix[..., :3] / np.maximum(a2[..., None], 1e-3) * 255, 0)
            out = np.dstack([rgb2, a2]).round().clip(0, 255).astype(np.uint8)
            out[out[..., 3] == 0, :3] = 0
            out[bot - CONTACT:] = np.asarray(frames[0])[bot - CONTACT:]
        frames.append(Image.fromarray(out, 'RGBA'))
    return frames, dict(W=W, H=H, s0=s0)


if __name__ == '__main__':
    still, out = sys.argv[1], sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 else 'spec'
    os.makedirs(out, exist_ok=True)
    frames, info = build(still, mode)
    for i, im in enumerate(frames):
        a = np.asarray(im)[..., 3]
        m = 24 if mode == 'spec' else 0
        if m:
            assert not (a[:m].any() or a[-m:].any() or a[:, :m].any() or a[:, -m:].any()), f'frame {i}: margin'
        assert im.size == (info['W'], info['H'])
        im.save(os.path.join(out, f'baby_trex_happy_{i:02d}.png'), optimize=True)
    print(f"wrote baby_trex_happy_00..07 ({mode}: {info['W']}x{info['H']}, character scale {info['s0']:.4f})")

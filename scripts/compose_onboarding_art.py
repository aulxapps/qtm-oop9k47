#!/usr/bin/env python3
"""Onboarding art layers for the first-launch flow. Copies the Oopsy candidate cutouts (peek, peek_wave, front) into
PoopMachine/Art/Onboarding/ unchanged, and derives ORIGINAL closed-eye blink frames from them (eyes painted over with
the surrounding fur colour and a soft lash curve) so Oopsy can blink. Sources stay untouched; outputs are recorded in
art/review/onboarding/provenance.json with sha256. Usage: python3 scripts/compose_onboarding_art.py"""
import os, json, hashlib, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
SRC, OUT = R('art/review/oopsy/source'), R('PoopMachine/Art/Onboarding')
os.makedirs(OUT, exist_ok=True); os.makedirs(R('art/review/onboarding'), exist_ok=True)
# eye boxes (centre x, centre y, half width, half height), measured on each source canvas
EYES = {'oopsy_peek': [(440, 712, 106, 98), (788, 712, 106, 98)],
        'oopsy_reference_front': [(530, 533, 86, 72), (778, 522, 84, 74)]}
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
rec = []
for name in ['oopsy_peek', 'oopsy_peek_wave', 'oopsy_reference_front', 'oopsy_peek_giggle', 'oopsy_peek_book', 'oopsy_peek_shoe']:   # mascot state frames
    src = os.path.join(SRC, name + '.png'); dst = os.path.join(OUT, 'onb_' + name.replace('oopsy_', 'oopsy_') + '.png')
    shutil.copyfile(src, dst); rec.append(dict(file=os.path.basename(dst), source=name + '.png', sha256=sha(dst), kind='copy of candidate cutout'))
for name, eyes in EYES.items():
    im = Image.open(os.path.join(SRC, name + '.png')).convert('RGBA'); a = np.array(im).astype(int)
    out = im.copy()
    for cx, cy, hw, hh in eyes:
        ring = a[cy - hh - 34: cy - hh - 8, cx - hw // 2: cx + hw // 2]       # fur just above the eye (brow)
        ring = ring[ring[..., 3] > 200][:, :3]
        fur = tuple(int(v) for v in np.median(ring, axis=0)) if len(ring) else (190, 90, 220)
        shade = tuple(int(v * 0.9) for v in fur)
        lid = Image.new('RGBA', im.size, fur + (0,))
        grad = Image.linear_gradient('L').resize((1, 2 * hh + 32)).resize((2 * hw + 36, 2 * hh + 32))
        col = Image.composite(Image.new('RGB', grad.size, fur), Image.new('RGB', grad.size, shade), grad)  # darker at the top
        lid.paste(col, (cx - hw - 18, cy - hh - 16))
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse([cx - hw - 14, cy - hh - 12, cx + hw + 14, cy + hh + 14], fill=255)
        lid.putalpha(m.filter(ImageFilter.GaussianBlur(9)))
        out.alpha_composite(lid)
        ImageDraw.Draw(out).arc([cx - hw, cy - hh * 0.9, cx + hw, cy + hh * 0.55], 15, 165, fill=(74, 30, 96, 255), width=max(8, hw // 9))
    out.putalpha(Image.fromarray(np.array(im)[..., 3]))                       # keep the original silhouette exactly
    dst = os.path.join(OUT, 'onb_' + name + '_blink.png'); out.save(dst, optimize=True)
    rec.append(dict(file=os.path.basename(dst), source=name + '.png', sha256=sha(dst), kind='derived blink frame (original paint-over)'))
json.dump(dict(batch='onboarding', script='scripts/compose_onboarding_art.py', status='candidate — Oopsy art pending owner approval; used by the approved onboarding brief', files={r['file'][:-4]: dict(game='onboarding', source='art/review/oopsy/source/' + r['source'], bundled='PoopMachine/Art/Onboarding/' + r['file'], bundled_sha256=r['sha256'], made_from=r['kind']) for r in rec}),
          open(R('art/review/onboarding/provenance.json'), 'w'), indent=1)
print('onboarding art:', len(rec), 'files')

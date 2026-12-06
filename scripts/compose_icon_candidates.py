#!/usr/bin/env python3
"""App icon CANDIDATES for the owner's choice (not installed, not approved). 1024x1024 RGB, no transparency, full bleed
(iOS applies the rounded mask). Built from the candidate Oopsy cutouts (art/review/oopsy/source) on the approved 3D
palette (turquoise, lilac, mint, gold, rainbow). If the owner already has an approved icon, that file wins and these
are discarded. Output: art/review/app_icon_candidates/*.png + sheet.png + provenance.json
Usage: python3 scripts/compose_icon_candidates.py"""
import os, json, hashlib
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
OUT = R('art/review/app_icon_candidates'); os.makedirs(OUT, exist_ok=True)
S = 1024
def grad(top, bot):
    im = Image.new('RGB', (S, S)); d = ImageDraw.Draw(im)
    for y in range(S):
        t = y / (S - 1); d.line([(0, y), (S, y)], fill=tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3)))
    return im
def glow(im, c, r, col, a=150):
    g = Image.new('RGBA', (S, S), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=col + (a,))
    im.paste(g.filter(ImageFilter.GaussianBlur(r * 0.35)), (0, 0), g.filter(ImageFilter.GaussianBlur(r * 0.35)))
def rainbow(im, cy, r0, w=34):
    d = ImageDraw.Draw(im)
    for i, col in enumerate([(255, 140, 122), (255, 204, 77), (128, 230, 194), (107, 189, 255), (178, 148, 250)]):
        r = r0 - i * w; d.arc([S / 2 - r, cy - r, S / 2 + r, cy + r], 180, 360, fill=col, width=w)
def place(im, name, h, cy, crop=None):
    a = Image.open(R(f'art/review/oopsy/source/{name}.png')).convert('RGBA')
    if crop: a = a.crop(crop)
    k = h / a.height; a = a.resize((int(a.width * k), h), Image.LANCZOS)
    sh = Image.new('RGBA', (S, S), (0, 0, 0, 0)); sh.paste((40, 20, 80, 110), (int(S / 2 - a.width / 2), int(cy - h / 2 + 22)), a)
    im.paste(sh.filter(ImageFilter.GaussianBlur(18)), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
    im.paste(a, (int(S / 2 - a.width / 2), int(cy - h / 2)), a)
cands = {}
a = grad((26, 178, 189), (178, 148, 250)); glow(a, (512, 470), 360, (255, 220, 120)); rainbow(a, 760, 560)
place(a, 'oopsy_peek', 820, 600); cands['A_peek_rainbow'] = a
b = grad((128, 230, 194), (26, 150, 180)); glow(b, (512, 520), 380, (255, 255, 255), 120)
place(b, 'oopsy_peek_wave', 860, 590); cands['B_wave_mint'] = b
c = grad((178, 148, 250), (102, 69, 189)); glow(c, (512, 500), 420, (255, 204, 77), 120); rainbow(c, 1000, 620, 40)
place(c, 'oopsy_peek', 1060, 590, crop=(40, 0, 1160, 1080)); cands['C_face_lilac'] = c
rec = {}
for k, im in cands.items():
    p = os.path.join(OUT, f'icon_candidate_{k}.png'); im.save(p, optimize=True)
    rec[k] = dict(file=os.path.relpath(p, ROOT), sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), size='1024x1024', alpha=False,
                  made_from='art/review/oopsy/source (candidate Oopsy cutouts) + approved palette', status='CANDIDATE — not approved, not installed')
sheet = Image.new('RGB', (3 * 340 + 40, 420), (60, 40, 110)); d = ImageDraw.Draw(sheet)
for i, (k, im) in enumerate(cands.items()):
    t = im.resize((320, 320)); m = Image.new('L', (320, 320), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 319, 319], 72, fill=255)
    sheet.paste(t, (20 + i * 340, 20), m); d.text((20 + i * 340, 355), k + ' (candidate)', fill=(255, 230, 150))
sheet.save(os.path.join(OUT, 'sheet.png'))
json.dump(dict(status='candidates for the owner to choose; the gate needs the owner-approved file', items=rec), open(os.path.join(OUT, 'candidates.json'), 'w'), indent=1)
print('icon candidates:', list(rec))

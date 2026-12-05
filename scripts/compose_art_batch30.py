#!/usr/bin/env python3
"""Artwork batch 30, CANDIDATES: the seven pictures Ultimate Poop Machine still needs (its laboratory scenery machine_bg is batch 12's) (brief:
art/specs/ultimatePoopMachine-art.md). The machine, its buttons, the laboratory and the cover are drawn here in the
approved palette; no generation service, no downloads, no third-party art, no text. Plop is NOT redrawn: as the brief
asks, `machine_plop` and the cover use the approved homepage Plop (PoopMachine/Art/Home/home_poop.png) pixel for pixel,
only scaled, and the cover's apple is the approved obj_apple. Silly, never gross: no smell lines, no mess. The three
button pictures are drawn at 1024×1024 (the pipeline needs 1024), not 512. Things are single subjects on flat mint
#8ED5A8 with no shadow. Writes art/review/batch30/<name>.png only.
Usage: python3 scripts/compose_art_batch30.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import stamp, cut
from compose_art_batch12 import GOLD, star_pts
OUT = os.path.join(B.ROOT, 'art/review/batch30'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); ROSE = (236, 120, 110); BODY = mix(PAL['turquoise'], BLUE, 0.3); CREAM = PAL['cream']; WATER = mix(BLUE, PAL['ivory'], 0.3)
APPROVED_PLOP = os.path.join(B.ROOT, 'PoopMachine/Art/Home/home_poop.png'); APPROVED_APPLE = os.path.join(B.ROOT, 'PoopMachine/Art/Objects/obj_apple.png')

def approved(path, width):
    """An approved picture as a working-scale layer, scaled only (never redrawn)."""
    im = Image.open(path).convert('RGBA'); k = width * S / im.width
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)

# ---------- the machine ----------
def machine(L, body=BODY, rainbow=False, turbo=False):
    if turbo:
        for x0, x1 in ((90, 230), (794, 934)): shape(L, PAL['lavender'], lambda d: (rr(d, x0, 380, x1, 430, 24), rr(d, (x0 + x1) / 2 - 25, 380, (x0 + x1) / 2 + 25, 700, 24)), depth=14)   # extra pipes
    shape(L, PAL['golden'], lambda d: poly(d, [(330, 150), (694, 150), (600, 300), (424, 300)]), depth=30, **GOLD)                 # the funnel
    shape(L, mix(PAL['golden'], PAL['amber'], 0.4), lambda d: ell(d, 512, 155, 185, 34), depth=10, **GOLD)
    m, d = new_mask(1024, 1024); rr(d, 230, 280, 794, 800, 120); L.alpha_composite(toy(m, body, depth=50))                          # the body
    if rainbow:
        for i, c in enumerate((ROSE, PAL['amber'], PAL['golden'], mix(PAL['turquoise'], PAL['mint'], 0.0), BLUE, PAL['lavender'])):
            clipped(L, c, lambda d: d.rectangle(P(230, 280 + i * 87, 794, 280 + (i + 1) * 87), fill=255), m, depth=6, light=0.25, shade=0.15)
        for x, y, r in ((300, 360, 40), (720, 420, 34), (330, 700, 30), (700, 730, 38)): shape(L, PAL['ivory'], lambda d: poly(d, star_pts(x, y, r)), depth=5, shade=0.15, shade_colour=PAL['golden'])   # star stickers
    shape(L, CREAM, lambda d: ell(d, 512, 540, 170, 170), depth=24, shade=0.2, shade_colour=PAL['peach'])                         # window rim
    shape(L, mix(PAL['sky'], PAL['ivory'], 0.35), lambda d: ell(d, 512, 540, 125, 125), depth=14, light=0.55, shade=0.12)          # the round window tummy
    shape(L, PAL['ivory'], lambda d: ell(d, 470, 490, 34, 22), depth=3, shade=0.0)
    shape(L, PAL['golden'], lambda d: (rr(d, 794, 500, 880, 540, 18), rr(d, 860, 420, 900, 540, 18), ell(d, 880, 410, 40, 40)), depth=12, **GOLD)   # the crank
    shape(L, CREAM, lambda d: (rr(d, 432, 780, 592, 900, 50), rr(d, 400, 860, 624, 930, 34)), depth=24, shade=0.2, shade_colour=PAL['peach'])   # the chute
    if turbo:
        shape(L, PAL['ivory'], lambda d: ell(d, 330, 380, 62, 62), depth=12, shade=0.2, shade_colour=PAL['lavender'])            # a pressure dial without numbers
        m2, d2 = new_mask(1024, 1024); d2.line([P(330, 380), P(370, 345)], fill=255, width=12 * S); L.alpha_composite(toy(m2, ROSE, depth=3))
        m3, d3 = new_mask(1024, 1024)
        for i in range(5): d3.arc(P(462, 96 + i * 18, 562, 136 + i * 18), 0, 360, fill=255, width=14 * S)                         # a wobbly spring on top
        L.alpha_composite(toy(m3, PAL['lavender'], depth=6)); shape(L, ROSE, lambda d: ell(d, 512, 92, 30, 30), depth=8)
def classic_L(): L = layer(); machine(L); return L
def turbo_L(): L = layer(); machine(L, turbo=True); return L
def rainbow_L(): L = layer(); machine(L, rainbow=True); return L
def crank_L():
    L = layer(); shape(L, PAL['ivory'], lambda d: ell(d, 512, 540, 360, 360), depth=50, shade=0.22, shade_colour=PAL['lavender'])   # a round button
    m, d = new_mask(1024, 1024); d.arc(P(272, 300, 752, 780), 200, 520, fill=255, width=60 * S); L.alpha_composite(toy(m, mix(PAL['sky'], PAL['ivory'], 0.25), depth=12))   # a soft swirl on it, no arrow
    shape(L, PAL['golden'], lambda d: (ell(d, 512, 540, 90, 90), rr(d, 490, 300, 534, 540, 20), rr(d, 490, 300, 720, 344, 20)), depth=20, **GOLD)
    shape(L, ROSE, lambda d: rr(d, 690, 250, 760, 390, 34), depth=14); return L                                                    # the handle
def flush_L():
    L = layer(); shape(L, PAL['ivory'], lambda d: ell(d, 512, 512, 380, 380), depth=50, shade=0.22, shade_colour=PAL['lavender'])
    m, d = new_mask(1024, 1024)
    for a in (0, 120, 240): d.arc(P(262, 262, 762, 762), a, a + 90, fill=255, width=60 * S)
    ell(d, 512, 512, 80, 80); L.alpha_composite(toy(m, WATER, depth=14, light=0.5)); return L                                     # a water swirl on the round button
def plop_L():
    L = layer(); p = approved(APPROVED_PLOP, 860); L.alpha_composite(p, (round((512 - 430) * S), round((512 * S) - p.height / 2))); return L

# ---------- scenery and cover ----------
def machine_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['ivory'], 0.55)), (0.2, mix(PAL['sky'], PAL['ivory'], 0.72)), (1, PAL['ivory'])])
    for y in (70, 150): shape(img, mix(PAL['turquoise'], PAL['ivory'], 0.35), lambda d: rr(d, 0, y, w, y + 26, 12), depth=8)          # pastel pipes
    for x in (220, 780): shape(img, mix(PAL['turquoise'], PAL['ivory'], 0.35), lambda d: rr(d, x, 70, x + 26, 270, 12), depth=8)
    for x, c in ((120, PAL['peach']), (420, PAL['lavender']), (640, PAL['golden']), (900, PAL['sky'])):
        shape(img, mix(PAL['ivory'], PAL['sky'], 0.2), lambda d: (rr(d, x - 46, 190, x + 46, 280, 20), rr(d, x - 20, 170, x + 20, 200, 8)), depth=10, light=0.4)   # jars
        shape(img, c, lambda d: rr(d, x - 40, 228, x + 40, 274, 16), depth=6, light=0.3); shape(img, PAL['ivory'], lambda d: ell(d, x, 214, 12, 12), depth=3, shade=0.0)   # bubbling
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['lavender'], PAL['ivory'], 0.72)))   # plain floor
    edge, d = new_mask(w, h); d.rectangle(P(0, 288, w, 304), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.85))
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['sky'], PAL['ivory'], 0.62)))   # plain strip
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    B.finish(img, w, h, 'machine_bg')
def cover_machine(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['ivory'], 0.5)), (1, mix(PAL['sky'], PAL['ivory'], 0.6))]); B.glow(img, 512, 480, 560, PAL['ivory'], 0.55)
    stamp(img, T['machine_classic'], 470, 520, 760)
    a = approved(APPROVED_APPLE, 150); img.alpha_composite(a, (round((470 - 75) * S), round(40 * S)))                               # the apple dropping into the funnel
    p = approved(APPROVED_PLOP, 300); img.alpha_composite(p, (round(600 * S), round(700 * S)))                                     # the original Plop waving from the chute
    for x, y in ((200, 200), (830, 260), (160, 700)): sparkle(img, x, y, 24)
    B.finish(img, w, h, 'cover_ultimatePoopMachine')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
REUSE = 'the approved homepage Plop (PoopMachine/Art/Home/home_poop.png), scaled only, placed on mint; not redrawn'
THINGS = {'machine_classic': classic_L, 'machine_turbo': turbo_L, 'machine_rainbow': rainbow_L, 'machine_crank': crank_L, 'machine_flush': flush_L, 'machine_plop': plop_L}
# machine_bg is NOT part of this batch: it is batch 12's candidate (shared with the Wonder Machine) and stays as it is.
FILES = {'cover_ultimatePoopMachine': ('ultimatePoopMachine', D + ' (the machine, the approved obj_apple dropping in, the approved homepage Plop at the chute, scaled only)')}
FILES |= {n: ('ultimatePoopMachine', REUSE + BIG if n == 'machine_plop' else D + (BIG if n in ('machine_crank', 'machine_flush') else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 4; cell = 300; rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 170)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 30 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch30.py (Plop reused, not redrawn)', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 170); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    cover_machine(T); contact_sheet()

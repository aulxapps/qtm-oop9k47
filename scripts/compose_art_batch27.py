#!/usr/bin/env python3
"""Artwork batch 27, CANDIDATES: the ten pictures Fantasy Castle still needs (brief: art/specs/fantasyCastle-art.md);
its crown and cape came with batch 26 and its key, flag, lantern and flower already exist. No characters: the hall is
empty, the garden bed is empty, the gate is closed. Drawn here with Pillow/numpy in the approved palette; no generation
service, no downloads, no third-party art, no text, no symbol on the banner. The five button pictures are drawn at
1024×1024 (the pipeline needs 1024), not 512. Things are single subjects on flat mint #8ED5A8 with no shadow.
Writes art/review/batch27/<name>.png only.
Usage: python3 scripts/compose_art_batch27.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import stamp, cut
from compose_art_batch12 import GOLD, star_pts
OUT = os.path.join(B.ROOT, 'art/review/batch27'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); ROSE = (236, 120, 110); PINK = (246, 150, 170); STONE = mix(PAL['lavender'], PAL['ivory'], 0.55); STONE2 = mix(PAL['lavender'], PAL['ivory'], 0.38)
ROOF = PAL['coral']; DOOR = mix(PAL['wood'], PAL['coral'], 0.2); SOIL = mix(PAL['wood'], B.SHADE, 0.25); WATER = mix(BLUE, PAL['ivory'], 0.25)
def rot(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))
def pennant(L, x, y, c):
    shape(L, PAL['wood'], lambda d: rr(d, x - 8, y - 110, x + 8, y + 10, 6), depth=4)
    shape(L, c, lambda d: poly(d, [(x + 6, y - 110), (x + 110, y - 80), (x + 6, y - 50)]), depth=8)
def tower(L, x0, x1, top, base):
    shape(L, STONE, lambda d: rr(d, x0, top, x1, base, 20), depth=30, shade=0.25)
    shape(L, ROOF, lambda d: poly(d, [((x0 + x1) / 2, top - 230), (x1 + 30, top + 10), (x0 - 30, top + 10)]), depth=30)
    shape(L, mix(PAL['sky'], PAL['ivory'], 0.3), lambda d: B.arch(d, (x0 + x1) / 2 - 30, top + 60, (x0 + x1) / 2 + 30, top + 150), depth=6, light=0.4)   # a tower window
    pennant(L, (x0 + x1) / 2, top - 220, PAL['lavender'])

# ---------- places ----------
def gatehouse_L():
    L = layer(); tower(L, 100, 300, 380, 900); tower(L, 724, 924, 380, 900)
    shape(L, STONE2, lambda d: (rr(d, 260, 430, 764, 900, 16), *[rr(d, x, 380, x + 60, 450, 10) for x in range(280, 744, 100)]), depth=30, shade=0.25)   # the wall with soft crenellations
    shape(L, mix(STONE2, B.SHADE, 0.2), lambda d: B.arch(d, 362, 540, 662, 900), depth=12, light=0.1)                       # gate arch
    shape(L, DOOR, lambda d: B.arch(d, 382, 560, 642, 900), depth=20)                                                         # the closed gate
    shape(L, mix(DOOR, B.SHADE, 0.25), lambda d: rr(d, 506, 600, 518, 900, 4), depth=2, light=0.1)                           # where the two doors meet
    for x in (440, 584):
        for y in (680, 780): shape(L, PAL['golden'], lambda d: ell(d, x, y, 14, 14), depth=4, **GOLD)                      # golden studs
    shape(L, PAL['golden'], lambda d: (ell(d, 488, 740, 18, 18), ell(d, 536, 740, 18, 18)), depth=4, **GOLD)              # handles
    return L
def hall_L():
    L = layer(); shape(L, STONE2, lambda d: rr(d, 70, 110, 954, 930, 60), depth=40)                                          # stone frame
    back, d = new_mask(1024, 1024); rr(d, 130, 170, 894, 660, 24); L.alpha_composite(toy(back, mix(PAL['lavender'], PAL['ivory'], 0.62), depth=8, light=0.15, shade=0.12))
    for x in (220, 724): shape(L, mix(PAL['sky'], PAL['ivory'], 0.4), lambda d: B.arch(d, x, 230, x + 80, 520), depth=8, light=0.4)   # tall arched windows
    shape(L, PAL['peach'], lambda d: rr(d, 130, 650, 894, 870, 24), depth=10, light=0.2, shade=0.12)                         # the dance floor
    for i in range(7):
        for j in range(3):
            if (i + j) % 2 == 0: shape(L, mix(PAL['peach'], PAL['ivory'], 0.55), lambda d: rr(d, 130 + i * 109, 650 + j * 73, 130 + (i + 1) * 109, 650 + (j + 1) * 73, 4), depth=2, light=0.0, shade=0.0)
    shape(L, STONE, lambda d: rr(d, 392, 560, 632, 660, 16), depth=14)                                                       # the step
    shape(L, PAL['golden'], lambda d: (rr(d, 432, 280, 592, 600, 50), ell(d, 512, 290, 90, 60)), depth=30, **GOLD)        # an empty throne
    shape(L, ROSE, lambda d: rr(d, 452, 470, 572, 560, 30), depth=12)                                                         # its cushion
    shape(L, PAL['lavender'], lambda d: ell(d, 512, 320, 34, 34), depth=8); return L
def garden_L():
    L = layer(); shape(L, STONE2, lambda d: (rr(d, 80, 300, 944, 900, 50), *[rr(d, x, 250, x + 70, 330, 12) for x in range(100, 900, 120)]), depth=36, shade=0.25)   # the garden wall
    shape(L, mix(PAL['cream'], PAL['peach'], 0.25), lambda d: rr(d, 140, 400, 884, 860, 30), depth=10, light=0.2, shade=0.1)   # paved ground inside
    shape(L, SOIL, lambda d: rr(d, 170, 640, 470, 820, 40), depth=16, light=0.15)                                           # the empty flower bed
    shape(L, STONE, lambda d: rr(d, 150, 620, 490, 660, 18), depth=8)
    shape(L, STONE, lambda d: (ell(d, 690, 760, 170, 70), rr(d, 520, 690, 860, 770, 30)), depth=30)                        # fountain basin
    shape(L, WATER, lambda d: ell(d, 690, 700, 140, 34), depth=8, light=0.5)
    shape(L, STONE, lambda d: rr(d, 666, 520, 714, 700, 20), depth=12)                                                       # pillar
    shape(L, WATER, lambda d: (ell(d, 690, 500, 90, 50), rr(d, 676, 420, 704, 520, 14), ell(d, 690, 420, 40, 40)), depth=16, light=0.5, shade=0.15, shade_colour=BLUE)   # the spout and splash
    return L

# ---------- buttons ----------
def gate_L():
    L = layer(); shape(L, STONE2, lambda d: B.arch(d, 160, 140, 864, 900), depth=40, shade=0.25)
    shape(L, mix(PAL['golden'], PAL['ivory'], 0.5), lambda d: B.arch(d, 300, 280, 724, 900), depth=12, light=0.5, shade=0.1)   # warm light through the open gate
    sparkle(L, 512, 560, 70, PAL['ivory'])
    shape(L, DOOR, lambda d: poly(d, [(300, 480), (380, 420), (380, 960), (300, 900)]), depth=16)                            # doors swung open
    shape(L, DOOR, lambda d: poly(d, [(724, 480), (644, 420), (644, 960), (724, 900)]), depth=16)
    return L
def horn_L():
    L = layer(); shape(L, PAL['golden'], lambda d: (rr(d, 140, 330, 760, 390, 30), poly(d, [(700, 360), (900, 200), (900, 520)])), depth=24, **GOLD)   # a long royal trumpet
    shape(L, mix(PAL['golden'], PAL['amber'], 0.4), lambda d: ell(d, 900, 360, 50, 160), depth=12, **GOLD)
    shape(L, PAL['golden'], lambda d: rr(d, 110, 320, 170, 400, 20), depth=10, **GOLD)                                      # mouthpiece
    shape(L, PAL['lavender'], lambda d: rr(d, 260, 380, 640, 760, 20), depth=30)                                             # the banner, plain: no symbol
    shape(L, PAL['golden'], lambda d: rr(d, 250, 370, 650, 410, 16), depth=8, **GOLD)
    for x in range(270, 640, 62): shape(L, PAL['golden'], lambda d: poly(d, [(x, 750), (x + 50, 750), (x + 25, 820)]), depth=6, **GOLD)   # fringe
    return L
def shoe(L, x, y, deg):
    one = layer(); shape(one, PINK, lambda d: (ell(d, 512, 600, 230, 120), rr(d, 300, 500, 724, 640, 80)), depth=36, shade=0.25, shade_colour=ROSE)
    shape(one, mix(PINK, PAL['ivory'], 0.5), lambda d: ell(d, 470, 560, 140, 60), depth=8, light=0.2, shade=0.1)           # the opening
    shape(one, ROSE, lambda d: (ell(d, 450, 505, 46, 30), ell(d, 530, 505, 46, 30), ell(d, 490, 510, 22, 22)), depth=6)      # ribbon bow, sitting on the shoe
    small = rot(one, deg).resize((round(900 * S), round(900 * S)), Image.LANCZOS); L.alpha_composite(small, (round((x - 450) * S), round((y - 450) * S)))
def dance_L():
    L = layer()
    for r, a in ((360, 1.0),):                                                                                     # motion marks, joined to both shoes
        m, d = new_mask(1024, 1024); d.arc(P(512 - r, 760 - r, 512 + r, 760 + r), 195, 345, fill=255, width=96 * S); L.alpha_composite(toy(m, PAL['lavender'], depth=6))
    shoe(L, 330, 600, 20); shoe(L, 694, 630, -15); return L
def can_L():
    L = layer(); shape(L, PAL['lavender'], lambda d: poly(d, [(680, 520), (900, 280), (940, 320), (720, 600)]), depth=20)    # the spout
    shape(L, mix(PAL['lavender'], PAL['ivory'], 0.4), lambda d: ell(d, 920, 300, 50, 70), depth=12)                         # the rose
    shape(L, PAL['lavender'], lambda d: rr(d, 220, 380, 740, 880, 90), depth=50)                                             # the can
    m, d = new_mask(1024, 1024); d.arc(P(260, 160, 700, 560), 180, 360, fill=255, width=50 * S); L.alpha_composite(toy(m, mix(PAL['lavender'], PAL['purple'], 0.25), depth=12))   # handle
    shape(L, PAL['golden'], lambda d: poly(d, star_pts(480, 630, 90)), depth=8, **GOLD); return L
def wand_L():
    L = layer(); shape(L, mix(PAL['lavender'], PAL['purple'], 0.2), lambda d: rr(d, 480, 380, 544, 930, 30), depth=16)
    shape(L, PAL['golden'], lambda d: poly(d, star_pts(512, 300, 230)), depth=40, **GOLD)
    shape(L, PINK, lambda d: (ell(d, 512, 560, 46, 46), ell(d, 470, 600, 40, 30), ell(d, 554, 600, 40, 30)), depth=8, shade=0.2, shade_colour=ROSE)   # a bow at the top of the stick
    return rot(L, -18)

# ---------- scenery and cover ----------
def rainbow(img, cx, cy, r, w, alpha=1.0):
    for i, c in enumerate((ROSE, PAL['amber'], PAL['golden'], PAL['sky'], PAL['lavender'])):
        m, d = new_mask(img.size[0] // S, img.size[1] // S); rr_ = r - i * w; d.arc(P(cx - rr_, cy - rr_, cx + rr_, cy + rr_), 180, 360, fill=255, width=int(w * S))
        img.alpha_composite(solid(blur(m, 1), mix(c, PAL['ivory'], 0.35), alpha))
def castle_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.18, mix(PAL['sky'], PAL['ivory'], 0.75)), (1, PAL['ivory'])])
    rainbow(img, 700, 300, 230, 18, 0.75); cloud(img, 220, 120, 0.45, 0.95); cloud(img, 860, 90, 0.35, 0.9)
    for x, rx, c in ((200, 360, mix(PAL['mint'], PAL['ivory'], 0.35)), (820, 380, mix(PAL['mint'], PAL['ivory'], 0.25))): shape(img, c, lambda d: ell(d, x, 300, rx, 90), depth=14, light=0.2, shade=0.05)   # soft hills
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['mint'], PAL['ivory'], 0.6)))   # plain floor
    edge, d = new_mask(w, h); d.rectangle(P(0, 288, w, 304), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['lavender'], PAL['ivory'], 0.62)))   # plain strip for the tray
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    B.finish(img, w, h, 'castle_bg')
def cover_castle(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.6, mix(PAL['sky'], PAL['ivory'], 0.7)), (1, PAL['ivory'])]); B.glow(img, 512, 380, 600, PAL['ivory'], 0.5)
    cloud(img, 170, 150, 0.5, 0.95); cloud(img, 860, 200, 0.42, 0.9)
    shape(img, mix(PAL['mint'], PAL['turquoise'], 0.25), lambda d: ell(d, 512, 1000, 720, 360), depth=40, light=0.25, shade=0.15)   # the hill
    stamp(img, T['castle_gatehouse'], 512, 520, 620)
    for i, c in enumerate((ROSE, PAL['amber'], PAL['golden'], PAL['sky'], PAL['lavender'])):                                # a rainbow path up to the gate
        o = (i - 2) * 22; shape(img, mix(c, PAL['ivory'], 0.2), lambda d: poly(d, [(512 + o - 11, 820), (512 + o + 11, 820), (512 + o * 6 + 60, 1024), (512 + o * 6 - 60, 1024)]), depth=6, light=0.3, shade=0.05)
    for x, y in ((150, 420), (880, 470), (240, 700), (800, 720)): sparkle(img, x, y, 22)
    B.finish(img, w, h, 'cover_fantasyCastle')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
THINGS = {'castle_gatehouse': gatehouse_L, 'castle_hall': hall_L, 'castle_garden': garden_L, 'castle_gate': gate_L, 'castle_horn': horn_L,
          'castle_dance': dance_L, 'castle_can': can_L, 'castle_wand': wand_L}
BUTTONS = ('castle_gate', 'castle_horn', 'castle_dance', 'castle_can', 'castle_wand')
FILES = {'cover_fantasyCastle': ('fantasyCastle', D + ' (the gatehouse on a hill, pennants, a rainbow path to the gate, clouds)'),
         'castle_bg': ('fantasyCastle', D + ' (sky, far rainbow, clouds and soft hills in the top third, plain floor, plain strip)')}
FILES |= {n: ('fantasyCastle', D + (BIG if n in BUTTONS else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 5; cell = 300; rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 170)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 27 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch27.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 170); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    castle_bg(); cover_castle(T); contact_sheet()

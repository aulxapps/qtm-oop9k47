#!/usr/bin/env python3
"""Artwork batch 25, CANDIDATES: the eleven non-character pictures Pirate Discovery Island still needs (brief:
art/specs/pirateIsland-art.md). The cover is left out on purpose: it shows a parrot, a character reserved for
supplied artwork. Drawn here with Pillow/numpy in the approved palette; no generation service, no downloads, no
third-party art, no text. Friendly pirates only: no skull, sword, cannon or fighting; the sail carries a smiling
star and the chest is empty. The four button pictures are drawn at 1024×1024 (the pipeline needs 1024), not 512.
Things are single subjects on flat mint #8ED5A8 with no shadow. Writes art/review/batch25/<name>.png only.
Usage: python3 scripts/compose_art_batch25.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch2 import SAND
from compose_art_batch8 import layer, clipped, INK
from compose_art_batch10 import cut
from compose_art_batch12 import GOLD, star_pts
import compose_art_batch15 as B15
import compose_art_batch16 as B16
import compose_art_batch20 as B20
OUT = os.path.join(B.ROOT, 'art/review/batch25'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); ROSE = (236, 120, 110); TIMBER = B16.TIMBER; DARKLEAF = B16.DARKLEAF; FROND = (74, 150, 92)
HULL = mix(PAL['turquoise'], BLUE, 0.25); SAIL = PAL['cream']; SEA = mix(mix(PAL['turquoise'], BLUE, 0.5), PAL['ivory'], 0.35)
SANDY = mix(SAND, PAL['coral'], 0.12); SD = dict(shade=0.26, shade_colour=mix(SAND, PAL['coral'], 0.35))
def rot(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))
def smile_star(L, cx, cy, r):
    shape(L, PAL['golden'], lambda d: poly(d, star_pts(cx, cy, r)), depth=max(4, r * 0.08), **GOLD)
    for ex in (cx - r * 0.2, cx + r * 0.2): shape(L, INK, lambda d: ell(d, ex, cy - r * 0.05, r * 0.06, r * 0.07), depth=2, light=0.6)
    m, d = new_mask(1024, 1024); d.arc(P(cx - r * 0.18, cy - r * 0.02, cx + r * 0.18, cy + r * 0.22), 20, 160, fill=255, width=max(4, int(r * 0.05 * S))); L.alpha_composite(solid(m, INK, 0.95))

# ---------- things ----------
def ship_L():
    L = layer(); shape(L, PAL['wood'], lambda d: rr(d, 486, 90, 538, 700, 22), depth=12)                                     # mast
    shape(L, PAL['lavender'], lambda d: poly(d, [(538, 90), (690, 130), (538, 170)]), depth=10)                              # a pennant, no symbol
    shape(L, SAIL, lambda d: (poly(d, [(250, 200), (780, 200), (800, 600), (230, 600)]), ell(d, 515, 600, 285, 40)), depth=40, shade=0.22, shade_colour=PAL['peach'])
    shape(L, mix(PAL['peach'], PAL['cream'], 0.3), lambda d: rr(d, 610, 250, 740, 360, 16), depth=6, shade=0.15)             # a patch
    for x in range(626, 740, 28): shape(L, mix(PAL['peach'], PAL['coral'], 0.4), lambda d: rr(d, x, 262, x + 12, 274, 4), depth=1, shade=0.0)   # its stitches
    smile_star(L, 440, 400, 130)
    shape(L, HULL, lambda d: poly(d, [(80, 640), (944, 640), (820, 900), (204, 900)]), depth=50, shade=0.3)
    shape(L, PAL['cream'], lambda d: rr(d, 60, 610, 964, 690, 36), depth=16, shade=0.22, shade_colour=PAL['peach'])          # rail
    for x in (300, 440, 580, 720): shape(L, PAL['ivory'], lambda d: ell(d, x, 770, 34, 34), depth=8, shade=0.2, shade_colour=PAL['lavender'])   # portholes, round and friendly
    return L
def island_L():
    L = layer(); shape(L, SANDY, lambda d: (ell(d, 512, 760, 440, 150), ell(d, 430, 690, 260, 110)), depth=50, **SD)
    shape(L, PAL['wood'], lambda d: poly(d, [(380, 700), (440, 700), (500, 300), (456, 300)]), depth=12)                    # palm trunk
    for x, y in ((392, 640), (414, 540), (440, 440), (462, 360)): shape(L, mix(PAL['wood'], B.SHADE, 0.2), lambda d: rr(d, x, y, x + 54, y + 12, 6), depth=2, light=0.1)
    for deg, n, c in ((200, 230, DARKLEAF), (160, 230, FROND), (340, 230, DARKLEAF), (20, 230, FROND), (250, 180, FROND), (290, 180, DARKLEAF)): B15.frond(L, 478, 296, deg, n, c)
    for x, y in ((470, 330), (510, 336)): shape(L, PAL['wood'], lambda d: ell(d, x, y, 30, 30), depth=8)                     # coconuts
    shape(L, PAL['coral'], lambda d: poly(d, [(600, 760), (900, 760), (850, 850), (650, 850)]), depth=30)                    # the rowing boat, pulled up on the sand
    shape(L, PAL['cream'], lambda d: rr(d, 590, 740, 910, 780, 20), depth=10, shade=0.2, shade_colour=PAL['peach'])
    return L
def chest_L():
    """Open, empty: the lid is thrown back and seen from inside, the dark empty inside shows, no gold."""
    L = layer(); inner = mix(TIMBER, PAL['cream'], 0.3)
    shape(L, TIMBER, lambda d: (d.pieslice(P(130, 90, 894, 560), 180, 360, fill=255), rr(d, 130, 320, 894, 470, 20)), depth=30, shade=0.25)   # the lid, standing up behind
    shape(L, inner, lambda d: (d.pieslice(P(180, 140, 844, 520), 180, 360, fill=255), rr(d, 180, 330, 844, 440, 16)), depth=18, light=0.2, shade=0.2)   # its inside face
    for x in (170, 792): shape(L, PAL['golden'], lambda d: rr(d, x, 140, x + 62, 470, 20), depth=10, **GOLD)
    shape(L, PAL['golden'], lambda d: rr(d, 120, 440, 904, 490, 22), depth=10, **GOLD)                                      # lid trim
    shape(L, mix(TIMBER, B.SHADE, 0.45), lambda d: rr(d, 150, 470, 874, 600, 30), depth=12, light=0.05, shade=0.2)          # the empty inside
    B16.chest_body(L)
    shape(L, mix(TIMBER, B.SHADE, 0.5), lambda d: rr(d, 160, 470, 864, 620, 40), depth=14, light=0.05, shade=0.25)          # the empty inside, seen over the front edge
    shape(L, PAL['golden'], lambda d: rr(d, 100, 600, 924, 660, 24), depth=12, **GOLD)                                      # front rim
    shape(L, PAL['golden'], lambda d: rr(d, 452, 640, 572, 760, 30), depth=14, **GOLD); return L
def wind_L():
    L = layer(); shape(L, PAL['wood'], lambda d: rr(d, 620, 110, 670, 900, 22), depth=12)
    sail, d = new_mask(1024, 1024); d.pieslice(P(330, 160, 900, 820), 90, 270, fill=255); d.rectangle(P(615, 160, 640, 820), fill=255)
    L.alpha_composite(toy(sail, SAIL, depth=50, shade=0.25, shade_colour=PAL['peach']))                                     # a sail bellied out to the left
    shape(L, mix(PAL['sky'], PAL['ivory'], 0.35), lambda d: (ell(d, 250, 470, 140, 120), ell(d, 140, 420, 90, 80), ell(d, 160, 540, 90, 76), ell(d, 330, 400, 90, 80), ell(d, 340, 540, 80, 70)), depth=30, light=0.4, shade=0.2, shade_colour=BLUE)   # the puff of wind, touching the sail
    for y in (330, 470, 610): shape(L, mix(PAL['sky'], PAL['ivory'], 0.2), lambda d: rr(d, 60, y, 200, y + 26, 12), depth=6, shade=0.15, shade_colour=BLUE)   # breeze lines joined to the puff
    return L
def oar(L, deg):
    one = layer(); shape(one, PAL['wood'], lambda d: rr(d, 482, 70, 542, 640, 28), depth=14)
    shape(one, mix(PAL['wood'], PAL['cream'], 0.3), lambda d: (rr(d, 412, 600, 612, 920, 90)), depth=40, shade=0.25)
    shape(one, PAL['coral'], lambda d: rr(d, 470, 160, 554, 240, 24), depth=10); L.alpha_composite(rot(one, deg))
def oars_L(): L = layer(); oar(L, 28); oar(L, -28); return L
def popper_L():
    L = layer(); mouth = (640, 360)
    for (ex, ey, c) in ((400, 190, ROSE), (560, 120, PAL['golden']), (730, 120, BLUE), (870, 220, PAL['turquoise']), (890, 390, ROSE)):   # thick streamers fanning out of the mouth
        m, d = new_mask(1024, 1024); mx, my = (mouth[0] + ex) / 2 + (ey - mouth[1]) * 0.25, (mouth[1] + ey) / 2 - (ex - mouth[0]) * 0.25
        d.line([P(*mouth), P(mx, my), P(ex, ey)], fill=255, width=64 * S, joint='curve'); ell(d, ex, ey, 52, 52); L.alpha_composite(toy(m, c, depth=8))
    shape(L, mix(PAL['golden'], PAL['ivory'], 0.2), lambda d: ell(d, 640, 370, 150, 110), depth=24, **GOLD)                  # the burst at the mouth
    cone, d = new_mask(1024, 1024); poly(d, [(170, 920), (530, 290), (770, 470)]); L.alpha_composite(toy(cone, PAL['lavender'], depth=40))
    for t in (0.35, 0.6, 0.85): clipped(L, PAL['cream'], lambda d: d.line([P(200 + (560 - 200) * t - 120, 900 + (320 - 900) * t + 60), P(200 + (740 - 200) * t + 120, 900 + (440 - 900) * t + 60)], fill=255, width=46 * S), cone, depth=6, shade=0.15, shade_colour=PAL['peach'])
    return L
def map_L():
    L = layer(); paper = mix(PAL['cream'], PAL['peach'], 0.2)
    shape(L, paper, lambda d: rr(d, 170, 240, 854, 780, 20), depth=24, light=0.2, shade=0.2, shade_colour=PAL['peach'])
    for x in (170, 854): shape(L, mix(paper, PAL['wood'], 0.35), lambda d: rr(d, x - 70, 200, x + 70, 820, 70), depth=40, shade=0.28, shade_colour=PAL['wood'])   # the two rolls
    shape(L, mix(PAL['turquoise'], PAL['ivory'], 0.35), lambda d: (ell(d, 340, 420, 110, 80), ell(d, 650, 600, 130, 90)), depth=10, light=0.15, shade=0.1)   # two little islands
    for i in range(9): t = i / 8; x, y = 300 + 400 * t, 360 + 280 * t + 70 * math.sin(t * 6.28); shape(L, ROSE, lambda d: ell(d, x, y, 14, 14), depth=3)   # the dotted path
    shape(L, PAL['golden'], lambda d: poly(d, star_pts(720, 620, 46)), depth=6, **GOLD); return L                          # the end of the path: a star, not a word
def telescope_L():
    L = layer()
    for (x0, x1, h, c) in ((120, 400, 110, PAL['lavender']), (380, 660, 136, mix(PAL['lavender'], PAL['purple'], 0.25)), (640, 920, 164, PAL['lavender'])):
        shape(L, c, lambda d: rr(d, x0, 512 - h / 2, x1, 512 + h / 2, h / 2.4), depth=30)
    for x, h in ((390, 130), (650, 156), (900, 184)): shape(L, PAL['golden'], lambda d: rr(d, x - 22, 512 - h / 2, x + 22, 512 + h / 2, 18), depth=8, **GOLD)
    shape(L, mix(PAL['sky'], PAL['ivory'], 0.3), lambda d: ell(d, 912, 512, 30, 74), depth=8, light=0.6)                    # the lens
    return rot(L, 20)
def gem_L():
    L = layer(); top = [(260, 380), (380, 220), (644, 220), (764, 380)]; c = mix(PAL['lavender'], BLUE, 0.35)
    shape(L, c, lambda d: poly(d, top + [(512, 860)]), depth=30, light=0.5, shade=0.3, shade_colour=PAL['purple'])
    for pts, k in (([(380, 220), (512, 220), (450, 380)], 0.55), ([(512, 220), (644, 220), (574, 380)], 0.4), ([(260, 380), (450, 380), (512, 860)], 0.15), ([(574, 380), (764, 380), (512, 860)], -0.2)):
        shape(L, mix(c, PAL['ivory'], k) if k > 0 else mix(c, PAL['purple'], -k), lambda d: poly(d, pts), depth=4, light=0.2, shade=0.05)
    sparkle(L, 420, 290, 46, PAL['ivory']); return L

# ---------- scenery ----------
def pirate_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.18, mix(PAL['sky'], PAL['ivory'], 0.75)), (1, PAL['ivory'])]); cloud(img, 230, 110, 0.45, 0.9); cloud(img, 800, 170, 0.38, 0.85)
    for x, rx in ((180, 130), (820, 170)): shape(img, mix(PAL['turquoise'], PAL['ivory'], 0.45), lambda d: ell(d, x, 262, rx, 40), depth=8, shade=0.1)   # far islands
    m, d = new_mask(w, h); d.rectangle(P(0, 270, w, h), fill=255); img.alpha_composite(solid(m, mix(SEA, PAL['ivory'], 0.35)))   # one calm sea
    for y, a in ((276, 0.8), (288, 0.5)):
        m, d = new_mask(w, h)
        for x in range(-40, w, 120): d.arc(P(x, y - 10, x + 120, y + 14), 200, 340, fill=255, width=5 * S)
        img.alpha_composite(solid(m, PAL['ivory'], a))                                                                      # gentle waves at the horizon
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(SAND, PAL['ivory'], 0.45)))   # plain sand strip for the tray
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    B.finish(img, w, h, 'pirate_bg')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
def pirate_digging_L():
    """The batch 20 spade lifting sand, with a gold coin turning up in it (Pirate Island's own; the beach has none)."""
    L = B20.digging_L()
    shape(L, PAL['golden'], lambda d: ell(d, 560, 470, 90, 90), depth=16, **GOLD); shape(L, mix(PAL['golden'], PAL['amber'], 0.4), lambda d: ell(d, 560, 470, 56, 56), depth=6, **GOLD)
    return L
THINGS = {'pirate_ship': ship_L, 'pirate_island': island_L, 'pirate_chest': chest_L, 'pirate_wind': wind_L, 'pirate_oar': oars_L,
          'pirate_digging': pirate_digging_L, 'pirate_cheer': popper_L, 'obj_map': map_L, 'obj_telescope': telescope_L, 'obj_gem': gem_L}
BUTTONS = ('pirate_wind', 'pirate_oar', 'pirate_digging', 'pirate_cheer')
FILES = {'pirate_bg': ('pirateIsland', D + ' (pale sky, two clouds, far islands, gentle waves at the horizon, plain sea, plain sand strip)')}
FILES |= {n: ('pirateIsland', D + (BIG if n in BUTTONS else '') + (' (the batch 20 spade lifting sand, with a gold coin in it)' if n == 'pirate_digging' else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 6; cell = 300; sheet = Image.new('RGB', (cols * cell + 20, 40 + 2 * (cell + 170)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 25 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch25.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 170); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    pirate_bg(); contact_sheet()

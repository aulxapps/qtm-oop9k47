#!/usr/bin/env python3
"""Artwork batch 24, CANDIDATES: all twelve missing pictures of Interactive Dollhouse (brief:
art/specs/interactiveDollhouse-art.md). Drawn here with Pillow/numpy in the approved palette; no generation service,
no downloads, no third-party art, no text, no people or animals. The rooms are empty as the brief asks: a bare
mattress, an empty table, a bath of bubbles with nobody in it. The five button pictures are drawn at 1024×1024 (the
pipeline needs 1024), not 512. Things are single subjects on flat mint #8ED5A8 with no shadow.
Writes art/review/batch24/<name>.png only.
Usage: python3 scripts/compose_art_batch24.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import stamp, cut
from compose_art_batch12 import GOLD, star_pts
from compose_art_batch17 import note
OUT = os.path.join(B.ROOT, 'art/review/batch24'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); ROSE = (236, 120, 110); WATER = mix(BLUE, PAL['sky'], 0.5); FOAM = mix(PAL['ivory'], PAL['sky'], 0.15)
TIMBER = mix(PAL['wood'], PAL['coral'], 0.2); LIGHTWOOD = mix(PAL['wood'], PAL['cream'], 0.35); NIGHT = mix(BLUE, PAL['purple'], 0.35)

# ---------- an open-fronted dollhouse room: frame, back wall, floor ----------
def room(L, wall, stripe, floor):
    frame, d = new_mask(1024, 1024); rr(d, 70, 110, 954, 930, 60); L.alpha_composite(toy(frame, TIMBER, depth=40))           # the wooden box
    back, d = new_mask(1024, 1024); rr(d, 130, 170, 894, 700, 24); L.alpha_composite(toy(back, wall, depth=8, light=0.15, shade=0.12))
    for x in range(170, 894, 90): clipped(L, stripe, lambda d: d.rectangle(P(x, 170, x + 34, 700), fill=255), back, depth=2, light=0.0, shade=0.0)   # soft wallpaper stripes
    shape(L, floor, lambda d: rr(d, 130, 690, 894, 870, 24), depth=10, light=0.25, shade=0.15)                               # the floor
    shape(L, LIGHTWOOD, lambda d: rr(d, 130, 680, 894, 704, 10), depth=4, shade=0.15)                                         # skirting
def bedroom_L():
    L = layer(); room(L, mix(PAL['lavender'], PAL['ivory'], 0.6), mix(PAL['lavender'], PAL['ivory'], 0.45), mix(PAL['wood'], PAL['cream'], 0.45))
    shape(L, LIGHTWOOD, lambda d: rr(d, 560, 230, 820, 470, 30), depth=14)                                                   # window frame
    shape(L, NIGHT, lambda d: rr(d, 584, 254, 796, 446, 18), depth=6, light=0.2, shade=0.1)
    for cx, cy, r in ((640, 320, 30), (735, 290, 22), (720, 395, 26), (625, 410, 16)): shape(L, PAL['golden'], lambda d: poly(d, star_pts(cx, cy, r)), depth=3, **GOLD)
    shape(L, LIGHTWOOD, lambda d: rr(d, 680, 254, 700, 446, 6), depth=3)                                                     # window bar
    shape(L, TIMBER, lambda d: (rr(d, 200, 470, 260, 820, 24), rr(d, 200, 470, 260, 520, 24)), depth=16)                       # headboard post
    shape(L, mix(TIMBER, PAL['cream'], 0.2), lambda d: rr(d, 200, 470, 300, 760, 40), depth=20)                              # headboard
    shape(L, TIMBER, lambda d: (rr(d, 250, 700, 680, 760, 20), rr(d, 640, 640, 690, 830, 20), rr(d, 250, 740, 290, 830, 16)), depth=14)   # bed frame and legs
    shape(L, PAL['cream'], lambda d: rr(d, 270, 620, 670, 710, 36), depth=22, shade=0.25, shade_colour=PAL['peach'])         # the bare mattress
    for x in range(330, 640, 80): shape(L, mix(PAL['cream'], PAL['peach'], 0.45), lambda d: ell(d, x, 662, 9, 9), depth=2, shade=0.0)   # mattress buttons
    return L
def kitchen_L():
    L = layer(); room(L, mix(PAL['peach'], PAL['ivory'], 0.62), mix(PAL['peach'], PAL['ivory'], 0.48), mix(PAL['wood'], PAL['cream'], 0.45))
    shape(L, PAL['ivory'], lambda d: rr(d, 520, 420, 840, 820, 30), depth=26, shade=0.2, shade_colour=PAL['lavender'])       # toy stove
    shape(L, mix(PAL['lavender'], PAL['ivory'], 0.3), lambda d: rr(d, 560, 560, 800, 780, 24), depth=10, light=0.3)         # oven door
    shape(L, PAL['ivory'], lambda d: rr(d, 620, 590, 740, 610, 10), depth=4)                                                 # handle
    for x in (570, 640, 710, 780): shape(L, ROSE, lambda d: ell(d, x, 470, 18, 18), depth=4)                                 # knobs
    shape(L, BLUE, lambda d: (rr(d, 560, 300, 800, 420, 40), ell(d, 680, 300, 120, 28)), depth=26)                          # pot
    shape(L, mix(BLUE, PAL['ivory'], 0.4), lambda d: ell(d, 680, 300, 104, 20), depth=4)
    shape(L, BLUE, lambda d: (rr(d, 520, 330, 572, 352, 10), rr(d, 788, 330, 840, 352, 10)), depth=6)                        # handles
    shape(L, LIGHTWOOD, lambda d: rr(d, 170, 560, 470, 610, 22), depth=16)                                                    # little empty table
    shape(L, TIMBER, lambda d: (rr(d, 200, 590, 236, 820, 14), rr(d, 404, 590, 440, 820, 14)), depth=10)
    return L
def bathroom_L():
    L = layer(); room(L, mix(PAL['sky'], PAL['ivory'], 0.62), mix(PAL['sky'], PAL['ivory'], 0.46), mix(PAL['turquoise'], PAL['ivory'], 0.62))
    for y in range(230, 640, 100):
        for x in range(190, 860, 120): shape(L, mix(PAL['sky'], PAL['ivory'], 0.72), lambda d: rr(d, x, y, x + 100, y + 80, 14), depth=3, light=0.2, shade=0.05)   # soft tiles
    for x in (260, 760): shape(L, PAL['golden'], lambda d: rr(d, x - 22, 790, x + 22, 860, 14), depth=6, **GOLD)           # feet
    shape(L, PAL['ivory'], lambda d: (rr(d, 200, 560, 824, 820, 120), rr(d, 180, 540, 844, 600, 30)), depth=34, shade=0.22, shade_colour=PAL['lavender'])   # the bath
    shape(L, PAL['golden'], lambda d: (rr(d, 760, 420, 790, 560, 12), rr(d, 700, 420, 790, 448, 12)), depth=6, **GOLD)    # tap
    for x, y, r in ((260, 520, 70), (360, 490, 86), (470, 500, 76), (570, 480, 90), (680, 505, 74), (420, 440, 56), (620, 430, 52), (530, 420, 44)):
        shape(L, FOAM, lambda d: ell(d, x, y, r, r * 0.86), depth=max(6, r * 0.25), light=0.4, shade=0.2, shade_colour=mix(PAL['sky'], PAL['lavender'], 0.5))   # bubbles heaped in the bath: nobody in it
    return L

# ---------- button pictures ----------
def lamp_L():
    L = layer(); shape(L, TIMBER, lambda d: rr(d, 300, 820, 724, 920, 46), depth=24)
    shape(L, LIGHTWOOD, lambda d: rr(d, 480, 450, 544, 840, 26), depth=14)
    shape(L, mix(PAL['golden'], PAL['ivory'], 0.35), lambda d: poly(d, [(360, 140), (664, 140), (820, 500), (204, 500)]), depth=50, light=0.5, shade=0.28, shade_colour=PAL['amber'])
    shape(L, mix(PAL['golden'], PAL['amber'], 0.3), lambda d: rr(d, 200, 470, 824, 520, 24), depth=10, **GOLD); return L
def music_L():
    L = layer(); shape(L, TIMBER, lambda d: rr(d, 160, 520, 864, 900, 50), depth=40)                                         # the box
    shape(L, mix(TIMBER, PAL['cream'], 0.25), lambda d: poly(d, [(170, 530), (854, 530), (800, 360), (224, 360)]), depth=26)   # lid, open
    shape(L, PAL['golden'], lambda d: (rr(d, 864, 680, 940, 710, 12), rr(d, 920, 620, 952, 780, 14)), depth=6, **GOLD)      # wind-up handle
    shape(L, ROSE, lambda d: rr(d, 220, 620, 804, 660, 16), depth=6)
    note(L, 470, 350, 1.0, mix(PAL['purple'], PAL['lavender'], 0.35)); return L                                              # the note rests on the lid edge
def pot_L():
    L = layer(); shape(L, LIGHTWOOD, lambda d: (rr(d, 610, 160, 680, 520, 30), ell(d, 660, 175, 66, 84)), depth=16)          # spoon handle and bowl, touching the pot
    shape(L, BLUE, lambda d: (rr(d, 210, 420, 814, 880, 110), ell(d, 512, 420, 302, 64)), depth=50)
    shape(L, mix(BLUE, PAL['ivory'], 0.45), lambda d: ell(d, 512, 420, 270, 46), depth=6)
    shape(L, mix(PAL['peach'], PAL['amber'], 0.3), lambda d: ell(d, 512, 430, 240, 34), depth=6, shade=0.1)                  # soup
    shape(L, LIGHTWOOD, lambda d: rr(d, 610, 360, 680, 450, 30), depth=16)                                                    # spoon dips in
    shape(L, BLUE, lambda d: (rr(d, 110, 480, 216, 530, 22), rr(d, 808, 480, 914, 530, 22)), depth=12); return L
def bell_L():
    L = layer(); shape(L, TIMBER, lambda d: rr(d, 470, 80, 554, 330, 40), depth=20)                                          # wooden handle
    shape(L, PAL['golden'], lambda d: (poly(d, [(512, 290), (650, 360), (760, 760), (264, 760), (374, 360)]), ell(d, 512, 340, 140, 70)), depth=60, **GOLD)
    shape(L, PAL['golden'], lambda d: rr(d, 170, 730, 854, 820, 44), depth=20, **GOLD)
    shape(L, mix(PAL['golden'], PAL['amber'], 0.4), lambda d: ell(d, 512, 860, 60, 60), depth=14, **GOLD); return L        # clapper, touching the rim
def splash_L():
    L = layer(); w = mix(WATER, PAL['ivory'], 0.15)
    shape(L, w, lambda d: (ell(d, 512, 780, 380, 110), poly(d, [(170, 760), (230, 470), (330, 690), (420, 330), (512, 660), (604, 300), (694, 690), (800, 440), (854, 760)])), depth=40, light=0.55, shade=0.25, shade_colour=BLUE)
    for x, y, r in ((230, 440, 52), (420, 300, 58), (604, 270, 62), (800, 410, 50)): shape(L, w, lambda d: ell(d, x, y, r, r * 1.15), depth=16, light=0.6, shade=0.2, shade_colour=BLUE)   # drops sitting on the crown tips
    shape(L, PAL['ivory'], lambda d: ell(d, 400, 720, 90, 24), depth=4, shade=0.0); return L
def pillow_L():
    L = layer(); c = mix(PAL['lavender'], PAL['ivory'], 0.45)
    shape(L, c, lambda d: (rr(d, 150, 280, 874, 760, 180), ell(d, 190, 320, 80, 80), ell(d, 834, 320, 80, 80), ell(d, 190, 720, 80, 80), ell(d, 834, 720, 80, 80)), depth=90, light=0.45, shade=0.3)
    shape(L, mix(PAL['lavender'], PAL['purple'], 0.25), lambda d: ell(d, 512, 520, 30, 30), depth=8)                        # a button in the middle
    return L
def plate_L():
    L = layer(); shape(L, mix(PAL['sky'], PAL['ivory'], 0.25), lambda d: ell(d, 512, 540, 420, 300), depth=40, shade=0.25, shade_colour=BLUE)   # rim
    shape(L, PAL['ivory'], lambda d: ell(d, 512, 540, 330, 226), depth=24, light=0.2, shade=0.18, shade_colour=PAL['lavender'])
    for a in range(0, 360, 30): x, y = 512 + 375 * math.cos(math.radians(a)), 540 + 263 * math.sin(math.radians(a)); shape(L, ROSE, lambda d: ell(d, x, y, 16, 12), depth=3)   # rim dots
    return L

# ---------- scenery and cover ----------
def dollhouse_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['ivory'], 0.55)), (0.2, mix(PAL['lavender'], PAL['ivory'], 0.7)), (1, PAL['ivory'])])
    for x in range(40, w, 120):
        m, d = new_mask(w, h); d.rectangle(P(x, 0, x + 44, 300), fill=255); img.alpha_composite(solid(m, mix(PAL['lavender'], PAL['ivory'], 0.45), 0.7))   # wallpaper stripes, top third only
    shape(img, LIGHTWOOD, lambda d: rr(d, 120, 210, 904, 246, 14), depth=10)                                                 # the shelf
    for x, c in ((210, PAL['peach']), (300, PAL['golden']), (390, PAL['sky'])): shape(img, c, lambda d: rr(d, x, 140, x + 76, 212, 14), depth=10)   # toy blocks
    shape(img, PAL['turquoise'], lambda d: ell(d, 700, 172, 42, 40), depth=12); shape(img, PAL['lavender'], lambda d: poly(d, [(790, 212), (840, 120), (890, 212)]), depth=10)
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['wood'], PAL['ivory'], 0.62)))   # plain warm floor
    edge, d = new_mask(w, h); d.rectangle(P(0, 286, w, 306), fill=255); img.alpha_composite(solid(blur(edge, 3), LIGHTWOOD, 0.9))   # skirting
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['peach'], PAL['ivory'], 0.55)))   # a plain rug strip for the tray
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['peach'], 0.6))
    B.finish(img, w, h, 'dollhouse_bg')
def cover_dollhouse(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['peach'], PAL['ivory'], 0.45)), (1, mix(PAL['lavender'], PAL['ivory'], 0.55))]); B.glow(img, 512, 520, 560, PAL['ivory'], 0.5)
    shape(img, ROSE, lambda d: poly(d, [(512, 60), (930, 330), (94, 330)]), depth=40, shadow_at=(0, 10, 16))                 # roof
    shape(img, mix(PAL['ivory'], PAL['peach'], 0.2), lambda d: ell(d, 512, 230, 54, 54), depth=12)                           # round attic window
    shape(img, TIMBER, lambda d: rr(d, 130, 310, 894, 970, 40), depth=40, shadow_at=(0, 14, 20))
    stamp(img, T['dollhouse_bedroom'], 320, 480, 380, drop=False); stamp(img, T['dollhouse_kitchen'], 704, 480, 380, drop=False); stamp(img, T['dollhouse_bathroom'], 512, 800, 380, drop=False)
    for x, y in ((240, 830), (790, 830)): B.glow(img, x, y, 130, PAL['golden'], 0.35)
    for x, y in ((180, 760), (840, 760)): sparkle(img, x, y, 26)
    B.finish(img, w, h, 'cover_interactiveDollhouse')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
THINGS = {'dollhouse_bedroom': bedroom_L, 'dollhouse_kitchen': kitchen_L, 'dollhouse_bathroom': bathroom_L, 'dollhouse_lamp': lamp_L, 'dollhouse_music': music_L,
          'dollhouse_pot': pot_L, 'dollhouse_bell': bell_L, 'dollhouse_splash': splash_L, 'obj_pillow': pillow_L, 'obj_plate': plate_L}
BUTTONS = ('dollhouse_lamp', 'dollhouse_music', 'dollhouse_pot', 'dollhouse_bell', 'dollhouse_splash')
FILES = {'cover_interactiveDollhouse': ('interactiveDollhouse', D + ' (roofed open-fronted house holding the three room pictures, warm glow)'),
         'dollhouse_bg': ('interactiveDollhouse', D + ' (wallpaper and a shelf of blocks in the top third, plain floor, plain rug strip)')}
FILES |= {n: ('interactiveDollhouse', D + (BIG if n in BUTTONS else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 6; cell = 300; sheet = Image.new('RGB', (cols * cell + 20, 40 + 2 * (cell + 170)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 24 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch24.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 170); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    dollhouse_bg(); cover_dollhouse(T); contact_sheet()

#!/usr/bin/env python3
"""Artwork batch 20, CANDIDATES: the seven non-character pictures of Animal Spa (brief: art/specs/animalSpa-art.md;
the puppy, kitten and bunny in their tub are characters and are NOT drawn, and the cover leaves the puppy and duck
out) and all eleven missing pictures of Magical Beach (brief: art/specs/magicalBeach-art.md; the starfish on the
cover is a plain star with no face). Drawn here with Pillow/numpy in the approved palette; no generation service,
no downloads, no third-party art, no text. Button pictures are drawn at 1024×1024 (the pipeline needs 1024), not
512. Things are single subjects on flat mint #8ED5A8 with no shadow.
Writes art/review/batch20/<name>.png only. Usage: python3 scripts/compose_art_batch20.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch3 as B3
import compose_art_batch12 as B12
import compose_art_batch15 as B15
import compose_art_batch18 as B18
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch2 import SAND
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import stamp, cut
from compose_art_batch12 import GOLD, star_pts
OUT = os.path.join(B.ROOT, 'art/review/batch20'); NO = lambda *a, **k: None; BLUE = (112, 184, 240); ROSE = (236, 120, 110); PALEBLUE = mix(BLUE, PAL['ivory'], 0.5); FOAM = mix(BLUE, PAL['ivory'], 0.8)
SANDC = mix(SAND, PAL['coral'], 0.12); DSAND = mix(SAND, PAL['coral'], 0.35); BEACH = mix(SAND, PAL['ivory'], 0.25); SEA = mix(mix(PAL['turquoise'], BLUE, 0.5), PAL['ivory'], 0.25); PEBBLE = (176, 164, 190)
SALON = mix(mix(PAL['lavender'], PAL['peach'], 0.35), PAL['ivory'], 0.62); WHITE = dict(shade=0.28, shade_colour=PAL['lavender']); SD = dict(shade=0.26, shade_colour=DSAND)
def rot(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))
def water(L, draw, depth=20, c=BLUE): shape(L, c, draw, depth=depth, light=0.5, shade=0.2, shade_colour=(84, 156, 222))

# ---------- Animal Spa ----------
def shower_L():
    L = layer()
    for i, (x, low) in enumerate(((400, 830), (560, 890), (720, 830))):                                                 # three solid streams of water, each ending in a round drop
        water(L, lambda d: (rr(d, x - 56, 480, x + 56, low, 56), ell(d, x, low - 20, 72, 72)), 20, PALEBLUE if i == 1 else BLUE)
    shape(L, PAL['lavender'], lambda d: (rr(d, 150, 130, 250, 560, 46), rr(d, 150, 130, 600, 230, 46)), depth=24); shape(L, PAL['lavender'], lambda d: poly(d, [(480, 200), (640, 200), (800, 470), (320, 470)]), depth=36)
    shape(L, PAL['golden'], lambda d: rr(d, 290, 440, 830, 530, 44), depth=16, **GOLD); return L
def dryer_L():
    L = layer()
    for y, n in ((330, 100), (420, 150), (510, 100)): water(L, lambda d: rr(d, 700, y - 34, 800 + n, y + 34, 34), 12, PALEBLUE)   # soft air, three rounded puffs touching the nozzle
    shape(L, mix(PAL['turquoise'], B.SHADE, 0.12), lambda d: poly(d, [(250, 520), (450, 520), (420, 940), (250, 940)]), depth=30); shape(L, PAL['cream'], lambda d: poly(d, [(560, 290), (760, 320), (760, 520), (560, 550)]), depth=24, shade=0.22, shade_colour=PAL['peach'])
    shape(L, PAL['turquoise'], lambda d: ell(d, 370, 420, 280, 250), depth=56); shape(L, PAL['golden'], lambda d: ell(d, 250, 420, 100, 130), depth=20, **GOLD); shape(L, PAL['coral'], lambda d: rr(d, 300, 640, 380, 760, 34), depth=10); return L
def comb_L():
    L = layer()
    for i in range(6): shape(L, PAL['coral'], lambda d: rr(d, 96 + i * 144, 380, 208 + i * 144, 930, 54), depth=24)                                                  # six thick teeth
    shape(L, PAL['coral'], lambda d: rr(d, 70, 110, 954, 480, 110), depth=50); shape(L, mix(PAL['coral'], PAL['ivory'], 0.4), lambda d: rr(d, 170, 190, 854, 250, 28), depth=8, shade=0.15); return L
def brush_L():
    L = layer(); shape(L, PAL['turquoise'], lambda d: (rr(d, 440, 560, 584, 960, 66), ell(d, 512, 380, 330, 300)), depth=50); shape(L, PAL['cream'], lambda d: ell(d, 512, 380, 250, 220), depth=20, shade=0.2, shade_colour=PAL['peach'])
    for r, n in ((60, 6), (140, 10), (205, 14)):
        for i in range(n): a = i * 2 * math.pi / n; shape(L, PAL['lavender'], lambda d: ell(d, 512 + r * math.cos(a), 380 + r * 0.88 * math.sin(a), 18, 18), depth=5)   # soft bristle tips
    shape(L, PAL['lavender'], lambda d: ell(d, 512, 380, 18, 18), depth=5); return rot(L, -18)
def bow_L():
    L = layer()
    for sx in (-1, 1):
        shape(L, mix(ROSE, B.SHADE, 0.15), lambda d: poly(d, [(512 + sx * 30, 560), (512 + sx * 150, 600), (512 + sx * 260, 900), (512 + sx * 150, 840), (512 + sx * 70, 920)]), depth=20)   # tails
        shape(L, ROSE, lambda d: poly(d, [(512, 500), (512 + sx * 180, 300), (512 + sx * 440, 240), (512 + sx * 470, 520), (512 + sx * 440, 760), (512 + sx * 180, 700)]), depth=50); shape(L, mix(ROSE, PAL['ivory'], 0.3), lambda d: ell(d, 512 + sx * 300, 480, 90, 120), depth=20, shade=0.2)
    shape(L, ROSE, lambda d: rr(d, 422, 400, 602, 620, 70), depth=36); return L
def spa_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(SALON, PAL['ivory'], 0.25)), (0.2, SALON), (1, SALON)]); lines, d = new_mask(w, h)
    for y in range(0, 290, 96): d.rectangle(P(0, y, w, y + 4), fill=255)
    for x in range(0, w, 128): d.rectangle(P(x, 0, x + 4, 290), fill=255)
    img.alpha_composite(solid(blur(lines, 0.8), PAL['ivory'], 0.7)); shape(img, PAL['golden'], lambda d: ell(d, 512, 150, 124, 124), shadow_at=(0, 6, 8, 0.16), depth=12, **GOLD)
    shape(img, mix(BLUE, PAL['ivory'], 0.7), lambda d: ell(d, 512, 150, 96, 96), depth=10, light=0.5, shade=0.15, shade_colour=BLUE)                                 # a round mirror
    m, d = new_mask(w, h); d.rectangle(P(0, 300, w, 960), fill=255); img.alpha_composite(solid(m, mix(PAL['lavender'], PAL['ivory'], 0.5)))                          # the raised bath platform, plain
    shape(img, mix(PAL['lavender'], PAL['ivory'], 0.25), lambda d: rr(d, -20, 282, w + 20, 316, 14), depth=6, shade=0.15); shape(img, mix(PAL['lavender'], PAL['purple'], 0.12), lambda d: rr(d, -20, 940, w + 20, 990, 16), shadow_at=(0, 6, 8, 0.16), depth=8)
    B.wood_front(img, 990, h); B.finish(img, w, h, 'spa_bg')
def cover_spa(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(SALON, PAL['ivory'], 0.3)), (0.6, SALON), (1, SALON)]); B.glow(img, 512, 380, 600, PAL['ivory'], 0.5); lines, d = new_mask(w, h)
    for y in range(40, 640, 150): d.rectangle(P(0, y, w, y + 4), fill=255)
    for x in range(60, w, 180): d.rectangle(P(x, 0, x + 4, 660), fill=255)
    img.alpha_composite(solid(blur(lines, 0.8), PAL['ivory'], 0.6)); m, d = new_mask(w, h); d.rectangle(P(0, 660, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['lavender'], PAL['ivory'], 0.5)))
    stamp(img, B15.tub_L(), 500, 560, 620); stamp(img, B18.towel_L(), 860, 770, 250); stamp(img, T['obj_brush'], 150, 800, 230); stamp(img, T['obj_bow'], 190, 260, 200)   # a bubble bath waiting: the puppy and duck are left out
    for x, y, r in ((690, 190, 44), (780, 300, 28), (620, 110, 22), (360, 150, 30)): shape(img, FOAM, lambda d: ell(d, x, y, r, r), shadow_at=(0, 3, 5, 0.1), depth=r * 0.3, light=0.6, shade=0.14, shade_colour=BLUE)
    for x, y, r in [(880, 140, 14), (110, 480, 11)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_animalSpa')

# ---------- Magical Beach ----------
def tower(L, x, top, wdt):
    shape(L, SANDC, lambda d: rr(d, x - wdt, top + 50, x + wdt, 900, 30), depth=30, **SD); shape(L, SANDC, lambda d: rr(d, x - wdt - 20, top + 30, x + wdt + 20, top + 110, 26), depth=14, **SD)
    for dx in (-wdt * 0.7, 0, wdt * 0.7): shape(L, SANDC, lambda d: rr(d, x + dx - wdt * 0.22, top, x + dx + wdt * 0.22, top + 70, 12), depth=8, **SD)
def castle_L():
    L = layer(); shape(L, SANDC, lambda d: rr(d, 150, 560, 874, 900, 30), depth=30, **SD); tower(L, 230, 380, 120); tower(L, 794, 380, 120); tower(L, 512, 200, 150)   # three round towers, plain
    shape(L, DSAND, lambda d: B.arch(d, 440, 660, 584, 900), depth=12, light=0.1); shape(L, mix(SANDC, PAL['ivory'], 0.2), lambda d: rr(d, 90, 860, 934, 950, 44), depth=20, **SD); return L
def bay_L():
    L = layer(); shape(L, BEACH, lambda d: ell(d, 512, 540, 450, 330), depth=40, **SD); water(L, lambda d: ell(d, 512, 530, 340, 230), 30, mix(SEA, PAL['ivory'], 0.15))
    for i in range(14):
        a = i * 2 * math.pi / 14; r = 44 + 14 * (i % 3); shape(L, PEBBLE, lambda d: ell(d, 512 + 372 * math.cos(a), 536 + 262 * math.sin(a), r, r * 0.8), depth=r * 0.3, shade=0.3)   # a ring of rocks
    for x, y, r in ((420, 470, 40), (610, 560, 30), (520, 630, 24), (640, 440, 22)): shape(L, PAL['ivory'], lambda d: poly(d, [(x + (r if i % 2 == 0 else r * 0.35) * math.sin(i * math.pi / 4), y - (r if i % 2 == 0 else r * 0.35) * math.cos(i * math.pi / 4)) for i in range(8)]), depth=4, shade=0.0)   # sparkles on the water: nothing floating
    return L
def hole_L():
    L = layer(); shape(L, BEACH, lambda d: ell(d, 512, 620, 460, 270), depth=40, **SD); shape(L, SANDC, lambda d: (ell(d, 760, 500, 180, 150), ell(d, 660, 560, 130, 100)), depth=40, **SD)   # the little pile beside it
    shape(L, mix(SANDC, PAL['ivory'], 0.3), lambda d: ell(d, 400, 640, 260, 150), depth=14, **SD); shape(L, mix(DSAND, B.SHADE, 0.18), lambda d: ell(d, 400, 656, 220, 116), depth=24, light=0.1, shade=0.3); return L
def spade(L, blade=BLUE):
    shape(L, PAL['wood'], lambda d: rr(d, 472, 230, 552, 640, 36), depth=18); shape(L, PAL['coral'], lambda d: rr(d, 372, 120, 652, 250, 60), depth=26)
    shape(L, blade, lambda d: (rr(d, 322, 560, 702, 860, 70), ell(d, 512, 820, 190, 130)), depth=40, light=0.5, shade=0.22)
def spade_L(): L = layer(); spade(L); return rot(L, 18)
def digging_L():
    L = layer(); spade(L); shape(L, SANDC, lambda d: (ell(d, 512, 600, 200, 130), ell(d, 420, 660, 120, 80), ell(d, 610, 660, 120, 80)), depth=36, **SD)            # sand lifted on the blade
    for x, y, r in ((300, 520, 40), (730, 540, 34)): shape(L, SANDC, lambda d: ell(d, x, y + 60, r + 40, r), depth=10, **SD)
    return rot(L, -30)
def hand_L():
    """An open hand as one soft shape in the palette's peach: no nails, lines or other detail."""
    L = layer(); m, d = new_mask(1024, 1024); rr(d, 300, 470, 730, 930, 150)
    for x, top in ((300, 260), (410, 150), (522, 130), (634, 210)): rr(d, x, top, x + 96, 620, 48)
    poly(d, [(700, 560), (860, 420), (930, 490), (760, 720)]); ell(d, 895, 455, 49, 49); L.alpha_composite(toy(m, PAL['peach'], depth=40, shade=0.24, shade_colour=PAL['coral'])); return L
def wave_L():
    L = layer(); water(L, lambda d: (rr(d, 80, 620, 944, 900, 120), ell(d, 400, 500, 330, 330), poly(d, [(400, 830), (940, 830), (700, 560)])), 50)
    water(L, lambda d: ell(d, 470, 540, 190, 190), 30, PALEBLUE); water(L, lambda d: ell(d, 520, 580, 100, 100), 20)                                                  # the curl
    for x, y, r in ((170, 420, 80), (270, 300, 90), (400, 220, 96), (540, 230, 86), (650, 320, 70)): shape(L, PAL['ivory'], lambda d: ell(d, x, y, r, r * 0.85), depth=r * 0.25, **WHITE)   # foam along the crest
    return L
def shell_L():
    L = layer(); fan, d = new_mask(1024, 1024); d.pieslice(P(72, 150, 952, 1030), 180, 360, fill=255); rr(d, 390, 560, 634, 700, 40); rr(d, 100, 560, 924, 640, 40); L.alpha_composite(toy(fan, mix(ROSE, PAL['ivory'], 0.35), depth=50, shade=0.24, shade_colour=ROSE))
    for a in range(200, 350, 22): clipped(L, mix(ROSE, PAL['ivory'], 0.1), lambda d: d.line([P(512, 620), P(512 + 470 * math.cos(math.radians(a)), 590 + 470 * math.sin(math.radians(a)))], fill=255, width=26 * S), fan, depth=6, shade=0.15)   # ridges
    shape(L, mix(ROSE, PAL['ivory'], 0.1), lambda d: rr(d, 372, 600, 652, 760, 60), depth=20, shade=0.2); return L
def flag_L():
    L = layer(); shape(L, ROSE, lambda d: poly(d, [(330, 130), (900, 330), (330, 540)]), depth=40); shape(L, PAL['wood'], lambda d: rr(d, 250, 110, 340, 900, 40), depth=22)
    shape(L, PAL['golden'], lambda d: ell(d, 295, 100, 60, 60), depth=16, **GOLD); shape(L, SANDC, lambda d: ell(d, 330, 890, 250, 70), depth=24, **SD); return L
def beach_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.35)), (200 / h, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); cloud(img, 240, 90, 0.45, 0.9)
    m, d = new_mask(w, h); d.rectangle(P(0, 210, w, 300), fill=255); img.alpha_composite(solid(m, SEA)); foam, d = new_mask(w, h); d.rectangle(P(0, 286, w, 300), fill=255); img.alpha_composite(solid(blur(foam, 3), PAL['ivory'], 0.85))   # a calm sea line
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, BEACH))                                                             # open sand, kept plain
    m, d = new_mask(w, h); d.rectangle(P(0, 990, w, h), fill=255); img.alpha_composite(solid(m, mix(BEACH, SANDC, 0.5))); edge, d = new_mask(w, h); d.rectangle(P(0, 984, w, 996), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.6))   # a plain strip for the tray
    B3.umbrella(img, 800, 170, 120, tilt=-8); B.finish(img, w, h, 'beach_bg')
def cover_beach(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.4, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); B.glow(img, 300, 240, 480, PAL['ivory'], 0.55); cloud(img, 760, 130, 0.5, 0.9)
    shape(img, PAL['golden'], lambda d: ell(d, 180, 170, 76, 76), shadow_at=(0, 6, 10, 0.12), depth=16, **GOLD); m, d = new_mask(w, h); d.rectangle(P(0, 430, w, 560), fill=255); img.alpha_composite(solid(m, SEA))
    m, d = new_mask(w, h); d.rectangle(P(0, 540, w, h), fill=255); img.alpha_composite(solid(m, BEACH)); foam, d = new_mask(w, h)
    for x in range(-40, w + 80, 120): ell(d, x, 544, 74, 22)
    img.alpha_composite(solid(blur(foam, 2), PAL['ivory'], 0.95))                                                                                                    # a gentle wave on the shore
    stamp(img, T['beach_castle'], 470, 600, 540); stamp(img, T['obj_flag'], 510, 366, 190, drop=False); stamp(img, B12.bucket_L(), 840, 800, 220); stamp(img, T['obj_spade'], 150, 800, 240)
    shape(img, PAL['golden'], lambda d: poly(d, star_pts(690, 900, 70)), shadow_at=(0, 5, 6, 0.16), depth=10, **GOLD)                                                 # a starfish, without a face (a face would make it a character)
    for x, y, r in [(420, 110, 14), (930, 330, 11)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_magicalBeach')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
THINGS = {'spa_shower': shower_L, 'spa_dryer': dryer_L, 'spa_comb': comb_L, 'obj_brush': brush_L, 'obj_bow': bow_L,
          'beach_castle': castle_L, 'beach_bay': bay_L, 'beach_hole': hole_L, 'beach_digging': digging_L, 'beach_hand': hand_L, 'beach_wave': wave_L, 'obj_spade': spade_L, 'obj_shell': shell_L, 'obj_flag': flag_L}
SPA = ('spa_shower', 'spa_dryer', 'spa_comb', 'obj_brush', 'obj_bow'); BUTTONS = ('spa_shower', 'spa_dryer', 'spa_comb', 'beach_digging', 'beach_hand', 'beach_wave')
FILES = {'cover_animalSpa': ('animalSpa', D + ' (tub of foam, towel, brush, bow, bubbles; the puppy and duck are left out)'), 'spa_bg': ('animalSpa', D + ' (tiled wall, round mirror, plain raised platform, shelf front)'),
         'cover_magicalBeach': ('magicalBeach', D + ' (sandcastle with flag, bucket, spade, gentle wave, plain starfish without a face)'), 'beach_bg': ('magicalBeach', D + ' (pale sky, calm sea line, one striped umbrella, plain sand, plain strip)')}
FILES |= {n: ('animalSpa' if n in SPA else 'magicalBeach', D + (' (one soft shape in the palette peach, no detail)' if n == 'beach_hand' else '') + (BIG if n in BUTTONS else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 6; cell = 300; sheet = Image.new('RGB', (cols * cell + 20, 40 + 3 * (cell + 170)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 20 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch20.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 170); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    spa_bg(); cover_spa(T); beach_bg(); cover_beach(T); contact_sheet()

#!/usr/bin/env python3
"""Artwork batch 12: the seven missing pictures of Theme Park (brief: art/specs/themePark-art.md) and all ten of
Wonder Machine (list: art/manifest.json; machine_bg follows the brief in art/specs/ultimatePoopMachine-art.md, which
shares it) as CANDIDATES. Drawn here with Pillow/numpy in the approved palette; no generation service, no downloads,
no third-party art, no text; nothing of the approved Home or Plop is redrawn or used. The riders asked for on the
Theme Park cover are characters that are themselves unapproved candidates, so the cover shows the carousel with
empty seats (recorded as a gap). Things are single subjects on flat mint #8ED5A8 with no shadow.
Writes art/review/batch12/<name>.png only. Usage: python3 scripts/compose_art_batch12.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch9 as B9
import compose_art_batch11 as B11
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch2 import waves, SAND
from compose_art_batch8 import layer, clipped, INK
from compose_art_batch10 import stamp, cut, MEADOW, flask_L
OUT = os.path.join(B.ROOT, 'art/review/batch12'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); ROSE = (236, 120, 110); FLOOR = mix(PAL['lavender'], PAL['ivory'], 0.5); WALL = mix(mix(PAL['sky'], PAL['lavender'], 0.4), PAL['ivory'], 0.6); GOLD = dict(shade=0.25, shade_colour=PAL['amber'])
def star_pts(cx, cy, r): return [(cx + (r if i % 2 == 0 else r * 0.5) * math.sin(i * math.pi / 5), cy - (r if i % 2 == 0 else r * 0.5) * math.cos(i * math.pi / 5)) for i in range(10)]

# ---------- Wonder Machine things ----------
def hopper_L():
    L = layer(); shape(L, PAL['golden'], lambda d: rr(d, 404, 560, 620, 930, 36), depth=24, **GOLD); shape(L, PAL['golden'], lambda d: poly(d, [(120, 170), (904, 170), (640, 660), (384, 660)]), depth=40, **GOLD)
    shape(L, PAL['coral'], lambda d: rr(d, 84, 100, 940, 210, 46), depth=18); shape(L, PAL['coral'], lambda d: rr(d, 380, 890, 644, 960, 30), depth=12); return L
def ramp_L():
    L = layer(); shape(L, PAL['golden'], lambda d: poly(d, [(190, 610), (834, 462), (834, 930), (190, 930)]), depth=30, **GOLD); shape(L, PAL['coral'], lambda d: rr(d, 130, 880, 894, 962, 34), depth=14)   # one solid stand under the sloping bar
    bar = layer(); shape(bar, PAL['lavender'], lambda d: rr(d, 60, 420, 964, 600, 60), depth=30); shape(bar, mix(PAL['lavender'], PAL['ivory'], 0.5), lambda d: rr(d, 110, 440, 914, 492, 24), depth=8, shade=0.15)   # the groove the marble rolls in
    for x in (150, 874): shape(bar, PAL['cream'], lambda d: ell(d, x, 550, 24, 24), depth=6, shade=0.25)
    L.alpha_composite(bar.rotate(-13, resample=Image.BICUBIC, center=P(512, 510))); return L
def wheel_L():
    L = layer()
    for i, a in enumerate(range(0, 360, 60)):
        p = layer(); shape(p, (PAL['turquoise'], PAL['coral'])[i % 2], lambda d: rr(d, 512 - 70, 60, 512 + 70, 420, 40), depth=22); L.alpha_composite(p.rotate(a, resample=Image.BICUBIC, center=P(512, 512)))
    shape(L, PAL['cream'], lambda d: ell(d, 512, 512, 270, 270), depth=36, shade=0.25, shade_colour=PAL['peach']); shape(L, PAL['golden'], lambda d: ell(d, 512, 512, 96, 96), depth=20, **GOLD); return L
def gear_L(): L = layer(); B9.gear(L, 512, 512, 450, PAL['lavender']); return L
def bell_L():
    L = layer(); shape(L, PAL['coral'], lambda d: ell(d, 512, 880, 76, 76), depth=18); shape(L, PAL['golden'], lambda d: (ell(d, 512, 420, 300, 300), poly(d, [(212, 420), (812, 420), (900, 790), (124, 790)])), depth=44, **GOLD)
    shape(L, mix(PAL['golden'], PAL['amber'], 0.5), lambda d: rr(d, 90, 740, 934, 840, 46), depth=16, shade=0.2); shape(L, PAL['coral'], lambda d: rr(d, 452, 60, 572, 170, 40), depth=14); return L
def bucket_L():
    L = layer(); m, d = new_mask(1024, 1024); d.arc(P(190, 70, 834, 640), 180, 360, fill=255, width=44 * S); L.alpha_composite(toy(m, PAL['golden'], depth=12, **GOLD))
    shape(L, PAL['turquoise'], lambda d: poly(d, [(150, 360), (874, 360), (770, 950), (254, 950)]), depth=44); shape(L, mix(PAL['turquoise'], PAL['ivory'], 0.4), lambda d: rr(d, 110, 300, 914, 410, 46), depth=18, shade=0.2)
    shape(L, mix(PAL['turquoise'], PAL['ivory'], 0.25), lambda d: rr(d, 230, 560, 794, 620, 24), depth=8, shade=0.15); return L
def button_L(ring=PAL['cream'], face=PAL['turquoise'], mark=PAL['golden']):
    L = layer(); shape(L, ring, lambda d: ell(d, 512, 512, 450, 450), depth=40, shade=0.25, shade_colour=PAL['peach']); shape(L, face, lambda d: ell(d, 512, 512, 360, 360), depth=50)
    shape(L, mark, lambda d: poly(d, star_pts(512, 524, 230)), depth=22, **GOLD); return L
def marble_L():
    L = layer(); disc, d = new_mask(1024, 1024); ell(d, 512, 512, 430, 430); L.alpha_composite(toy(disc, BLUE, depth=70, light=0.5, shade=0.35))
    clipped(L, mix(BLUE, PAL['ivory'], 0.6), lambda d: d.arc(P(190, 260, 900, 860), 200, 330, fill=255, width=80 * S), disc, depth=16, shade=0.1); clipped(L, PAL['turquoise'], lambda d: d.arc(P(120, 420, 780, 1010), 210, 320, fill=255, width=60 * S), disc, depth=14, shade=0.1); return L

# ---------- Theme Park things ----------
def carousel_L():
    L = layer(); shape(L, mix(PAL['lavender'], PAL['ivory'], 0.62), lambda d: rr(d, 130, 350, 894, 880, 30), depth=30, shade=0.2)          # the drum behind the seats: one solid ride, no gaps
    shape(L, PAL['golden'], lambda d: rr(d, 482, 300, 542, 880, 20), depth=12, **GOLD)
    for i, x in enumerate((240, 512, 784)):
        y = (660, 600, 660)[i]; c = (PAL['turquoise'], ROSE, PAL['lavender'])[i]
        shape(L, PAL['cream'], lambda d: rr(d, x - 14, 340, x + 14, 880, 12), depth=6, shade=0.25, shade_colour=PAL['peach'])
        shape(L, c, lambda d: (rr(d, x - 90, y, x + 90, y + 90, 34), rr(d, x - 90, y - 110, x - 30, y + 60, 26)), depth=18)                   # a plain seat with a back: empty
    shape(L, PAL['coral'], lambda d: rr(d, 100, 860, 924, 965, 40), depth=22); shape(L, PAL['cream'], lambda d: rr(d, 70, 830, 954, 890, 28), depth=12, shade=0.22, shade_colour=PAL['peach'])
    cone, d = new_mask(1024, 1024); poly(d, [(512, 70), (940, 340), (84, 340)]); L.alpha_composite(toy(cone, PAL['cream'], depth=30, shade=0.25, shade_colour=PAL['peach']))
    xs = [84 + i * 856 / 6 for i in range(7)]
    for i in (0, 2, 4): clipped(L, PAL['lavender'], lambda d: poly(d, [(512, 70), (xs[i], 340), (xs[i + 1], 340)]), cone, depth=14, shade=0.2)
    shape(L, PAL['coral'], lambda d: rr(d, 64, 318, 960, 396, 36), depth=16); shape(L, PAL['golden'], lambda d: ell(d, 512, 78, 36, 36), depth=10, **GOLD); return L
def car(L, x, c):
    shape(L, c, lambda d: rr(d, x + 180, 520, x + 256, 760, 28), depth=14); shape(L, c, lambda d: rr(d, x, 690, x + 270, 890, 40), depth=28)   # open car with a tall seat back
    shape(L, PAL['cream'], lambda d: rr(d, x - 12, 676, x + 282, 730, 24), depth=10, shade=0.22, shade_colour=PAL['peach'])
    for wx in (x + 66, x + 204): shape(L, B11.WHEEL, lambda d: ell(d, wx, 904, 56, 56), depth=10); shape(L, PAL['cream'], lambda d: ell(d, wx, 904, 22, 22), depth=4, shade=0.2)
def parktrain_L():
    L = layer(); shape(L, PAL['golden'], lambda d: (rr(d, 330, 800, 400, 846, 16), rr(d, 630, 800, 700, 846, 16)), depth=8, **GOLD)                # couplings
    car(L, 380, PAL['lavender']); car(L, 680, ROSE)
    shape(L, PAL['coral'], lambda d: rr(d, 92, 500, 156, 660, 18), depth=10); shape(L, PAL['golden'], lambda d: rr(d, 72, 462, 176, 520, 20), depth=10, **GOLD)
    shape(L, PAL['turquoise'], lambda d: rr(d, 50, 630, 300, 880, 70), depth=30); shape(L, PAL['turquoise'], lambda d: rr(d, 200, 470, 356, 880, 40), depth=26)
    shape(L, PAL['coral'], lambda d: rr(d, 176, 430, 380, 500, 28), depth=12); shape(L, mix(PAL['sky'], PAL['ivory'], 0.35), lambda d: rr(d, 236, 530, 326, 640, 24), depth=8, light=0.6)
    shape(L, PAL['coral'], lambda d: rr(d, 44, 850, 362, 900, 24), depth=10)
    for wx in (110, 290): shape(L, B11.WHEEL, lambda d: ell(d, wx, 904, 56, 56), depth=10); shape(L, PAL['cream'], lambda d: ell(d, wx, 904, 22, 22), depth=4, shade=0.2)
    return L
def slide_L():
    L = layer(); top = [(580 + 370 * t, 250 + 590 * (1 - (1 - t) ** 2)) for t in [i / 24 for i in range(25)]]
    shape(L, PAL['turquoise'], lambda d: poly(d, top + [(x, y + 116) for x, y in reversed(top)]), depth=24); shape(L, mix(PAL['turquoise'], PAL['ivory'], 0.45), lambda d: poly(d, top + [(x, y + 34) for x, y in reversed(top)]), depth=8, shade=0.15)
    shape(L, PAL['golden'], lambda d: (rr(d, 350, 150, 384, 270, 12), rr(d, 576, 150, 610, 270, 12)), depth=8, **GOLD); shape(L, PAL['coral'], lambda d: poly(d, [(310, 170), (650, 170), (480, 54)]), depth=16)
    shape(L, PAL['lavender'], lambda d: poly(d, [(110, 965), (110, 830), (170, 830), (170, 690), (230, 690), (230, 550), (290, 550), (290, 410), (350, 410), (350, 260), (620, 260), (620, 965)]), depth=24)   # steps on the left, climbing to the platform
    shape(L, PAL['cream'], lambda d: rr(d, 330, 240, 640, 296, 24), depth=10, shade=0.22, shade_colour=PAL['peach']); shape(L, mix(PAL['lavender'], PAL['purple'], 0.2), lambda d: B.arch(d, 410, 700, 560, 965), depth=10, light=0.2); return L
def balloon_L():
    L = layer(); m, d = new_mask(1024, 1024); pts = [(512, 770), (540, 830), (490, 890), (520, 975)]; d.line([P(*p) for p in pts], fill=255, width=20 * S, joint='curve'); L.alpha_composite(toy(m, PAL['wood'], depth=4, shade=0.1))
    shape(L, ROSE, lambda d: (ell(d, 512, 400, 330, 350), poly(d, [(470, 730), (554, 730), (580, 800), (444, 800)])), depth=60, light=0.5, shade=0.3); shape(L, mix(ROSE, PAL['ivory'], 0.6), lambda d: ell(d, 390, 270, 60, 90), depth=10, shade=0.0); return L

# ---------- sceneries and covers ----------
def bunting(img, x0, y0, x1, y1, sag, n, k=1.0):
    pts = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * math.sin(t * math.pi)) for t in [i / 40 for i in range(41)]]
    m, d = new_mask(img.size[0] // S, img.size[1] // S); d.line([P(*p) for p in pts], fill=255, width=round(6 * k) * S, joint='curve'); img.alpha_composite(solid(m, PAL['wood'], 0.95))
    for i in range(n):
        x, y = pts[round((i + 0.5) / n * 40)]; c = (PAL['coral'], PAL['golden'], PAL['turquoise'], PAL['lavender'])[i % 4]
        shape(img, c, lambda d: poly(d, [(x - 28 * k, y), (x + 28 * k, y), (x, y + 62 * k)]), depth=max(3, 5 * k), shade=0.2)
def tent(img, cx, base, k, c):
    shape(img, mix(c, PAL['ivory'], 0.35), lambda d: rr(d, cx - 60 * k, base - 60 * k, cx + 60 * k, base, 8 * k), depth=max(3, 6 * k)); shape(img, mix(PAL['cream'], PAL['ivory'], 0.3), lambda d: rr(d, cx - 16 * k, base - 60 * k, cx + 16 * k, base, 4), depth=2, shade=0.1)
    shape(img, mix(c, PAL['ivory'], 0.2), lambda d: poly(d, [(cx - 78 * k, base - 56 * k), (cx + 78 * k, base - 56 * k), (cx, base - 130 * k)]), depth=max(3, 7 * k))
def themepark_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.18, mix(PAL['sky'], PAL['ivory'], 0.75)), (1, PAL['ivory'])])
    waves(img, 250, 12, mix(MEADOW, PAL['ivory'], 0.35), 1.0, 0.8, depth=8); tent(img, 150, 262, 0.8, PAL['coral']); tent(img, 860, 266, 0.9, PAL['lavender']); tent(img, 560, 256, 0.6, PAL['turquoise'])
    m, d = new_mask(w, h); d.rectangle(P(0, 280, w, h), fill=255); img.alpha_composite(solid(m, MEADOW))
    m, d = new_mask(w, h); ell(d, 512, 625, 480, 335); img.alpha_composite(solid(m, FLOOR)); lip, d = new_mask(w, h); d.ellipse(P(32, 290, 992, 960), outline=255, width=8 * S); img.alpha_composite(solid(blur(lip, 1.5), PAL['ivory'], 0.8))   # the open paved circle
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, FLOOR)); edge, d = new_mask(w, h); d.rectangle(P(0, 996, w, 1004), fill=255); img.alpha_composite(solid(blur(edge, 1.5), PAL['ivory'], 0.8))   # plain path for the tray
    bunting(img, -20, 60, 520, 70, 70, 7); bunting(img, 504, 70, 1044, 60, 70, 7); B.finish(img, w, h, 'themepark_bg')
def cover_themepark(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.6, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); B.glow(img, 512, 380, 600, PAL['ivory'], 0.5)
    cloud(img, 180, 250, 0.5, 0.9); waves(img, 640, 14, mix(MEADOW, PAL['ivory'], 0.3), 1.0, 0.8, depth=10); waves(img, 700, 10, MEADOW, 2.6, 1.0, depth=10)
    m, d = new_mask(w, h); ell(d, 512, 900, 520, 110); img.alpha_composite(solid(m, FLOOR))
    bunting(img, 60, 70, 964, 70, 90, 11, 1.1); stamp(img, T['themepark_carousel'], 512, 560, 680)
    for x, y, s, c in ((150, 520, 190, ROSE), (880, 470, 210, PAL['golden']), (800, 640, 150, BLUE)): stamp(img, balloon_L() if c == ROSE else recolour(balloon_L(), c), x, y, s)
    for x, y, r in [(330, 170, 14), (700, 190, 12), (90, 330, 11)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_themePark')
def recolour(L, c):
    """The balloon in another colour: redrawn, not tinted."""
    global ROSE; old = ROSE; ROSE = c
    try: return balloon_L()
    finally: ROSE = old
def pipes(img, w):
    for y, c, x0, x1 in ((34, PAL['turquoise'], -20, 700), (96, PAL['peach'], 300, w + 20)):
        cc = mix(c, PAL['ivory'], 0.45); shape(img, cc, lambda d: rr(d, x0, y, x1, y + 40, 18), depth=8, shade=0.2)
        for jx in (x0 + 180, x1 - 180): shape(img, mix(cc, PAL['ivory'], 0.3), lambda d: rr(d, jx, y - 8, jx + 34, y + 48, 10), depth=5, shade=0.2)
def machine_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(WALL, PAL['ivory'], 0.2)), (300 / h, WALL), (1, WALL)]); pipes(img, w)
    shape(img, mix(PAL['wood'], PAL['cream'], 0.45), lambda d: rr(d, 90, 266, 934, 296, 14), shadow_at=(0, 5, 6, 0.12), depth=7, shade=0.2)       # a shelf of bubbling jars, all in the top third
    for cx, c in ((190, ROSE), (400, PAL['golden']), (624, PAL['turquoise']), (834, PAL['lavender'])): stamp(img, flask_L(mix(c, PAL['ivory'], 0.35)), cx, 214, 116, drop=False)
    m, d = new_mask(w, h); d.rectangle(P(0, 990, w, h), fill=255); img.alpha_composite(solid(m, FLOOR)); shape(img, mix(PAL['sky'], PAL['lavender'], 0.35), lambda d: rr(d, -20, 968, w + 20, 1000, 14), shadow_at=(0, 5, 6, 0.14), depth=6)
    B.finish(img, w, h, 'machine_bg')
def cover_machine(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(WALL, PAL['ivory'], 0.3)), (0.7, WALL), (1, mix(WALL, PAL['ivory'], 0.3))]); B.glow(img, 512, 400, 600, PAL['ivory'], 0.5)
    m, d = new_mask(w, h); d.rectangle(P(0, 890, w, h), fill=255); img.alpha_composite(solid(m, FLOOR))
    stamp(img, T['obj_gear'], 760, 300, 260); stamp(img, T['obj_hopper'], 250, 230, 300)
    stamp(img, T['obj_ramp'], 440, 500, 420); stamp(img, T['obj_ramp'].transpose(Image.FLIP_LEFT_RIGHT), 600, 690, 380)                       # the marble run zigzags down
    stamp(img, T['obj_paddle_wheel'], 200, 720, 250); stamp(img, T['obj_bucket'], 850, 800, 230); stamp(img, T['obj_bell'], 880, 520, 150)
    for x, y in ((250, 400), (520, 420), (700, 640)): stamp(img, T['obj_marble'], x, y, 64)
    for x, y, r in [(520, 110, 16), (930, 150, 12), (90, 480, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_wonderMachine')

D = 'drawn entirely in the script'
THINGS = {'themepark_carousel': carousel_L, 'themepark_train': parktrain_L, 'themepark_slide': slide_L, 'themepark_go': lambda: button_L(PAL['golden'], (96, 196, 170), PAL['ivory']), 'obj_balloon': balloon_L,
          'obj_hopper': hopper_L, 'obj_ramp': ramp_L, 'obj_paddle_wheel': wheel_L, 'obj_gear': gear_L, 'obj_bell': bell_L, 'obj_bucket': bucket_L, 'obj_go_button': button_L, 'obj_marble': marble_L}
FILES = {'cover_themePark': ('themePark', D + ' (carousel with empty seats, balloons, bunting; the teddy and bunny of the brief are left out)'), 'themepark_bg': ('themePark', D + ' (sky, bunting, far-off tents, open paved circle, plain path)'),
         'cover_wonderMachine': ('wonderMachine', D + ' (hopper, two ramps, paddle wheel, gear, bell, bucket, marbles)'), 'machine_bg': ('wonderMachine', D + ' (pale pipes and a shelf of jars in the top third, plain wall, plain floor strip); also on the list of ultimatePoopMachine')}
FILES |= {n: ('themePark' if n.startswith('themepark') or n == 'obj_balloon' else 'wonderMachine', D + (' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)' if n == 'themepark_go' else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 9; cell = 300; rows = (len(names) + cols - 1) // cols; sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 170)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 12 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch12.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 170); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real                  # nothing may fall on the mint backdrop
    for n, L in T.items(): cut(L, n)
    themepark_bg(); cover_themepark(T); machine_bg(); cover_machine(T); contact_sheet()

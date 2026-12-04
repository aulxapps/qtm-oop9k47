#!/usr/bin/env python3
"""Artwork batch 2: CANDIDATES for Around the World and Miniature Airport, to the briefs in art/specs/<id>-art.md.
Same rules and drawing helpers as scripts/compose_art_batch1.py: drawn here with Pillow/numpy in the approved palette,
or composed from OWNED, approved cut-outs (obj_aeroplane, obj_alligator, Panda poses). No generation service, no
downloads, no third-party art, no text; nothing of the approved Home or Plop is redrawn or used.
Writes art/review/batch2/<name>.png only (not the app bundle). Usage: python3 scripts/compose_art_batch2.py"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shadow, glow, shape, ell, rr, poly, arch, sparkle, cut_out, place, cloud, SHADE
B.OUT = os.path.join(B.ROOT, 'art/review/batch2')
MINT = PAL['mint']
GREEN = (126, 194, 104); LEAF = (88, 164, 98); SEA = (96, 186, 226); SAND = (255, 214, 150)       # scene colours; none equals the mint backdrop
def mint_canvas(): return Image.new('RGBA', (1024 * S, 1024 * S), MINT + (255,))
def waves(img, y, amp, colour, seed=0, n=1.0, clip=None, **kw):
    """Everything below a gentle wavy line at height y."""
    pts = [(x, y + amp * math.sin(seed + x / 1024 * 6.28 * n) + amp * 0.35 * math.sin(seed * 2 + x / 1024 * 6.28 * n * 2.6)) for x in range(-20, 1045, 8)]
    return shape(img, colour, lambda d: poly(d, pts + [(1044, 1044), (-20, 1044)]), **({'depth': 16, 'light': 0.3, 'shade': 0.0} | kw))
def tile(name, paint):
    """A place picture: a rounded picture card on the mint backdrop (cut out by the pipeline). `paint(img)` draws the scene."""
    scene = Image.new('RGBA', (1024 * S, 1024 * S)); paint(scene)
    m, d = new_mask(1024, 1024); rr(d, 86, 86, 938, 938, 84)
    img = mint_canvas(); shape(img, PAL['cream'], lambda d: rr(d, 64, 64, 960, 960, 100), depth=10)                # cream frame keeps scene greens away from the backdrop
    scene.putalpha(ImageChops.multiply(scene.getchannel('A'), m)); img.alpha_composite(scene)
    lip = ImageChops.subtract(m, ImageChops.offset(m, 6 * S, 8 * S)); img.alpha_composite(solid(blur(lip, 5), SHADE, 0.20)); B.finish(img, 1024, 1024, name)
def sky_into(img, top, bottom, horizon=0.6): img.alpha_composite(vgrad(1024, 1024, [(0, top), (horizon, bottom), (1, bottom)]))

# ---------- Around the World: ten places ----------
def snow(img):
    sky_into(img, mix(PAL['sky'], PAL['ivory'], 0.25), mix(PAL['sky'], PAL['ivory'], 0.75)); glow(img, 700, 260, 300, PAL['ivory'], 0.6)
    for y, a, c, s in [(470, 60, (226, 238, 250), 1.0), (560, 44, (240, 247, 253), 2.6), (640, 30, PAL['white'], 4.1)]: waves(img, y, a, c, s, 0.8, shade=0.18, shade_colour=mix(PAL['sky'], PAL['lavender'], 0.5))
    waves(img, 790, 10, SEA, 0.5, 2.0, light=0.45); waves(img, 870, 8, mix(SEA, PAL['turquoise'], 0.5), 2.0, 2.4, light=0.35)
    for x, y, r in [(250, 800, 46), (640, 850, 60), (820, 790, 34)]: shape(img, PAL['white'], lambda d: ell(d, x, y, r * 1.5, r * 0.5), depth=6, shade=0.25, shade_colour=mix(PAL['sky'], PAL['lavender'], 0.5))
def desert(img):
    sky_into(img, mix(PAL['peach'], PAL['ivory'], 0.55), mix(PAL['golden'], PAL['ivory'], 0.60)); glow(img, 760, 250, 260, PAL['ivory'], 0.9); shape(img, mix(PAL['golden'], PAL['ivory'], 0.35), lambda d: ell(d, 760, 250, 70, 70), depth=8, shade=0.1)
    for y, a, c, s in [(520, 46, mix(SAND, PAL['ivory'], 0.25), 0.4), (620, 60, SAND, 2.2), (740, 44, mix(SAND, PAL['amber'], 0.35), 4.0)]: waves(img, y, a, c, s, 0.9, shade=0.22, shade_colour=PAL['coral'])
    shape(img, SEA, lambda d: ell(d, 330, 770, 120, 28), depth=5, light=0.5)                                       # the oasis pool
    shape(img, PAL['wood'], lambda d: poly(d, [(318, 760), (300, 560), (330, 556), (346, 760)]), depth=5)
    for ang in (-150, -110, -70, -30, 200, 20):
        a = math.radians(ang); shape(img, LEAF, lambda d: poly(d, [(316, 560), (316 + 130 * math.cos(a) - 26 * math.sin(a), 560 + 110 * math.sin(a) + 26 * math.cos(a)), (316 + 170 * math.cos(a), 560 + 150 * math.sin(a) + 30)]), depth=4)
def jungle(img):
    sky_into(img, (170, 214, 120), (92, 168, 100)); rnd = random.Random(4)
    for k in range(46):
        x, y = rnd.uniform(60, 960), rnd.uniform(100, 960); L, wdt, ang = rnd.uniform(150, 260), rnd.uniform(44, 76), rnd.uniform(0, 360); a = math.radians(ang)
        col = mix(rnd.choice([GREEN, LEAF, (150, 204, 104), (72, 150, 96)]), PAL['ivory'], rnd.uniform(0, 0.10))
        pts = [(x + math.cos(a) * L * t - math.sin(a) * wdt * math.sin(t * math.pi) * s, y + math.sin(a) * L * t + math.cos(a) * wdt * math.sin(t * math.pi) * s) for s in (1, -1) for t in (np.linspace(0, 1, 14) if s == 1 else np.linspace(1, 0, 14))]
        shape(img, col, lambda d: poly(d, pts), shadow_at=(3, 5, 6, 0.18), depth=6, light=0.3, shade=0.25)
    for x0, sag in [(140, 260), (420, 360), (700, 240)]:                                                            # vines
        m, d = new_mask(1024, 1024); d.arc(P(x0, 60 - sag, x0 + 260, 60 + sag), 0, 180, fill=255, width=12 * S); img.alpha_composite(toy(m, (150, 200, 110), depth=3))
def ocean(img):
    sky_into(img, mix(PAL['sky'], PAL['ivory'], 0.2), mix(PAL['sky'], PAL['ivory'], 0.7), 0.4); glow(img, 300, 220, 260, PAL['ivory'], 0.7); cloud(img, 720, 230, 0.6)
    for i, y in enumerate(range(430, 960, 66)): waves(img, y, 16, mix(SEA, (70, 150, 214), i / 9), i * 1.7, 2.2 + i * 0.2, depth=8, light=0.55)
def savanna(img):
    sky_into(img, mix(PAL['peach'], PAL['ivory'], 0.5), mix(PAL['golden'], PAL['ivory'], 0.55)); glow(img, 250, 330, 280, PAL['ivory'], 0.8)
    waves(img, 610, 20, mix(PAL['golden'], PAL['ivory'], 0.3), 1.0, 0.7, shade=0.1)
    shape(img, PAL['wood'], lambda d: poly(d, [(640, 640), (654, 420), (600, 330), (624, 322), (668, 392), (720, 318), (744, 330), (690, 420), (700, 640)]), depth=5)   # the flat-topped tree
    shape(img, LEAF, lambda d: (ell(d, 668, 300, 250, 62), ell(d, 560, 322, 110, 40), ell(d, 790, 322, 110, 40)), shadow_at=(0, 10, 10, 0.2), depth=12)
    waves(img, 700, 14, PAL['golden'], 2.4, 1.1, shade=0.15, shade_colour=PAL['amber']); rnd = random.Random(2)
    for k in range(70):                                                                                             # tall grass
        x, y, hgt = rnd.uniform(70, 950), rnd.uniform(760, 960), rnd.uniform(90, 170); lean = rnd.uniform(-26, 26)
        shape(img, mix(PAL['golden'], PAL['amber'], rnd.uniform(0, 0.6)), lambda d: poly(d, [(x - 7, y), (x + lean, y - hgt), (x + 7, y)]), depth=2, shade=0.1)
def bamboo(img):
    sky_into(img, (232, 242, 204), (206, 228, 164)); glow(img, 512, 300, 500, PAL['ivory'], 0.5); rnd = random.Random(9)
    for x, wdt, back in sorted([(rnd.uniform(90, 930), rnd.uniform(26, 48), rnd.random() < 0.45) for _ in range(13)], key=lambda t: not t[2]):
        col = mix(GREEN, (232, 242, 204), 0.5) if back else rnd.choice([GREEN, LEAF, (150, 204, 104)])
        shape(img, col, lambda d: rr(d, x - wdt / 2, 70, x + wdt / 2, 960, wdt / 2), depth=wdt * 0.22, light=0.45, shade=0.3)
        for y in range(170 + int(x) % 60, 940, 150):
            ring, d = new_mask(1024, 1024); rr(d, x - wdt / 2 - 3, y, x + wdt / 2 + 3, y + 9, 4); img.alpha_composite(solid(ring, mix(col, SHADE, 0.3), 0.8))
        if not back:
            for y, side in [(260 + int(x) % 200, 1), (520 + int(x) % 160, -1)]:
                shape(img, mix(col, PAL['ivory'], 0.15), lambda d: poly(d, [(x, y), (x + side * 120, y - 50), (x + side * 150, y - 26), (x + side * 70, y + 6)]), depth=3)
def river(img):
    sky_into(img, mix(PAL['sky'], PAL['ivory'], 0.4), mix(PAL['sky'], PAL['ivory'], 0.8), 0.35); cloud(img, 250, 200, 0.55)
    waves(img, 400, 40, mix(GREEN, PAL['golden'], 0.22), 0.8, 0.8); waves(img, 500, 26, GREEN, 3.0, 1.0)
    shape(img, (120, 196, 190), lambda d: poly(d, [(560, 500), (700, 500), (760, 640), (600, 800), (640, 1040), (160, 1040), (300, 800), (520, 640)]), depth=18, light=0.5, shade=0.15)   # the slow river
    for y in (700, 840, 940):
        m, d = new_mask(1024, 1024); d.arc(P(330, y - 30, 560, y + 30), 200, 340, fill=255, width=6 * S); img.alpha_composite(solid(blur(m, 1), PAL['ivory'], 0.7))
    rnd = random.Random(5)
    for bx in [100, 150, 210, 780, 840, 900, 950, 260]:                                                             # reeds
        by = rnd.uniform(820, 960); hgt = rnd.uniform(220, 330)
        shape(img, LEAF, lambda d: rr(d, bx - 5, by - hgt, bx + 5, by, 5), depth=2); shape(img, PAL['wood'], lambda d: rr(d, bx - 13, by - hgt - 70, bx + 13, by - hgt + 20, 13), depth=5)
def outback(img):
    sky_into(img, mix(PAL['sky'], PAL['ivory'], 0.45), mix(PAL['peach'], PAL['ivory'], 0.5)); glow(img, 512, 380, 420, PAL['ivory'], 0.5)
    shape(img, mix(PAL['coral'], PAL['peach'], 0.15), lambda d: (rr(d, 250, 400, 790, 700, 110), ell(d, 520, 420, 250, 60)), shadow_at=(0, 10, 12, 0.2), depth=26, shade=0.35)   # the big rock
    for y, a, c, s in [(600, 14, mix(PAL['amber'], PAL['peach'], 0.3), 1.0), (720, 18, mix(PAL['coral'], PAL['amber'], 0.45), 2.6), (860, 14, mix(PAL['coral'], PAL['amber'], 0.2), 4.4)]: waves(img, y, a, c, s, 0.9, shade=0.15, shade_colour=PAL['coral'])
    rnd = random.Random(7)
    for k in range(9):
        x, y, r = rnd.uniform(90, 930), rnd.uniform(700, 930), rnd.uniform(22, 40); shape(img, mix(GREEN, PAL['golden'], 0.45), lambda d: (ell(d, x, y, r, r * 0.6), ell(d, x + r * 0.7, y + 4, r * 0.7, r * 0.45)), depth=5)
def arctic(img):
    sky_into(img, mix(PAL['lavender'], PAL['ivory'], 0.7), mix(PAL['sky'], PAL['ivory'], 0.8), 0.4); glow(img, 512, 260, 420, PAL['ivory'], 0.6)
    for i, y in enumerate(range(420, 960, 90)): waves(img, y, 8, mix((120, 200, 226), (86, 170, 214), i / 6), i * 2.1, 1.6, depth=8, light=0.4)
    for x, y, rx, ry in [(300, 520, 170, 40), (720, 600, 210, 50), (380, 740, 250, 62), (800, 860, 190, 50), (200, 900, 150, 40)]:   # floating ice
        shape(img, mix((150, 206, 232), PAL['ivory'], 0.2), lambda d: rr(d, x - rx, y, x + rx, y + ry * 1.3, ry * 0.6), depth=4, light=0.1, shade=0.1)
        shape(img, PAL['white'], lambda d: rr(d, x - rx, y - ry * 0.5, x + rx, y + ry * 0.7, ry * 0.6), depth=7, shade=0.22, shade_colour=mix(PAL['sky'], PAL['lavender'], 0.5))
def reef(img):
    sky_into(img, (150, 222, 232), (96, 190, 214), 1.0)
    for x in (200, 430, 700):                                                                                       # light from above
        ray, d = new_mask(1024, 1024); poly(d, [(x, 60), (x + 90, 60), (x + 260, 980), (x + 60, 980)]); img.alpha_composite(solid(blur(ray, 16), PAL['ivory'], 0.22))
    waves(img, 840, 18, SAND, 1.0, 1.2, shade=0.2, shade_colour=PAL['coral']); rnd = random.Random(11)
    def coral(x, y, col, hgt, n):
        def draw(d):
            for i in range(n):
                a = math.radians(-90 + (i - (n - 1) / 2) * 26); L = hgt * (1 - 0.18 * abs(i - (n - 1) / 2)); ex, ey = x + L * math.cos(a), y + L * math.sin(a)
                d.line(P(x, y, ex, ey), fill=255, width=int(34 * S)); ell(d, ex, ey, 26, 26)
            ell(d, x, y, 44, 30)
        shape(img, col, draw, shadow_at=(4, 6, 8, 0.2), depth=8)
    for x, col, hgt, n in [(190, PAL['coral'], 260, 4), (390, PAL['lavender'], 190, 3), (560, PAL['peach'], 300, 5), (760, PAL['golden'], 210, 3), (890, (240, 150, 170), 250, 4)]: coral(x, 870 + rnd.uniform(-10, 20), col, hgt, n)
    for k in range(16):
        x, y, r = rnd.uniform(100, 920), rnd.uniform(120, 620), rnd.uniform(8, 20); m, d = new_mask(1024, 1024); ell(d, x, y, r, r); ell(d, x, y, r - 3, r - 3, 0); img.alpha_composite(solid(m, PAL['ivory'], 0.8))
PLACES = dict(snow=snow, desert=desert, jungle=jungle, ocean=ocean, savanna=savanna, bamboo=bamboo, river=river, outback=outback, arctic=arctic, reef=reef)

def suitcase_draw(img, cx, cy, k=1.0, colour=None, shadow_on=None):
    colour = colour or PAL['coral']; w2, h2 = 150 * k, 190 * k
    shape(img, PAL['wood'], lambda d: (rr(d, cx - 60 * k, cy - h2 - 62 * k, cx + 60 * k, cy - h2 + 20 * k, 26 * k), rr(d, cx - 36 * k, cy - h2 - 38 * k, cx + 36 * k, cy - h2 + 20 * k, 12 * k, 0)), depth=max(2, 5 * k))   # handle
    shape(img, colour, lambda d: rr(d, cx - w2, cy - h2, cx + w2, cy + h2, 40 * k), shadow_at=shadow_on, depth=max(3, 14 * k))
    for x in (cx - 78 * k, cx + 78 * k): shape(img, mix(colour, PAL['ivory'], 0.55), lambda d: rr(d, x - 15 * k, cy - h2, x + 15 * k, cy + h2, 6 * k), depth=max(2, 4 * k), light=0.2, shade=0.2)
    shape(img, PAL['golden'], lambda d: rr(d, cx - 34 * k, cy - 26 * k, cx + 34 * k, cy + 26 * k, 12 * k), depth=max(2, 5 * k), shade_colour=PAL['coral'])
    for x in (cx - 92 * k, cx + 92 * k): shape(img, mix(PAL['lavender'], PAL['purple'], 0.3), lambda d: ell(d, x, cy + h2 + 14 * k, 24 * k, 24 * k), depth=max(2, 5 * k))
def world_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['cream'], PAL['ivory'], 0.3)), (0.62, mix(PAL['cream'], PAL['peach'], 0.25)), (1, mix(PAL['cream'], PAL['peach'], 0.5))])
    shape(img, PAL['wood'], lambda d: rr(d, 40, 40, 984, 840, 40), shadow_at=(0, 10, 14, 0.22), depth=10)          # the big wall map, shapes only
    mp, d = new_mask(w, h); rr(d, 66, 66, 958, 814, 24); sea = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.35)), (1, mix(PAL['sky'], PAL['ivory'], 0.6))]); sea.putalpha(mp); img.alpha_composite(sea)
    rnd = random.Random(21); land = Image.new('RGBA', img.size)
    for cx, cy, r in [(210, 230, 110), (300, 520, 90), (540, 170, 70), (760, 240, 150), (820, 560, 80), (560, 640, 60), (150, 700, 50)]:
        pts = [(cx + r * (0.75 + 0.35 * math.sin(3 * a + rnd.uniform(0, 6)) * 0.6 + rnd.uniform(-0.08, 0.08)) * math.cos(a) * 1.25, cy + r * (0.75 + 0.3 * math.sin(2 * a + rnd.uniform(0, 6)) * 0.6) * math.sin(a)) for a in np.linspace(0, 6.28, 40)]
        shape(land, mix(rnd.choice([GREEN, SAND, PAL['peach'], (176, 214, 150)]), PAL['ivory'], 0.35), lambda d: poly(d, pts), depth=10, light=0.3, shade=0.18)
    land.putalpha(ImageChops.multiply(land.getchannel('A'), mp)); img.alpha_composite(land)
    shape(img, PAL['cream'], lambda d: ell(d, 512, 470, 258, 258), shadow_at=(0, 8, 12, 0.22), depth=12)           # the plain round frame for the place picture
    m, d = new_mask(w, h); ell(d, 512, 470, 222, 222); img.alpha_composite(solid(m, mix(PAL['cream'], PAL['ivory'], 0.55)))
    lip = ImageChops.subtract(m, ImageChops.offset(m, 0, 12 * S)); img.alpha_composite(solid(blur(lip, 6), SHADE, 0.16))
    floor = vgrad(w, h, [(0, mix(PAL['cream'], PAL['peach'], 0.45)), (1, mix(PAL['cream'], PAL['peach'], 0.6))]); m, d = new_mask(w, h); d.rectangle(P(0, 900, w, h), fill=255); floor.putalpha(m); img.alpha_composite(floor)
    pat, d = new_mask(w, h)                                                                                        # suitcase-patterned floor, tone on tone
    for j, y in enumerate(range(960, h, 110)):
        for x in range(40 + (j % 2) * 70, w, 140): rr(d, x, y, x + 56, y + 40, 9); rr(d, x + 18, y - 12, x + 38, y + 4, 5); rr(d, x + 23, y - 7, x + 33, y + 4, 2, 0)
    img.alpha_composite(solid(blur(pat, 0.5), mix(PAL['coral'], PAL['peach'], 0.5), 0.30))
    shape(img, mix(PAL['wood'], PAL['cream'], 0.3), lambda d: d.rectangle(P(0, 878, w, 912), fill=255), shadow_at=(0, 8, 10, 0.18), depth=6); B.finish(img, w, h, 'world_bg')
def cover_world():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.7, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); glow(img, 512, 440, 620, PAL['ivory'], 0.55)
    cloud(img, 150, 170, 0.6, 0.9); cloud(img, 880, 130, 0.55, 0.9); waves(img, 800, 22, mix(GREEN, PAL['ivory'], 0.25), 1.0, 0.8); waves(img, 880, 14, GREEN, 3.0, 1.1)
    shape(img, PAL['wood'], lambda d: (rr(d, 400, 800, 624, 846, 20), rr(d, 494, 730, 530, 820, 10)), shadow_at=(0, 10, 12, 0.25), depth=8)                # globe stand
    gm = shape(img, SEA, lambda d: ell(d, 512, 470, 290, 290), shadow_at=(0, 16, 18, 0.25), depth=40, light=0.5, shade=0.35)
    land = Image.new('RGBA', img.size); rnd = random.Random(3)
    for cx, cy, r in [(400, 360, 120), (600, 300, 80), (640, 540, 130), (380, 600, 70), (520, 690, 50)]:
        pts = [(cx + r * (0.8 + 0.25 * math.sin(3 * a + rnd.uniform(0, 6))) * math.cos(a), cy + r * (0.8 + 0.25 * math.sin(2 * a + rnd.uniform(0, 6))) * math.sin(a)) for a in np.linspace(0, 6.28, 40)]
        shape(land, GREEN, lambda d: poly(d, pts), depth=12, light=0.35, shade=0.25)
    land.putalpha(ImageChops.multiply(land.getchannel('A'), gm)); img.alpha_composite(land)
    hl, d = new_mask(w, h); ell(d, 400, 330, 90, 60); img.alpha_composite(solid(blur(hl, 26), PAL['ivory'], 0.5))
    orbit, d = new_mask(w, h)
    for a in np.linspace(200, 330, 15): ell(d, 512 + 400 * math.cos(math.radians(a)), 470 + 150 * math.sin(math.radians(a)) - 220, 7, 7)
    img.alpha_composite(solid(orbit, PAL['golden'], 0.9))
    plane = cut_out('Objects/obj_aeroplane.png', 170).rotate(8, resample=Image.BICUBIC, expand=True); img.alpha_composite(plane, P(690, 130))              # the tiny aeroplane circling
    place(img, cut_out('Characters/panda_wave.png', 330), 190, 940); place(img, cut_out('Objects/obj_alligator.png', 210), 800, 940)
    for x, y, r in [(520, 90, 18), (120, 420, 13), (930, 470, 14)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_aroundTheWorld')
def obj_panda():
    img = mint_canvas(); c = cut_out('Characters/panda_front.png', 800); img.alpha_composite(c, (round(512 * S - c.width / 2), round(112 * S))); B.finish(img, 1024, 1024, 'obj_panda')

# ---------- Miniature Airport ----------
def tower(img, x, base, k=1.0):
    shape(img, PAL['cream'], lambda d: poly(d, [(x - 34 * k, base), (x - 24 * k, base - 230 * k), (x + 24 * k, base - 230 * k), (x + 34 * k, base)]), shadow_at=(4, 6, 8, 0.2), depth=max(3, 8 * k))
    shape(img, mix(PAL['sky'], PAL['ivory'], 0.2), lambda d: poly(d, [(x - 70 * k, base - 300 * k), (x + 70 * k, base - 300 * k), (x + 52 * k, base - 228 * k), (x - 52 * k, base - 228 * k)]), depth=max(3, 7 * k), light=0.6)
    shape(img, PAL['coral'], lambda d: (rr(d, x - 80 * k, base - 322 * k, x + 80 * k, base - 296 * k, 10 * k), rr(d, x - 4 * k, base - 380 * k, x + 4 * k, base - 320 * k, 3 * k), ell(d, x, base - 384 * k, 10 * k, 10 * k)), depth=max(2, 5 * k))
def tarmac(img, w, h, y0, y1=None):
    y1 = h if y1 is None else y1; m, d = new_mask(w, h); d.rectangle(P(0, y0, w, y1), fill=255)
    f = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['ivory'], 0.55)), (y0 / h, mix(PAL['lavender'], PAL['ivory'], 0.62)), (1, mix(PAL['lavender'], PAL['ivory'], 0.48))]); f.putalpha(m); img.alpha_composite(f)
def airport_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.2, mix(PAL['sky'], PAL['ivory'], 0.75)), (1, PAL['ivory'])])
    cloud(img, 420, 110, 0.6, 0.95); cloud(img, 760, 190, 0.5, 0.9); waves(img, 262, 10, mix(GREEN, PAL['ivory'], 0.3), 1.0, 0.8, depth=10)
    tarmac(img, w, h, 296); tower(img, 150, 300, 0.74)
    shape(img, PAL['cream'], lambda d: rr(d, 880, 110, 890, 300, 4), depth=3)                                       # windsock
    for i, c in enumerate([PAL['coral'], PAL['ivory'], PAL['coral'], PAL['ivory']]): shape(img, c, lambda d: poly(d, [(888 + i * 26, 116 + i * 3), (914 + i * 26, 120 + i * 3), (914 + i * 26, 152 - i * 3), (888 + i * 26, 158 - i * 3)]), depth=3)
    dash, d = new_mask(w, h)
    for x in range(40, w, 150): rr(d, x, 318, x + 80, 330, 5)
    img.alpha_composite(solid(dash, PAL['ivory'], 0.8))
    strip = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['ivory'], 0.38)), (1, mix(PAL['lavender'], PAL['ivory'], 0.44))]); m, d = new_mask(w, h); d.rectangle(P(0, 960, w, h), fill=255); strip.putalpha(m); img.alpha_composite(strip)   # tray strip
    line, d = new_mask(w, h); d.rectangle(P(0, 952, w, 964), fill=255); img.alpha_composite(solid(line, PAL['golden'], 0.85)); B.finish(img, w, h, 'airport_bg')
def bus(img, x, y, k=1.0):
    shape(img, PAL['golden'], lambda d: rr(d, x, y - 150 * k, x + 330 * k, y, 36 * k), depth=max(3, 12 * k), shade_colour=PAL['coral'])
    for i in range(3): shape(img, mix(PAL['sky'], PAL['ivory'], 0.3), lambda d: rr(d, x + (24 + i * 98) * k, y - 126 * k, x + (104 + i * 98) * k, y - 66 * k, 12 * k), depth=max(2, 4 * k), light=0.6)
    for wx in (x + 76 * k, x + 254 * k): shape(img, mix(PAL['lavender'], PAL['purple'], 0.35), lambda d: ell(d, wx, y, 34 * k, 34 * k), depth=max(2, 7 * k)); shape(img, PAL['cream'], lambda d: ell(d, wx, y, 13 * k, 13 * k), depth=2)
def airport_gate():
    img = mint_canvas()
    shape(img, PAL['cream'], lambda d: rr(d, 80, 250, 620, 880, 36), depth=14); shape(img, PAL['coral'], lambda d: rr(d, 60, 214, 640, 286, 26), depth=9)   # the gate building
    shape(img, mix(PAL['sky'], PAL['ivory'], 0.25), lambda d: rr(d, 120, 330, 330, 520, 18), depth=6, light=0.6)
    shape(img, mix(PAL['lavender'], PAL['purple'], 0.2), lambda d: arch(d, 410, 400, 560, 640), depth=7)                                                # the door at the top of the steps
    for i in range(6): shape(img, mix(PAL['lavender'], PAL['ivory'], 0.25 + i * 0.05), lambda d: rr(d, 392 + i * 44, 640 + i * 40, 640 + i * 44, 690 + i * 40, 8), depth=5)   # boarding steps
    m, d = new_mask(1024, 1024); d.line(P(400, 560, 640, 780), fill=255, width=10 * S); d.line(P(640, 780, 640, 880), fill=255, width=10 * S); img.alpha_composite(toy(m, PAL['golden'], depth=2))
    bus(img, 640, 900, 1.0); B.finish(img, 1024, 1024, 'airport_gate')
def airport_runway():
    img = mint_canvas()
    shape(img, mix(PAL['lavender'], PAL['ivory'], 0.30), lambda d: poly(d, [(250, 640), (774, 640), (964, 940), (60, 940)]), depth=12, light=0.4, shade=0.2)
    dash, d = new_mask(1024, 1024)
    for y0, y1, wd in [(660, 700, 12), (730, 790, 18), (830, 910, 26)]: poly(d, [(512 - wd, y0), (512 + wd, y0), (512 + wd * 1.25, y1), (512 - wd * 1.25, y1)])
    img.alpha_composite(solid(dash, PAL['ivory'], 0.95))
    for x, y in [(210, 760), (150, 880), (814, 760), (874, 880)]: shape(img, PAL['golden'], lambda d: ell(d, x, y, 16, 12), depth=4, shade_colour=PAL['coral'])   # runway lights
    plane = cut_out('Objects/obj_aeroplane.png', 330).rotate(-7, resample=Image.BICUBIC, expand=True); img.alpha_composite(plane, (round(512 * S - plane.width / 2), round(170 * S)))
    B.finish(img, 1024, 1024, 'airport_runway')
def airport_belt():
    img = mint_canvas(); shape(img, mix(PAL['lavender'], PAL['purple'], 0.3), lambda d: rr(d, 90, 700, 934, 840, 70), depth=14)
    shape(img, mix(PAL['lavender'], PAL['ivory'], 0.45), lambda d: rr(d, 120, 716, 904, 780, 30), depth=6, light=0.3)
    for x in range(190, 880, 130): shape(img, PAL['cream'], lambda d: ell(d, x, 800, 22, 22), depth=5)
    suitcase_draw(img, 512, 470, 1.25); B.finish(img, 1024, 1024, 'airport_belt')
def plane_button(name, angle, up):
    img = mint_canvas()                                   # one connected subject: the pipeline drops small loose pieces
    plane = cut_out('Objects/obj_aeroplane.png', 430).rotate(angle, resample=Image.BICUBIC, expand=True); img.alpha_composite(plane, (round(560 * S - plane.width / 2), round((430 if up else 520) * S - plane.height / 2)))
    B.finish(img, 1024, 1024, name)
def airport_wave():
    img = mint_canvas(); skin = mix(PAL['peach'], PAL['ivory'], 0.25); hand = Image.new('RGBA', img.size)
    def draw(d):
        rr(d, 360, 430, 690, 800, 120)
        for i, (x, top) in enumerate([(372, 250), (456, 190), (540, 180), (622, 230)]): rr(d, x, top, x + 70, 560, 35)
        poly(d, [(380, 600), (250, 470), (290, 420), (330, 430), (440, 560)]); ell(d, 286, 452, 40, 40); rr(d, 430, 760, 620, 900, 40)
    shape(hand, skin, draw, depth=16, shade=0.3, shade_colour=PAL['coral']); img.alpha_composite(hand.rotate(-14, resample=Image.BICUBIC, center=P(525, 800)))
    B.finish(img, 1024, 1024, 'airport_wave')
def obj_suitcase(): img = mint_canvas(); suitcase_draw(img, 512, 540, 1.8); B.finish(img, 1024, 1024, 'obj_suitcase')
def obj_backpack():
    img = mint_canvas(); col = PAL['turquoise']
    shape(img, mix(col, SHADE, 0.25), lambda d: (rr(d, 250, 330, 330, 800, 40), rr(d, 694, 330, 774, 800, 40)), depth=8)                              # straps
    shape(img, PAL['wood'], lambda d: (rr(d, 440, 130, 584, 280, 60), rr(d, 472, 164, 552, 280, 30, 0)), depth=6)
    shape(img, col, lambda d: rr(d, 290, 220, 734, 900, 150), depth=30, shade=0.3)
    shape(img, mix(col, PAL['ivory'], 0.3), lambda d: rr(d, 350, 560, 674, 840, 60), shadow_at=(0, 6, 8, 0.2), depth=12)
    m, d = new_mask(1024, 1024); d.arc(P(330, 250, 694, 560), 180, 360, fill=255, width=12 * S); img.alpha_composite(toy(m, PAL['cream'], depth=2))
    shape(img, PAL['golden'], lambda d: rr(d, 480, 640, 544, 700, 16), depth=5, shade_colour=PAL['coral']); B.finish(img, 1024, 1024, 'obj_backpack')
def obj_ticket():
    img = mint_canvas(); t = Image.new('RGBA', img.size)
    def body(d): rr(d, 150, 330, 874, 700, 46); ell(d, 640, 330, 34, 34, 0); ell(d, 640, 700, 34, 34, 0)
    shape(t, PAL['cream'], body, depth=10, shade=0.25, shade_colour=PAL['peach'])
    shape(t, PAL['coral'], lambda d: rr(d, 150, 330, 240, 700, 40), depth=6); dots, d = new_mask(1024, 1024)
    for y in range(380, 680, 44): ell(d, 640, y, 7, 7)
    t.alpha_composite(solid(dots, PAL['peach'], 0.9))
    star = [(430 + r * math.cos(math.radians(-90 + i * 36)), 515 + r * math.sin(math.radians(-90 + i * 36))) for i, r in zip(range(10), [110, 46] * 5)]
    shape(t, PAL['golden'], lambda d: poly(d, star), depth=6, shade_colour=PAL['coral']); shape(t, PAL['turquoise'], lambda d: ell(d, 760, 515, 54, 54), depth=6)   # a star and a dot: no words
    img.alpha_composite(t.rotate(8, resample=Image.BICUBIC, center=P(512, 515))); B.finish(img, 1024, 1024, 'obj_ticket')
def cover_airport():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.6, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); glow(img, 520, 380, 600, PAL['ivory'], 0.55)
    cloud(img, 330, 170, 0.7, 0.95); cloud(img, 820, 250, 0.55, 0.9); waves(img, 610, 14, mix(GREEN, PAL['ivory'], 0.3), 1.0, 0.8, depth=10); tarmac(img, w, h, 660)
    dash, d = new_mask(w, h)
    for x in range(30, w, 170): rr(d, x, 700, x + 90, 714, 6)
    img.alpha_composite(solid(dash, PAL['ivory'], 0.85)); tower(img, 150, 680, 1.15)
    place(img, cut_out('Objects/obj_aeroplane.png', 430), 590, 900, shade=0.26)                                     # the approved aeroplane
    shape(img, PAL['wood'], lambda d: rr(d, 60, 900, 330, 930, 12), shadow_at=(0, 8, 10, 0.25), depth=6)           # the suitcase trolley
    for x in (100, 290): shape(img, mix(PAL['lavender'], PAL['purple'], 0.35), lambda d: ell(d, x, 944, 22, 22), depth=5)
    suitcase_draw(img, 140, 810, 0.42, PAL['coral']); suitcase_draw(img, 250, 822, 0.36, PAL['turquoise'])
    for x, y, r in [(560, 90, 18), (930, 520, 13), (60, 430, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_miniatureAirport')

# name → (game, what it is made from); the record of this batch
FILES = {'cover_aroundTheWorld': ('aroundTheWorld', 'globe and meadow drawn in the script; approved `panda_wave`, `obj_alligator`, `obj_aeroplane`. The brief asks for a penguin, kangaroo and giraffe: not available yet, so approved characters stand in'),
         'world_bg': ('aroundTheWorld', 'drawn entirely in the script (wall map of abstract land shapes, round frame, suitcase-pattern floor)'),
         **{f'world_{k}': ('aroundTheWorld', 'drawn entirely in the script as a framed place picture on flat mint') for k in PLACES},
         'obj_panda': ('aroundTheWorld', 'the approved `panda_front` pose placed on flat mint, unchanged'),
         'cover_miniatureAirport': ('miniatureAirport', 'airport drawn in the script; the approved `obj_aeroplane`'), 'airport_bg': ('miniatureAirport', 'drawn entirely in the script'),
         'airport_gate': ('miniatureAirport', 'drawn entirely in the script on flat mint'), 'airport_runway': ('miniatureAirport', 'runway drawn in the script; the approved `obj_aeroplane`'),
         'airport_belt': ('miniatureAirport', 'drawn entirely in the script on flat mint'), 'airport_go': ('miniatureAirport', 'the approved `obj_aeroplane`, tilted up, on flat mint'),
         'airport_landing': ('miniatureAirport', 'the approved `obj_aeroplane`, tilted down, on flat mint'), 'airport_wave': ('miniatureAirport', 'drawn entirely in the script on flat mint'),
         'obj_suitcase': ('miniatureAirport', 'drawn entirely in the script on flat mint'), 'obj_backpack': ('miniatureAirport', 'drawn entirely in the script on flat mint'), 'obj_ticket': ('miniatureAirport', 'drawn entirely in the script on flat mint')}
def contact_sheet():
    names = list(FILES); cols = 7; cell = 300; rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 30) + 480), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 2 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch2.py - mint backdrops are cut out by the app pipeline', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(B.OUT, n + '.png')).convert('RGB'); im.thumbnail((cell - 16, cell - 16)); x, y = 12 + (i % cols) * cell, 40 + (i // cols) * (cell + 30)
        sheet.paste(im, (x + (cell - 16 - im.width) // 2, y)); d.text((x, y + cell - 12), n, fill=PAL['purple'])
    y = 40 + rows * (cell + 30) + 10; x = 12
    for bgname, share in (('world_bg', 0.5), ('airport_bg', 0.64)):
        bg = Image.open(os.path.join(B.OUT, bgname + '.png')).convert('RGB')
        for W, H, t, b, s_ in ((393, 852, 59, 34, 0), (852, 393, 0, 21, 59), (1366, 1024, 24, 20, 0)):
            im = B.in_window(bg, W, H, t, b, s_, share, 3); im.thumbnail((440, 440)); sheet.paste(im, (x, y)); x += im.width + 12
        x += 24
    sheet.save(os.path.join(B.OUT, 'contact_sheet.png'), optimize=True); print('wrote contact_sheet', sheet.size)

if __name__ == '__main__':
    for k, f in PLACES.items(): tile('world_' + k, f)
    for f in (world_bg, cover_world, obj_panda, airport_bg, airport_gate, airport_runway, airport_belt, lambda: plane_button('airport_go', 16, True), lambda: plane_button('airport_landing', -14, False),
              airport_wave, obj_suitcase, obj_backpack, obj_ticket, cover_airport, contact_sheet): f()

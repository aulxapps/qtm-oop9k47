#!/usr/bin/env python3
"""Artwork batch 8: the nine space pictures of Discover the Universe and the ten plant pictures of From Seed to
Flower, as CANDIDATES (briefs in art/specs/<id>-art.md). Drawn here with Pillow/numpy in the approved palette; no
generation service, no downloads, no third-party art, no text. Each is ONE connected subject on flat mint #8ED5A8,
with no shadow or glow on the backdrop and no colour close to mint (the pipeline cuts it out). The four growth
stages share one mound of soil, so the plant is seen to grow. Writes art/review/batch8/<name>.png only.
Usage: python3 scripts/compose_art_batch8.py"""
import os, sys, math
from PIL import Image, ImageDraw, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch7 as B7
from compose_art_batch1 import PAL, S, P, mix, blur, new_mask, solid, toy, shape, ell, rr, poly, SHADE
from compose_art_batch2 import mint_canvas, GREEN, LEAF, SAND
OUT = os.path.join(B.ROOT, 'art/review/batch8'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); INK = mix(SHADE, PAL['purple'], 0.3); SOIL = B7.SOIL
def layer(): return Image.new('RGBA', (1024 * S, 1024 * S))
def done(L, name):
    img = mint_canvas(); img.alpha_composite(L); B.OUT = OUT; B.finish(img, 1024, 1024, name)
def clipped(L, colour, draw, clip, **kw):
    m, d = new_mask(1024, 1024); draw(d); L.alpha_composite(toy(ImageChops.multiply(m, clip), colour, **kw))
def face(L, cx, cy, k):
    """Eyes, a smile and cheeks in soft purple and peach: never black."""
    for ex in (cx - 46 * k, cx + 46 * k): shape(L, INK, lambda d: ell(d, ex, cy, 13 * k, 15 * k), depth=2, light=0.6)
    m, d = new_mask(1024, 1024); d.arc(P(cx - 34 * k, cy, cx + 34 * k, cy + 58 * k), 20, 160, fill=255, width=int(9 * k * S)); L.alpha_composite(solid(m, INK, 0.95))
    for ex in (cx - 82 * k, cx + 82 * k): shape(L, PAL['peach'], lambda d: ell(d, ex, cy + 36 * k, 17 * k, 11 * k), depth=2, shade=0.0)

# ---------- Discover the Universe ----------
def sun(name, pointed):
    L = layer(); cx = cy = 512; ray = mix(PAL['golden'], PAL['amber'], 0.45)
    for a in range(0, 360, 30):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        if pointed: pts = [(cx + 240 * math.cos(math.radians(a + d)), cy + 240 * math.sin(math.radians(a + d))) for d in (-10, 10)] + [(cx + 440 * c, cy + 440 * s)]; shape(L, ray, lambda d: poly(d, pts), depth=8, shade=0.15)
        else: shape(L, ray, lambda d: ell(d, cx + 330 * c, cy + 330 * s, 62, 62), depth=14, shade=0.2)
    shape(L, PAL['golden'], lambda d: ell(d, cx, cy, 290, 290), depth=44, shade=0.25, shade_colour=PAL['amber']); face(L, cx, cy - 20, 2.6); done(L, name)
def moon():
    L = layer(); m, d = new_mask(1024, 1024); ell(d, 500, 512, 440, 440); ell(d, 500 + 236, 512 - 96, 330, 330, 0)        # a plump crescent
    L.alpha_composite(toy(m, PAL['cream'], depth=50, shade=0.3, shade_colour=PAL['golden'])); done(L, 'universe_moon')
def earth():
    L = layer(); disc, d = new_mask(1024, 1024); ell(d, 512, 512, 420, 420); L.alpha_composite(toy(disc, (92, 164, 232), depth=60, shade=0.3))
    clipped(L, GREEN, lambda d: (ell(d, 360, 380, 170, 130), ell(d, 300, 520, 110, 150), ell(d, 690, 650, 190, 130), ell(d, 760, 520, 90, 120), ell(d, 560, 900, 150, 70)), disc, depth=12, shade=0.2, shade_colour=LEAF)
    clipped(L, PAL['white'], lambda d: (rr(d, 420, 250, 800, 300, 25), rr(d, 150, 640, 470, 690, 25), rr(d, 560, 430, 900, 474, 22), rr(d, 300, 800, 620, 840, 20)), disc, depth=8, shade=0.12, shade_colour=PAL['lavender'])
    done(L, 'universe_earth')
def star(): L = layer(); B7.star(L, 512, 548, 450); done(L, 'universe_star')
def rocket(): L = layer(); B7.rocket(L, 512, 470, 2.5, tilt=0); done(L, 'universe_rocket')
def saturn(): L = layer(); B7.planet(L, 512, 512, 235); done(L, 'universe_saturn')
def comet():
    L = layer(); hx, hy = 700, 330
    for (tx, ty), wdt, c in (((120, 700), 120, mix(PAL['lavender'], PAL['ivory'], 0.25)), ((330, 930), 120, mix(PAL['turquoise'], PAL['ivory'], 0.2)), ((150, 890), 150, BLUE)):
        dx, dy = tx - hx, ty - hy; n = math.hypot(dx, dy); nx, ny = -dy / n * wdt, dx / n * wdt
        shape(L, c, lambda d: poly(d, [(hx + nx, hy + ny), (tx, ty), (hx - nx, hy - ny)]), depth=16, shade=0.2)
    shape(L, PAL['cream'], lambda d: ell(d, hx, hy, 190, 190), depth=36, shade=0.3, shade_colour=PAL['golden']); done(L, 'universe_comet')
def astronaut():
    L = layer(); suit = PAL['ivory']; kw = dict(shade=0.3, shade_colour=PAL['lavender'])
    shape(L, suit, lambda d: (rr(d, 400, 700, 492, 900, 36), rr(d, 532, 700, 624, 900, 36)), depth=14, **kw)
    shape(L, PAL['turquoise'], lambda d: (rr(d, 380, 852, 498, 936, 34), rr(d, 526, 852, 644, 936, 34)), depth=12)
    m, d = new_mask(1024, 1024); rr(d, 286, 470, 380, 700, 44); d.line([P(640, 500), P(800, 330)], fill=255, width=92 * S); ell(d, 800, 330, 46, 46); L.alpha_composite(toy(m, suit, depth=14, **kw))   # one arm down, one arm up and out: waving
    shape(L, PAL['turquoise'], lambda d: (ell(d, 333, 700, 54, 54), ell(d, 820, 308, 58, 58)), depth=14)
    shape(L, suit, lambda d: rr(d, 356, 430, 668, 770, 80), depth=26, **kw)
    shape(L, PAL['coral'], lambda d: rr(d, 446, 560, 578, 650, 20), depth=7); shape(L, PAL['golden'], lambda d: ell(d, 482, 605, 18, 18), depth=4); shape(L, PAL['turquoise'], lambda d: ell(d, 542, 605, 18, 18), depth=4)
    shape(L, suit, lambda d: ell(d, 512, 300, 216, 204), depth=34, **kw)
    shape(L, mix(BLUE, PAL['ivory'], 0.45), lambda d: rr(d, 366, 196, 658, 404, 96), depth=12, light=0.6, shade=0.25); face(L, 512, 280, 1.5); done(L, 'universe_astronaut')
def telescope(): L = layer(); B7.telescope(L, 512, 936, 1.25); done(L, 'universe_telescope')

# ---------- From Seed to Flower ----------
def mound(L, colour=SOIL):
    shape(L, colour, lambda d: d.pieslice(P(62, 590, 962, 1250), 180, 360, fill=255), depth=30, shade=0.25)           # one big mound, the same in every stage
def stalk(L, pts, wdt=52):
    m, d = new_mask(1024, 1024); d.line([P(*p) for p in pts], fill=255, width=wdt * S, joint='curve')
    for p in pts: ell(d, p[0], p[1], wdt / 2, wdt / 2)
    L.alpha_composite(toy(m, LEAF, depth=12, shade=0.2))
def leaf(L, x, y, deg, length, wide=None):
    """A plump leaf growing from (x, y) in direction deg (0 = right, 90 = down)."""
    wide = wide or length * 0.55; c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    pts = [(x + c * length * (0.5 + 0.5 * math.cos(t)) - s * wide * 0.5 * math.sin(t), y + s * length * (0.5 + 0.5 * math.cos(t)) + c * wide * 0.5 * math.sin(t)) for t in [i * math.pi / 18 for i in range(36)]]
    shape(L, GREEN, lambda d: poly(d, pts), depth=14, shade=0.25, shade_colour=LEAF)
def bloom(L, cx, cy, k):
    for a in range(0, 360, 60): shape(L, PAL['coral'], lambda d: ell(d, cx + 96 * k * math.cos(math.radians(a)), cy + 96 * k * math.sin(math.radians(a)), 76 * k, 76 * k), depth=max(4, 16 * k), shade=0.25)
    shape(L, PAL['golden'], lambda d: ell(d, cx, cy, 70 * k, 70 * k), depth=max(4, 16 * k), shade=0.25, shade_colour=PAL['amber'])
def closed_bud(L, cx, cy, k=1.0):
    shape(L, PAL['peach'], lambda d: ell(d, cx, cy, 74 * k, 100 * k), depth=16 * k, shade_colour=PAL['coral']); shape(L, LEAF, lambda d: ell(d, cx, cy + 74 * k, 70 * k, 36 * k), depth=6, shade=0.2)
def seed():
    L = layer(); mound(L); shape(L, mix(PAL['wood'], PAL['cream'], 0.4), lambda d: ell(d, 512, 580, 70, 44), depth=10, shade=0.3); done(L, 'seed_seed')
def sprout():
    L = layer(); stalk(L, [(512, 620), (512, 450)]); leaf(L, 512, 470, -40, 230); leaf(L, 512, 470, 220, 230); mound(L); done(L, 'seed_sprout')
def tall(L, top):
    stalk(L, [(512, 620), (512, top)]); leaf(L, 512, 520, -32, 250); leaf(L, 512, 520, 212, 250); leaf(L, 512, 390, -18, 200); leaf(L, 512, 390, 198, 200)
def bud():
    L = layer(); tall(L, 300); closed_bud(L, 512, 232); mound(L); done(L, 'seed_bud')
def flower():
    L = layer(); tall(L, 300); bloom(L, 512, 222, 1.0); mound(L); done(L, 'seed_flower')
def thirsty():
    L = layer(); stalk(L, [(512, 620), (512, 430), (560, 320), (660, 270), (740, 300)], 64); leaf(L, 512, 520, 195, 250); leaf(L, 512, 540, -5, 110)   # limp leaves, the head nods to the right
    bloom(L, 770, 420, 0.9); mound(L, mix(SAND, PAL['wood'], 0.25))
    m, d = new_mask(1024, 1024)                                                                                       # dry cracks in the pale soil
    for pts in ([(250, 760), (300, 820), (270, 880)], [(520, 700), (490, 770), (540, 850)], [(760, 770), (720, 830), (770, 890)], [(390, 740), (420, 800)], [(640, 730), (630, 800)]): d.line([P(*p) for p in pts], fill=255, width=9 * S, joint='curve')
    L.alpha_composite(solid(blur(m, 0.6), PAL['wood'], 0.8)); done(L, 'seed_thirsty')
def shade():
    L = layer(); stalk(L, [(512, 440), (530, 330), (590, 230), (670, 170)], 40); leaf(L, 524, 360, 200, 170); leaf(L, 560, 280, -20, 160); closed_bud(L, 700, 140, 0.7)
    B7.pot(L, 512, 930, 2.6); L.alpha_composite(solid(L.getchannel('A'), PAL['lavender'], 0.42)); done(L, 'seed_shade')   # the whole plant sits in a lavender shadow
def pot(): L = layer(); B7.pot(L, 512, 940, 2.9); done(L, 'seed_pot')
def water():
    L = layer(); can = PAL['turquoise']
    m, d = new_mask(1024, 1024); d.arc(P(500, 370, 920, 870), -97, 97, fill=255, width=64 * S); L.alpha_composite(toy(m, PAL['golden'], depth=12, shade=0.25, shade_colour=PAL['amber']))   # the handle
    for x, y in ((150, 440), (128, 524), (114, 608), (106, 692), (102, 776)): shape(L, BLUE, lambda d: ell(d, x, y, 50, 50), depth=14, light=0.6, shade=0.2)                                 # the water, bead after bead
    shape(L, can, lambda d: poly(d, [(350, 540), (350, 740), (150, 410), (236, 350)]), depth=16); shape(L, PAL['golden'], lambda d: ell(d, 190, 372, 78, 52), depth=12, shade=0.25, shade_colour=PAL['amber'])
    shape(L, can, lambda d: rr(d, 330, 330, 720, 930, 70), depth=40); shape(L, mix(can, PAL['ivory'], 0.35), lambda d: rr(d, 306, 296, 744, 380, 36), depth=14); done(L, 'seed_water')
def bee():
    L = layer(); wing = mix(PAL['sky'], PAL['ivory'], 0.55)
    shape(L, wing, lambda d: (ell(d, 540, 300, 120, 180), ell(d, 700, 320, 110, 160)), depth=18, shade=0.2, shade_colour=PAL['lavender'])
    m, d = new_mask(1024, 1024); d.line([P(330, 340), P(296, 200)], fill=255, width=16 * S); d.line([P(420, 300), P(436, 170)], fill=255, width=16 * S); ell(d, 296, 196, 28, 28); ell(d, 436, 166, 28, 28); L.alpha_composite(toy(m, INK, depth=4, shade=0.1))
    shape(L, INK, lambda d: poly(d, [(820, 520), (930, 580), (820, 640)]), depth=8)                                   # a tiny rounded sting, more tail than point
    body, d = new_mask(1024, 1024); ell(d, 512, 580, 340, 300); L.alpha_composite(toy(body, PAL['golden'], depth=50, shade=0.25, shade_colour=PAL['amber']))
    clipped(L, INK, lambda d: (d.rectangle(P(560, 200, 640, 900), fill=255), d.rectangle(P(710, 200, 780, 900), fill=255)), body, depth=10, light=0.3, shade=0.1)
    face(L, 370, 540, 1.7); done(L, 'seed_bee')

D = 'drawn entirely in the script'
FILES = {'universe_sun': ('discoverUniverse', D), 'universe_moon': ('discoverUniverse', D), 'universe_earth': ('discoverUniverse', D), 'universe_star': ('discoverUniverse', D), 'universe_rocket': ('discoverUniverse', D),
         'universe_saturn': ('discoverUniverse', D), 'universe_comet': ('discoverUniverse', D), 'universe_astronaut': ('discoverUniverse', D + ' (a simple toy figure; a painted character may replace it)'),
         'universe_telescope': ('discoverUniverse', D + ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'),
         'seed_seed': ('seedToFlower', D), 'seed_sprout': ('seedToFlower', D), 'seed_bud': ('seedToFlower', D), 'seed_flower': ('seedToFlower', D), 'seed_thirsty': ('seedToFlower', D), 'seed_shade': ('seedToFlower', D),
         'seed_pot': ('seedToFlower', D), 'seed_water': ('seedToFlower', D), 'seed_sun': ('seedToFlower', D), 'seed_bee': ('seedToFlower', D + ' (a simple toy figure; a painted character may replace it)')}
def contact_sheet():
    names = list(FILES); cols = 7; cell = 300; rows = (len(names) + cols - 1) // cols; sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 30)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 8 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch8.py - mint backdrops are cut out by the app pipeline', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')).resize((cell - 20, cell - 20), Image.LANCZOS); x, y = 10 + (i % cols) * cell, 40 + (i // cols) * (cell + 30); sheet.paste(im, (x + 10, y)); d.text((x + 10, y + cell - 16), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)

if __name__ == '__main__':
    B.shadow = B.glow = B7.shadow = B7.glow = NO                                                                      # nothing may fall on the mint backdrop
    for f in (lambda: sun('universe_sun', False), moon, earth, star, rocket, saturn, comet, astronaut, telescope, seed, sprout, bud, flower, thirsty, shade, pot, water, lambda: sun('seed_sun', True), bee, contact_sheet): f()

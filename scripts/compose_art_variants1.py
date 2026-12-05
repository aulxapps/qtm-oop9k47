#!/usr/bin/env python3
"""Visual-differentiation ALTERNATIVES, round 1 (owner review only: nothing here is bundled, swapped or approved).
Owner direction 5 Dec 2026, from the 37-pair look-alike review: give each game its own world.
 - poopmachine_bg: a NEW scene for Ultimate Poop Machine, which today shares machine_bg with Wonder Machine. A warm
   cream-and-turquoise "factory of fun": big pipes, a conveyor and a round porthole; no lavender gears or marble run.
 - railway_bg_v2 + cover_patternRailway_v2: a warm ORCHARD line (apricot sky, peach and golden fruit trees, a wooden
   picket fence). Same game layout: the rail top stays on row 520 in the same rail colour; rows 620 down stay plain.
 - phonics_bg_v2 + cover_phonicsExpress_v2: a magical BLUE SOUND STATION (sky-to-lavender dusk, a glass station roof
   of arches, floating sound bubbles, sound-wave bunting). Plain from row 480 down, as the game needs.
 - train_bg_v2 + cover_trainJourney_v2: a GOLDEN MOUNTAIN STATION (amber hills, a tunnel mouth, a cream station
   house); the cover's track climbs a switchback instead of running flat. Plain from row 480 down.
The three railway covers no longer share a composition: orchard frame, the view from inside the station roof, and a
mountain switchback. Approved palette, nothing dark, no strong red, no text. Writes art/review/optional/variants/ only.
Usage: python3 scripts/compose_art_variants1.py"""
import os, sys, math, random
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch2 import waves
from compose_art_batch10 import stamp
import compose_art_batch11 as B11
OUT = os.path.join(B.ROOT, 'art/review/optional/variants'); W, H = 1024, 1536
APRICOT = mix(PAL['peach'], PAL['amber'], 0.25); PINK = (246, 150, 170); NO = lambda *a, **k: None

def band(img, y0, y1, colour, w=W, h=H):
    m, d = new_mask(w, h); d.rectangle(P(0, y0, w, y1), fill=255); img.alpha_composite(solid(m, colour))

# ---------- Ultimate Poop Machine: its own factory ----------
def poopmachine_bg():
    wall = mix(PAL['turquoise'], PAL['ivory'], 0.62); img = vgrad(W, H, [(0, mix(PAL['turquoise'], PAL['ivory'], 0.72)), (300 / H, wall), (1, wall)])
    teal = mix(PAL['turquoise'], PAL['ivory'], 0.25)
    for y in (70, 150): shape(img, teal, lambda d: rr(d, -20, y, W + 20, y + 34, 17), depth=12, light=0.3, shade=0.2)        # two long pipes across the top
    for x in (150, 512, 874): shape(img, mix(PAL['golden'], PAL['ivory'], 0.2), lambda d: rr(d, x - 26, 62, x + 26, 192, 14), depth=8, shade=0.2)   # golden pipe clamps
    shape(img, mix(PAL['ivory'], PAL['sky'], 0.3), lambda d: ell(d, 512, 250, 46, 46), depth=10, light=0.5, shade=0.15)     # a round porthole
    band(img, 990, H, mix(PAL['peach'], PAL['amber'], 0.15))                                                                    # warm floor, plain
    shape(img, mix(PAL['wood'], PAL['cream'], 0.35), lambda d: rr(d, -20, 960, W + 20, 1000, 16), depth=8, shade=0.2)         # a conveyor rail along the floor
    for x in range(40, W, 120): shape(img, mix(PAL['wood'], PAL['amber'], 0.3), lambda d: ell(d, x, 980, 14, 14), depth=4, shade=0.2)
    B.finish(img, W, H, 'poopmachine_bg')

# ---------- Pattern Railway: the orchard line ----------
def fruit_tree(img, x, base, s, fruit):
    shape(img, mix(PAL['wood'], PAL['cream'], 0.2), lambda d: rr(d, x - 12 * s, base - 90 * s, x + 12 * s, base, 6), depth=6, shade=0.2)
    shape(img, mix(PAL['golden'], (170, 196, 140), 0.55), lambda d: (ell(d, x, base - 130 * s, 70 * s, 60 * s), ell(d, x - 45 * s, base - 105 * s, 45 * s, 40 * s), ell(d, x + 45 * s, base - 105 * s, 45 * s, 40 * s)), depth=10, light=0.25, shade=0.15)
    for dx, dy in ((-30, -120), (25, -140), (40, -100), (-50, -95)): shape(img, fruit, lambda d: ell(d, x + dx * s, base + dy * s, 11 * s, 11 * s), depth=3, shade=0.15)
def fence(img, y0, y1, w=W):
    wood = mix(PAL['wood'], PAL['ivory'], 0.5)
    shape(img, wood, lambda d: (rr(d, -10, y0 + 18, w + 10, y0 + 30, 5), rr(d, -10, y1 - 28, w + 10, y1 - 16, 5)), depth=3, shade=0.12)
    for x in range(10, w, 44): shape(img, wood, lambda d: poly(d, [(x, y1), (x, y0 + 10), (x + 10, y0), (x + 20, y0 + 10), (x + 20, y1)]), depth=3, shade=0.12)
def railway_bg_v2():
    img = vgrad(W, H, [(0, mix(APRICOT, PAL['ivory'], 0.55)), (0.22, mix(PAL['peach'], PAL['ivory'], 0.78)), (1, PAL['ivory'])])
    B.glow(img, 780, 170, 260, PAL['golden'], 0.35)                                                                             # warm afternoon sun glow, no hard sun
    waves(img, 340, 14, mix((200, 196, 150), PAL['ivory'], 0.4), 1.2, 0.8, depth=8); waves(img, 405, 10, mix((200, 196, 150), PAL['ivory'], 0.15), 2.4, 1.0, depth=8, light=0.15)
    for x, c in ((110, PAL['amber']), (300, PINK), (720, PAL['golden']), (910, PAL['amber'])): fruit_tree(img, x, 430, 0.95, c)
    fence(img, 440, 505)
    band(img, 505, H, mix(PAL['cream'], PAL['peach'], 0.3)); B11.track(img, W, 520)                                              # orchard-path ground; the rail top stays on row 520
    B.finish(img, W, H, 'railway_bg_v2')
def cover_patternRailway_v2():
    w = h = 1024; img = vgrad(w, h, [(0, mix(APRICOT, PAL['ivory'], 0.5)), (0.6, mix(PAL['peach'], PAL['ivory'], 0.8)), (1, PAL['ivory'])])
    B.glow(img, 512, 330, 520, PAL['golden'], 0.3)
    for x, c, s in ((150, PAL['amber'], 1.7), (874, PAL['golden'], 1.7), (512, PINK, 1.0)): fruit_tree(img, x, 560 if s > 1 else 470, s, c)   # an orchard arch framing the train
    fence(img, 560, 640, w); band(img, 640, h, mix(PAL['cream'], PAL['peach'], 0.3), w, h)
    B11.track(img, w, 800); beds = B11.train(img, B11.engine_L(PAL['amber'], PAL['turquoise']), 3, 800, ex=200, es=250, ws=190)
    for (cx, bed), c in zip(beds, (PAL['amber'], PINK, PAL['amber'])): shape(img, c, lambda d: (ell(d, cx - 30, bed - 30, 34, 34), ell(d, cx + 30, bed - 30, 34, 34), ell(d, cx, bed - 62, 34, 34)), depth=10, shade=0.2)   # crates of fruit, a repeating pattern
    for cx, bed in beds: stamp(img, B11.wagon_L(), cx, bed - (560 - 512) / 1024 * 190, 190)
    B.finish(img, w, h, 'cover_patternRailway_v2')

# ---------- Phonics Express: the blue sound station ----------
def roof(img, y_top, y_eave, w=W, h=H):
    """A glass station roof of round arches with lavender frames."""
    glass = mix(PAL['sky'], PAL['ivory'], 0.55); frame = mix(PAL['lavender'], PAL['ivory'], 0.35)
    for x0 in range(-40, w, 270):
        box = (x0, y_top, x0 + 270, y_eave + (y_eave - y_top))
        m, d = new_mask(w, h); d.chord(P(*box), 180, 360, fill=255); img.alpha_composite(toy(m, glass, depth=6, light=0.5, shade=0.05))
        m, d = new_mask(w, h); d.arc(P(*box), 180, 360, fill=255, width=14 * S); img.alpha_composite(toy(m, frame, depth=4, shade=0.1))
    m, d = new_mask(w, h); rr(d, -10, y_eave - 8, w + 10, y_eave + 10, 6); img.alpha_composite(toy(m, frame, depth=4, shade=0.12))
def bubbles(img, spots):
    for x, y, r in spots:
        shape(img, mix(PAL['sky'], PAL['ivory'], 0.6), lambda d: ell(d, x, y, r, r), depth=4, light=0.6, shade=0.05)
        shape(img, PAL['ivory'], lambda d: ell(d, x - r * 0.35, y - r * 0.35, r * 0.22, r * 0.22), depth=1, shade=0.0)
def phonics_bg_v2():
    img = vgrad(W, H, [(0, mix(PAL['sky'], PAL['lavender'], 0.45)), (0.25, mix(PAL['sky'], PAL['ivory'], 0.7)), (1, PAL['ivory'])])
    roof(img, 40, 230); bubbles(img, [(180, 330, 22), (420, 300, 16), (690, 340, 26), (880, 290, 14)])
    m, d = new_mask(W, H)                                                                                                         # soft sound-wave garland under the roof
    for x in range(60, W, 180): d.arc(P(x - 60, 330, x + 60, 420), 20, 160, fill=255, width=10 * S)
    img.alpha_composite(toy(m, mix(PAL['lavender'], PAL['purple'], 0.1), depth=2, shade=0.05))
    band(img, 450, H, mix(PAL['lavender'], PAL['ivory'], 0.78)); shape(img, mix(PAL['lavender'], PAL['ivory'], 0.55), lambda d: rr(d, -10, 446, W + 10, 462, 6), depth=3, shade=0.1)   # station platform edge
    B.finish(img, W, H, 'phonics_bg_v2')
def cover_phonicsExpress_v2():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['lavender'], 0.4)), (0.6, mix(PAL['sky'], PAL['ivory'], 0.7)), (1, PAL['ivory'])])
    roof(img, 60, 420, w, h); bubbles(img, [(220, 520, 34), (512, 470, 24), (800, 530, 30)])
    band(img, 640, h, mix(PAL['lavender'], PAL['ivory'], 0.75), w, h)
    B11.track(img, w, 800); beds = B11.train(img, B11.engine_L(PAL['sky'], PAL['lavender']), 3, 800, ex=200, es=250, ws=190)
    for (cx, bed), c in zip(beds, (PAL['sky'], PAL['lavender'], PAL['turquoise'])): stamp(img, B11.block_L(c), cx, bed - 52, 120)
    for cx, bed in beds: stamp(img, B11.wagon_L(), cx, bed - (560 - 512) / 1024 * 190, 190)
    m, d = new_mask(w, h)
    for r in (50, 85, 120): d.arc(P(150 - r, 600 - r, 150 + r, 600 + r), 220, 320, fill=255, width=14 * S)               # sound waves from the engine
    img.alpha_composite(toy(m, mix(PAL['lavender'], PAL['purple'], 0.15), depth=3, shade=0.1))
    B.finish(img, w, h, 'cover_phonicsExpress_v2')

# ---------- Train Journey: the golden mountain station ----------
def golden_hills(img, y):
    for x, yy, r, c in ((180, y, 260, mix(PAL['amber'], PAL['ivory'], 0.55)), (560, y + 10, 330, mix(PAL['golden'], PAL['ivory'], 0.5)), (920, y, 250, mix(PAL['amber'], PAL['ivory'], 0.6))):
        shape(img, c, lambda d: poly(d, [(x - r, yy), (x - r * 0.2, yy - r * 0.85), (x + r * 0.15, yy - r * 0.7), (x + r, yy)]), depth=14, light=0.25, shade=0.15)
def tunnel(img, x, y, r):
    shape(img, mix(PAL['wood'], PAL['cream'], 0.35), lambda d: (d.chord(P(x - r - 30, y - r - 30, x + r + 30, y + r + 30), 180, 360, fill=255), rr(d, x - r - 30, y - 2, x + r + 30, y + 30, 6)), depth=12, shade=0.2)
    shape(img, mix(PAL['lavender'], PAL['ivory'], 0.45), lambda d: (d.chord(P(x - r, y - r, x + r, y + r), 180, 360, fill=255), rr(d, x - r, y - 2, x + r, y + 30, 4)), depth=6, light=0.0, shade=0.1)
def station(img, x, y, s=1.0):
    shape(img, PAL['cream'], lambda d: rr(d, x - 90 * s, y - 110 * s, x + 90 * s, y, 10), depth=12, shade=0.2, shade_colour=PAL['peach'])
    shape(img, mix(PAL['coral'], PAL['peach'], 0.45), lambda d: poly(d, [(x - 110 * s, y - 105 * s), (x + 110 * s, y - 105 * s), (x, y - 175 * s)]), depth=10, shade=0.2)
    shape(img, mix(PAL['sky'], PAL['ivory'], 0.4), lambda d: (rr(d, x - 60 * s, y - 80 * s, x - 20 * s, y - 40 * s, 8), rr(d, x + 20 * s, y - 80 * s, x + 60 * s, y - 40 * s, 8)), depth=4, light=0.4)
def train_bg_v2():
    img = vgrad(W, H, [(0, mix(PAL['golden'], PAL['ivory'], 0.6)), (0.22, mix(PAL['cream'], PAL['ivory'], 0.6)), (1, PAL['ivory'])])
    golden_hills(img, 420); tunnel(img, 150, 440, 60); station(img, 800, 440, 0.9)
    band(img, 450, H, mix(PAL['cream'], PAL['golden'], 0.18)); shape(img, mix(PAL['wood'], PAL['cream'], 0.45), lambda d: rr(d, -10, 444, W + 10, 458, 6), depth=3, shade=0.12)   # the game lays its own track here
    B.finish(img, W, H, 'train_bg_v2')
def cover_trainJourney_v2():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['golden'], PAL['ivory'], 0.55)), (0.6, mix(PAL['cream'], PAL['ivory'], 0.6)), (1, PAL['ivory'])])
    golden_hills(img, 760); station(img, 820, 330, 1.0)
    m, d = new_mask(w, h); pts = [(120, 880), (620, 800), (300, 640), (780, 520)]                                               # a switchback track climbing the hill
    d.line([P(*p) for p in pts], fill=255, width=34 * S, joint='curve'); img.alpha_composite(toy(m, B11.RAIL, depth=6, shade=0.2))
    es = 230; stamp(img, B11.engine_L(PAL['golden'], PAL['turquoise']), 470, 720 - (940 - 512) / 1024 * es, es)
    tunnel(img, 160, 900, 70); [sparkle(img, x, y, r) for x, y, r in ((520, 120, 16), (930, 600, 12), (90, 420, 12))]
    B.finish(img, w, h, 'cover_trainJourney_v2')

THINGS = [poopmachine_bg, railway_bg_v2, cover_patternRailway_v2, phonics_bg_v2, cover_phonicsExpress_v2, train_bg_v2, cover_trainJourney_v2]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); B.OUT = OUT
    for f in THINGS: f()

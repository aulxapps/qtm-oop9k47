#!/usr/bin/env python3
"""Artwork batch 51, CANDIDATES: the last props of Ice Cream Factory (9) and Construction Paradise (7), to the briefs in
art/handoff/pending_art.csv. Ice Cream Factory keeps its cool parlour palette (sky, ivory, strawberry pink, golden
wafer); Construction Paradise its sunny builder palette (golden, amber, wood, turquoise, a red-free coral roof).
Button pictures (bell, churn, freezer, jug; crane, brush, digger, hammer) are bold, simple single shapes that read at
about 55 pt. The cone and the sundae dish are EMPTY (the app adds the scoops). The three finished builds stand on the
bottom edge, front view. Every picture is one connected piece; approved palette, no green near the mint, no text.
Writes art/review/batch51/<name>.png only.
Usage: python3 scripts/compose_art_batch51.py"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, new_mask, toy, shape, ell, rr, poly
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import cut
from compose_art_batch12 import GOLD, star_pts
OUT = os.path.join(B.ROOT, 'art/review/batch51'); NO = lambda *a, **k: None
PINK = (246, 150, 170); ICE = mix(PAL['sky'], PAL['ivory'], 0.45); GLASS = mix(PAL['sky'], PAL['ivory'], 0.6); WAFER = mix(PAL['golden'], PAL['amber'], 0.35)
WOOD = mix(PAL['wood'], PAL['cream'], 0.2); BRICK = mix(PAL['coral'], PAL['peach'], 0.45); ROOF = mix(PAL['coral'], PAL['peach'], 0.2); TEAL = mix(PAL['turquoise'], PAL['sky'], 0.45)
STEEL = mix(PAL['lavender'], PAL['ivory'], 0.45)

def line(L, pts, w, colour, **kw):
    m, d = new_mask(1024, 1024); d.line([P(*p) for p in pts], fill=255, width=w * S, joint='curve')
    for x, y in (pts[0], pts[-1]): ell(d, x, y, w / 2, w / 2)
    L.alpha_composite(toy(m, colour, **kw))

# ---------- Ice Cream Factory ----------
def bell():
    L = layer(); shape(L, mix(PAL['lavender'], PAL['ivory'], 0.2), lambda d: rr(d, 170, 700, 854, 800, 40), depth=24, shade=0.25)    # base
    shape(L, PAL['golden'], lambda d: (d.chord(P(220, 300, 804, 880), 180, 360, fill=255), rr(d, 210, 580, 814, 720, 30)), depth=48, **GOLD)
    shape(L, mix(PAL['golden'], PAL['amber'], 0.4), lambda d: (rr(d, 482, 220, 542, 320, 20), ell(d, 512, 215, 60, 40)), depth=20, **GOLD)   # the press button
    shape(L, mix(PAL['golden'], PAL['ivory'], 0.55), lambda d: rr(d, 320, 400, 380, 560, 30), depth=3, shade=0.0)                     # shine
    return L
def churn():
    L = layer(); shape(L, ICE, lambda d: (rr(d, 260, 330, 764, 860, 70), ell(d, 512, 330, 252, 60)), depth=44, shade=0.25, shade_colour=PAL['lavender'])   # bucket
    for y in (450, 720): shape(L, mix(PAL['sky'], PAL['lavender'], 0.3), lambda d: rr(d, 250, y, 774, y + 46, 20), depth=10, shade=0.2)   # hoops
    shape(L, PINK, lambda d: (rr(d, 300, 230, 724, 330, 40), rr(d, 480, 150, 544, 250, 20)), depth=24, shade=0.2)                    # lid and spindle
    line(L, [(512, 180), (760, 180), (760, 280)], 40, PAL['golden'], depth=14, **GOLD)                                               # crank handle
    shape(L, PAL['ivory'], lambda d: ell(d, 760, 300, 50, 50), depth=14, shade=0.2, shade_colour=PAL['lavender'])                    # knob
    return L
def cone():
    L = layer(); shape(L, mix(PAL['lavender'], PAL['ivory'], 0.25), lambda d: (ell(d, 512, 860, 260, 50), rr(d, 380, 620, 644, 860, 30)), depth=28, shade=0.25)   # little stand
    shape(L, WAFER, lambda d: poly(d, [(330, 270), (694, 270), (512, 800)]), depth=40, **GOLD)
    shape(L, mix(WAFER, PAL['cream'], 0.4), lambda d: ell(d, 512, 270, 182, 50), depth=14, shade=0.12)                               # empty open top
    body, d = new_mask(1024, 1024); poly(d, [(330, 300), (694, 300), (512, 800)])
    def hatch(d):
        for k in range(-6, 7): d.line([P(512 + k * 70 - 200, 300), P(512 + k * 70 + 200, 800)], fill=255, width=12 * S); d.line([P(512 + k * 70 + 200, 300), P(512 + k * 70 - 200, 800)], fill=255, width=12 * S)
    clipped(L, mix(WAFER, PAL['amber'], 0.5), hatch, body, depth=2, shade=0.0)                                                      # waffle grid kept inside the cone
    return L
def cone_clean():
    L = cone(); return L
def freezer():
    L = layer(); shape(L, ICE, lambda d: rr(d, 220, 170, 804, 880, 70), depth=44, shade=0.25, shade_colour=PAL['lavender'])
    shape(L, mix(ICE, PAL['ivory'], 0.5), lambda d: rr(d, 270, 220, 754, 830, 50), depth=10, shade=0.1)                           # door
    shape(L, PAL['ivory'], lambda d: rr(d, 690, 380, 730, 620, 20), depth=10, shade=0.2, shade_colour=PAL['lavender'])           # handle
    cx, cy = 490, 520
    for a in range(0, 180, 60): line(L, [(cx - 180 * math.cos(math.radians(a)), cy - 180 * math.sin(math.radians(a))), (cx + 180 * math.cos(math.radians(a)), cy + 180 * math.sin(math.radians(a)))], 44, mix(PAL['sky'], PAL['purple'], 0.15), depth=6, shade=0.1)
    shape(L, mix(PAL['sky'], PAL['purple'], 0.15), lambda d: ell(d, cx, cy, 50, 50), depth=6, shade=0.1)
    return L
def jug():
    L = layer(); line(L, [(700, 380), (840, 420), (840, 620), (700, 680)], 54, ICE, depth=20, shade=0.25)                          # handle
    shape(L, GLASS, lambda d: (rr(d, 260, 300, 720, 860, 80), poly(d, [(220, 300), (330, 230), (720, 230), (720, 320)])), depth=40, light=0.55, shade=0.2, shade_colour=PAL['lavender'])
    shape(L, PINK, lambda d: rr(d, 290, 450, 690, 830, 60), depth=20, light=0.4, shade=0.2)                                         # pink juice
    shape(L, mix(PINK, PAL['ivory'], 0.45), lambda d: ell(d, 490, 455, 200, 24), depth=4, shade=0.0)
    return L
def lolly():
    L = layer(); shape(L, mix(PAL['lavender'], PAL['ivory'], 0.35), lambda d: rr(d, 250, 340, 774, 880, 60), depth=36, shade=0.25)   # the mould
    shape(L, mix(PAL['lavender'], PAL['purple'], 0.15), lambda d: rr(d, 320, 410, 704, 810, 140), depth=8, light=0.1, shade=0.1)   # its hollow
    shape(L, PINK, lambda d: rr(d, 340, 430, 684, 790, 130), depth=30, light=0.5, shade=0.2)                                       # plain pink lolly
    shape(L, WOOD, lambda d: rr(d, 472, 130, 552, 470, 30), depth=16, shade=0.2)                                                   # stick
    return L
def sundae():
    L = layer(); shape(L, GLASS, lambda d: (d.chord(P(200, 140, 824, 720), 0, 180, fill=255), rr(d, 190, 400, 834, 460, 30)), depth=34, light=0.6, shade=0.15, shade_colour=PAL['lavender'])   # empty bowl
    shape(L, mix(GLASS, PAL['sky'], 0.4), lambda d: (rr(d, 472, 700, 552, 800, 20), ell(d, 512, 830, 200, 50)), depth=24, light=0.5, shade=0.2)   # stem and foot
    shape(L, mix(PAL['ivory'], PAL['white'], 0.5), lambda d: rr(d, 290, 470, 340, 600, 25), depth=2, shade=0.0)                       # glint
    return L
def vanilla():
    L = layer(); shape(L, PAL['cream'], lambda d: ([ell(d, 512 + 230 * math.cos(math.radians(a)), 650 + 40 * math.sin(math.radians(a)), 110, 90) for a in range(0, 360, 45)], ell(d, 512, 520, 280, 230)), depth=44, light=0.5, shade=0.22, shade_colour=PAL['amber'])
    for x, y in ((420, 460), (580, 420), (520, 560), (640, 540)): shape(L, mix(PAL['wood'], PAL['cream'], 0.4), lambda d: ell(d, x, y, 9, 9), depth=1, shade=0.0)   # vanilla flecks
    return L
def wafer():
    L = layer(); pts = [(512, 860)] + [(512 + 380 * math.cos(math.radians(a)), 860 - 380 * math.sin(math.radians(a))) for a in range(30, 151, 10)]
    shape(L, WAFER, lambda d: (poly(d, pts), [ell(d, x, y, 60, 60) for x, y in pts[1:]]), depth=36, **GOLD)                          # a fan wafer
    for a in range(40, 141, 20): line(L, [(512, 840), (512 + 330 * math.cos(math.radians(a)), 860 - 330 * math.sin(math.radians(a)))], 12, mix(WAFER, PAL['amber'], 0.5), depth=2, shade=0.0)
    return L

# ---------- Construction Paradise ----------
def ground(L): shape(L, mix(PAL['wood'], PAL['cream'], 0.45), lambda d: rr(d, 120, 880, 904, 960, 30), depth=14, shade=0.2)
def house():
    L = layer(); ground(L)
    shape(L, BRICK, lambda d: rr(d, 220, 470, 804, 890, 20), depth=36, shade=0.22)                                                   # brick walls
    for y in range(520, 880, 60):
        for x in range(240 + (30 if (y // 60) % 2 else 0), 790, 120): shape(L, mix(BRICK, PAL['cream'], 0.3), lambda d: rr(d, x, y, x + 100, y + 44, 10), depth=3, shade=0.05)
    shape(L, ROOF, lambda d: poly(d, [(170, 490), (854, 490), (512, 170)]), depth=36, shade=0.22)                                    # red-free coral roof
    shape(L, WOOD, lambda d: rr(d, 190, 470, 834, 510, 14), depth=10, shade=0.2)                                                      # plank trim
    shape(L, GLASS, lambda d: rr(d, 290, 580, 450, 720, 20), depth=12, light=0.5, shade=0.15)                                       # window
    line(L, [(370, 590), (370, 710)], 14, WOOD, depth=2); line(L, [(300, 650), (440, 650)], 14, WOOD, depth=2)
    shape(L, TEAL, lambda d: rr(d, 560, 620, 720, 890, 70), depth=20, shade=0.2)                                                     # door
    shape(L, PAL['golden'], lambda d: ell(d, 690, 760, 14, 14), depth=4, **GOLD)
    return L
def tower():
    L = layer(); ground(L); cols = [PAL['sky'], PAL['golden'], TEAL, PAL['lavender'], PAL['amber']]
    for i, y in enumerate(range(760, 300, -120)):
        x = 512 + (20 if i % 2 else -20); c = cols[i % 5]; shape(L, c, lambda d: rr(d, x - 150, y, x + 150, y + 124, 24), depth=26, shade=0.22)
    line(L, [(512, 340), (512, 110)], 22, WOOD, depth=6, shade=0.2)                                                                  # flagpole
    shape(L, PINK, lambda d: poly(d, [(522, 110), (700, 160), (522, 220)]), depth=10, shade=0.2)                                     # flag
    return L
def bridge():
    L = layer(); ground(L)
    for x in (140, 664): shape(L, BRICK, lambda d: rr(d, x, 560, x + 220, 890, 16), depth=30, shade=0.22)                            # two brick piers
    shape(L, WOOD, lambda d: rr(d, 130, 490, 894, 570, 20), depth=24, shade=0.22)                                                    # plank deck
    for x in range(170, 860, 70): shape(L, mix(WOOD, PAL['amber'], 0.3), lambda d: rr(d, x, 495, x + 8, 565, 3), depth=1, shade=0.0)
    rope = mix(PAL['amber'], PAL['cream'], 0.3)
    for x in (170, 854): line(L, [(x, 520), (x, 320)], 84, WOOD, depth=8, shade=0.2)                                                  # rope posts on the deck
    shape(L, mix(PAL['cream'], PAL['ivory'], 0.4), lambda d: poly(d, [(170, 340), (512, 410), (854, 340), (854, 500), (170, 500)]), depth=6, shade=0.1)   # rope netting panel
    line(L, [(170, 340), (512, 410), (854, 340)], 60, rope, depth=6, shade=0.15)                                                     # sagging rope rail joined to both posts
    for x in (300, 420, 512, 604, 724): line(L, [(x, 340 + (1 - abs(512 - x) / 342) * 70), (x, 500)], 30, rope, depth=3, shade=0.1)   # hangers from rail to deck
    return L
def crane():
    L = layer(); shape(L, PAL['golden'], lambda d: (rr(d, 300, 640, 760, 820, 50)), depth=36, **GOLD)                                 # body
    for x in (380, 680): shape(L, mix(PAL['lavender'], PAL['purple'], 0.25), lambda d: ell(d, x, 830, 80, 80), depth=24, shade=0.2)   # wheels
    shape(L, TEAL, lambda d: rr(d, 330, 520, 500, 660, 30), depth=20, shade=0.2)                                                     # cab
    line(L, [(450, 640), (800, 200)], 70, PAL['amber'], depth=20, **GOLD)                                                            # boom
    line(L, [(800, 200), (800, 470)], 18, STEEL, depth=4, shade=0.1)                                                                 # cable
    shape(L, STEEL, lambda d: poly(d, [(760, 470), (840, 470), (800, 540)]), depth=8, shade=0.2)                                     # hook block
    return L
def brush():
    """A chunky paint brush lying almost flat, bristles dipped in turquoise paint (reads at 55 pt)."""
    L = layer(); shape(L, WOOD, lambda d: (rr(d, 500, 400, 900, 600, 90)), depth=26, shade=0.22)                                    # handle
    shape(L, STEEL, lambda d: rr(d, 380, 330, 540, 670, 30), depth=16, shade=0.2)                                                   # ferrule
    shape(L, TEAL, lambda d: (rr(d, 130, 300, 420, 700, 50), ell(d, 150, 500, 70, 180)), depth=24, shade=0.2)                        # paint-dipped bristles
    shape(L, mix(TEAL, PAL['ivory'], 0.35), lambda d: rr(d, 190, 350, 330, 390, 18), depth=3, shade=0.0)
    return L
def digger():
    L = layer(); shape(L, PAL['amber'], lambda d: rr(d, 220, 560, 640, 760, 50), depth=36, **GOLD)                                    # body
    shape(L, GLASS, lambda d: rr(d, 300, 400, 500, 570, 30), depth=16, light=0.5, shade=0.15)                                       # cab window
    shape(L, PAL['amber'], lambda d: rr(d, 280, 380, 520, 420, 20), depth=10, **GOLD)                                               # roof
    shape(L, mix(PAL['lavender'], PAL['purple'], 0.3), lambda d: rr(d, 190, 750, 680, 880, 65), depth=24, shade=0.2)                 # tracks
    line(L, [(600, 600), (760, 360), (860, 560)], 60, PAL['golden'], depth=18, **GOLD)                                               # arm
    shape(L, STEEL, lambda d: poly(d, [(800, 520), (920, 520), (900, 660), (790, 640)]), depth=14, shade=0.2)                       # bucket
    return L
def hammer():
    L = layer(); line(L, [(320, 820), (600, 400)], 90, WOOD, depth=26, shade=0.22)                                                  # handle
    m, d = new_mask(1024, 1024); rr(d, 330, 250, 790, 420, 40); L.alpha_composite(toy(m.rotate(-34, center=(560 * S, 335 * S)), TEAL, depth=30, shade=0.22))   # toy hammer head
    return L

THINGS = {'icecream_bell': bell, 'icecream_churn': churn, 'icecream_cone': cone, 'icecream_freezer': freezer, 'icecream_jug': jug,
          'icecream_lolly': lolly, 'icecream_sundae': sundae, 'obj_vanilla': vanilla, 'obj_wafer': wafer,
          'construction_house': house, 'construction_tower': tower, 'construction_bridge': bridge,
          'construction_crane': crane, 'construction_brush': brush, 'construction_digger': digger, 'construction_hammer': hammer}
FILES = {n: ('constructionParadise' if n.startswith('construction') else 'iceCreamFactory', 'drawn entirely in the script') for n in THINGS}
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)

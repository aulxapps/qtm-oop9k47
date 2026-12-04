#!/usr/bin/env python3
"""Artwork batch 11: the four missing pictures of Pattern Railway (brief: art/specs/patternRailway-art.md) and all
five of Phonics Express (list: art/manifest.json; the scene in LearnGames.swift draws its own track, train and
letters) as CANDIDATES. Drawn here with Pillow/numpy in the approved palette; the Pattern Railway cover also places
the approved, already bundled cut-outs obj_apple and obj_ant on its wagons (read only, not changed). No generation
service, no downloads, no third-party art, no text, letters or numbers; nothing of the approved Home or Plop is
redrawn or used. Train parts are single subjects on flat mint #8ED5A8 with no shadow.
Writes art/review/batch11/<name>.png only. Usage: python3 scripts/compose_art_batch11.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch2 import mint_canvas, waves, GREEN, LEAF, SAND
from compose_art_batch8 import layer
from compose_art_batch10 import stamp, cut, MEADOW
OUT = os.path.join(B.ROOT, 'art/review/batch11'); WHEEL = mix(PAL['lavender'], PAL['purple'], 0.38); RAIL = mix(PAL['lavender'], PAL['purple'], 0.3)
def wheel(L, cx, r):
    shape(L, WHEEL, lambda d: ell(d, cx, 940 - r, r, r), depth=max(4, r * 0.16)); shape(L, PAL['cream'], lambda d: ell(d, cx, 940 - r, r * 0.42, r * 0.42), depth=max(3, r * 0.08), shade=0.2)
def engine_L(body=PAL['turquoise'], trim=PAL['coral']):
    """Toy steam engine, exact side view, facing left, wheels resting on row 940."""
    L = layer(); gold = dict(shade=0.25, shade_colour=PAL['amber'])
    shape(L, PAL['golden'], lambda d: (rr(d, 46, 640, 120, 800, 20), rr(d, 900, 770, 980, 826, 18)), depth=10, **gold)                     # front buffer, rear coupling
    shape(L, trim, lambda d: rr(d, 190, 380, 296, 560, 22), depth=12); shape(L, PAL['golden'], lambda d: rr(d, 166, 340, 320, 400, 24), depth=10, **gold)   # funnel, no smoke
    shape(L, PAL['golden'], lambda d: ell(d, 440, 524, 76, 70), depth=14, **gold)
    shape(L, body, lambda d: rr(d, 90, 520, 720, 810, 96), depth=40); shape(L, body, lambda d: rr(d, 600, 340, 934, 810, 50), depth=36)        # boiler and cab
    shape(L, trim, lambda d: rr(d, 566, 290, 966, 372, 34), depth=14); shape(L, mix(PAL['sky'], PAL['ivory'], 0.35), lambda d: rr(d, 684, 420, 862, 580, 34), depth=10, light=0.6)
    for x in (230, 330): shape(L, PAL['golden'], lambda d: rr(d, x, 530, x + 30, 800, 12), depth=6, **gold)                                 # two boiler bands
    shape(L, trim, lambda d: rr(d, 84, 780, 944, 856, 34), depth=14); wheel(L, 240, 62); wheel(L, 430, 62); wheel(L, 770, 96); return L
def wagon_L():
    """One open-topped toy wagon, same baseline as the engine, flat bed with its top edge on row 560."""
    L = layer(); shape(L, PAL['golden'], lambda d: (rr(d, 44, 730, 140, 794, 20), rr(d, 884, 730, 980, 794, 20)), depth=10, shade=0.25, shade_colour=PAL['amber'])
    shape(L, PAL['lavender'], lambda d: rr(d, 116, 580, 908, 830, 44), depth=34); shape(L, PAL['cream'], lambda d: rr(d, 90, 560, 934, 624, 28), depth=12, shade=0.22, shade_colour=PAL['peach'])
    shape(L, WHEEL, lambda d: rr(d, 170, 806, 854, 860, 26), depth=10); wheel(L, 300, 84); wheel(L, 724, 84); return L
def coach_L():
    """A closed toy carriage with three plain windows."""
    L = layer(); shape(L, PAL['turquoise'], lambda d: (rr(d, 44, 730, 140, 794, 20), rr(d, 884, 730, 980, 794, 20)), depth=10)
    shape(L, PAL['golden'], lambda d: rr(d, 110, 380, 914, 830, 50), depth=40, shade=0.25, shade_colour=PAL['amber']); shape(L, PAL['lavender'], lambda d: rr(d, 84, 320, 940, 410, 40), depth=16)
    for x in (170, 412, 654): shape(L, mix(PAL['sky'], PAL['ivory'], 0.35), lambda d: rr(d, x, 460, x + 200, 640, 34), depth=10, light=0.6)
    shape(L, PAL['coral'], lambda d: rr(d, 110, 700, 914, 740, 16), depth=6); shape(L, WHEEL, lambda d: rr(d, 170, 806, 854, 860, 26), depth=10); wheel(L, 300, 84); wheel(L, 724, 84); return L
def block_L(colour=PAL['turquoise']):
    """A toy block with a blank cream face: the app writes the letter."""
    L = layer(); shape(L, mix(colour, PAL['ivory'], 0.3), lambda d: poly(d, [(140, 290), (780, 290), (890, 170), (250, 170)]), depth=12, shade=0.15)
    shape(L, mix(colour, B.SHADE, 0.2), lambda d: poly(d, [(780, 290), (890, 170), (890, 800), (780, 920)]), depth=12, light=0.2)
    shape(L, colour, lambda d: rr(d, 130, 280, 790, 930, 50), depth=30); shape(L, PAL['cream'], lambda d: rr(d, 210, 360, 710, 850, 40), depth=10, shade=0.2, shade_colour=PAL['peach']); return L
def track(img, w, top, k=1.0):
    """Sleepers and one rail whose top is on row `top`."""
    shape(img, mix(SAND, PAL['ivory'], 0.2), lambda d: d.rectangle(P(-10, top + 20 * k, w + 10, top + 62 * k), fill=255), depth=6, shade=0.15)
    for x in range(-20, w + 40, round(72 * k)): shape(img, PAL['wood'], lambda d: rr(d, x, top + 10 * k, x + 34 * k, top + 56 * k, 8 * k), depth=4, shade=0.2)
    shape(img, RAIL, lambda d: d.rectangle(P(-10, top, w + 10, top + 16 * k), fill=255), depth=4, shade=0.2)
def meadow(img, w, h, y):
    m, d = new_mask(w, h); d.rectangle(P(0, y, w, h), fill=255); img.alpha_composite(solid(m, MEADOW))
def trees(img, spots):
    for x, y, r in spots: shape(img, PAL['wood'], lambda d: rr(d, x - r * 0.12, y, x + r * 0.12, y + r * 1.1, 4), depth=3); shape(img, mix(LEAF, PAL['ivory'], 0.25), lambda d: ell(d, x, y - r * 0.3, r, r), depth=r * 0.25, shade=0.25)

# ---------- Pattern Railway ----------
def railway_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.2, mix(PAL['sky'], PAL['ivory'], 0.75)), (1, PAL['ivory'])]); cloud(img, 240, 120, 0.5, 0.9); cloud(img, 790, 190, 0.4, 0.85)
    waves(img, 330, 16, mix(MEADOW, PAL['ivory'], 0.35), 1.0, 0.8, depth=8); waves(img, 400, 12, MEADOW, 2.6, 1.0, depth=8, light=0.15); meadow(img, w, h, 440)
    trees(img, [(120, 380, 40), (880, 392, 46), (700, 372, 30)]); track(img, w, 520)                                        # rail top on row 520; rows 600 down stay plain
    B.finish(img, w, h, 'railway_bg')
def load(img, name, cx, base, size):
    im = Image.open(B.ART(f'Objects/{name}.png')).convert('RGBA'); k = size * S / max(im.size); im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
    img.alpha_composite(im, (round(cx * S - im.size[0] / 2), round(base * S - im.size[1])))
def train(img, engine, wagons, rail, ex=176, es=250, ws=196):
    """An engine and wagons standing on the rail; returns each wagon's (centre x, bed row)."""
    stamp(img, engine, ex, rail - (940 - 512) / 1024 * es, es); beds = []
    for i in range(wagons):
        cx = ex + es * 0.46 + ws * 0.49 + i * ws * 0.94; cy = rail - (940 - 512) / 1024 * ws; beds.append((cx, cy + (560 - 512) / 1024 * ws))
    return beds
def cover_railway():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.55, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); B.glow(img, 512, 320, 560, PAL['ivory'], 0.5)
    cloud(img, 260, 150, 0.6, 0.95); cloud(img, 760, 220, 0.45, 0.9); waves(img, 500, 16, mix(MEADOW, PAL['ivory'], 0.3), 1.0, 0.8, depth=10); waves(img, 580, 12, MEADOW, 2.6, 1.0, depth=10); trees(img, [(860, 520, 50), (120, 540, 40)])
    track(img, w, 770); beds = train(img, engine_L(), 3, 770)
    for (cx, bed), name in zip(beds, ('obj_apple', 'obj_ant', 'obj_apple')): load(img, name, cx, bed + 6, 118)              # apple, ant, apple: a pattern
    for cx, bed in beds: stamp(img, wagon_L(), cx, bed - (560 - 512) / 1024 * 196, 196)
    for x, y, r in [(520, 110, 16), (930, 400, 12), (90, 380, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_patternRailway')

# ---------- Phonics Express ----------
def phonics_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.2, mix(PAL['sky'], PAL['ivory'], 0.75)), (1, PAL['ivory'])]); cloud(img, 760, 130, 0.5, 0.9)
    waves(img, 340, 16, mix(MEADOW, PAL['ivory'], 0.35), 2.0, 0.8, depth=8); waves(img, 410, 12, MEADOW, 0.6, 1.0, depth=8, light=0.15); meadow(img, w, h, 450)
    trees(img, [(150, 392, 46), (330, 380, 30), (900, 386, 40)])                                                            # the game lays its own track and train on the plain meadow
    B.finish(img, w, h, 'phonics_bg')
def cover_phonics():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.55, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); B.glow(img, 420, 300, 560, PAL['ivory'], 0.5)
    cloud(img, 760, 150, 0.6, 0.95); waves(img, 500, 16, mix(MEADOW, PAL['ivory'], 0.3), 2.0, 0.8, depth=10); waves(img, 580, 12, MEADOW, 0.6, 1.0, depth=10); trees(img, [(900, 520, 46)])
    track(img, w, 770); beds = train(img, engine_L(PAL['coral'], PAL['turquoise']), 3, 770)
    for (cx, bed), c in zip(beds, (PAL['golden'], PAL['turquoise'], PAL['lavender'])): stamp(img, block_L(c), cx, bed - 52, 124)   # three blank blocks: three sounds
    for cx, bed in beds: stamp(img, wagon_L(), cx, bed - (560 - 512) / 1024 * 196, 196)
    m, d = new_mask(w, h)                                                                                                   # the engine's "choo": three soft sound curves, no letters
    for r in (60, 100, 140): d.arc(P(110 - r, 520 - r, 110 + r, 520 + r), 215, 325, fill=255, width=16 * S)
    img.alpha_composite(solid(blur(m, 1), PAL['golden'], 0.95))
    for x, y, r in [(520, 110, 16), (930, 400, 12), (300, 250, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_phonicsExpress')

D = 'drawn entirely in the script'
FILES = {'cover_patternRailway': ('patternRailway', 'drawn in the script (engine, three wagons, track, hills) plus the approved cut-outs obj_apple and obj_ant as the loads'), 'railway_bg': ('patternRailway', D + ' (sky, hills, one level track with its rail top on row 520, plain meadow)'),
         'railway_engine': ('patternRailway', D), 'railway_carriage': ('patternRailway', D), 'cover_phonicsExpress': ('phonicsExpress', D + ' (engine, three wagons with blank blocks, sound curves; no letters)'),
         'phonics_bg': ('phonicsExpress', D + ' (sky, hills, trees, plain meadow)'), 'obj_locomotive': ('phonicsExpress', D), 'obj_carriage': ('phonicsExpress', D), 'obj_letter_block': ('phonicsExpress', D + ' (blank face: the app writes the letter)')}
def contact_sheet():
    names = list(FILES); cell = 300; sheet = Image.new('RGB', (len(names) * cell + 20, 40 + cell + 160), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 11 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch11.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); sheet.paste(im, (20 + i * cell, 40)); d.text((20 + i * cell, 40 + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; railway_bg(); cover_railway(); phonics_bg(); cover_phonics()
    for n, L in (('railway_engine', engine_L()), ('railway_carriage', wagon_L()), ('obj_locomotive', engine_L(PAL['coral'], PAL['turquoise'])), ('obj_carriage', coach_L()), ('obj_letter_block', block_L())): cut(L, n)
    contact_sheet()

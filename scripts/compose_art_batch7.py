#!/usr/bin/env python3
"""Artwork batch 7: cover and scenery CANDIDATES for Discover the Universe and From Seed to Flower (briefs in
art/specs/<id>-art.md). Same rules and helpers as the earlier batches: drawn here with Pillow/numpy in the approved
palette; no generation service, no downloads, no third-party art, no text; nothing of the approved Home or Plop is
redrawn or used. The bee asked for on the seed cover is a character and is NOT drawn (recorded as a gap).
Writes art/review/batch7/<name>.png only. Usage: python3 scripts/compose_art_batch7.py"""
import os, sys, math
import numpy as np
from PIL import Image, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch3 as B3
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, shadow, glow, shape, ell, rr, poly, sparkle, cloud, SHADE
from compose_art_batch2 import waves, GREEN, LEAF
B.OUT = os.path.join(B.ROOT, 'art/review/batch7')
LILAC = mix(PAL['lavender'], PAL['purple'], 0.25); SOIL = mix(PAL['wood'], PAL['purple'], 0.28)

# ---------- Discover the Universe ----------
def star(img, cx, cy, r, colour=PAL['golden']):
    pts = [(cx + (r if i % 2 == 0 else r * 0.45) * math.sin(i * math.pi / 5), cy - (r if i % 2 == 0 else r * 0.45) * math.cos(i * math.pi / 5)) for i in range(10)]
    glow(img, cx, cy, r * 2.4, PAL['ivory'], 0.4); shape(img, colour, lambda d: poly(d, pts), depth=max(2, r * 0.18), shade=0.2, shade_colour=PAL['amber'])
def moon(img, cx, cy, r):
    m, d = new_mask(img.size[0] // S, img.size[1] // S); ell(d, cx, cy, r, r); ell(d, cx + r * 0.42, cy - r * 0.18, r * 0.86, r * 0.86, 0)
    glow(img, cx, cy, r * 2.2, PAL['ivory'], 0.45); img.alpha_composite(B.toy(m, PAL['cream'], depth=r * 0.12, shade=0.3, shade_colour=PAL['golden']))
def planet(img, cx, cy, r, tilt=-18):
    layer = Image.new('RGBA', img.size); ring = mix(PAL['lavender'], PAL['ivory'], 0.45)
    back, d = new_mask(img.size[0] // S, img.size[1] // S); ell(d, cx, cy, r * 1.9, r * 0.5); ell(d, cx, cy, r * 1.45, r * 0.3, 0); layer.alpha_composite(B.toy(back, ring, depth=max(2, r * 0.05), shade=0.2))
    shape(layer, PAL['peach'], lambda d: ell(d, cx, cy, r, r), depth=r * 0.22, shade=0.3, shade_colour=PAL['coral'])
    front, d = new_mask(img.size[0] // S, img.size[1] // S); ell(d, cx, cy, r * 1.9, r * 0.5); ell(d, cx, cy, r * 1.45, r * 0.3, 0); d.rectangle(P(cx - r * 2, cy - r, cx + r * 2, cy), fill=0)   # the near half of the ring passes in front
    layer.alpha_composite(B.toy(front, ring, depth=max(2, r * 0.05), shade=0.2))
    layer = layer.rotate(tilt, resample=Image.BICUBIC, center=P(cx, cy)); shadow(img, layer.getchannel('A'), 0, 8, 10, 0.18); img.alpha_composite(layer)
def rocket(img, cx, cy, k, tilt=-28):
    layer = Image.new('RGBA', img.size)
    shape(layer, PAL['coral'], lambda d: (poly(d, [(cx - 44 * k, cy + 40 * k), (cx - 96 * k, cy + 130 * k), (cx - 40 * k, cy + 110 * k)]), poly(d, [(cx + 44 * k, cy + 40 * k), (cx + 96 * k, cy + 130 * k), (cx + 40 * k, cy + 110 * k)])), depth=max(2, 5 * k))
    shape(layer, PAL['golden'], lambda d: poly(d, [(cx - 30 * k, cy + 112 * k), (cx + 30 * k, cy + 112 * k), (cx, cy + 190 * k)]), depth=max(2, 5 * k), shade=0.2, shade_colour=PAL['amber'])
    shape(layer, PAL['turquoise'], lambda d: (ell(d, cx, cy - 20 * k, 56 * k, 130 * k), rr(d, cx - 50 * k, cy + 10 * k, cx + 50 * k, cy + 118 * k, 18 * k)), depth=max(3, 12 * k))
    shape(layer, PAL['coral'], lambda d: (ell(d, cx, cy - 20 * k, 56 * k, 130 * k), d.rectangle(P(cx - 80 * k, cy - 84 * k, cx + 80 * k, cy + 200 * k), fill=0)), depth=max(2, 8 * k))      # the nose cap
    shape(layer, PAL['cream'], lambda d: ell(d, cx, cy - 20 * k, 30 * k, 30 * k), depth=max(2, 5 * k)); shape(layer, mix(PAL['sky'], PAL['ivory'], 0.3), lambda d: ell(d, cx, cy - 20 * k, 20 * k, 20 * k), depth=max(2, 4 * k), light=0.6)
    layer = layer.rotate(tilt, resample=Image.BICUBIC, center=P(cx, cy)); shadow(img, layer.getchannel('A'), 0, 8, 10, 0.18); img.alpha_composite(layer)
def telescope(img, cx, base, k):
    """A toy telescope on a tripod, pointing up to the right; (cx, base) is where the tripod stands."""
    for dx in (-110, 0, 110): shape(img, PAL['wood'], lambda d: poly(d, [(cx - 14 * k, base - 250 * k), (cx + 14 * k, base - 250 * k), (cx + (dx + 16) * k, base), (cx + (dx - 16) * k, base)]), shadow_at=(0, 6 * k, 6 * k, 0.18), depth=max(2, 6 * k))
    layer = Image.new('RGBA', img.size); y = base - 290 * k
    shape(layer, PAL['turquoise'], lambda d: rr(d, cx - 250 * k, y - 46 * k, cx + 70 * k, y + 46 * k, 30 * k), depth=max(3, 14 * k))
    shape(layer, mix(PAL['turquoise'], PAL['ivory'], 0.2), lambda d: rr(d, cx + 30 * k, y - 66 * k, cx + 270 * k, y + 66 * k, 34 * k), depth=max(3, 16 * k))
    for bx in (cx - 240 * k, cx + 20 * k, cx + 236 * k): shape(layer, PAL['golden'], lambda d: rr(d, bx, y - 74 * k, bx + 40 * k, y + 74 * k, 14 * k), depth=max(2, 7 * k), shade=0.25, shade_colour=PAL['amber'])
    layer = layer.rotate(34, resample=Image.BICUBIC, center=P(cx, y)); shadow(img, layer.getchannel('A'), 0, 10 * k, 10 * k, 0.2); img.alpha_composite(layer)
    shape(img, PAL['coral'], lambda d: ell(d, cx, y, 30 * k, 30 * k), depth=max(2, 7 * k))
def night(w, h, low): return vgrad(w, h, [(0, LILAC), (0.4 * low, PAL['lavender']), (low, mix(PAL['lavender'], PAL['ivory'], 0.5)), (1, mix(PAL['lavender'], PAL['ivory'], 0.6))])
def universe_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, LILAC), (300 / h, mix(PAL['lavender'], PAL['ivory'], 0.30)), (780 / h, mix(PAL['lavender'], PAL['ivory'], 0.38)), (1, mix(PAL['lavender'], PAL['ivory'], 0.4))])   # the centre stays plain for the telescope
    for x, y, r in [(120, 150, 15), (330, 90, 11), (560, 190, 13), (790, 110, 15), (930, 260, 11), (70, 300, 10)]: star(img, x, y, r)
    waves(img, 800, 16, mix(GREEN, PAL['lavender'], 0.25), 0.6, 0.7); waves(img, 850, 12, GREEN, 2.2, 0.9)
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, GREEN))                     # the hill carries on to the bottom edge
    B.finish(img, w, h, 'universe_bg')
def cover_universe():
    w = h = 1024; img = night(w, h, 0.8); glow(img, 512, 420, 560, PAL['ivory'], 0.35)
    waves(img, 810, 18, mix(GREEN, PAL['lavender'], 0.25), 0.6, 0.7); waves(img, 870, 12, GREEN, 2.2, 0.9)
    moon(img, 230, 220, 110); planet(img, 760, 250, 84); rocket(img, 520, 190, 0.62)
    telescope(img, 430, 900, 1.0)
    for x, y, r in [(420, 110, 14), (900, 480, 13), (110, 460, 12), (640, 430, 10), (880, 110, 11)]: star(img, x, y, r)
    B.finish(img, w, h, 'cover_discoverUniverse')

# ---------- From Seed to Flower ----------
def pot(img, cx, base, k):
    shape(img, PAL['coral'], lambda d: poly(d, [(cx - 78 * k, base - 150 * k), (cx + 78 * k, base - 150 * k), (cx + 58 * k, base), (cx - 58 * k, base)]), shadow_at=(0, 10 * k, 10 * k, 0.22), depth=max(3, 12 * k))
    shape(img, SOIL, lambda d: ell(d, cx, base - 168 * k, 78 * k, 20 * k), depth=max(2, 4 * k), shade=0.15)
    shape(img, mix(PAL['coral'], PAL['peach'], 0.35), lambda d: rr(d, cx - 92 * k, base - 176 * k, cx + 92 * k, base - 132 * k, 16 * k), depth=max(3, 8 * k))
def stem(img, cx, y0, y1, k): shape(img, LEAF, lambda d: rr(d, cx - 8 * k, y1, cx + 8 * k, y0, 7 * k), depth=max(2, 4 * k), shade=0.2)
def leaves(img, cx, y, k, s=1.0):
    for sx in (-1, 1):
        layer = Image.new('RGBA', img.size); shape(layer, GREEN, lambda d: ell(d, cx + sx * 44 * k * s, y, 44 * k * s, 20 * k * s), depth=max(2, 5 * k), shade=0.25, shade_colour=LEAF)
        img.alpha_composite(layer.rotate(sx * 28, resample=Image.BICUBIC, center=P(cx, y)))
def plant(img, cx, base, k, stage):
    top = base - 176 * k                                                                                             # the plant goes in first, the pot rim covers its foot
    if stage == 1: stem(img, cx, top + 20 * k, top - 70 * k, k); leaves(img, cx, top - 66 * k, k, 0.8)
    if stage >= 2:
        hgt = 190 if stage == 2 else 250; stem(img, cx, top + 20 * k, top - hgt * k, k); leaves(img, cx, top - 70 * k, k); leaves(img, cx, top - 150 * k, k, 0.8)
        if stage == 2: shape(img, PAL['peach'], lambda d: ell(d, cx, top - (hgt + 26) * k, 30 * k, 44 * k), depth=max(2, 8 * k), shade_colour=PAL['coral']); shape(img, LEAF, lambda d: ell(d, cx, top - (hgt - 6) * k, 30 * k, 16 * k), depth=3, shade=0.2)
        if stage == 3:
            fy = top - (hgt + 30) * k
            for a in range(0, 360, 60): shape(img, PAL['lavender'], lambda d: ell(d, cx + 52 * k * math.cos(math.radians(a)), fy + 52 * k * math.sin(math.radians(a)), 36 * k, 36 * k), depth=max(2, 8 * k), shade=0.25)
            shape(img, PAL['golden'], lambda d: ell(d, cx, fy, 34 * k, 34 * k), depth=max(2, 8 * k), shade=0.25, shade_colour=PAL['amber'])
    pot(img, cx, base, k)
    if stage == 0: shape(img, mix(PAL['wood'], PAL['cream'], 0.35), lambda d: ell(d, cx, top + 4 * k, 22 * k, 13 * k), depth=3, shade=0.25)   # the seed on the soil
def seed_bg():
    w, h = 1024, 1536; img = B3.wall(w, h, 860); glow(img, 512, 420, 560, PAL['ivory'], 0.45)
    shape(img, PAL['wood'], lambda d: rr(d, 150, 120, 874, 730, 30), shadow_at=(0, 10, 14, 0.22), depth=14)          # the open shed window
    m, d = new_mask(w, h); rr(d, 190, 160, 834, 690, 14); pane = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.4)), (0.3, mix(PAL['sky'], PAL['ivory'], 0.72)), (1, PAL['ivory'])]); view = Image.new('RGBA', img.size); view.alpha_composite(pane)
    waves(view, 610, 12, mix(GREEN, PAL['ivory'], 0.3), 1.0, 0.8, depth=8); waves(view, 650, 8, GREEN, 3.0, 1.1, depth=8); view.putalpha(ImageChops.multiply(view.getchannel('A'), m)); img.alpha_composite(view)
    lip = ImageChops.subtract(m, ImageChops.offset(m, 0, 14 * S)); img.alpha_composite(solid(blur(lip, 7), SHADE, 0.16))
    shape(img, mix(PAL['wood'], PAL['cream'], 0.2), lambda d: rr(d, 110, 716, 914, 770, 22), shadow_at=(0, 8, 10, 0.2), depth=10)   # the sill
    B.wood_front(img, 850, h); B.finish(img, w, h, 'seed_bg')
def cover_seed():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.6, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); glow(img, 620, 300, 560, PAL['ivory'], 0.55)
    cloud(img, 250, 150, 0.6, 0.95); waves(img, 640, 16, mix(GREEN, PAL['ivory'], 0.3), 1.0, 0.8, depth=10)
    B.wood_front(img, 760, h); shape(img, mix(PAL['wood'], PAL['cream'], 0.2), lambda d: rr(d, -20, 730, w + 20, 790, 20), shadow_at=(0, 8, 10, 0.2), depth=10)   # the bench top
    for i, cx in enumerate((176, 400, 624, 848)): plant(img, cx, 760, 0.95, i)
    for x, y, r in [(520, 120, 16), (930, 330, 12), (90, 400, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_seedToFlower')

FILES = {'cover_discoverUniverse': ('discoverUniverse', 'drawn entirely in the script (telescope, moon, ringed planet, rocket, stars, hill)'), 'universe_bg': ('discoverUniverse', 'drawn entirely in the script (lavender night sky, six stars, grassy hill)'),
         'cover_seedToFlower': ('seedToFlower', 'drawn entirely in the script (four pots: seed, sprout, bud, flower; the bee in the brief is a character and is left out)'), 'seed_bg': ('seedToFlower', 'drawn entirely in the script (shed window with garden, sill, wooden bench front)')}
SHEET = [('discoverUniverse', 'Discover the Universe', 'universe_bg', 0.5, 3), ('seedToFlower', 'From Seed to Flower', 'seed_bg', 0.5, 3)]
def contact_sheet():
    B.GAMES = SHEET; B.SHEET_TITLE = 'Artwork batch 7 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch7.py'; B.contact_sheet()

if __name__ == '__main__':
    for f in (universe_bg, cover_universe, seed_bg, cover_seed, contact_sheet): f()

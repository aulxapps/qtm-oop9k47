#!/usr/bin/env python3
"""Artwork batch 3: cover and scenery CANDIDATES for the next question games whose rounds need no character art, in
tracker order: Number Construction Site, Little Weather Scientist, Little Recycling Centre (briefs in
art/specs/<id>-art.md). Same rules and helpers as batches 1 and 2: drawn here with Pillow/numpy in the approved
palette; no generation service, no downloads, no third-party art, no text or numbers; nothing of the approved Home or
Plop is redrawn or used. Writes art/review/batch3/<name>.png only. Usage: python3 scripts/compose_art_batch3.py"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch2 as B2
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shadow, glow, shape, ell, rr, poly, arch, sparkle, cloud, SHADE
from compose_art_batch2 import waves, GREEN, LEAF, SAND, SEA
B.OUT = os.path.join(B.ROOT, 'art/review/batch3')
DEEP_SAND = mix(SAND, PAL['peach'], 0.45)

# ---------- Number Construction Site ----------
def fence(img, w, y0, y1):
    def draw(d):
        d.rectangle(P(0, y0 + 34, w, y0 + 52), fill=255); d.rectangle(P(0, y1 - 40, w, y1 - 22), fill=255)
        for x in range(10, w, 74): rr(d, x, y0, x + 44, y1, 14)
    shape(img, PAL['cream'], draw, shadow_at=(0, 6, 8, 0.16), depth=6, shade=0.22, shade_colour=PAL['peach'])
def block(img, x, y, s, colour=None):
    shape(img, colour or PAL['golden'], lambda d: rr(d, x, y - s, x + s, y, s * 0.16), shadow_at=(0, s * 0.05, s * 0.06, 0.22), depth=max(3, s * 0.07), shade=0.3, shade_colour=PAL['coral'])
def digger(img, x, y, k=1.0):
    """A toy digger, side view, facing right; (x, y) is where its left wheel meets the ground."""
    body = PAL['turquoise']; arm = PAL['golden']
    m, d = new_mask(img.size[0] // S, img.size[1] // S)
    d.line([P(x + 250 * k, y - 190 * k), P(x + 390 * k, y - 330 * k), P(x + 500 * k, y - 190 * k)], fill=255, width=int(34 * k * S), joint='curve'); ell(d, x + 390 * k, y - 330 * k, 24 * k, 24 * k)
    shadow(img, m, 0, 6 * k, 6 * k, 0.2); img.alpha_composite(toy(m, arm, depth=max(2, 6 * k), shade_colour=PAL['coral']))                                         # the arm
    shape(img, PAL['coral'], lambda d: poly(d, [(x + 452 * k, y - 206 * k), (x + 560 * k, y - 196 * k), (x + 546 * k, y - 96 * k), (x + 470 * k, y - 80 * k), (x + 440 * k, y - 130 * k)]), shadow_at=(0, 6 * k, 6 * k, 0.2), depth=max(3, 9 * k))   # the bucket
    shape(img, body, lambda d: rr(d, x - 30 * k, y - 190 * k, x + 290 * k, y - 60 * k, 34 * k), shadow_at=(0, 10 * k, 10 * k, 0.24), depth=max(3, 12 * k))
    shape(img, body, lambda d: rr(d, x + 20 * k, y - 330 * k, x + 200 * k, y - 160 * k, 30 * k), depth=max(3, 10 * k))                                          # the cab
    shape(img, mix(PAL['sky'], PAL['ivory'], 0.35), lambda d: rr(d, x + 46 * k, y - 304 * k, x + 174 * k, y - 196 * k, 16 * k), depth=max(2, 5 * k), light=0.6)
    for wx, r in ((x + 20 * k, 62 * k), (x + 220 * k, 62 * k)):
        shape(img, mix(PAL['lavender'], PAL['purple'], 0.38), lambda d: ell(d, wx, y - r, r, r), depth=max(3, 10 * k)); shape(img, PAL['cream'], lambda d: ell(d, wx, y - r, r * 0.4, r * 0.4), depth=max(2, 3 * k))
def numcon_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.25, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); glow(img, 512, 180, 480, PAL['ivory'], 0.5)
    cloud(img, 230, 120, 0.55, 0.9); cloud(img, 800, 170, 0.5, 0.9)
    m, d = new_mask(w, h); d.rectangle(P(0, 396, w, h), fill=255)
    ground = vgrad(w, h, [(0, mix(SAND, PAL['ivory'], 0.12)), (420 / h, mix(SAND, PAL['ivory'], 0.12)), (620 / h, mix(SAND, PAL['ivory'], 0.04)), (700 / h, DEEP_SAND), (1, mix(DEEP_SAND, PAL['coral'], 0.10))]); ground.putalpha(m); img.alpha_composite(ground)
    fence(img, w, 270, 410)
    edge, d = new_mask(w, h); d.rectangle(P(0, 628, w, 640), fill=255); img.alpha_composite(solid(blur(edge, 5), PAL['coral'], 0.30))                            # the level strip ends in a soft step
    B.finish(img, w, h, 'numcon_bg')
def cover_numcon():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.6, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); glow(img, 512, 330, 600, PAL['ivory'], 0.55)
    cloud(img, 220, 150, 0.7, 0.95); cloud(img, 820, 210, 0.55, 0.9); fence(img, w, 470, 640)
    m, d = new_mask(w, h); d.rectangle(P(0, 620, w, h), fill=255); g = vgrad(w, h, [(0, SAND), (0.6, mix(SAND, PAL['ivory'], 0.1)), (1, DEEP_SAND)]); g.putalpha(m); img.alpha_composite(g)
    digger(img, 110, 880, 0.92)
    for bx, by in [(660, 880), (810, 880), (735, 730)]: block(img, bx, by, 150)                                                                                 # a neat stack of three
    for x, y, r in [(540, 110, 18), (930, 430, 13), (70, 330, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_numberConstruction')

# ---------- Little Weather Scientist ----------
def wall(w, h, floor_y):
    img = vgrad(w, h, [(0, mix(PAL['cream'], PAL['ivory'], 0.25)), (floor_y / h, mix(PAL['cream'], PAL['peach'], 0.22)), (1, PAL['ivory'])])
    return img
def weather_bg():
    w, h = 1024, 1536; img = wall(w, h, 860); glow(img, 512, 400, 560, PAL['ivory'], 0.5)
    shape(img, PAL['wood'], lambda d: ell(d, 512, 420, 340, 340), shadow_at=(0, 10, 14, 0.22), depth=14)                                                          # the big round window frame
    m, d = new_mask(w, h); ell(d, 512, 420, 298, 298); pane = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.45)), (0.5, mix(PAL['sky'], PAL['ivory'], 0.72)), (1, PAL['ivory'])]); pane.putalpha(m); img.alpha_composite(pane)   # plain pale sky
    lip = ImageChops.subtract(m, ImageChops.offset(m, 0, 14 * S)); img.alpha_composite(solid(blur(lip, 7), SHADE, 0.16))
    shape(img, mix(PAL['lavender'], PAL['ivory'], 0.35), lambda d: rr(d, 120, 770, 904, 850, 40), shadow_at=(0, 8, 10, 0.2), depth=14)                           # the window-seat cushion
    B.wood_front(img, 850, h); B.finish(img, w, h, 'weather_bg')
def umbrella(img, cx, cy, r, tilt=0):
    layer = Image.new('RGBA', img.size); cols = [PAL['turquoise'], PAL['cream'], PAL['coral'], PAL['cream'], PAL['turquoise']]
    shape(layer, PAL['wood'], lambda d: (rr(d, cx - 7, cy - r * 0.2, cx + 7, cy + r * 1.05, 6), d.arc(P(cx - 52, cy + r * 0.85, cx + 6, cy + r * 1.25), 0, 180, fill=255, width=14 * S)), depth=3)
    for i, c in enumerate(cols):
        a0, a1 = 180 + i * 36, 180 + (i + 1) * 36
        def seg(d):
            d.pieslice(P(cx - r, cy - r, cx + r, cy + r), a0, a1, fill=255); x0 = cx + r * math.cos(math.radians(a0)); x1 = cx + r * math.cos(math.radians(a1)); ell(d, (x0 + x1) / 2, cy, abs(x1 - x0) / 2, r * 0.10, 0)
        shape(layer, c, seg, depth=7, shade=0.22)
    shape(layer, PAL['golden'], lambda d: ell(d, cx, cy - r, 12, 12), depth=3)
    if tilt: layer = layer.rotate(tilt, resample=Image.BICUBIC, center=P(cx, cy))
    shadow(img, layer.getchannel('A'), 6, 10, 10, 0.2); img.alpha_composite(layer)
def kite(img, cx, cy, s):
    m, d = new_mask(img.size[0] // S, img.size[1] // S); pts = [(cx, cy + s * 1.2), (cx - 40, cy + s * 1.8), (cx + 30, cy + s * 2.4), (cx - 20, cy + s * 3.0)]
    d.line([P(*p) for p in pts], fill=255, width=max(5, round(s / 20)) * S, joint='curve'); img.alpha_composite(solid(m, PAL['wood'], 1.0 if s > 120 else 0.9))
    for (px, py), c in zip(pts[1:], [PAL['coral'], PAL['turquoise'], PAL['golden']]): shape(img, c, lambda d: poly(d, [(px - 26, py - 12), (px, py), (px - 26, py + 12), (px + 26, py - 12), (px, py), (px + 26, py + 12)]), depth=3)
    shape(img, PAL['lavender'], lambda d: poly(d, [(cx, cy - s), (cx + s * 0.75, cy), (cx, cy + s * 1.2), (cx - s * 0.75, cy)]), shadow_at=(6, 10, 10, 0.2), depth=8)
    shape(img, PAL['golden'], lambda d: poly(d, [(cx, cy - s), (cx + s * 0.75, cy), (cx, cy)]), depth=5, shade=0.15); shape(img, PAL['peach'], lambda d: poly(d, [(cx, cy), (cx, cy + s * 1.2), (cx - s * 0.75, cy)]), depth=5, shade=0.15)
def cover_weather():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.22)), (0.7, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); glow(img, 620, 300, 520, PAL['ivory'], 0.6)
    waves(img, 800, 22, mix(GREEN, PAL['ivory'], 0.3), 1.0, 0.8); waves(img, 880, 14, GREEN, 3.0, 1.1)
    sx, sy = 600, 300                                                                                                                                              # the sun, peeking from behind a cloud
    for a in range(0, 360, 30): shape(img, mix(PAL['golden'], PAL['ivory'], 0.25), lambda d: poly(d, [(sx + 150 * math.cos(math.radians(a - 7)), sy + 150 * math.sin(math.radians(a - 7))), (sx + 215 * math.cos(math.radians(a)), sy + 215 * math.sin(math.radians(a))), (sx + 150 * math.cos(math.radians(a + 7)), sy + 150 * math.sin(math.radians(a + 7)))]), depth=3, shade=0.1)
    shape(img, PAL['golden'], lambda d: ell(d, sx, sy, 135, 135), shadow_at=(0, 8, 12, 0.18), depth=22, shade=0.25, shade_colour=PAL['amber'])
    cloud(img, 470, 400, 1.15)
    shape(img, PAL['cream'], lambda d: rr(d, 196, 600, 216, 900, 8), depth=4); shape(img, PAL['ivory'], lambda d: rr(d, 120, 470, 292, 620, 22), shadow_at=(0, 8, 10, 0.22), depth=9, shade_colour=PAL['lavender'])   # the little weather station
    for y in (504, 540, 576): shape(img, mix(PAL['lavender'], PAL['ivory'], 0.4), lambda d: rr(d, 138, y, 274, y + 14, 6), depth=2)
    shape(img, PAL['coral'], lambda d: (rr(d, 108, 444, 304, 480, 14), rr(d, 200, 380, 212, 450, 5), poly(d, [(150, 372), (250, 372), (250, 356), (282, 384), (250, 412), (250, 396), (150, 396)])), depth=5)
    umbrella(img, 760, 720, 190, tilt=-10); kite(img, 190, 190, 86)
    for x, y, r in [(900, 120, 16), (400, 110, 13), (940, 560, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_weatherScientist')

# ---------- Little Recycling Centre ----------
LIDS = [mix(PAL['sky'], PAL['lavender'], 0.45), PAL['golden'], (122, 196, 110)]
def bin_icon(img, kind, cx, cy, s):
    if kind == 0:                                                                                                                                                  # a sheet of paper
        shape(img, PAL['ivory'], lambda d: rr(d, cx - s * 0.55, cy - s * 0.7, cx + s * 0.55, cy + s * 0.7, s * 0.08), depth=3, shade_colour=PAL['lavender'])
        for i in range(3): shape(img, mix(PAL['lavender'], PAL['ivory'], 0.3), lambda d: rr(d, cx - s * 0.36, cy - s * 0.4 + i * s * 0.32, cx + s * 0.36, cy - s * 0.3 + i * s * 0.32, 3), depth=1)
    elif kind == 1:                                                                                                                                                # a bottle and a can
        shape(img, PAL['turquoise'], lambda d: (rr(d, cx - s * 0.62, cy - s * 0.25, cx - s * 0.1, cy + s * 0.7, s * 0.14), rr(d, cx - s * 0.46, cy - s * 0.75, cx - s * 0.26, cy - s * 0.1, s * 0.08)), depth=4)
        shape(img, PAL['coral'], lambda d: rr(d, cx + s * 0.1, cy - s * 0.2, cx + s * 0.62, cy + s * 0.7, s * 0.12), depth=4)
    else:                                                                                                                                                          # an apple core and a leaf
        shape(img, PAL['cream'], lambda d: rr(d, cx - s * 0.2, cy - s * 0.5, cx + s * 0.2, cy + s * 0.5, s * 0.14), depth=3)
        shape(img, PAL['coral'], lambda d: (ell(d, cx, cy - s * 0.52, s * 0.42, s * 0.2), ell(d, cx, cy + s * 0.52, s * 0.42, s * 0.2)), depth=4); shape(img, LEAF, lambda d: ell(d, cx + s * 0.34, cy - s * 0.82, s * 0.26, s * 0.12), depth=2)
def bin_(img, cx, base, k, kind, face=True):
    lid = LIDS[kind]; bodyc = mix(lid, PAL['ivory'], 0.38); w2, hh = 130 * k, 330 * k
    for wx in (cx - 84 * k, cx + 84 * k): shape(img, mix(PAL['lavender'], PAL['purple'], 0.38), lambda d: ell(d, wx, base - 6 * k, 30 * k, 30 * k), depth=max(2, 6 * k))
    shape(img, bodyc, lambda d: poly(d, [(cx - w2, base - hh), (cx + w2, base - hh), (cx + w2 * 0.86, base - 20 * k), (cx - w2 * 0.86, base - 20 * k)]), shadow_at=(0, 12 * k, 14 * k, 0.24), depth=max(3, 16 * k))
    shape(img, lid, lambda d: rr(d, cx - w2 - 16 * k, base - hh - 44 * k, cx + w2 + 16 * k, base - hh + 14 * k, 24 * k), shadow_at=(0, 6 * k, 6 * k, 0.2), depth=max(3, 9 * k))
    shape(img, PAL['ivory'], lambda d: rr(d, cx - 70 * k, base - 178 * k, cx + 70 * k, base - 50 * k, 20 * k), depth=max(2, 5 * k), shade=0.2); bin_icon(img, kind, cx, base - 114 * k, 56 * k)
    if face:                                                                                                                                                       # a smile: soft purple, never black
        eye = mix(SHADE, PAL['purple'], 0.3)
        for ex in (cx - 46 * k, cx + 46 * k): shape(img, eye, lambda d: ell(d, ex, base - 262 * k, 13 * k, 15 * k), depth=2, light=0.6); 
        m, d = new_mask(img.size[0] // S, img.size[1] // S); d.arc(P(cx - 34 * k, base - 262 * k, cx + 34 * k, base - 204 * k), 20, 160, fill=255, width=int(9 * k * S)); img.alpha_composite(solid(m, eye, 0.95))
        for ex in (cx - 78 * k, cx + 78 * k): shape(img, PAL['peach'], lambda d: ell(d, ex, base - 226 * k, 16 * k, 10 * k), depth=2, shade=0.0)
def truck(img, x, y, k=1.0):
    shape(img, mix(PAL['turquoise'], PAL['ivory'], 0.15), lambda d: rr(d, x, y - 150 * k, x + 250 * k, y - 20 * k, 22 * k), shadow_at=(0, 8 * k, 8 * k, 0.2), depth=max(3, 10 * k))
    shape(img, PAL['turquoise'], lambda d: rr(d, x + 256 * k, y - 118 * k, x + 360 * k, y - 20 * k, 22 * k), depth=max(3, 9 * k)); shape(img, mix(PAL['sky'], PAL['ivory'], 0.35), lambda d: rr(d, x + 286 * k, y - 100 * k, x + 346 * k, y - 62 * k, 9 * k), depth=2, light=0.6)
    shape(img, PAL['ivory'], lambda d: ell(d, x + 125 * k, y - 86 * k, 40 * k, 40 * k), depth=4, shade=0.2); m, d = new_mask(img.size[0] // S, img.size[1] // S)
    for a in (90, 210, 330): d.arc(P(x + 101 * k, y - 110 * k, x + 149 * k, y - 62 * k), a, a + 80, fill=255, width=int(8 * k * S))                                # three curved strokes: "round and round"
    img.alpha_composite(solid(m, LEAF, 0.95))
    for wx in (x + 62 * k, x + 300 * k): shape(img, mix(PAL['lavender'], PAL['purple'], 0.38), lambda d: ell(d, wx, y - 16 * k, 30 * k, 30 * k), depth=max(2, 6 * k)); shape(img, PAL['cream'], lambda d: ell(d, wx, y - 16 * k, 11 * k, 11 * k), depth=2)
def recycling_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.22, mix(PAL['sky'], PAL['ivory'], 0.78)), (1, PAL['ivory'])]); cloud(img, 250, 110, 0.55, 0.9)
    m, d = new_mask(w, h); d.rectangle(P(0, 330, w, 900), fill=255); yard = vgrad(w, h, [(0, mix(PAL['cream'], PAL['ivory'], 0.2)), (330 / h, mix(PAL['cream'], PAL['ivory'], 0.2)), (900 / h, mix(PAL['cream'], PAL['peach'], 0.3)), (1, PAL['ivory'])]); yard.putalpha(m); img.alpha_composite(yard)   # the yard wall
    shape(img, PAL['coral'], lambda d: rr(d, -20, 312, w + 20, 352, 16), shadow_at=(0, 6, 8, 0.18), depth=7); truck(img, 600, 326, 0.9)
    shape(img, mix(PAL['wood'], PAL['cream'], 0.35), lambda d: (rr(d, 170, 800, 214, 900, 10), rr(d, 810, 800, 854, 900, 10)), depth=6)                          # the plain sorting table
    shape(img, mix(PAL['wood'], PAL['cream'], 0.2), lambda d: rr(d, 110, 740, 914, 812, 26), shadow_at=(0, 10, 12, 0.22), depth=12)
    m, d = new_mask(w, h); d.rectangle(P(0, 900, w, h), fill=255); pave = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['ivory'], 0.52)), (1, mix(PAL['lavender'], PAL['ivory'], 0.44))]); pave.putalpha(m); img.alpha_composite(pave)   # clean paving
    lines, d = new_mask(w, h)
    for y in range(900, h, 150): d.rectangle(P(0, y, w, y + 3), fill=255)
    for j, y in enumerate(range(900, h, 150)):
        for x in range((j % 2) * 128, w, 256): d.rectangle(P(x, y, x + 3, y + 150), fill=255)
    img.alpha_composite(solid(blur(lines, 0.6), PAL['ivory'], 0.55)); B.finish(img, w, h, 'recycling_bg')
def cover_recycling():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.62, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); glow(img, 512, 360, 600, PAL['ivory'], 0.55)
    cloud(img, 200, 140, 0.65, 0.95); cloud(img, 850, 190, 0.5, 0.9); waves(img, 640, 14, mix(GREEN, PAL['ivory'], 0.3), 1.0, 0.8, depth=10)
    m, d = new_mask(w, h); d.rectangle(P(0, 700, w, h), fill=255); pave = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['ivory'], 0.55)), (1, mix(PAL['lavender'], PAL['ivory'], 0.42))]); pave.putalpha(m); img.alpha_composite(pave)
    for i, cx in enumerate((352, 596, 840)): bin_(img, cx, 900, 0.84, i)                                                                                           # three smiling bins in a row
    dots, d = new_mask(w, h)                                                                                                                                       # hop paths
    for x0, y0 in ((110, 610), (180, 470), (110, 800)):
        for t in np.linspace(0.2, 0.8, 4): ell(d, x0 + 90 * t, y0 - 70 * math.sin(t * math.pi) + 40 * t, 6, 6)
    img.alpha_composite(solid(dots, PAL['golden'], 0.9))
    n = Image.new('RGBA', img.size); shape(n, PAL['ivory'], lambda d: rr(d, 74, 500, 204, 600, 12), depth=5, shade_colour=PAL['lavender'])                         # a folded newspaper (plain bars, no words)
    for i in range(3): shape(n, mix(PAL['lavender'], PAL['ivory'], 0.25), lambda d: rr(d, 90, 520 + i * 24, 188 - i * 20, 532 + i * 24, 5), depth=1)
    n = n.rotate(12, resample=Image.BICUBIC, center=P(139, 550)); shadow(img, n.getchannel('A'), 4, 8, 8, 0.2); img.alpha_composite(n)
    b = Image.new('RGBA', img.size); shape(b, PAL['turquoise'], lambda d: (rr(d, 130, 330, 200, 470, 22), rr(d, 150, 270, 180, 350, 10)), depth=8); shape(b, PAL['golden'], lambda d: rr(d, 146, 258, 184, 280, 6), depth=3)
    b = b.rotate(-16, resample=Image.BICUBIC, center=P(165, 380)); shadow(img, b.getchannel('A'), 4, 8, 8, 0.2); img.alpha_composite(b)                            # a bottle
    shape(img, PAL['cream'], lambda d: rr(d, 102, 720, 142, 810, 16), shadow_at=(4, 8, 8, 0.2), depth=5)                                                            # an apple core
    shape(img, PAL['coral'], lambda d: (ell(d, 122, 716, 44, 22), ell(d, 122, 814, 44, 22)), depth=6); shape(img, PAL['wood'], lambda d: rr(d, 118, 676, 126, 704, 4), depth=2); shape(img, LEAF, lambda d: ell(d, 146, 684, 22, 10), depth=2)
    for x, y, r in [(520, 110, 18), (940, 470, 13), (400, 300, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_recyclingCentre')

FILES = {'cover_numberConstruction': ('numberConstruction', 'drawn entirely in the script (digger, three blocks, fence, sand)'), 'numcon_bg': ('numberConstruction', 'drawn entirely in the script (sky, fence, level sandy strip, sand)'),
         'cover_weatherScientist': ('weatherScientist', 'drawn entirely in the script (sun behind a cloud, weather station, umbrella, kite)'), 'weather_bg': ('weatherScientist', 'drawn entirely in the script (round window, cushion, wooden shelf)'),
         'cover_recyclingCentre': ('recyclingCentre', 'drawn entirely in the script (three smiling bins, newspaper, bottle, apple core)'), 'recycling_bg': ('recyclingCentre', 'drawn entirely in the script (yard, truck, sorting table, paving)')}
SHEET = [('numberConstruction', 'Number Construction Site', 'numcon_bg', 0.5, 3), ('weatherScientist', 'Little Weather Scientist', 'weather_bg', 0.5, 3), ('recyclingCentre', 'Little Recycling Centre', 'recycling_bg', 0.5, 3)]
def contact_sheet():
    B.GAMES = SHEET; B.SHEET_TITLE = 'Artwork batch 3 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch3.py'; B.contact_sheet()

if __name__ == '__main__':
    for f in (numcon_bg, cover_numcon, weather_bg, cover_weather, recycling_bg, cover_recycling, contact_sheet): f()

#!/usr/bin/env python3
"""Artwork batch 1: cover and scenery CANDIDATES for Big and Small World, Puzzle Kingdom, Shadow Theatre, Memory
Mansion and Musical Rainbow, to the briefs in art/specs/<id>-art.md.

Everything is drawn here with Pillow/numpy in the approved palette, or composed from OWNED, already approved layers
(Panda pose, obj_apple, obj_ant, obj_aeroplane, obj_alligator). No generation service, no downloads, no third-party
art, no text. Nothing of the approved Home or Plop is redrawn or used.

Writes art/review/batch1/<name>.png only (not the app bundle). Deterministic: the same script gives the same files.
Usage: python3 scripts/compose_art_batch1.py"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = lambda p: os.path.join(ROOT, 'PoopMachine/Art', p)
OUT = os.path.join(ROOT, 'art/review/batch1')
S = 2                                                     # supersampling
PAL = dict(purple=(113, 54, 184), lavender=(181, 154, 233), turquoise=(88, 199, 192), sky=(140, 206, 242), golden=(255, 200, 77), amber=(244, 168, 76),
           peach=(255, 182, 141), coral=(233, 148, 91), mint=(142, 213, 168), cream=(255, 240, 217), ivory=(255, 248, 238), wood=(201, 149, 104), white=(255, 255, 255))
SHADE = (104, 74, 160)                                    # shadows are soft purple, never grey or black
mix = lambda a, b, t: tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
P = lambda *v: tuple(round(x * S) for x in v)
blur = lambda im, r: im.filter(ImageFilter.GaussianBlur(r * S))

def vgrad(w, h, stops):
    """Vertical gradient; stops = [(row 0…1, colour)]."""
    ys = np.linspace(0, 1, h * S); pos = [s[0] for s in stops]
    cols = np.stack([np.interp(ys, pos, [s[1][c] for s in stops]) for c in range(3)], axis=1)
    return Image.fromarray(np.repeat(cols[:, None, :], w * S, axis=1).astype(np.uint8), 'RGB').convert('RGBA')
def new_mask(w, h): m = Image.new('L', (w * S, h * S), 0); return m, ImageDraw.Draw(m)
def solid(m, colour, alpha=1.0):
    return Image.merge('RGBA', [Image.new('L', m.size, c) for c in colour] + [m.point(lambda v: int(v * alpha))])
def toy(m, colour, depth=9, light=0.42, shade=0.36, shade_colour=None):
    """A soft, pillowy toy surface: lit from the top left, shaded bottom right (the Magical Playroom look)."""
    a = np.asarray(m, np.float32) / 255; d = int(depth * S); bm = np.asarray(blur(m, depth), np.float32) / 255
    l = -((np.roll(bm, d, 1) - np.roll(bm, -d, 1)) + (np.roll(bm, d, 0) - np.roll(bm, -d, 0)))
    base = np.array(colour, np.float32)[None, None]; hi = np.clip(l, 0, 1)[..., None] * light; lo = np.clip(-l, 0, 1)[..., None] * shade
    dark = np.array(shade_colour or mix(colour, SHADE, 0.55), np.float32)[None, None]
    rgb = base + (255 - base) * hi; rgb = rgb + (dark - rgb) * lo
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a[..., None] * 255]).astype(np.uint8), 'RGBA')
def shadow(img, m, dx, dy, r, alpha=0.28):
    sh = ImageChops.offset(blur(m, r), int(dx * S), int(dy * S)); img.alpha_composite(solid(sh, SHADE, alpha))
def glow(img, cx, cy, radius, colour, peak=0.6, power=2.0):
    h, w = img.size[1], img.size[0]; yy, xx = np.mgrid[:h, :w]
    d = np.clip(np.hypot(xx - cx * S, yy - cy * S) / (radius * S), 0, 1); a = ((1 - d) ** power * 255 * peak).astype(np.uint8)
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', (w, h), c) for c in colour] + [Image.fromarray(a)]))
def shape(img, colour, draw, shadow_at=None, **kw):
    """Draws one toy-shaded shape; `draw(d)` paints its mask in base units via the helpers below."""
    m, d = new_mask(img.size[0] // S, img.size[1] // S); draw(d)
    if shadow_at: shadow(img, m, *shadow_at)
    img.alpha_composite(toy(m, colour, **kw)); return m
def ell(d, cx, cy, rx, ry, fill=255): d.ellipse(P(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill)
def rr(d, x0, y0, x1, y1, r, fill=255): d.rounded_rectangle(P(x0, y0, x1, y1), radius=r * S, fill=fill)
def poly(d, pts, fill=255): d.polygon([P(*p) for p in pts], fill=fill)
def arch(d, x0, y0, x1, y1, fill=255):
    """A round-topped door/window: (x0, y0) is the top of the arch."""
    r = (x1 - x0) / 2; d.pieslice(P(x0, y0, x1, y0 + 2 * r), 180, 360, fill=fill); d.rectangle(P(x0, y0 + r, x1, y1), fill=fill)
def sparkle(img, cx, cy, r, colour=PAL['golden']):
    glow(img, cx, cy, r * 2.2, PAL['ivory'], 0.55)
    m, d = new_mask(img.size[0] // S, img.size[1] // S)
    poly(d, [(cx, cy - r), (cx + r * .22, cy - r * .22), (cx + r, cy), (cx + r * .22, cy + r * .22), (cx, cy + r), (cx - r * .22, cy + r * .22), (cx - r, cy), (cx - r * .22, cy - r * .22)])
    img.alpha_composite(toy(m, colour, depth=2, shade=0.15))
def cut_out(name, height):
    """An approved, bundled cut-out scaled to `height` (base units), as RGBA at working scale."""
    im = Image.open(ART(name)).convert('RGBA'); k = height * S / im.height
    return im.resize((max(1, round(im.width * k)), round(height * S)), Image.LANCZOS)
def place(img, cut, cx, base_y, shade=0.30):
    """Stands a cut-out on the ground at (cx, base_y) with a contact shadow shaped by its own footprint."""
    w, h = cut.size; x, y = round(cx * S - w / 2), round(base_y * S - h)
    foot = Image.new('L', img.size, 0); ImageDraw.Draw(foot).ellipse([x + w * 0.08, base_y * S - h * 0.07, x + w * 0.92, base_y * S + h * 0.05], fill=255)
    img.alpha_composite(solid(blur(foot, max(3, h / S * 0.035)), SHADE, shade)); img.alpha_composite(cut, (x, y))
def finish(img, w, h, name):
    os.makedirs(OUT, exist_ok=True)
    img.convert('RGB').resize((w, h), Image.LANCZOS).save(os.path.join(OUT, name + '.png'), optimize=True); print('wrote', name, f'{w}×{h}')

# ---------- shared scenery ----------
def sky(w, h, horizon):
    return vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.30)), (horizon / h, mix(PAL['sky'], PAL['ivory'], 0.80)), (1, PAL['ivory'])])
def hills(img, w, h, horizon, seed=3, layers=3):
    """Soft rolling grass, nearer hills a little deeper; nothing with a recognisable size."""
    rnd = random.Random(seed)
    for k in range(layers):
        y0 = horizon + k * (h - horizon) * 0.16; amp = 26 - k * 5; ph = rnd.uniform(0, 6.28); f = rnd.uniform(0.8, 1.3)
        col = mix(mix(PAL['mint'], PAL['ivory'], 0.30 - k * 0.12), PAL['turquoise'], 0.04 * k)
        pts = [(x, y0 + amp * math.sin(ph + x / w * 6.28 * f) + amp * 0.4 * math.sin(ph * 2 + x / w * 6.28 * 2.3)) for x in range(-20, w + 21, 8)]
        shape(img, col, lambda d: poly(d, pts + [(w + 20, h + 20), (-20, h + 20)]), depth=22, light=0.30, shade=0.0)
    lower = vgrad(w, h, [(0, PAL['mint']), (1, mix(PAL['mint'], PAL['ivory'], 0.12))]); a = np.zeros((h * S, w * S), np.float32)
    y1 = int((horizon + (h - horizon) * 0.55) * S); a[y1:] = np.linspace(0, 0.55, h * S - y1)[:, None]            # the foreground settles to one calm green
    lower.putalpha(Image.fromarray((a * 255).astype(np.uint8))); img.alpha_composite(lower)
def cloud(img, cx, cy, k=1.0, alpha=1.0):
    def puffs(d):
        for dx, dy, r in [(-95, 12, 52), (-40, -18, 68), (30, -30, 78), (95, 0, 58), (0, 22, 70), (-150, 30, 34), (150, 26, 36)]: ell(d, cx + dx * k, cy + dy * k, r * k, r * k * 0.86)
        rr(d, cx - 165 * k, cy + 10 * k, cx + 170 * k, cy + 62 * k, 26 * k)
    m, d = new_mask(img.size[0] // S, img.size[1] // S); puffs(d)
    layer = toy(m, PAL['white'], depth=16, light=0.0, shade=0.22, shade_colour=mix(PAL['sky'], PAL['lavender'], 0.5))
    if alpha < 1: layer.putalpha(layer.getchannel('A').point(lambda v: int(v * alpha)))
    img.alpha_composite(layer)

# ---------- Big and Small World ----------
def bigsmall_bg():
    w, h = 1024, 1536; img = sky(w, h, 760); glow(img, 512, 300, 620, PAL['ivory'], 0.45)
    hills(img, w, h, 760); finish(img, w, h, 'bigsmall_bg')
def cover_bigsmall():
    w = h = 1024; img = sky(w, h, 600); glow(img, 512, 330, 560, PAL['ivory'], 0.55); hills(img, w, h, 600, seed=5)
    place(img, cut_out('Objects/obj_apple.png', 560), 304, 930)                      # the very big apple
    place(img, cut_out('Characters/panda_wave.png', 470), 672, 938)                  # Panda, arms out: "big!"
    place(img, cut_out('Objects/obj_apple.png', 112), 908, 934)                      # the very small apple
    for x, y, r in [(520, 250, 20), (830, 420, 14), (930, 760, 12), (150, 180, 12)]: sparkle(img, x, y, r)
    finish(img, w, h, 'cover_bigSmallWorld')

# ---------- Puzzle Kingdom ----------
def castle_wall(w, h, floor_y):
    img = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['ivory'], 0.46)), (floor_y / h, mix(PAL['lavender'], PAL['ivory'], 0.60)), (1, PAL['ivory'])])   # lavender all the way down: white cards must stand out on it
    stripes = np.zeros((h * S, w * S), np.float32); xs = np.arange(w * S)
    stripes[:int(floor_y * S)] = (0.5 + 0.5 * np.sin(xs / (64 * S) * math.pi))[None] * 0.10                       # soft wallpaper stripes
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', img.size, c) for c in PAL['ivory']] + [Image.fromarray((stripes * 255).astype(np.uint8))]))
    return img
def puzzle_bg():
    w, h = 1024, 1536; fy = 1040; img = castle_wall(w, h, fy)
    glow(img, 800, 150, 420, PAL['ivory'], 0.55)                                                                   # daylight from the window
    shape(img, PAL['cream'], lambda d: arch(d, 680, 36, 920, 236), shadow_at=(4, 6, 8, 0.20), depth=7)             # arched window, high up and to the right: clear of the back button and the progress dots
    m, d = new_mask(w, h); arch(d, 702, 58, 898, 222); pane = sky(w, h, 300); pane.putalpha(m); img.alpha_composite(pane)
    shape(img, PAL['cream'], lambda d: (d.rectangle(P(794, 60, 806, 222), fill=255), d.rectangle(P(702, 150, 898, 162), fill=255)), depth=3, shade=0.2)
    # a low battlement-shaped rail: the "castle" in the playroom, kept pale and below the puzzle board
    def rail(d):
        d.rectangle(P(0, 985, w, fy), fill=255)
        for x in range(0, w, 96): rr(d, x + 8, 950, x + 56, 1000, 8)
    shape(img, mix(PAL['lavender'], PAL['ivory'], 0.50), rail, depth=6, light=0.5, shade=0.25)
    floor = vgrad(w, h, [(0, PAL['cream']), (fy / h, mix(PAL['cream'], PAL['peach'], 0.42)), (1, mix(PAL['cream'], PAL['peach'], 0.55))])   # deep enough for white cards to stand out
    m, d = new_mask(w, h); d.rectangle(P(0, fy, w, h), fill=255); floor.putalpha(m); img.alpha_composite(floor)
    band, d = new_mask(w, h); d.rectangle(P(0, fy, w, fy + 26), fill=255); img.alpha_composite(solid(blur(band, 10), SHADE, 0.16))  # wall meets floor
    finish(img, w, h, 'puzzle_bg')
def puzzle_piece(colour, merlons, knob=None, window=True, door=None):
    """One square of the castle on its own 460×460 layer (the square is 300 wide, centred)."""
    n = 460; img = Image.new('RGBA', (n * S, n * S)); x0 = y0 = 80; x1 = y1 = 380
    def body(d):
        rr(d, x0, y0, x1, y1, 34)
        if merlons:
            for mx in (x0 + 24, x0 + 120, x0 + 216): rr(d, mx, y0 - 44, mx + 60, y0 + 20, 12)
        if knob == 'up': ell(d, 230, y0 - 24, 44, 44)
        if knob == 'right': ell(d, x1 + 24, 230, 44, 44)
    shape(img, colour, body, depth=13)
    if window:
        shape(img, mix(colour, PAL['ivory'], 0.75), lambda d: arch(d, 196, 150, 264, 268), depth=4, light=0.2, shade=0.3)
        m, d = new_mask(n, n); arch(d, 206, 162, 254, 258); img.alpha_composite(solid(m, mix(PAL['golden'], PAL['ivory'], 0.45)))
    if door == 'left':  shape(img, PAL['wood'], lambda d: (arch(d, x1 - 86, 190, x1 + 60, y1), d.rectangle(P(x1, 0, n, n), fill=0)), depth=6)
    if door == 'right': shape(img, PAL['wood'], lambda d: (arch(d, x0 - 60, 190, x0 + 86, y1), d.rectangle(P(0, 0, x0, n), fill=0)), depth=6)
    return img
def cover_puzzle():
    w = h = 1024; fy = 800; img = castle_wall(w, h, fy); glow(img, 512, 430, 620, PAL['ivory'], 0.6)
    floor = vgrad(w, h, [(0, PAL['ivory']), (fy / h, mix(PAL['cream'], PAL['ivory'], 0.2)), (1, mix(PAL['cream'], PAL['peach'], 0.18))])
    m, d = new_mask(w, h); d.rectangle(P(0, fy, w, h), fill=255); floor.putalpha(m); img.alpha_composite(floor)
    def paste(piece, x, y, angle=0, shade=(8, 14, 14, 0.30)):
        if angle: piece = piece.rotate(angle, resample=Image.BICUBIC)
        full = Image.new('RGBA', img.size); full.alpha_composite(piece, P(x - 80, y - 80))
        shadow(img, full.getchannel('A'), *shade); img.alpha_composite(full)
    gx, gy = 212, 330                                                                 # top-left corner of the 2 × 2 castle
    gap, d = new_mask(w, h); rr(d, gx + 300, gy, gx + 600, gy + 300, 34)              # where the last square belongs
    img.alpha_composite(solid(gap, PAL['ivory'], 0.55)); ring = ImageChops.subtract(gap, gap.filter(ImageFilter.MinFilter(4 * S + 1))); img.alpha_composite(solid(ring, PAL['golden'], 0.9))
    paste(puzzle_piece(PAL['peach'], False, knob='up', window=False, door='left'), gx, gy + 300)
    paste(puzzle_piece(PAL['lavender'], False, knob='up', window=False, door='right'), gx + 300, gy + 300)
    paste(puzzle_piece(PAL['turquoise'], True, knob='right'), gx, gy)
    for t in np.linspace(0.15, 0.85, 6):                                              # the path the last square floats in on
        ell_x, ell_y = gx + 450 + 250 * t, gy + 150 - 250 * t - 60 * math.sin(t * math.pi)
        dot, d = new_mask(w, h); ell(d, ell_x, ell_y, 7, 7); img.alpha_composite(solid(dot, PAL['golden'], 0.85))
    paste(puzzle_piece(PAL['golden'], True), gx + 300 + 122, gy - 168, angle=-13, shade=(26, 44, 22, 0.24))
    # gold crown on top of the tower that is already built
    cx, cy = gx + 150, gy - 96
    def crown(d):
        poly(d, [(cx - 84, cy + 44), (cx - 96, cy - 34), (cx - 46, cy + 4), (cx, cy - 58), (cx + 46, cy + 4), (cx + 96, cy - 34), (cx + 84, cy + 44)])
        rr(d, cx - 88, cy + 30, cx + 88, cy + 58, 12)
        for px, py in [(-96, -38), (0, -62), (96, -38)]: ell(d, cx + px, cy + py, 13, 13)
    glow(img, cx, cy, 190, PAL['ivory'], 0.6); shape(img, PAL['golden'], crown, shadow_at=(4, 8, 8, 0.25), depth=6, shade=0.30, shade_colour=PAL['coral'])
    for px, col in [(-44, PAL['turquoise']), (0, PAL['coral']), (44, PAL['lavender'])]: shape(img, col, lambda d: ell(d, cx + px, cy + 44, 10, 10), depth=3)
    for x, y, r in [(872, 96, 20), (140, 220, 14), (934, 520, 13), (96, 640, 12)]: sparkle(img, x, y, r)
    finish(img, w, h, 'cover_puzzleKingdom')

# ---------- Shadow Theatre ----------
def curtain(img, x0, x1, y0, y1, colour, folds=4, seed=1):
    """A hanging curtain with soft vertical folds and a gently scalloped hem."""
    w, h = img.size[0] // S, img.size[1] // S; m, d = new_mask(w, h); n = 24
    hem = [(x0 + (x1 - x0) * i / n, y1 + 12 * math.sin(i / n * math.pi * folds * 2)) for i in range(n + 1)]
    poly(d, [(x0, y0), (x1, y0)] + hem[::-1]); xs = np.arange(w * S, dtype=np.float32) / S
    f = 0.5 + 0.5 * np.sin((xs - x0) / (x1 - x0) * math.pi * 2 * folds + seed); base = np.array(colour, np.float32)
    rgb = base[None, :] + (np.array(PAL['ivory'], np.float32) - base)[None, :] * (f[:, None] * 0.34) + (np.array(mix(colour, PAL['purple'], 0.45), np.float32) - base)[None, :] * ((1 - f)[:, None] * 0.30)
    layer = Image.fromarray(np.repeat(rgb[None], h * S, axis=0).astype(np.uint8), 'RGB').convert('RGBA'); layer.putalpha(m)
    shadow(img, m, 6, 8, 12, 0.22); img.alpha_composite(layer)
def valance(img, x0, x1, y0, y1, colour, scallops):
    def draw(d):
        d.rectangle(P(x0, y0, x1, y1 - 30), fill=255); step = (x1 - x0) / scallops
        for i in range(scallops): ell(d, x0 + step * (i + 0.5), y1 - 34, step / 2 + 1, 36)
    shape(img, colour, draw, shadow_at=(0, 10, 12, 0.22), depth=10, light=0.35, shade=0.30)
    trim, d = new_mask(img.size[0] // S, img.size[1] // S); d.rectangle(P(x0, y0 + 16, x1, y0 + 26), fill=255); img.alpha_composite(solid(trim, PAL['golden'], 0.95))
def wood_front(img, y0, y1, x0=0, x1=None):
    w, h = img.size[0] // S, img.size[1] // S; x1 = w if x1 is None else x1
    light = mix(PAL['wood'], PAL['cream'], 0.42); m, d = new_mask(w, h); d.rectangle(P(x0, y0, x1, y1), fill=255)
    panel = vgrad(w, h, [(0, light), (y0 / h, mix(light, PAL['ivory'], 0.15)), (1, mix(light, PAL['wood'], 0.18))]); panel.putalpha(m); img.alpha_composite(panel)
    lines, d = new_mask(w, h)
    for x in range(int(x0) + 128, int(x1), 128): d.rectangle(P(x - 1.5, y0 + 46, x + 1.5, y1), fill=255)
    img.alpha_composite(solid(blur(lines, 1), PAL['wood'], 0.38))
    shape(img, mix(PAL['wood'], PAL['cream'], 0.18), lambda d: rr(d, x0 - 20 if x0 == 0 else x0 - 14, y0 - 12, x1 + 20 if x1 == w else x1 + 14, y0 + 40, 18), shadow_at=(0, 8, 10, 0.22), depth=8)
def shadow_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['ivory'], 0.62)), (0.52, mix(PAL['cream'], PAL['ivory'], 0.45)), (1, PAL['ivory'])])
    glow(img, 512, 430, 520, PAL['ivory'], 0.5)
    curt = mix(PAL['lavender'], PAL['purple'], 0.10)
    curtain(img, -20, 196, 60, 780, curt, folds=3, seed=0.6); curtain(img, 828, 1044, 60, 780, curt, folds=3, seed=2.2)
    valance(img, -10, w + 10, -10, 150, mix(PAL['lavender'], PAL['purple'], 0.22), 8)
    wood_front(img, 800, h); finish(img, w, h, 'shadow_bg')
def cover_shadow():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['purple'], 0.16)), (0.7, mix(PAL['lavender'], PAL['ivory'], 0.25)), (1, mix(PAL['lavender'], PAL['ivory'], 0.45))])
    glow(img, 512, 500, 640, PAL['golden'], 0.42); glow(img, 512, 500, 420, PAL['ivory'], 0.5)
    shape(img, mix(PAL['wood'], PAL['cream'], 0.25), lambda d: rr(d, 150, 140, 874, 900, 40), shadow_at=(0, 18, 22, 0.30), depth=12)        # the theatre box
    scr, d = new_mask(w, h); rr(d, 214, 214, 810, 800, 22)
    screen = solid(scr, (255, 244, 212)); img.alpha_composite(screen)
    lit = Image.new('RGBA', img.size); glow(lit, 512, 500, 360, (255, 252, 236), 0.95, 1.4); lit.putalpha(ImageChops.multiply(lit.getchannel('A'), scr)); img.alpha_composite(lit)
    apple = cut_out('Objects/obj_apple.png', 400); am = apple.getchannel('A')                                      # the shadow: the approved apple's own outline
    sh = Image.new('L', img.size, 0); sh.paste(am, (round(512 * S - apple.width / 2), round(520 * S - apple.height / 2)))
    img.alpha_composite(solid(ImageChops.multiply(blur(sh, 1.6), scr), (96, 80, 146), 0.92))
    edge = ImageChops.subtract(scr.filter(ImageFilter.MaxFilter(5 * S + 1)), scr); img.alpha_composite(solid(blur(edge, 1), PAL['wood'], 0.55))
    curt = mix(PAL['lavender'], PAL['purple'], 0.14)
    curtain(img, 176, 318, 200, 790, curt, folds=2, seed=0.8); curtain(img, 706, 848, 200, 790, curt, folds=2, seed=2.4)
    valance(img, 176, 848, 176, 286, mix(PAL['lavender'], PAL['purple'], 0.28), 6)
    wood_front(img, 800, 900, 150, 874)
    for x, y, r in [(110, 150, 18), (920, 230, 14), (80, 700, 12), (946, 780, 16)]: sparkle(img, x, y, r)
    finish(img, w, h, 'cover_shadowTheatre')

# ---------- Memory Mansion ----------
def persp_coeffs(dst, src):
    A = []
    for (x, y), (u, v) in zip(dst, src): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    return np.linalg.solve(np.array(A, float), np.array(src, float).reshape(8))
def door_shape(img, x0, top, x1, y1, knob=True, frame=True):
    """The mansion door (also used for memory_door): round-topped, lavender, panelled, golden knob."""
    wdt = x1 - x0; f = wdt * 0.055
    if frame: shape(img, mix(PAL['lavender'], PAL['purple'], 0.34), lambda d: arch(d, x0, top, x1, y1), depth=max(4, wdt * 0.02))
    shape(img, PAL['lavender'], lambda d: arch(d, x0 + f, top + f, x1 - f, y1 - f * 0.4), depth=max(4, wdt * 0.022), light=0.5)
    panel = mix(PAL['lavender'], PAL['ivory'], 0.22); pw = wdt * 0.30; cx = (x0 + x1) / 2; r = wdt / 2
    def inset(draw): shape(img, panel, draw, depth=max(3, wdt * 0.012), light=0.25, shade=0.45)
    inset(lambda d: arch(d, cx - pw - wdt * 0.04, top + r * 0.42, cx - wdt * 0.04, top + r + (y1 - top - r) * 0.40))
    inset(lambda d: arch(d, cx + wdt * 0.04, top + r * 0.42, cx + pw + wdt * 0.04, top + r + (y1 - top - r) * 0.40))
    yb0 = top + r + (y1 - top - r) * 0.50; yb1 = y1 - wdt * 0.12
    inset(lambda d: rr(d, cx - pw - wdt * 0.04, yb0, cx - wdt * 0.04, yb1, wdt * 0.03)); inset(lambda d: rr(d, cx + wdt * 0.04, yb0, cx + pw + wdt * 0.04, yb1, wdt * 0.03))
    if knob:
        kx, ky, kr = x1 - wdt * 0.15, top + r + (y1 - top - r) * 0.46, wdt * 0.052
        shape(img, PAL['golden'], lambda d: ell(d, kx, ky, kr, kr), shadow_at=(2, 4, 4, 0.3), depth=max(2, kr * 0.35), shade=0.4, shade_colour=PAL['coral'])
        hl, d = new_mask(img.size[0] // S, img.size[1] // S); ell(d, kx - kr * 0.3, ky - kr * 0.3, kr * 0.28, kr * 0.28); img.alpha_composite(solid(blur(hl, 0.6), PAL['ivory'], 0.9))
def memory_door():
    w = h = 1024; img = Image.new('RGBA', (w * S, h * S), PAL['mint'] + (255,))                                    # flat mint backdrop, no shadow on it
    door_shape(img, 232, 70, 792, 968); finish(img, w, h, 'memory_door')
def memory_bg():
    w, h = 1024, 1536; fy = 1010
    img = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['ivory'], 0.50)), (fy / h, mix(PAL['lavender'], PAL['ivory'], 0.68)), (1, PAL['ivory'])])
    pat, d = new_mask(w, h)                                                                                        # wallpaper: small soft diamonds
    for j, y in enumerate(range(20, fy, 64)):
        for x in range(-32 + (j % 2) * 48, w + 32, 96): poly(d, [(x, y - 13), (x + 10, y), (x, y + 13), (x - 10, y)])
    img.alpha_composite(solid(blur(pat, 0.6), PAL['ivory'], 0.50))
    glow(img, 512, 150, 460, PAL['golden'], 0.26); glow(img, 512, 560, 430, PAL['ivory'], 0.45)
    # the plain arched alcove (picture and door are shown here)
    shape(img, PAL['cream'], lambda d: arch(d, 236, 268, 788, 868), shadow_at=(0, 8, 12, 0.20), depth=10)
    m, d = new_mask(w, h); arch(d, 266, 298, 758, 868); inner = vgrad(w, h, [(0, mix(PAL['cream'], PAL['lavender'], 0.24)), (868 / h, mix(PAL['cream'], PAL['peach'], 0.34)), (1, PAL['ivory'])]); inner.putalpha(m); img.alpha_composite(inner)
    lip = ImageChops.subtract(m, ImageChops.offset(m, 0, 14 * S)); img.alpha_composite(solid(blur(lip, 6), SHADE, 0.16))
    shape(img, mix(PAL['cream'], PAL['peach'], 0.40), lambda d: rr(d, 206, 860, 818, 900, 14), shadow_at=(0, 6, 8, 0.20), depth=7)          # alcove sill
    # chandelier, high up
    cx = 512
    chain, d = new_mask(w, h); d.rectangle(P(cx - 3, 0, cx + 3, 86), fill=255); img.alpha_composite(solid(chain, PAL['amber'], 1))
    def arms(d):
        for dx in (-150, -78, 78, 150): d.arc(P(min(cx, cx + dx) , 40, max(cx, cx + dx), 200), 0, 180, fill=255, width=9 * S)
        ell(d, cx, 96, 30, 22); rr(d, cx - 10, 96, cx + 10, 176, 8); ell(d, cx, 182, 18, 14)
    shape(img, PAL['golden'], arms, shadow_at=(0, 6, 8, 0.16), depth=4, shade=0.35, shade_colour=PAL['coral'])
    for dx in (-150, -78, 0, 78, 150):
        by = 112 if dx else 206; glow(img, cx + dx, by, 70, (255, 244, 200), 0.75)
        shape(img, (255, 248, 222), lambda d: ell(d, cx + dx, by, 15, 19), depth=4, shade=0.2, shade_colour=PAL['golden'])
    # chequered floor in soft perspective, low contrast so the cards stay clear
    tile = 128; fw, fh = 2816, 1152; flat = Image.new('RGB', (fw, fh), mix(PAL['cream'], PAL['peach'], 0.45)); fd = ImageDraw.Draw(flat)
    for i in range(fw // tile):
        for j in range(fh // tile):
            if (i + j) % 2: fd.rectangle([i * tile, j * tile, (i + 1) * tile, (j + 1) * tile], fill=mix(PAL['lavender'], PAL['ivory'], 0.42))
    W2, H2 = w * S, h * S; top = fy * S; inset_x = fw * 0.30
    co = persp_coeffs([(0, top), (W2, top), (W2, H2), (0, H2)], [(0, 0), (fw, 0), (fw - inset_x, fh), (inset_x, fh)])
    fl = flat.transform((W2, H2), Image.PERSPECTIVE, tuple(co), Image.BICUBIC).convert('RGBA')
    m, d = new_mask(w, h); d.rectangle(P(0, fy, w, h), fill=255); fl.putalpha(m); img.alpha_composite(fl)
    shape(img, mix(PAL['cream'], PAL['peach'], 0.40), lambda d: d.rectangle(P(0, fy - 34, w, fy + 6), fill=255), shadow_at=(0, 8, 10, 0.18), depth=6)   # skirting board
    finish(img, w, h, 'memory_bg')
def cover_memory():
    w = h = 1024; img = sky(w, h, 700); glow(img, 512, 380, 620, PAL['ivory'], 0.5)
    cloud(img, 170, 150, 0.7, 0.9); cloud(img, 880, 220, 0.6, 0.9); hills(img, w, h, 720, seed=8)
    for bx, by, br in [(150, 880, 74), (880, 884, 80), (250, 905, 46), (792, 908, 50)]:                            # round bushes
        shape(img, mix(PAL['mint'], PAL['turquoise'], 0.30), lambda d: ell(d, bx, by, br, br * 0.9), shadow_at=(0, 8, 10, 0.2), depth=14, light=0.4)
    shape(img, mix(PAL['coral'], PAL['peach'], 0.35), lambda d: poly(d, [(170, 392), (300, 186), (724, 186), (854, 392)]), shadow_at=(0, 12, 14, 0.25), depth=14, shade=0.3)   # roof
    shape(img, mix(PAL['coral'], PAL['peach'], 0.2), lambda d: rr(d, 640, 120, 706, 250, 10), depth=6)                                                                          # chimney
    shape(img, PAL['cream'], lambda d: rr(d, 208, 372, 816, 920, 30), shadow_at=(0, 14, 16, 0.26), depth=14)                                                                    # the house
    shape(img, mix(PAL['coral'], PAL['peach'], 0.5), lambda d: rr(d, 150, 356, 874, 410, 26), shadow_at=(0, 8, 8, 0.22), depth=8)                                               # eaves
    pictures = ['Objects/obj_apple.png', 'Objects/obj_ant.png', 'Objects/obj_aeroplane.png', 'Objects/obj_alligator.png']
    for (cx, cy), pic in zip([(338, 520), (686, 520), (338, 742), (686, 742)], pictures):                          # four round windows, a picture glowing in each
        glow(img, cx, cy, 150, PAL['golden'], 0.5)
        shape(img, PAL['lavender'], lambda d: ell(d, cx, cy, 92, 92), shadow_at=(0, 6, 8, 0.22), depth=8)
        m, d = new_mask(w, h); ell(d, cx, cy, 74, 74); img.alpha_composite(solid(m, (255, 236, 176))); lit = Image.new('RGBA', img.size); glow(lit, cx, cy, 80, (255, 252, 232), 0.9, 1.2)
        lit.putalpha(ImageChops.multiply(lit.getchannel('A'), m)); img.alpha_composite(lit)
        im = Image.open(ART(pic)).convert('RGBA'); k = 112 * S / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        img.alpha_composite(im, (round(cx * S - im.width / 2), round(cy * S - im.height / 2)))
    # the door, ajar: warm light in the doorway, the door leaf swung part-way open
    shape(img, mix(PAL['lavender'], PAL['purple'], 0.34), lambda d: arch(d, 440, 610, 584, 920), depth=5)
    m, d = new_mask(w, h); arch(d, 452, 622, 572, 920); img.alpha_composite(solid(m, (255, 226, 150))); lit = Image.new('RGBA', img.size); glow(lit, 512, 800, 150, (255, 250, 226), 0.9, 1.2)
    lit.putalpha(ImageChops.multiply(lit.getchannel('A'), m)); img.alpha_composite(lit)
    leaf = Image.new('RGBA', img.size); door_shape(leaf, 452, 622, 572, 920, frame=False)
    box = P(452, 622, 572, 920); part = leaf.crop(box); narrow = part.resize((round(part.width * 0.58), part.height), Image.LANCZOS)
    quad = narrow.transform(narrow.size, Image.QUAD, (0, 0, 0, narrow.height, narrow.width, narrow.height * 1.045, narrow.width, -narrow.height * 0.045), Image.BICUBIC)
    lm = Image.new('L', img.size, 0); lm.paste(quad.getchannel('A'), box[:2]); shadow(img, lm, 8, 4, 8, 0.26); img.alpha_composite(quad, box[:2])
    glow(img, 512, 930, 170, (255, 236, 170), 0.5)
    shape(img, mix(PAL['cream'], PAL['peach'], 0.2), lambda d: rr(d, 410, 912, 614, 944, 12), shadow_at=(0, 6, 8, 0.22), depth=6)       # step
    for x, y, r in [(250, 300, 14), (776, 300, 14), (512, 300, 18), (92, 560, 12), (936, 600, 13)]: sparkle(img, x, y, r)
    finish(img, w, h, 'cover_memoryMansion')

# ---------- Musical Rainbow ----------
RAINBOW = [(242, 112, 123), (255, 168, 92), (255, 217, 90), (111, 207, 151), (110, 182, 242), (169, 139, 224)]     # the game's own six colours, outermost first
def green_hill(img, w, h, crest, edge):
    pts = [(x, edge - (edge - crest) * max(0.0, math.cos((x / w - 0.5) * math.pi)) ** 1.4) for x in range(-20, w + 21, 8)]
    shape(img, mix(PAL['mint'], PAL['ivory'], 0.10), lambda d: poly(d, pts + [(w + 20, h + 20), (-20, h + 20)]), depth=26, light=0.35, shade=0.0)
    lower = vgrad(w, h, [(0, PAL['mint']), (1, mix(PAL['mint'], PAL['ivory'], 0.15))]); a = np.zeros((h * S, w * S), np.float32)
    y1 = int((edge + 40) * S); a[y1:] = np.linspace(0, 0.5, h * S - y1)[:, None]; lower.putalpha(Image.fromarray((a * 255).astype(np.uint8))); img.alpha_composite(lower)
def rainbow_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.42)), (0.52, mix(PAL['sky'], PAL['ivory'], 0.80)), (1, PAL['ivory'])])
    glow(img, 512, 420, 560, PAL['ivory'], 0.5)
    for cx, cy, k in [(40, 700, 1.25), (120, 772, 0.7), (984, 690, 1.3), (906, 772, 0.72)]: cloud(img, cx, cy, k)   # low on both sides; the middle stays plain
    green_hill(img, w, h, 800, 880); finish(img, w, h, 'rainbow_bg')
def note(img, cx, cy, size, angle, colour=PAL['ivory']):
    n = int(size * 3); layer = Image.new('RGBA', (n * S, n * S)); c = n / 2
    def draw(d):
        ell(d, c - size * 0.18, c + size * 0.55, size * 0.36, size * 0.27); d.rectangle(P(c + size * 0.10, c - size * 0.60, c + size * 0.19, c + size * 0.55), fill=255)
        poly(d, [(c + size * 0.19, c - size * 0.60), (c + size * 0.62, c - size * 0.30), (c + size * 0.56, c - size * 0.02), (c + size * 0.19, c - size * 0.30)])
    m, d = new_mask(n, n); draw(d); layer.alpha_composite(solid(ImageChops.offset(blur(m, 2), int(2 * S), int(3 * S)), SHADE, 0.35)); layer.alpha_composite(toy(m, colour, depth=3, shade=0.18))
    layer = layer.rotate(angle, resample=Image.BICUBIC); img.alpha_composite(layer, (round(cx * S - layer.width / 2), round(cy * S - layer.height / 2)))
def cover_rainbow():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.30)), (0.75, mix(PAL['sky'], PAL['ivory'], 0.78)), (1, PAL['ivory'])])
    glow(img, 512, 520, 640, PAL['ivory'], 0.5)
    cx, cy, R, bw = 512, 800, 440, 54
    for i, col in enumerate(RAINBOW):
        r = R - i * bw; m, d = new_mask(w, h); d.pieslice(P(cx - r, cy - r, cx + r, cy + r), 180, 360, fill=255); r2 = r - bw - (0 if i < 5 else 0); d.pieslice(P(cx - r2, cy - r2, cx + r2, cy + r2), 180, 360, fill=0)
        if i == 0: shadow(img, m, 0, 10, 14, 0.14)
        img.alpha_composite(toy(m, col, depth=7, light=0.34, shade=0.14))
    green_hill(img, w, h, 800, 880)
    for ccx, ccy, k in [(120, 800, 1.2), (300, 830, 0.72), (904, 800, 1.2), (724, 832, 0.72)]: cloud(img, ccx, ccy, k)
    for i, (band, deg, size) in enumerate([(0, 150, 50), (1, 118, 44), (2, 88, 48), (0, 62, 46), (3, 40, 42), (2, 138, 40), (4, 100, 40), (1, 28, 44)]):   # notes dancing along the bands
        r = R - (band + 0.5) * bw; a = math.radians(deg); note(img, cx + r * math.cos(a), cy - r * math.sin(a), size, [14, -12, 8, -16, 12, -8, 16, -14][i])
    for x, y, r in [(512, 110, 20), (130, 300, 14), (900, 330, 15), (512, 700, 14)]: sparkle(img, x, y, r)
    finish(img, w, h, 'cover_musicalRainbow')

# ---------- review sheet ----------
GAMES = [('bigSmallWorld', 'Big and Small World', 'bigsmall_bg', 0.42, 3), ('puzzleKingdom', 'Puzzle Kingdom', 'puzzle_bg', 0.55, 3), ('shadowTheatre', 'Shadow Theatre', 'shadow_bg', 0.5, 3),
         ('memoryMansion', 'Memory Mansion', 'memory_bg', 0.5, 3), ('musicalRainbow', 'Musical Rainbow', 'rainbow_bg', 0.5, 3)]
INK = (115, 84, 179)
SHEET_TITLE = 'Artwork batch 1 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch1.py'
def in_window(bg, W, H, top, bottom, side, share, n):
    """The scenery as the game shows it in a W×H window (aspect fill, centred) with the choice cards, prompt area
    outline and back button drawn where ChoiceLayout puts them."""
    k = max(W / bg.width, H / bg.height); im = bg.resize((round(bg.width * k), round(bg.height * k)), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2; im = im.crop((x0, y0, x0 + W, y0 + H)).convert('RGBA'); ov = Image.new('RGBA', im.size); d = ImageDraw.Draw(ov)
    d.ellipse([side + 14, top + 10, side + 86, top + 82], fill=(255, 255, 255, 235), outline=INK + (255,), width=3)
    b0, b1, bw = top + 92, H - bottom - 12, W - 2 * side - 20; ch = (b1 - b0) * (1 - share)
    cols = n if bw / n * 0.86 >= 84 else (n + 1) // 2; rows = (n + cols - 1) // cols; cw, chh = bw / cols, ch / rows; size = min(cw * 0.86, chh * 0.86, 170); pitch = min(cw, size * 1.3)
    for i in range(n):
        r = i // cols; inrow = min(cols, n - r * cols); cx = W / 2 + (i % cols - (inrow - 1) / 2) * pitch; cy = b1 - ch + (r + 0.5) * chh
        d.rounded_rectangle([cx - size / 2, cy - size / 2, cx + size / 2, cy + size / 2], radius=size * 0.22, fill=(255, 255, 255, 235), outline=INK + (64,), width=3)
    for i in range(5): d.ellipse([W / 2 + 30 + (i - 2) * 26 - 7, top + 39, W / 2 + 30 + (i - 2) * 26 + 7, top + 53], fill=(255, 255, 255, 200), outline=INK + (128,), width=2)
    im.alpha_composite(ov); return im.convert('RGB')
def contact_sheet():
    R = lambda n: Image.open(os.path.join(OUT, n + '.png')).convert('RGB'); pad = 16; row_h = 440
    sheet = Image.new('RGB', (pad + 420 + 380 + 290 + 215 + 480 + 250 + 6 * pad, 44 + len(GAMES) * (row_h + pad) + pad), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((pad, 14), SHEET_TITLE + ' - columns: cover 1024x1024 | cover as cropped in the library (0.9 box) | scenery 1024x1536 | '
                      'in a 393x852 phone with cards | in an 852x393 landscape phone | extra', fill=PAL['purple'])
    for r, (gid, title, bgname, share, n) in enumerate(GAMES):
        y = 44 + r * (row_h + pad); x = pad; cover = R('cover_' + gid); bg = R(bgname)
        d.text((x, y - 12), f'{title} ({gid})', fill=PAL['purple'])
        sheet.paste(cover.resize((420, 420), Image.LANCZOS), (x, y + 4)); x += 420 + pad
        crop = cover.crop((51, 0, 973, 1024)).resize((378, 420), Image.LANCZOS); sheet.paste(crop, (x, y + 4)); x += 380 + pad
        sheet.paste(bg.resize((287, 430), Image.LANCZOS), (x, y + 4)); x += 290 + pad
        ph = in_window(bg, 393, 852, 59, 34, 0, share, n); sheet.paste(ph.resize((198, 430), Image.LANCZOS), (x, y + 4)); x += 215 + pad
        ls = in_window(bg, 852, 393, 0, 21, 59, share, n); sheet.paste(ls.resize((480, 221), Image.LANCZOS), (x, y + 4))
        ip = in_window(bg, 1366, 1024, 24, 20, 0, share, n); sheet.paste(ip.resize((267, 200), Image.LANCZOS), (x, y + 234)); x += 480 + pad
        if gid == 'memoryMansion': sheet.paste(R('memory_door').resize((240, 240), Image.LANCZOS), (x, y + 4)); d.text((x, y + 250), 'memory_door (on mint, cut out by the app pipeline)', fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png'), optimize=True); print('wrote contact_sheet', sheet.size)

if __name__ == '__main__':
    for f in (bigsmall_bg, cover_bigsmall, puzzle_bg, cover_puzzle, shadow_bg, cover_shadow, memory_bg, memory_door, cover_memory, rainbow_bg, cover_rainbow, contact_sheet): f()

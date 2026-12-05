#!/usr/bin/env python3
"""Artwork batch 43, CANDIDATES: the eight non-character pictures Australian Wildlife Discovery still needs (brief:
art/specs/wildlifeDiscovery-art.md): the bush scene and the seven home cards the child matches each animal to (gum
tree, burrow, creek, grassland, branch, hollow log, tree hollow). Homes only, never an animal, so a card never gives
the answer away. Bush greens are eucalyptus sage and olive, kept well away from the mint cut-out backdrop; no dark
areas, no strong red (the soil is a soft ochre). Drawn with Pillow/numpy; no generation service, no downloads, no
third-party art, no text. Writes art/review/batch43/<name>.png only.
Usage: python3 scripts/compose_art_batch43.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, cloud
from compose_art_batch8 import layer, clipped, leaf
from compose_art_batch10 import cut
OUT = os.path.join(B.ROOT, 'art/review/batch43'); NO = lambda *a, **k: None
GUM = (150, 170, 120); GUM2 = (176, 184, 130); BARK = mix(PAL['cream'], PAL['wood'], 0.35); BARK2 = mix(PAL['wood'], PAL['peach'], 0.3)
OCHRE = mix(PAL['peach'], PAL['amber'], 0.35); GOLDGRASS = mix(PAL['golden'], PAL['cream'], 0.35); WATER = mix(PAL['sky'], PAL['ivory'], 0.2)
STONE = mix(PAL['lavender'], PAL['ivory'], 0.5)

def gum_leaves(L, pts, k=1.0):
    for x, y, a in pts:
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); ln = 150 * k
        pts_ = [(x + c * ln * (0.5 + 0.5 * math.cos(t)) - s_ * ln * 0.14 * math.sin(t), y + s_ * ln * (0.5 + 0.5 * math.cos(t)) + c * ln * 0.14 * math.sin(t)) for t in [i * math.pi / 18 for i in range(36)]]
        shape(L, GUM if (x + y) % 2 else GUM2, lambda d: poly(d, pts_), depth=8, shade=0.2)
def ground(L, colour=OCHRE, y=860):
    shape(L, colour, lambda d: ell(d, 512, y, 400, 70), depth=24, shade=0.22)
def gumtree_L():
    L = layer(); ground(L)
    shape(L, BARK, lambda d: (poly(d, [(452, 870), (572, 870), (560, 520), (464, 520)]), poly(d, [(470, 540), (520, 540), (380, 300), (340, 330)]), poly(d, [(510, 540), (560, 540), (690, 290), (650, 270)])), depth=24, shade=0.25, shade_colour=BARK2)   # a forked trunk
    shape(L, BARK2, lambda d: (ell(d, 500, 700, 24, 50), ell(d, 530, 600, 16, 30)), depth=4, shade=0.1)            # soft bark patches
    shape(L, GUM2, lambda d: (ell(d, 360, 250, 170, 120), ell(d, 670, 240, 180, 120), ell(d, 520, 190, 160, 110)), depth=20, shade=0.2)   # crown
    gum_leaves(L, [(250, 300, 110), (760, 300, 70), (430, 160, 200), (620, 160, -20), (300, 220, 160), (720, 200, 30)], 0.9); return L
def burrow_L():
    L = layer(); shape(L, mix(OCHRE, PAL['cream'], 0.2), lambda d: (ell(d, 512, 640, 420, 260), rr(d, 92, 640, 932, 880, 60)), depth=40, shade=0.25)   # a grassy bank
    shape(L, mix(PAL['wood'], PAL['lavender'], 0.25), lambda d: ell(d, 512, 700, 170, 140), depth=30, light=0.1, shade=0.2)   # the round burrow entrance (soft, not dark)
    for x in range(140, 900, 70): shape(L, GUM2, lambda d: poly(d, [(x, 470 - (x % 140) * 0.3), (x + 20, 400 - (x % 210) * 0.2), (x + 40, 470 - (x % 140) * 0.3)]), depth=4, shade=0.1)   # grass on top
    return L
def creek_L():
    L = layer(); shape(L, mix(OCHRE, PAL['cream'], 0.3), lambda d: rr(d, 90, 380, 934, 860, 120), depth=30, shade=0.22)   # banks
    shape(L, WATER, lambda d: poly(d, [(90, 520), (380, 480), (640, 560), (934, 500), (934, 720), (640, 780), (380, 700), (90, 760)]), depth=12, light=0.5, shade=0.1)   # the creek
    for x, y, r in ((260, 610, 60), (470, 650, 46), (700, 640, 70), (830, 700, 40)): shape(L, STONE, lambda d: ell(d, x, y, r, r * 0.7), depth=12, shade=0.2)   # smooth stones
    return L
def grassland_L():
    L = layer(); shape(L, GOLDGRASS, lambda d: rr(d, 90, 460, 934, 860, 120), depth=30, shade=0.22, shade_colour=PAL['amber'])
    for i, x in enumerate(range(110, 880, 64)):
        h = 140 + (i * 37) % 90; shape(L, mix(GOLDGRASS, PAL['amber'], 0.25), lambda d: poly(d, [(x, 500), (x + 32, 500 - h * 0.8), (x + 64, 500)]), depth=4, shade=0.1)   # an open golden plain
    return L
def branch_L():
    L = layer(); m, d = new_mask(1024, 1024); d.line([P(110, 620), P(420, 520), P(700, 470), P(920, 380)], fill=255, width=90 * S, joint='curve')
    ell(d, 110, 620, 45, 45); ell(d, 920, 380, 45, 45); d.line([P(600, 490), P(720, 330)], fill=255, width=50 * S); ell(d, 720, 330, 25, 25)
    L.alpha_composite(toy(m, BARK, depth=20, shade=0.25, shade_colour=BARK2)); return L                           # one bare gum branch
def log_L():
    L = layer(); ground(L, OCHRE, 820)
    shape(L, BARK2, lambda d: rr(d, 130, 470, 830, 780, 150), depth=40, shade=0.25)                                # a hollow log on the ground
    shape(L, BARK, lambda d: ell(d, 820, 625, 110, 155), depth=20, shade=0.2)
    shape(L, mix(PAL['wood'], PAL['lavender'], 0.3), lambda d: ell(d, 820, 625, 70, 110), depth=10, light=0.1, shade=0.2)   # the hollow, soft not dark
    for x in (300, 470, 620): shape(L, mix(BARK2, PAL['cream'], 0.3), lambda d: rr(d, x, 520, x + 70, 540, 10), depth=2, shade=0.0)
    return L
def hollow_L():
    L = layer(); shape(L, BARK, lambda d: rr(d, 330, 90, 694, 940, 120), depth=40, shade=0.25, shade_colour=BARK2)   # a tall trunk
    shape(L, BARK2, lambda d: ell(d, 512, 360, 130, 150), depth=20, shade=0.2)
    shape(L, mix(PAL['wood'], PAL['lavender'], 0.3), lambda d: ell(d, 512, 370, 90, 110), depth=10, light=0.1, shade=0.2)   # a round hollow high up
    return L
def wildlife_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['peach'], PAL['sky'], 0.45)), (0.3, mix(PAL['sky'], PAL['ivory'], 0.55)), (1, PAL['ivory'])])
    cloud(img, 220, 120, 0.6); cloud(img, 800, 90, 0.5)
    for x, top, k in ((130, 250, 1.0), (380, 300, 0.8), (720, 260, 0.95), (920, 320, 0.75)):                       # gum trees in the top half
        shape(img, BARK, lambda d: rr(d, x - 18 * k, top, x + 18 * k, 760, 10), depth=6, shade=0.2)
        shape(img, GUM2, lambda d: (ell(d, x, top, 120 * k, 80 * k), ell(d, x - 70 * k, top + 40 * k, 70 * k, 50 * k), ell(d, x + 70 * k, top + 40 * k, 70 * k, 50 * k)), depth=10, shade=0.15)
    m, d = new_mask(w, h); d.rectangle(P(0, 740, w, h), fill=255); img.alpha_composite(solid(m, mix(OCHRE, PAL['ivory'], 0.55)))   # plain sandy patch
    edge, d = new_mask(w, h); d.rectangle(P(0, 732, w, 748), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    m, d = new_mask(w, h); d.rectangle(P(0, 1100, w, h), fill=255); img.alpha_composite(solid(m, mix(GOLDGRASS, PAL['ivory'], 0.5)))   # dry grass for the cards
    edge, d = new_mask(w, h); d.rectangle(P(0, 1094, w, 1106), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    B.finish(img, w, h, 'wildlife_bg')

THINGS = {'wildlife_gumtree': gumtree_L, 'wildlife_burrow': burrow_L, 'wildlife_creek': creek_L, 'wildlife_grassland': grassland_L,
          'wildlife_branch': branch_L, 'wildlife_log': log_L, 'wildlife_hollow': hollow_L}
D = 'drawn entirely in the script (a home only, no animal)'
FILES = {'wildlife_bg': ('wildlifeDiscovery', 'drawn entirely in the script (warm sky and gum trees in the top half, plain sandy patch, dry grass strip)')}
FILES |= {n: ('wildlifeDiscovery', D) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 4; cell = 260; rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 160)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 43 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch43.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 120)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 160); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    wildlife_bg(); contact_sheet()

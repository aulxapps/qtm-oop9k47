#!/usr/bin/env python3
"""Artwork batch 47, CANDIDATES: eight stage backgrounds drawn locally after the supplied versions failed the scenery
checks (dark areas, strong red or busy calm zones): bakery_bg, construction_bg, icecream_bg, next_bg, opposites_bg,
sand_bg, village_bg, words_bg. Each follows its own brief and has its OWN palette (owner direction: every game looks
different): bakery cream and apricot, construction sky and sand, ice cream strawberry and sky, storyteller lilac,
opposites golden meadow, sand lavender and peach, village blue sky over green hills, words warm apricot playroom.
Nothing dark, no strong red, plain where the picture or the houses go. Drawn with Pillow/numpy; no generation service,
no downloads, no third-party art, no text. Writes art/review/batch47/<name>.png only.
Usage: python3 scripts/compose_art_batch47.py"""
import os, sys, math, random
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, cloud
from compose_art_batch12 import bunting
OUT = os.path.join(B.ROOT, 'art/review/batch47'); W, H = 1024, 1536
PINK = (246, 150, 170); BLUE = (112, 184, 240); SAGE = (170, 196, 140); APRICOT = mix(PAL['peach'], PAL['amber'], 0.3)

def band(img, y0, y1, colour):
    m, d = new_mask(W, H); d.rectangle(P(0, y0, W, y1), fill=255); img.alpha_composite(solid(m, colour))
def seam(img, y, colour=PAL['ivory'], a=0.8):
    e, d = new_mask(W, H); d.rectangle(P(0, y - 8, W, y + 8), fill=255); img.alpha_composite(solid(blur(e, 3), colour, a))
def hills(img, y, colour, amp=40, seed=1):
    r = random.Random(seed); ph = r.uniform(0, 6)
    pts = [(x, y + amp * math.sin(ph + x / W * 6.28 * 1.1)) for x in range(-20, W + 21, 16)]
    shape(img, colour, lambda d: poly(d, pts + [(W + 20, H + 20), (-20, H + 20)]), depth=16, shade=0.0, light=0.2)

def bakery_bg():
    img = vgrad(W, H, [(0, mix(PAL['cream'], PAL['peach'], 0.35)), (1, mix(PAL['cream'], PAL['peach'], 0.25))])
    shape(img, mix(PAL['sky'], PAL['ivory'], 0.25), lambda d: rr(d, 370, 70, 654, 300, 30), depth=10, light=0.4)   # a window at the top
    shape(img, mix(PAL['wood'], PAL['ivory'], 0.45), lambda d: (rr(d, 506, 70, 518, 300, 4), rr(d, 370, 180, 654, 192, 4)), depth=2, shade=0.1); cloud(img, 470, 130, 0.35)
    for x0, x1 in ((40, 190), (834, 984)):                                                                         # shelves at the edges only
        for y in (180, 330):
            shape(img, mix(PAL['wood'], PAL['ivory'], 0.4), lambda d: rr(d, x0, y, x1, y + 12, 5), depth=3, shade=0.15)
            for k, c in enumerate((PINK, PAL['golden'], PAL['lavender'])): shape(img, c, lambda d: rr(d, x0 + 10 + k * 48, y - 50, x0 + 46 + k * 48, y, 10), depth=4, shade=0.15)
    band(img, 850, H, mix(APRICOT, PAL['ivory'], 0.45)); seam(img, 850, PAL['ivory'], 0.9)                       # the counter top
    band(img, 1250, H, mix(APRICOT, PAL['ivory'], 0.3)); seam(img, 1250, mix(APRICOT, PAL['ivory'], 0.6), 0.9)    # counter front
    B.finish(img, W, H, 'bakery_bg')
def construction_bg():
    img = vgrad(W, H, [(0, mix(PAL['sky'], PAL['ivory'], 0.2)), (0.18, mix(PAL['sky'], PAL['ivory'], 0.55)), (1, PAL['ivory'])])
    cloud(img, 200, 90, 0.7); cloud(img, 790, 70, 0.6); hills(img, 210, mix(SAGE, PAL['ivory'], 0.4), 30, 2)
    band(img, 296, H, mix(PAL['golden'], PAL['cream'], 0.55)); seam(img, 296)                                    # the flat sandy plot
    band(img, 1000, H, mix(PAL['wood'], PAL['ivory'], 0.5)); seam(img, 1000)                                      # plain ground for the tray
    B.finish(img, W, H, 'construction_bg')
def icecream_bg():
    img = vgrad(W, H, [(0, mix(PINK, PAL['ivory'], 0.55)), (1, mix(PINK, PAL['ivory'], 0.75))])
    for x, c in ((120, PAL['sky']), (300, PAL['lavender']), (720, PAL['golden'])):                                 # pastel pipes in the top third
        shape(img, mix(c, PAL['ivory'], 0.25), lambda d: (rr(d, x - 26, 0, x + 26, 200, 20), rr(d, x - 26, 180, x + 120, 230, 24)), depth=8, shade=0.15)
    shape(img, mix(PAL['sky'], PAL['ivory'], 0.3), lambda d: rr(d, 420, 60, 640, 250, 40), depth=12, light=0.4)  # serving hatch
    shape(img, mix(PINK, PAL['ivory'], 0.25), lambda d: rr(d, 400, 40, 660, 80, 20), depth=6, shade=0.15)
    band(img, 296, H, mix(BLUE, PAL['ivory'], 0.62)); seam(img, 296)                                             # a clean counter
    band(img, 1000, H, mix(PINK, PAL['ivory'], 0.5)); seam(img, 1000)                                            # plain counter front
    B.finish(img, W, H, 'icecream_bg')
def next_bg():
    img = vgrad(W, H, [(0, mix(PAL['lavender'], PAL['ivory'], 0.5)), (1, mix(PAL['lavender'], PAL['ivory'], 0.62))])
    bunting(img, -20, 50, 1044, 50, 60, 9)
    shape(img, mix(PAL['sky'], PAL['ivory'], 0.3), lambda d: ell(d, 512, 380, 150, 150), depth=10, light=0.4)    # round window
    shape(img, mix(PAL['wood'], PAL['ivory'], 0.45), lambda d: (ell(d, 512, 380, 160, 160), ell(d, 512, 380, 144, 144, fill=0)), depth=4, shade=0.15); cloud(img, 480, 380, 0.4)
    for x0, x1 in ((180, 230), (794, 844)): shape(img, mix(PAL['wood'], PAL['ivory'], 0.4), lambda d: rr(d, x0, 700, x1, 1300, 18), depth=8, shade=0.2)   # easel legs
    shape(img, mix(PAL['wood'], PAL['ivory'], 0.55), lambda d: rr(d, 120, 740, 904, 1130, 30), depth=12, shade=0.15)   # the plain easel board (the "before" picture goes here)
    band(img, 1300, H, mix(PAL['peach'], PAL['ivory'], 0.45)); seam(img, 1300)                                    # the rug
    B.finish(img, W, H, 'next_bg')
def opposites_bg():
    img = vgrad(W, H, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.4, mix(PAL['sky'], PAL['ivory'], 0.65)), (1, PAL['ivory'])])
    cloud(img, 260, 110, 0.7); cloud(img, 800, 160, 0.5)
    hills(img, 520, mix(SAGE, PAL['ivory'], 0.35), 50, 3); hills(img, 640, mix(SAGE, PAL['golden'], 0.25), 40, 4)
    band(img, 760, H, mix(PAL['golden'], PAL['ivory'], 0.55)); seam(img, 760)                                    # the plain clearing
    band(img, 1150, H, mix(SAGE, PAL['golden'], 0.3)); seam(img, 1150, mix(SAGE, PAL['ivory'], 0.5), 0.9)          # the meadow for the cards
    B.finish(img, W, H, 'opposites_bg')
def sand_bg():
    img = vgrad(W, H, [(0, mix(PAL['peach'], PAL['ivory'], 0.55)), (1, PAL['ivory'])])
    shape(img, mix(PAL['wood'], PAL['ivory'], 0.4), lambda d: rr(d, 60, 230, 964, 246, 6), depth=4, shade=0.15)   # one shelf of sand jars
    for k, c in enumerate((PAL['lavender'], PINK, PAL['sky'], PAL['golden'], PAL['peach'], PAL['turquoise'], PAL['lavender'])):
        x = 120 + k * 130; shape(img, mix(PAL['ivory'], c, 0.25), lambda d: rr(d, x - 40, 120, x + 40, 230, 16), depth=6, light=0.4, shade=0.1)
        shape(img, mix(c, PAL['ivory'], 0.2), lambda d: rr(d, x - 34, 170, x + 34, 226, 12), depth=4, shade=0.1)
    band(img, 296, H, mix(PAL['lavender'], PAL['ivory'], 0.62)); seam(img, 296)                                  # the open floor
    band(img, 1000, H, mix(PAL['peach'], PAL['ivory'], 0.5)); seam(img, 1000)                                    # plain strip
    B.finish(img, W, H, 'sand_bg')
def village_bg():
    img = vgrad(W, H, [(0, mix(BLUE, PAL['ivory'], 0.35)), (0.55, mix(PAL['sky'], PAL['ivory'], 0.6)), (1, PAL['ivory'])])
    cloud(img, 200, 160, 0.8); cloud(img, 760, 120, 0.7); cloud(img, 520, 330, 0.5)
    hills(img, 700, mix(SAGE, PAL['ivory'], 0.45), 50, 5); hills(img, 820, mix(SAGE, PAL['ivory'], 0.3), 40, 6)   # soft far hills in the top 60%
    band(img, 1044, H, mix(PAL['peach'], PAL['ivory'], 0.45)); seam(img, 1044, PAL['ivory'], 0.9)                 # the house line (row 1044), then the path
    band(img, 1300, H, mix(SAGE, PAL['ivory'], 0.35)); seam(img, 1300, mix(SAGE, PAL['ivory'], 0.6), 0.9)          # grass to the bottom
    B.finish(img, W, H, 'village_bg')
def words_bg():
    img = vgrad(W, H, [(0, mix(APRICOT, PAL['ivory'], 0.45)), (1, mix(APRICOT, PAL['ivory'], 0.4))])              # a calm warm playroom wall
    band(img, 1250, H, mix(PAL['wood'], PAL['ivory'], 0.5)); seam(img, 1250, PAL['ivory'], 0.9)                     # the floor line near row 1250
    B.finish(img, W, H, 'words_bg')

MAKE = {'bakery_bg': ('littleBakery', bakery_bg), 'construction_bg': ('constructionParadise', construction_bg), 'icecream_bg': ('iceCreamFactory', icecream_bg),
        'next_bg': ('whatHappensNext', next_bg), 'opposites_bg': ('oppositesAdventure', opposites_bg), 'sand_bg': ('kineticSand', sand_bg),
        'village_bg': ('alphabetVillage', village_bg), 'words_bg': ('first500Words', words_bg)}
FILES = {n: (g, 'drawn entirely in the script, to the brief, in the game\'s own palette') for n, (g, _) in MAKE.items()}
if __name__ == '__main__':
    B.OUT = OUT
    for n, (g, f) in MAKE.items(): f()

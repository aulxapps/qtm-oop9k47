#!/usr/bin/env python3
"""Artwork batch 19, CANDIDATES: `potty_sit` for Potty Adventure (the owner chose the picture with no child and no
body: the little potty with a gentle downward bounce mark); ten pictures of Bubble Universe (brief:
art/specs/bubbleUniverse-art.md; `obj_fish` is a character in Ocean Paradise and is NOT drawn); the eight
non-character pictures of Animal Orchestra (brief: art/specs/animalOrchestra-art.md; the three groups of players
are characters and are NOT drawn, and the cover leaves them out). Drawn here with Pillow/numpy in the approved
palette; no generation service, no downloads, no third-party art, no text. Button pictures are drawn at 1024×1024
(the pipeline needs 1024), not 512. Things are single subjects on flat mint #8ED5A8 with no shadow.
Writes art/review/batch19/<name>.png only. Usage: python3 scripts/compose_art_batch19.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch8 as B8
import compose_art_batch12 as B12
import compose_art_batch17 as B17
import compose_art_batch18 as B18
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch2 import waves, LEAF
from compose_art_batch8 import layer, clipped, INK
from compose_art_batch10 import stamp, cut, MEADOW
from compose_art_batch12 import GOLD, star_pts
from compose_art_batch17 import note
OUT = os.path.join(B.ROOT, 'art/review/batch19'); NO = lambda *a, **k: None; BLUE = (112, 184, 240); ROSE = (236, 120, 110); FILM = mix(BLUE, PAL['ivory'], 0.72); FOAM = mix(BLUE, PAL['ivory'], 0.8)
WARM = mix(PAL['cream'], PAL['peach'], 0.3); STAGE = mix(PAL['wood'], PAL['cream'], 0.5); TIMBER = mix(PAL['wood'], PAL['coral'], 0.25); WHITE = dict(shade=0.28, shade_colour=PAL['lavender'])
def rot(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))
def bubble(L, x, y, r, sheen=True):
    """A soap bubble: a pale film (never transparent, so it survives the cut-out) with a soft rainbow rim and a highlight."""
    disc, d = new_mask(L.size[0] // S, L.size[1] // S); ell(d, x, y, r, r); L.alpha_composite(toy(disc, FILM, depth=max(3, r * 0.16), light=0.6, shade=0.18, shade_colour=BLUE))
    if sheen:
        for c, a0 in ((ROSE, 200), (PAL['golden'], 250), (PAL['lavender'], 20), (BLUE, 80)): clipped(L, mix(c, PAL['ivory'], 0.35), lambda d: d.arc(P(x - r * 0.92, y - r * 0.92, x + r * 0.92, y + r * 0.92), a0, a0 + 46, fill=255, width=max(2, round(r * 0.09)) * S), disc, depth=max(2, r * 0.03), shade=0.0) if L.size[0] == 2048 else None
    shape(L, PAL['ivory'], lambda d: ell(d, x - r * 0.38, y - r * 0.42, r * 0.2, r * 0.13), depth=max(2, r * 0.04), shade=0.0)

# ---------- Potty Adventure ----------
def sit_L():
    """No child, no body: the little potty and a gentle downward bounce mark above it."""
    L = layer(); m, d = new_mask(1024, 1024)
    for y, wdt in ((60, 190), (170, 150)): d.arc(P(512 - wdt, y - 150, 512 + wdt, y + 110), 25, 155, fill=255, width=48 * S)
    rr(d, 488, 150, 536, 330, 22); L.alpha_composite(toy(m, PAL['golden'], depth=12, **GOLD)); stamp(L, B18.potty_L(), 512, 640, 760, drop=False); return L

# ---------- Bubble Universe ----------
def bowl_L():
    L = layer(); shape(L, mix(PAL['coral'], B.SHADE, 0.15), lambda d: rr(d, 372, 880, 652, 956, 30), depth=10); shape(L, PAL['coral'], lambda d: d.pieslice(P(72, 110, 952, 930), 0, 180, fill=255), depth=50)
    shape(L, mix(PAL['coral'], PAL['ivory'], 0.5), lambda d: ell(d, 512, 520, 440, 110), depth=14, shade=0.2); shape(L, mix(BLUE, PAL['ivory'], 0.3), lambda d: ell(d, 512, 524, 380, 78), depth=10, light=0.4, shade=0.2, shade_colour=BLUE)
    for x, y, r in ((300, 470, 100), (440, 400, 120), (600, 410, 110), (730, 470, 96), (520, 480, 100)): shape(L, FOAM, lambda d: ell(d, x, y, r, r), depth=r * 0.22, light=0.6, shade=0.14, shade_colour=BLUE)   # foam on top
    return L
def giant_L(): L = layer(); bubble(L, 512, 512, 440); return L
def machine_L():
    L = layer(); shape(L, PAL['coral'], lambda d: (rr(d, 230, 860, 400, 950, 40), rr(d, 624, 860, 794, 950, 40)), depth=14); shape(L, PAL['lavender'], lambda d: rr(d, 150, 280, 874, 900, 130), depth=60)
    shape(L, PAL['golden'], lambda d: ell(d, 512, 470, 220, 220), depth=30, **GOLD); bubble(L, 512, 470, 160)                                                       # the round opening, a bubble forming in it
    B8.face(L, 512, 730, 1.5); shape(L, PAL['turquoise'], lambda d: rr(d, 420, 190, 604, 310, 50), depth=20)
    for x, y, r in ((340, 170, 80), (700, 190, 90)): bubble(L, x, y, r, False); shape(L, PAL['lavender'], lambda d: ell(d, x, y + r + 26, 30, 40), depth=6)         # two bubbles sitting on its shoulders
    return L
def wand(L, bx, by, r, k=1.0, deg=0):
    W = layer(); shape(W, PAL['coral'], lambda d: rr(d, bx - 34 * k, by + r - 10, bx + 34 * k, by + r + 330 * k, 30 * k), depth=18); shape(W, PAL['golden'], lambda d: ell(d, bx, by, r + 46 * k, r + 46 * k), depth=24, **GOLD)
    disc, d = new_mask(1024, 1024); ell(d, bx, by, r, r); W.alpha_composite(toy(disc, FILM, depth=r * 0.14, light=0.6, shade=0.15, shade_colour=BLUE)); L.alpha_composite(W.rotate(deg, resample=Image.BICUBIC, center=P(512, 512)))   # soapy film in the ring, not a hole
def wand_L(): L = layer(); wand(L, 512, 340, 220, 1.1); return L
def blow_L(): L = layer(); wand(L, 420, 420, 180, 1.0, -24); bubble(L, 690, 330, 230); return L
def pop_L():
    L = layer(); pts = [(512 + (440 if i % 2 == 0 else 150) * math.sin(i * math.pi / 8), 512 - (440 if i % 2 == 0 else 150) * math.cos(i * math.pi / 8)) for i in range(16)]
    shape(L, PAL['golden'], lambda d: poly(d, pts), depth=20, **GOLD); disc, d = new_mask(1024, 1024); ell(d, 512, 512, 250, 250)
    L.alpha_composite(toy(disc, FILM, depth=40, light=0.6, shade=0.18, shade_colour=BLUE))
    for a in range(0, 360, 60): clipped(L, PAL['golden'], lambda d: poly(d, [(512, 512), (512 + 300 * math.cos(math.radians(a - 7)), 512 + 300 * math.sin(math.radians(a - 7))), (512 + 300 * math.cos(math.radians(a + 7)), 512 + 300 * math.sin(math.radians(a + 7)))]), disc, depth=6, **GOLD)   # the bubble splitting apart
    shape(L, PAL['ivory'], lambda d: poly(d, star_pts(512, 520, 110)), depth=10, shade=0.15, shade_colour=PAL['golden']); return L
def water_L():
    L = layer(); shape(L, BLUE, lambda d: (ell(d, 512, 600, 330, 340), poly(d, [(512, 70), (800, 440), (224, 440)])), depth=60, light=0.5, shade=0.22, shade_colour=(84, 156, 222)); shape(L, mix(BLUE, PAL['ivory'], 0.6), lambda d: ell(d, 390, 560, 60, 110), depth=12, shade=0.0); return L
def star_L(): L = layer(); shape(L, PAL['golden'], lambda d: poly(d, star_pts(512, 540, 450)), depth=60, **GOLD); return L
def bubbles_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['ivory'], 0.55)), (0.12, mix(PAL['sky'], PAL['ivory'], 0.7)), (0.2, PAL['ivory']), (1, PAL['ivory'])])
    for x, y, k, c in ((200, 110, 0.55, mix(PAL['peach'], PAL['ivory'], 0.6)), (560, 170, 0.5, PAL['ivory']), (860, 100, 0.5, mix(PAL['lavender'], PAL['ivory'], 0.65))):
        L = Image.new('RGBA', img.size); cloud(L, x, y, k, 1.0); A = L.getchannel('A'); B.shadow(img, A, 0, 5, 8, 0.1); img.alpha_composite(solid(A, c)); img.alpha_composite(solid(A.point(lambda v: 0), c))   # soft pastel clouds
    waves(img, 280, 10, MEADOW, 1.3, 0.9, depth=8, light=0.15); m, d = new_mask(w, h); d.rectangle(P(0, 300, w, h), fill=255); img.alpha_composite(solid(m, MEADOW))   # one open lawn, plain to the bottom
    B.finish(img, w, h, 'bubbles_bg')
def cover_bubbles(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['ivory'], 0.5)), (0.4, mix(PAL['sky'], PAL['ivory'], 0.7)), (1, PAL['ivory'])]); B.glow(img, 512, 380, 600, PAL['ivory'], 0.5)
    waves(img, 700, 12, MEADOW, 1.3, 0.9, depth=10); m, d = new_mask(w, h); d.rectangle(P(0, 740, w, h), fill=255); img.alpha_composite(solid(m, MEADOW)); stamp(img, T['bubbles_bowl'], 512, 760, 520)
    for x, y, r in ((300, 380, 110), (690, 300, 150), (480, 190, 70), (820, 520, 60), (180, 560, 50), (560, 470, 46), (880, 180, 40), (150, 200, 64)):
        L = Image.new('RGBA', img.size); bubble(L, x, y, r, False); B.shadow(img, L.getchannel('A'), 0, 4, 6, 0.12); img.alpha_composite(L)
    shape(img, PAL['golden'], lambda d: poly(d, star_pts(690, 306, 62)), depth=8, **GOLD)                                                                             # a tiny star inside the biggest bubble
    for x, y, r in [(400, 90, 13), (940, 380, 11)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_bubbleUniverse')

# ---------- Animal Orchestra ----------
def baton_L():
    """A chunky baton with two notes that sit on it (nothing loose)."""
    L = layer(); m, d = new_mask(1024, 1024); d.line([P(330, 820), P(760, 150)], fill=255, width=96 * S); ell(d, 760, 150, 48, 48); L.alpha_composite(toy(m, PAL['ivory'], depth=22, **WHITE))
    m, d = new_mask(1024, 1024); d.line([P(300, 868), P(400, 712)], fill=255, width=170 * S); ell(d, 300, 868, 85, 85); ell(d, 400, 712, 85, 85); L.alpha_composite(toy(m, PAL['coral'], depth=30))
    note(L, 600, 570, 1.0); note(L, 455, 800, 0.85); return L                                                                                                        # each note's stem rests against the baton
def drum_L():
    L = layer(); st = layer(); shape(st, PAL['wood'], lambda d: (rr(d, 300, 90, 350, 520, 22), ell(d, 325, 90, 44, 44)), depth=12); L.alpha_composite(st.rotate(-28, resample=Image.BICUBIC, center=P(325, 480))); L.alpha_composite(st.transpose(Image.FLIP_LEFT_RIGHT).rotate(28, resample=Image.BICUBIC, center=P(699, 480)))
    body, d = new_mask(1024, 1024); rr(d, 150, 470, 874, 900, 60); L.alpha_composite(toy(body, PAL['coral'], depth=50))
    for i in range(6): clipped(L, PAL['cream'], lambda d: d.line([P(150 + i * 121, 520), P(210 + i * 121, 850), P(271 + i * 121, 520)], fill=255, width=16 * S, joint='curve'), body, depth=4, shade=0.15, shade_colour=PAL['peach'])   # lacing
    shape(L, PAL['golden'], lambda d: rr(d, 120, 840, 904, 940, 44), depth=16, **GOLD); shape(L, PAL['golden'], lambda d: ell(d, 512, 480, 392, 110), depth=16, **GOLD); shape(L, PAL['cream'], lambda d: ell(d, 512, 470, 350, 84), depth=10, shade=0.2, shade_colour=PAL['peach']); return L
def trumpet_L():
    L = layer(); shape(L, PAL['golden'], lambda d: (rr(d, 110, 462, 760, 562, 46), poly(d, [(660, 470), (930, 290), (930, 734), (660, 554)]), rr(d, 60, 440, 150, 584, 34)), depth=30, **GOLD)
    shape(L, PAL['golden'], lambda d: rr(d, 250, 540, 640, 720, 80), depth=24, **GOLD); shape(L, mix(PAL['golden'], PAL['ivory'], 0.45), lambda d: rr(d, 896, 300, 944, 724, 22), depth=8, shade=0.2, shade_colour=PAL['amber'])
    for x in (330, 430, 530): shape(L, PAL['coral'], lambda d: rr(d, x, 330, x + 64, 520, 26), depth=12); shape(L, PAL['cream'], lambda d: ell(d, x + 32, 330, 40, 26), depth=6, shade=0.2, shade_colour=PAL['peach'])
    small = layer(); stamp(small, rot(L, 22), 512, 512, 940, drop=False); return small
def strings(L, x0, y0, x1, y1, n, gap, c=PAL['cream']):
    m, d = new_mask(1024, 1024)
    for i in range(n): d.line([P(x0 + (i - (n - 1) / 2) * gap, y0), P(x1 + (i - (n - 1) / 2) * gap, y1)], fill=255, width=7 * S)
    L.alpha_composite(solid(blur(m, 0.5), c, 0.95))
def guitar_L():
    L = layer(); shape(L, TIMBER, lambda d: rr(d, 462, 90, 562, 560, 30), depth=16); shape(L, PAL['coral'], lambda d: rr(d, 432, 50, 592, 200, 40), depth=16)
    shape(L, PAL['golden'], lambda d: (ell(d, 512, 730, 300, 240), ell(d, 512, 480, 220, 190)), depth=50, **GOLD); shape(L, mix(TIMBER, B.SHADE, 0.3), lambda d: ell(d, 512, 590, 96, 96), depth=10, light=0.1)
    shape(L, PAL['cream'], lambda d: rr(d, 412, 800, 612, 840, 16), depth=6, shade=0.2, shade_colour=PAL['peach']); strings(L, 512, 120, 512, 820, 4, 22); return rot(L, -24)
def violin_L():
    L = layer(); shape(L, TIMBER, lambda d: rr(d, 476, 80, 548, 480, 26), depth=14); shape(L, mix(TIMBER, B.SHADE, 0.2), lambda d: ell(d, 512, 90, 60, 60), depth=12)
    body, d = new_mask(1024, 1024); ell(d, 512, 760, 250, 200); ell(d, 512, 480, 200, 170); rr(d, 372, 500, 652, 760, 60); L.alpha_composite(toy(body, PAL['coral'], depth=44))
    for sx in (-1, 1): shape(L, mix(TIMBER, B.SHADE, 0.3), lambda d: rr(d, 512 + sx * 110 - 12, 560, 512 + sx * 110 + 12, 700, 12), depth=4, light=0.1)             # the two sound slots
    shape(L, mix(TIMBER, B.SHADE, 0.2), lambda d: rr(d, 462, 830, 562, 930, 30), depth=10); strings(L, 512, 110, 512, 850, 4, 14)
    bow = layer(); shape(bow, PAL['wood'], lambda d: rr(d, 180, 150, 230, 930, 24), depth=12); shape(bow, PAL['ivory'], lambda d: rr(d, 226, 190, 252, 890, 10), depth=4, **WHITE); shape(bow, PAL['golden'], lambda d: rr(d, 170, 850, 262, 940, 24), depth=8, **GOLD)
    L.alpha_composite(bow.rotate(-38, resample=Image.BICUBIC, center=P(215, 540)).transform(bow.size, Image.AFFINE, (1, 0, -330 * S, 0, 1, 0)))                           # the bow lies across the strings
    return rot(L, -18)
def flute_L():
    L = layer(); shape(L, PAL['cream'], lambda d: (rr(d, 80, 422, 900, 602, 86), poly(d, [(820, 430), (950, 380), (950, 644), (820, 594)])), depth=44, shade=0.24, shade_colour=PAL['peach'])
    for x in (190, 640): shape(L, PAL['lavender'], lambda d: rr(d, x, 412, x + 56, 612, 20), depth=10)
    for x in (300, 400, 500, 780): shape(L, mix(PAL['wood'], B.SHADE, 0.25), lambda d: ell(d, x, 512, 30, 36), depth=6, light=0.1)
    shape(L, PAL['coral'], lambda d: rr(d, 60, 440, 140, 584, 34), depth=14); return rot(L, 30)
def bunting(img, x0, y0, x1, y1, sag, n): B12.bunting(img, x0, y0, x1, y1, sag, n)
def orchestra_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, WARM), (0.18, mix(WARM, PAL['ivory'], 0.55)), (1, PAL['ivory'])])                                                    # golden hour
    for x, y, r in ((90, 200, 110), (250, 230, 80), (930, 200, 110), (770, 232, 76)): shape(img, PAL['wood'], lambda d: rr(d, x - r * 0.1, y, x + r * 0.1, y + r * 0.8, 6), depth=4); shape(img, mix(LEAF, PAL['golden'], 0.25), lambda d: ell(d, x, y - r * 0.2, r, r * 0.9), depth=r * 0.22, shade=0.22)
    m, d = new_mask(w, h); d.rectangle(P(0, 290, w, h), fill=255); img.alpha_composite(solid(m, STAGE))                                                             # the empty bandstand floor, plain
    shape(img, PAL['coral'], lambda d: rr(d, -20, 262, w + 20, 300, 16), shadow_at=(0, 5, 6, 0.14), depth=7)
    for x in range(40, w, 118): shape(img, PAL['cream'], lambda d: rr(d, x, 196, x + 22, 270, 8), depth=4, shade=0.2, shade_colour=PAL['peach'])                        # the back rail
    shape(img, PAL['cream'], lambda d: rr(d, -20, 180, w + 20, 204, 10), depth=5, shade=0.2, shade_colour=PAL['peach'])
    shape(img, mix(PAL['wood'], PAL['coral'], 0.2), lambda d: rr(d, -20, 952, w + 20, 1000, 16), shadow_at=(0, 6, 8, 0.16), depth=8); m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, MEADOW))   # the stage edge, then lawn
    bunting(img, -20, 40, 520, 50, 60, 7); bunting(img, 504, 50, 1044, 40, 60, 7); B.finish(img, w, h, 'orchestra_bg')
def cover_orchestra(T):
    w = h = 1024; img = vgrad(w, h, [(0, WARM), (0.5, mix(WARM, PAL['ivory'], 0.55)), (1, PAL['ivory'])]); B.glow(img, 512, 330, 600, PAL['ivory'], 0.5)
    for x, y, r in ((110, 470, 130), (920, 470, 130)): shape(img, PAL['wood'], lambda d: rr(d, x - 14, y, x + 14, y + 130, 6), depth=4); shape(img, mix(LEAF, PAL['golden'], 0.25), lambda d: ell(d, x, y - 30, r, r * 0.9), depth=28, shade=0.22)
    m, d = new_mask(w, h); d.rectangle(P(0, 820, w, h), fill=255); img.alpha_composite(solid(m, MEADOW)); shape(img, STAGE, lambda d: rr(d, 110, 640, 914, 860, 40), shadow_at=(0, 8, 10, 0.18), depth=20, shade=0.2); shape(img, PAL['coral'], lambda d: rr(d, 90, 620, 934, 668, 20), depth=8)   # a tiny bandstand
    B12.bunting(img, 60, 60, 964, 60, 80, 11, 1.1); stamp(img, T['obj_drum'], 250, 560, 270); stamp(img, T['obj_violin'], 520, 500, 320); stamp(img, T['obj_trumpet'], 790, 560, 290)   # the instruments wait: the players are characters, left out
    for x, y, k in ((330, 300, 0.4), (640, 250, 0.46), (470, 210, 0.34)):
        L = Image.new('RGBA', img.size); note(L, x, y, k); B.shadow(img, L.getchannel('A'), 0, 5, 6, 0.18); img.alpha_composite(L)
    for x, y, r in [(880, 250, 13), (140, 280, 11)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_animalOrchestra')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
THINGS = {'potty_sit': sit_L, 'bubbles_bowl': bowl_L, 'bubbles_giant': giant_L, 'bubbles_machine': machine_L, 'bubbles_blow': blow_L, 'bubbles_pop': pop_L, 'obj_water': water_L, 'obj_wand': wand_L, 'obj_star': star_L,
          'orchestra_baton': baton_L, 'obj_drum': drum_L, 'obj_trumpet': trumpet_L, 'obj_guitar': guitar_L, 'obj_violin': violin_L, 'obj_flute': flute_L}
GAME = lambda n: 'pottyAdventure' if n == 'potty_sit' else 'animalOrchestra' if n in ('orchestra_baton', 'obj_drum', 'obj_trumpet', 'obj_guitar', 'obj_violin', 'obj_flute') else 'bubbleUniverse'
FILES = {'cover_bubbleUniverse': ('bubbleUniverse', D + ' (bowl of foam, bubbles of many sizes, a tiny star in the biggest)'), 'bubbles_bg': ('bubbleUniverse', D + ' (pastel clouds, one plain lawn)'),
         'cover_animalOrchestra': ('animalOrchestra', D + ' (tiny bandstand, drum, violin, trumpet, notes, bunting; the players are left out)'), 'orchestra_bg': ('animalOrchestra', D + ' (golden-hour sky, trees, bunting, back rail, plain bandstand floor, lawn)')}
FILES |= {n: (GAME(n), D + (' (no child and no body, as the owner chose: the little potty with a downward bounce mark)' if n == 'potty_sit' else '') + (BIG if n in ('potty_sit', 'bubbles_blow', 'bubbles_pop', 'orchestra_baton') else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 7; cell = 300; sheet = Image.new('RGB', (cols * cell + 20, 40 + 3 * (cell + 170)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 19 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch19.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 170); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    bubbles_bg(); cover_bubbles(T); orchestra_bg(); cover_orchestra(T); contact_sheet()

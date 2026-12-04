#!/usr/bin/env python3
"""Artwork batch 15: the four non-character pictures of Train Journey and the six of Dino Nursery as CANDIDATES.
Neither game has a painted brief; the lists are art/manifest.json and the scenes (FunGames.swift) draw their own
track, nest and controls, so the sceneries keep the play area plain. The riders and the baby dinosaurs are
characters and are NOT drawn (briefs in art/specs/character-gaps.md); both covers leave them out. Drawn here with
Pillow/numpy in the approved palette; no generation service, no downloads, no third-party art, no text. Things are
single subjects on flat mint #8ED5A8 with no shadow. The cracked egg stands on the same base as the whole egg.
Writes art/review/batch15/<name>.png only. Usage: python3 scripts/compose_art_batch15.py"""
import os, sys, math
from PIL import Image, ImageDraw, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch11 as B11
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch2 import waves, GREEN, LEAF, SAND
from compose_art_batch8 import layer, clipped, INK
from compose_art_batch10 import stamp, cut, MEADOW
from compose_art_batch12 import GOLD
OUT = os.path.join(B.ROOT, 'art/review/batch15'); NO = lambda *a, **k: None; BLUE = (112, 184, 240); ROSE = (236, 120, 110); WARM = mix(PAL['cream'], PAL['peach'], 0.25)

# ---------- things ----------
def sign_L():
    """A station sign with a blank board: no words."""
    L = layer(); shape(L, PAL['wood'], lambda d: (rr(d, 250, 420, 330, 940, 26), rr(d, 694, 420, 774, 940, 26)), depth=14); shape(L, PAL['coral'], lambda d: rr(d, 190, 880, 834, 962, 34), depth=14)
    shape(L, PAL['coral'], lambda d: rr(d, 110, 200, 914, 640, 60), depth=30); shape(L, PAL['cream'], lambda d: rr(d, 170, 260, 854, 580, 40), depth=12, shade=0.2, shade_colour=PAL['peach'])
    shape(L, PAL['turquoise'], lambda d: poly(d, [(80, 220), (944, 220), (840, 90), (184, 90)]), depth=22); shape(L, PAL['golden'], lambda d: ell(d, 512, 420, 86, 86), depth=18, **GOLD); return L
def lever_L():
    L = layer(); arm = layer(); shape(arm, PAL['cream'], lambda d: rr(d, 462, 200, 562, 760, 46), depth=20, shade=0.22, shade_colour=PAL['peach']); shape(arm, ROSE, lambda d: ell(d, 512, 200, 130, 130), depth=36)
    L.alpha_composite(arm.rotate(-22, resample=Image.BICUBIC, center=P(512, 760))); shape(L, PAL['golden'], lambda d: ell(d, 512, 760, 110, 110), depth=24, **GOLD)
    shape(L, PAL['turquoise'], lambda d: rr(d, 170, 740, 854, 950, 70), depth=36); shape(L, mix(PAL['turquoise'], PAL['ivory'], 0.4), lambda d: rr(d, 250, 772, 774, 820, 22), depth=8, shade=0.15); return L
def egg_mask():
    m, d = new_mask(1024, 1024); poly(d, [(512 + 310 * math.cos(t) * (1 - 0.16 * math.sin(t)), 520 - 400 * math.sin(t)) for t in [i * math.pi / 60 for i in range(120)]]); return m
SPOTS = [(380, 330, 60), (640, 420, 74), (430, 610, 82), (680, 700, 60), (330, 790, 50), (560, 240, 40), (540, 830, 46)]
def egg_L():
    L = layer(); E = egg_mask(); L.alpha_composite(toy(E, PAL['cream'], depth=60, shade=0.25, shade_colour=PAL['peach']))
    for x, y, r in SPOTS: clipped(L, PAL['lavender'], lambda d: ell(d, x, y, r, r * 0.9), E, depth=10, shade=0.2)
    return L
def cracked_L():
    """The same egg on the same base, its top lifted along a zigzag crack."""
    whole = egg_L(); zig = [(120, 480)] + [(180 + i * 74, 430 if i % 2 == 0 else 520) for i in range(10)] + [(904, 480)]
    low, d = new_mask(1024, 1024); poly(d, zig + [(904, 1000), (120, 1000)]); A = whole.getchannel('A')
    bottom = whole.copy(); bottom.putalpha(ImageChops.multiply(A, low)); cap = whole.copy(); cap.putalpha(ImageChops.multiply(A, ImageChops.invert(low)))
    cap = ImageChops.offset(cap.rotate(-9, resample=Image.BICUBIC, center=P(512, 300)), 14 * S, -44 * S)
    L = layer(); shape(L, mix(PAL['golden'], PAL['ivory'], 0.45), lambda d: ell(d, 520, 440, 262, 120), depth=20, shade=0.2, shade_colour=PAL['amber']); L.alpha_composite(cap); L.alpha_composite(bottom); return L
def melon_L():
    L = layer(); half = lambda r: (lambda d: d.pieslice(P(512 - r, 290 - r, 512 + r, 290 + r), 0, 180, fill=255))
    shape(L, LEAF, half(450), depth=30, shade=0.25); shape(L, mix(PAL['cream'], GREEN, 0.25), half(400), depth=10, shade=0.1); shape(L, ROSE, half(366), depth=30, shade=0.2)
    for x, y in ((360, 400), (512, 470), (664, 400), (430, 540), (594, 540), (512, 350)): shape(L, INK, lambda d: ell(d, x, y, 16, 26), depth=3)
    return L
def tub_L():
    L = layer(); shape(L, PAL['golden'], lambda d: (rr(d, 60, 470, 190, 560, 40), rr(d, 834, 470, 964, 560, 40)), depth=14, **GOLD)                         # two handles
    shape(L, PAL['lavender'], lambda d: poly(d, [(130, 440), (894, 440), (800, 930), (224, 930)]), depth=46); shape(L, mix(PAL['lavender'], PAL['ivory'], 0.45), lambda d: rr(d, 100, 390, 924, 500, 50), depth=18, shade=0.2)
    for x, y, r in ((250, 360, 110), (420, 300, 130), (610, 320, 120), (770, 370, 100), (520, 390, 110), (340, 410, 90), (690, 420, 90)): shape(L, mix(BLUE, PAL['ivory'], 0.72), lambda d: ell(d, x, y, r, r), depth=r * 0.22, light=0.6, shade=0.14, shade_colour=BLUE)   # foam
    shape(L, mix(PAL['lavender'], PAL['ivory'], 0.3), lambda d: rr(d, 260, 660, 764, 720, 26), depth=8, shade=0.15); return L

# ---------- sceneries and covers ----------
def meadow(img, w, h, y):
    m, d = new_mask(w, h); d.rectangle(P(0, y, w, h), fill=255); img.alpha_composite(solid(m, MEADOW))
def train_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.2, mix(PAL['sky'], PAL['ivory'], 0.75)), (1, PAL['ivory'])]); cloud(img, 300, 120, 0.5, 0.9)
    for x, y, r in ((200, 400, 200), (520, 420, 260), (860, 400, 210)): shape(img, mix(PAL['lavender'], PAL['ivory'], 0.55), lambda d: poly(d, [(x - r, y), (x, y - r * 0.8), (x + r, y)]), depth=14, shade=0.15)   # far-off soft mountains
    waves(img, 370, 14, mix(MEADOW, PAL['ivory'], 0.35), 1.6, 0.8, depth=8); waves(img, 420, 10, MEADOW, 0.3, 1.0, depth=8, light=0.15); meadow(img, w, h, 450)                                              # the game lays its own track here
    B.finish(img, w, h, 'train_bg')
def cover_train(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.55, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); B.glow(img, 512, 320, 560, PAL['ivory'], 0.5); cloud(img, 250, 150, 0.6, 0.95)
    for x, y, r in ((300, 560, 230), (760, 580, 280)): shape(img, mix(PAL['lavender'], PAL['ivory'], 0.55), lambda d: poly(d, [(x - r, y), (x, y - r * 0.8), (x + r, y)]), depth=14, shade=0.15)
    waves(img, 520, 16, mix(MEADOW, PAL['ivory'], 0.3), 1.6, 0.8, depth=10); waves(img, 590, 12, MEADOW, 0.3, 1.0, depth=10); B11.track(img, w, 790)
    stamp(img, T['obj_station_sign'], 800, 560, 300); es, ws = 330, 290; stamp(img, B11.engine_L(PAL['golden'], PAL['coral']), 230, 790 - (940 - 512) / 1024 * es, es)
    stamp(img, B11.coach_L(), 230 + es * 0.455 + ws * 0.45, 790 - (940 - 512) / 1024 * ws, ws)                                                                         # the engine and one coach: the riders are characters, left out
    for x, y, r in [(520, 110, 16), (930, 330, 12), (90, 380, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_trainJourney')
def frond(img, x, y, deg, length, c):
    L = Image.new('RGBA', img.size); shape(L, c, lambda d: ell(d, x + length / 2, y, length / 2, length * 0.17), depth=10, shade=0.2); img.alpha_composite(L.rotate(deg, resample=Image.BICUBIC, center=P(x, y)))
def volcano(img, cx, base, k):
    shape(img, mix(PAL['coral'], PAL['ivory'], 0.5), lambda d: poly(d, [(cx - 230 * k, base), (cx - 60 * k, base - 240 * k), (cx + 60 * k, base - 240 * k), (cx + 230 * k, base)]), depth=14 * k, shade=0.15)
    shape(img, mix(PAL['cream'], PAL['ivory'], 0.4), lambda d: rr(d, cx - 70 * k, base - 256 * k, cx + 70 * k, base - 222 * k, 14 * k), depth=5, shade=0.15)                    # a quiet, sleepy volcano: no fire
def dinonursery_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, WARM), (0.22, mix(WARM, PAL['ivory'], 0.5)), (1, PAL['ivory'])]); volcano(img, 700, 400, 0.8)
    waves(img, 370, 14, mix(MEADOW, PAL['ivory'], 0.35), 2.2, 0.8, depth=8); waves(img, 420, 10, MEADOW, 1.1, 1.0, depth=8, light=0.15); meadow(img, w, h, 450)        # the game draws its nest on the plain ground
    for x, y, deg, n, c in ((-10, 300, -20, 300, LEAF), (-10, 330, 12, 260, GREEN), (1034, 300, 200, 300, LEAF), (1034, 330, 168, 260, GREEN)): frond(img, x, y, deg, n, mix(c, PAL['ivory'], 0.2))
    B.finish(img, w, h, 'dinonursery_bg')
def cover_dino(T):
    w = h = 1024; img = vgrad(w, h, [(0, WARM), (0.5, mix(WARM, PAL['ivory'], 0.5)), (1, PAL['ivory'])]); B.glow(img, 512, 400, 600, PAL['ivory'], 0.5); volcano(img, 760, 560, 1.0)
    waves(img, 540, 16, mix(MEADOW, PAL['ivory'], 0.3), 2.2, 0.8, depth=10); waves(img, 610, 12, MEADOW, 1.1, 1.0, depth=10)
    for x, y, deg, n, c in ((60, 330, 20, 330, LEAF), (60, 300, -18, 280, GREEN), (964, 250, 160, 260, LEAF)): frond(img, x, y, deg, n, c)
    shape(img, mix(PAL['wood'], PAL['cream'], 0.35), lambda d: ell(d, 470, 850, 400, 110), shadow_at=(0, 10, 12, 0.2), depth=30, shade=0.25)                              # the nest
    stamp(img, T['obj_egg'], 330, 650, 330); stamp(img, T['obj_egg_cracked'], 600, 640, 350); stamp(img, T['obj_melon'], 850, 860, 210)
    shape(img, mix(PAL['wood'], PAL['cream'], 0.2), lambda d: d.pieslice(P(70, 760, 870, 990), 0, 180, fill=255), depth=24, shade=0.25)                                  # the near rim of the nest, in front of the eggs
    for x, y, r in [(520, 110, 16), (130, 150, 12), (930, 480, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_dinoNursery')

D = 'drawn entirely in the script'
THINGS = {'obj_station_sign': sign_L, 'obj_lever': lever_L, 'obj_egg': egg_L, 'obj_egg_cracked': cracked_L, 'obj_melon': melon_L, 'obj_bubble_tub': tub_L}
FILES = {'cover_trainJourney': ('trainJourney', D + ' (engine, one coach, track, blank station sign, mountains; the riders are left out)'), 'train_bg': ('trainJourney', D + ' (sky, far-off mountains, plain meadow)'), 'obj_station_sign': ('trainJourney', D + ' (blank board, no words)'), 'obj_lever': ('trainJourney', D),
         'cover_dinoNursery': ('dinoNursery', D + ' (nest, whole egg, cracked egg, melon, sleepy volcano; the baby dinosaurs are left out)'), 'dinonursery_bg': ('dinoNursery', D + ' (warm sky, sleepy volcano, leaf fronds, plain ground)'),
         'obj_egg': ('dinoNursery', D), 'obj_egg_cracked': ('dinoNursery', D + ' (the same egg on the same base)'), 'obj_melon': ('dinoNursery', D), 'obj_bubble_tub': ('dinoNursery', D)}
def contact_sheet():
    names = list(FILES); cols = 5; cell = 300; sheet = Image.new('RGB', (cols * cell + 20, 40 + 2 * (cell + 170)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 15 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch15.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 170); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    train_bg(); cover_train(T); dinonursery_bg(); cover_dino(T); contact_sheet()

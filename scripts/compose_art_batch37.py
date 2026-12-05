#!/usr/bin/env python3
"""Artwork batch 37, CANDIDATES: the nine non-character pictures Puppet Theatre still needs (brief:
art/specs/puppetTheatre-art.md): the playroom scene, the toy stage in three looks (plain backdrop, woodland, starry night
with two footlights; never any puppets) and five button pictures (a curtain being pulled, two dancing shoes, two
clapping hands, three music notes, a stage light). The puppets themselves are character art and are not drawn here.
Drawn with Pillow/numpy in the approved palette; no generation service, no downloads, no third-party art, no text,
nothing dark or red (the night backdrop is soft lilac, never black). Button pictures are drawn at 1024×1024 (the
pipeline needs 1024). Writes art/review/batch37/<name>.png only.
Usage: python3 scripts/compose_art_batch37.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import cut
from compose_art_batch12 import GOLD, star_pts, bunting
from compose_art_batch17 import note
from compose_art_batch27 import shoe
OUT = os.path.join(B.ROOT, 'art/review/batch37'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); PINK = (246, 150, 170); CURTAIN = mix(PINK, PAL['lavender'], 0.35); FRAME = mix(PAL['wood'], PAL['cream'], 0.2)
NIGHT = mix(PAL['lavender'], PAL['purple'], 0.2); SKIN = dict(shade=0.24, shade_colour=PAL['coral'])
def rot(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))

def stage_L(look):
    L = layer(); shape(L, FRAME, lambda d: rr(d, 90, 120, 934, 930, 40), depth=40, shade=0.25)                                 # the toy theatre box
    back = {'plain': mix(PAL['sky'], PAL['ivory'], 0.45), 'woods': mix(PAL['sky'], PAL['ivory'], 0.35), 'night': NIGHT}[look]
    win, d = new_mask(1024, 1024); rr(d, 170, 250, 854, 760, 20); L.alpha_composite(toy(win, back, depth=10, light=0.3, shade=0.1))
    if look == 'woods':
        clipped(L, mix(PAL['mint'], PAL['ivory'], 0.2), lambda d: ell(d, 512, 820, 460, 200), win, depth=10, shade=0.1)          # a hill
        for x, y, r in ((300, 520, 110), (500, 470, 130), (720, 530, 115)):
            clipped(L, mix(PAL['wood'], PAL['cream'], 0.1), lambda d: rr(d, x - 18, y, x + 18, y + 220, 10), win, depth=6, shade=0.15)
            clipped(L, mix(PAL['turquoise'], (126, 194, 104), 0.5), lambda d: ell(d, x, y, r, r * 0.9), win, depth=20, shade=0.2)   # round trees
    if look == 'night':
        clipped(L, PAL['ivory'], lambda d: ell(d, 700, 360, 60, 60), win, depth=12, shade=0.15, shade_colour=PAL['lavender'])   # the moon
        for x, y, r in ((300, 330, 28), (430, 420, 20), (560, 300, 24), (760, 520, 20), (330, 560, 22), (600, 600, 18)):
            clipped(L, PAL['golden'], lambda d: poly(d, star_pts(x, y, r)), win, depth=4, **GOLD)
    for x0, x1 in ((170, 330), (694, 854)):                                                                                  # curtains drawn open to the sides
        cx = (x0 + x1) / 2; shape(L, CURTAIN, lambda d: poly(d, [(x0, 250), (x1, 250), (cx + (x1 - cx) * 0.3, 600), (x1 if x0 > 500 else x0 + 30, 770), (x0 if x0 < 500 else x1 - 30, 770)] if False else [(x0, 250), (x1, 250), (x1 - 40 if x0 < 500 else x0 + 40, 560), (x1, 770), (x0, 770)]), depth=24, shade=0.3, shade_colour=mix(PINK, PAL['purple'], 0.4))
        shape(L, PAL['golden'], lambda d: rr(d, x0 + 10, 540, x1 - 10, 570, 14), depth=6, **GOLD)                             # tie-backs
    shape(L, CURTAIN, lambda d: (rr(d, 150, 200, 874, 290, 20), [ell(d, x, 290, 46, 34) for x in range(196, 860, 90)]), depth=18, shade=0.25, shade_colour=mix(PINK, PAL['purple'], 0.4))   # the valance
    shape(L, mix(FRAME, PAL['ivory'], 0.3), lambda d: rr(d, 120, 760, 904, 830, 20), depth=16, shade=0.2)                      # the stage front
    if look == 'night':
        for x in (330, 694): shape(L, PAL['golden'], lambda d: (ell(d, x, 760, 54, 38)), depth=10, **GOLD)                     # two little footlights on the stage edge
    shape(L, PAL['golden'], lambda d: poly(d, star_pts(512, 170, 46)), depth=8, **GOLD); return L                             # a star on the top
def curtain_L():
    L = layer(); shape(L, PAL['golden'], lambda d: rr(d, 120, 150, 904, 200, 24), depth=12, **GOLD)                             # the rail
    shape(L, CURTAIN, lambda d: poly(d, [(160, 190), (560, 190), (430, 520), (560, 880), (160, 880)]), depth=40, shade=0.3, shade_colour=mix(PINK, PAL['purple'], 0.4))   # one curtain, half pulled
    for x in (230, 330): shape(L, mix(CURTAIN, PAL['ivory'], 0.3), lambda d: rr(d, x, 220, x + 26, 860, 13), depth=4, shade=0.0)
    m, d = new_mask(1024, 1024); d.line([P(560, 300), P(860, 300)], fill=255, width=64 * S); L.alpha_composite(toy(m, mix(BLUE, PAL['ivory'], 0.3), depth=8))   # a pull arrow
    shape(L, mix(BLUE, PAL['ivory'], 0.3), lambda d: poly(d, [(820, 230), (920, 300), (820, 370)]), depth=10, shade=0.2)
    m, d = new_mask(1024, 1024); d.line([P(480, 300), P(560, 300)], fill=255, width=64 * S); L.alpha_composite(toy(m, mix(BLUE, PAL['ivory'], 0.3), depth=8)); return L   # joined to the curtain
def dance_L():
    L = layer()
    for x0, x1, y in ((70, 300, 560), (110, 300, 650), (740, 954, 470), (740, 914, 560)):                                    # speed lines, tucked under the shoes
        shape(L, PAL['golden'], lambda d: rr(d, x0, y - 22, x1, y + 22, 22), depth=6, **GOLD)
    shoe(L, 360, 560, 15); shoe(L, 640, 470, -15); return L
def clap_L():
    L = layer()
    for sx in (-1, 1):
        one = layer(); m, d = new_mask(1024, 1024); rr(d, 380, 450, 640, 880, 120)
        for i in range(4): rr(d, 380 + i * 66, 200 + abs(i - 1.5) * 30, 436 + i * 66, 600, 28)
        poly(d, [(600, 640), (740, 520), (790, 570), (640, 730)]); ell(d, 765, 545, 36, 36); one.alpha_composite(toy(m, PAL['peach'], depth=30, **SKIN))
        one = rot(one, sx * 22)
        if sx > 0: one = one.transpose(Image.FLIP_LEFT_RIGHT)
        L.alpha_composite(one, (round(sx * -110 * S), 0))
    for x, y, a in ((260, 200, -30), (764, 200, 30), (512, 120, 0)): shape(L, PAL['golden'], lambda d: poly(d, star_pts(x, y, 46)), depth=6, **GOLD)
    shape(L, PAL['golden'], lambda d: (rr(d, 270, 200, 300, 330, 14), rr(d, 724, 200, 754, 330, 14), rr(d, 498, 120, 526, 330, 14)), depth=4, **GOLD)   # joined sparkle lines
    return L
def music_L(pill=None):
    L = layer(); shape(L, pill or mix(PAL['lavender'], PAL['ivory'], 0.45), lambda d: rr(d, 110, 330, 914, 880, 150), depth=40, shade=0.2)   # one soft pill holding the notes
    note(L, 290, 700, 1.3, PAL['golden']); note(L, 520, 640, 1.3, mix(BLUE, PAL['purple'], 0.15)); note(L, 740, 720, 1.2, PINK); return L
def lamp_L():
    L = layer(); shape(L, mix(PAL['golden'], PAL['ivory'], 0.55), lambda d: poly(d, [(560, 380), (930, 830), (560, 900)]), depth=6, light=0.3, shade=0.05)   # the soft beam
    shape(L, PAL['lavender'], lambda d: (rr(d, 220, 860, 500, 920, 30), rr(d, 340, 520, 380, 880, 18)), depth=16)               # stand
    body = lambda d: poly(d, [(240, 300), (520, 260), (600, 520), (320, 600)])
    shape(L, mix(PAL['lavender'], PAL['purple'], 0.25), body, depth=40, shade=0.25)                                            # the lamp can, tilted
    shape(L, PAL['golden'], lambda d: ell(d, 560, 390, 60, 140), depth=16, **GOLD); return L                                    # the glowing lens

def puppet_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['peach'], PAL['ivory'], 0.55)), (0.2, mix(PAL['peach'], PAL['ivory'], 0.75)), (1, PAL['ivory'])])
    bunting(img, -20, 40, 1044, 40, 70, 9)
    for x, c in ((140, mix(PAL['lavender'], PAL['ivory'], 0.25)), (380, mix(PAL['turquoise'], PAL['ivory'], 0.35)), (640, mix(PINK, PAL['ivory'], 0.3)), (880, mix(PAL['golden'], PAL['ivory'], 0.3))):
        shape(img, c, lambda d: rr(d, x - 110, 190, x + 110, 290, 50), depth=20, shade=0.2)                                     # floor cushions for the audience
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['wood'], PAL['ivory'], 0.62)))   # plain floor
    edge, d = new_mask(w, h); d.rectangle(P(0, 288, w, 304), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.85))
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['lavender'], PAL['ivory'], 0.6)))   # plain strip
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    B.finish(img, w, h, 'puppet_bg')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
THINGS = {'puppet_stage': lambda: stage_L('plain'), 'puppet_woods': lambda: stage_L('woods'), 'puppet_night': lambda: stage_L('night'),
          'puppet_curtain': curtain_L, 'puppet_dance': dance_L, 'puppet_clap': clap_L, 'puppet_music': music_L, 'puppet_lamp': lamp_L}
BUTTONS = ('puppet_curtain', 'puppet_dance', 'puppet_clap', 'puppet_music', 'puppet_lamp')
NOTE = {'puppet_dance': ' (reuses the shoe drawing of batch 27)', 'puppet_music': ' (reuses the note drawing of batch 17)'}
FILES = {'puppet_bg': ('puppetTheatre', D + ' (playroom corner: bunting and floor cushions in the top third, plain floor, plain strip)')}
FILES |= {n: ('puppetTheatre', D + NOTE.get(n, '') + (' (no puppets)' if n in ('puppet_stage', 'puppet_woods', 'puppet_night') else '') + (BIG if n in BUTTONS else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 5; cell = 260; rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 160)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 37 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch37.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 120)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 160); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    puppet_bg(); contact_sheet()

#!/usr/bin/env python3
"""Artwork batch 38, CANDIDATES: the fifteen non-character pictures Build a Robot and Robot Workshop still need (briefs:
art/specs/buildARobot-art.md, art/specs/robotWorkshop-art.md): both workshop scenes, two robot parts (an antenna, a pair
of wheels), four spare parts (a light bulb, an oil can, a spring, a wheel shared with Toy Workshop and First 500 Words)
and seven button pictures. The robots, robot body parts and both covers show robot characters and are left to the
owner's art contributor. Drawn with Pillow/numpy in the approved palette; no generation service, no downloads, no
third-party art, no text, nothing dark or red. Button pictures are drawn at 1024×1024 (the pipeline needs 1024).
Writes art/review/batch38/<name>.png only.
Usage: python3 scripts/compose_art_batch38.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import cut
from compose_art_batch12 import GOLD, star_pts
from compose_art_batch35 import spring_L
from compose_art_batch37 import music_L
OUT = os.path.join(B.ROOT, 'art/review/batch38'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); PINK = (246, 150, 170); METAL = mix(PAL['lavender'], PAL['ivory'], 0.45); METAL2 = mix(PAL['lavender'], BLUE, 0.3)
TYRE = mix(PAL['lavender'], PAL['purple'], 0.3); BENCH = mix(PAL['wood'], PAL['cream'], 0.35)
def rot(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))

def wheel(L, cx, cy, r):
    shape(L, TYRE, lambda d: ell(d, cx, cy, r, r), depth=r * 0.14, shade=0.25)
    shape(L, METAL, lambda d: ell(d, cx, cy, r * 0.62, r * 0.62), depth=r * 0.08, shade=0.2, shade_colour=PAL['lavender'])
    shape(L, PAL['golden'], lambda d: ell(d, cx, cy, r * 0.26, r * 0.26), depth=r * 0.06, **GOLD)
def wheel_L(): L = layer(); wheel(L, 512, 512, 400); return L
def wheels_L():
    L = layer(); shape(L, METAL2, lambda d: rr(d, 230, 480, 794, 544, 30), depth=12, shade=0.2); wheel(L, 260, 512, 210); wheel(L, 764, 512, 210); return L
def antenna_L():
    L = layer(); shape(L, METAL2, lambda d: rr(d, 300, 760, 724, 900, 60), depth=30, shade=0.25)                              # base
    shape(L, METAL, lambda d: rr(d, 450, 300, 574, 780, 50), depth=14, shade=0.2, shade_colour=PAL['lavender'])
    for y in (440, 600): shape(L, METAL2, lambda d: rr(d, 410, y, 614, y + 44, 22), depth=8, shade=0.2)
    shape(L, PINK, lambda d: ell(d, 512, 230, 110, 110), depth=30, light=0.5, shade=0.25, shade_colour=PAL['coral']); return L     # the glowing ball on top
def bulb_L():
    L = layer(); glass = mix(PAL['golden'], PAL['ivory'], 0.35)
    shape(L, glass, lambda d: (ell(d, 512, 400, 290, 290), poly(d, [(330, 560), (694, 560), (630, 740), (394, 740)])), depth=40, light=0.55, shade=0.25, shade_colour=PAL['amber'])
    m, d = new_mask(1024, 1024); d.line([P(470, 680), P(480, 520)], fill=255, width=20 * S); d.line([P(554, 680), P(544, 520)], fill=255, width=20 * S); d.arc(P(452, 400, 572, 540), 180, 360, fill=255, width=20 * S); d.arc(P(452, 440, 572, 580), 0, 180, fill=255, width=20 * S); L.alpha_composite(toy(m, PAL['amber'], depth=4, shade=0.1))   # filament
    for y in (740, 800, 860): shape(L, METAL2 if y != 800 else METAL, lambda d: rr(d, 384, y, 640, y + 64, 26), depth=10, shade=0.2)   # screw base
    shape(L, TYRE, lambda d: ell(d, 512, 930, 60, 30), depth=8); return L
def oilcan_L():
    L = layer(); shape(L, METAL, lambda d: poly(d, [(560, 430), (890, 160), (930, 200), (640, 500)]), depth=14, shade=0.2, shade_colour=PAL['lavender'])   # the spout
    shape(L, mix(BLUE, PAL['ivory'], 0.2), lambda d: (ell(d, 470, 680, 300, 240)), depth=50, shade=0.25, shade_colour=PAL['lavender'])
    shape(L, PAL['golden'], lambda d: rr(d, 410, 380, 530, 470, 30), depth=12, **GOLD)                                        # cap
    m, d = new_mask(1024, 1024); d.arc(P(110, 470, 330, 850), 90, 270, fill=255, width=50 * S); L.alpha_composite(toy(m, METAL2, depth=12))   # handle
    shape(L, PAL['golden'], lambda d: ell(d, 905, 250, 34, 46), depth=6, **GOLD); return L                                    # one oil drop on the tip
def button_L(rim=None):
    L = layer(); shape(L, rim or METAL2, lambda d: ell(d, 512, 540, 400, 400), depth=40, shade=0.25)                                   # the rim
    shape(L, mix(PAL['golden'], PAL['ivory'], 0.25), lambda d: ell(d, 512, 520, 300, 300), depth=60, light=0.6, shade=0.25, shade_colour=PAL['amber'])   # glowing button
    m, d = new_mask(1024, 1024); d.arc(P(362, 370, 662, 670), 300, 600, fill=255, width=46 * S); rr(d, 489, 330, 535, 520, 23)
    L.alpha_composite(toy(m, PAL['amber'], depth=6, shade=0.15)); return L                                                    # the power symbol (no words)
def cloth_L():
    L = layer(); c = mix(BLUE, PAL['ivory'], 0.35)
    shape(L, c, lambda d: poly(d, [(180, 380), (700, 260), (850, 700), (420, 860), (250, 720)]), depth=40, shade=0.25, shade_colour=PAL['lavender'])
    for i in range(3): shape(L, mix(c, PAL['ivory'], 0.4), lambda d: poly(d, [(260 + i * 120, 420 - i * 30), (290 + i * 120, 412 - i * 30), (440 + i * 120, 820 - i * 30), (410 + i * 120, 830 - i * 30)]), depth=3, shade=0.0)   # folds
    shape(L, PAL['golden'], lambda d: poly(d, star_pts(760, 290, 150)), depth=12, **GOLD); return L                             # the shine star, touching the cloth
def screwdriver_L():
    L = layer(); shape(L, METAL2, lambda d: ell(d, 512, 850, 260, 90), depth=20, shade=0.2)                                     # the screw head, seen from above
    shape(L, METAL, lambda d: rr(d, 466, 500, 558, 860, 40), depth=8, shade=0.2, shade_colour=PAL['lavender'])                 # shaft
    shape(L, PAL['turquoise'], lambda d: rr(d, 410, 120, 614, 520, 90), depth=40, shade=0.25)                                   # chunky handle
    for x in (460, 512, 564): shape(L, mix(PAL['turquoise'], PAL['ivory'], 0.35), lambda d: rr(d, x - 10, 170, x + 10, 470, 10), depth=2, shade=0.0)
    return L
def spanner_L():
    L = layer(); shape(L, METAL2, lambda d: poly(d, [(512 + 150 * math.cos(a), 760 + 150 * math.sin(a)) for a in [i * math.pi / 3 + math.pi / 6 for i in range(6)]]), depth=24, shade=0.2)   # the bolt
    one = layer(); c = PAL['golden']
    m, d = new_mask(1024, 1024); rr(d, 452, 200, 572, 780, 60); ell(d, 512, 200, 150, 150); ell(d, 512, 150, 60, 90, fill=0)
    one.alpha_composite(toy(m, c, depth=30, **GOLD)); L.alpha_composite(rot(one, 30)); return L
def blueprint_L():
    L = layer(); paper = mix(BLUE, PAL['ivory'], 0.45)
    shape(L, paper, lambda d: rr(d, 160, 220, 864, 800, 30), depth=24, light=0.4, shade=0.15)                                  # the plan, unrolled
    shape(L, mix(BLUE, PAL['ivory'], 0.2), lambda d: (ell(d, 160, 510, 70, 300), ell(d, 864, 510, 70, 300)), depth=30, shade=0.25)   # rolled ends
    line = PAL['ivory']
    for draw in (lambda d: (rr(d, 420, 300, 604, 440, 30, fill=255), rr(d, 440, 320, 584, 420, 22, fill=0)), lambda d: (rr(d, 390, 460, 634, 680, 30, fill=255), rr(d, 412, 482, 612, 658, 22, fill=0)),
                 lambda d: (rr(d, 300, 490, 380, 520, 14), rr(d, 644, 490, 724, 520, 14), rr(d, 440, 680, 470, 740, 14), rr(d, 554, 680, 584, 740, 14), rr(d, 500, 260, 524, 300, 10))):
        m, d = new_mask(1024, 1024); draw(d); L.alpha_composite(toy(m, line, depth=2, shade=0.0))                               # a simple robot outline
    return L

def shelves(img, y, x0, x1):
    shape(img, mix(PAL['wood'], PAL['ivory'], 0.35), lambda d: rr(d, x0, y, x1, y + 14, 6), depth=4, shade=0.15)
def workshop_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.55)), (1, PAL['ivory'])])
    shape(img, mix(PAL['sky'], PAL['ivory'], 0.2), lambda d: ell(d, 820, 150, 110, 110), depth=10, light=0.4)                  # round window
    shape(img, mix(PAL['wood'], PAL['ivory'], 0.4), lambda d: (ell(d, 820, 150, 120, 120), ell(d, 820, 150, 104, 104, fill=0)), depth=6, shade=0.15)
    cloud(img, 800, 160, 0.4)
    for y in (130, 250): shelves(img, y, 40, 640)
    for x, y, c in ((90, 100, PAL['golden']), (200, 92, METAL2), (330, 104, PINK), (470, 96, PAL['turquoise']), (580, 104, PAL['lavender']), (120, 220, PAL['lavender']), (260, 212, PAL['golden']), (420, 224, BLUE), (560, 216, PAL['peach'])):
        shape(img, c, lambda d: rr(d, x - 36, y - 26, x + 36, y + 30, 14), depth=6, shade=0.2)                                  # boxes of spare parts
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['lavender'], PAL['ivory'], 0.72)))
    edge, d = new_mask(w, h); d.rectangle(P(0, 288, w, 304), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.85))
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['sky'], PAL['ivory'], 0.6)))
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    B.finish(img, w, h, 'workshop_bg')
def robot_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['peach'], PAL['ivory'], 0.6)), (1, PAL['ivory'])])
    board = mix(PAL['wood'], PAL['ivory'], 0.5); shape(img, board, lambda d: rr(d, 40, 40, 620, 270, 20), depth=6, shade=0.12)   # pegboard
    for x in range(80, 600, 50):
        for y in (70, 250): shape(img, mix(board, PAL['wood'], 0.3), lambda d: ell(d, x, y, 6, 6), depth=1, shade=0.0)
    out = mix(board, PAL['wood'], 0.45)
    for draw in (lambda d: (rr(d, 110, 100, 140, 220, 12), ell(d, 125, 100, 40, 40)), lambda d: (rr(d, 240, 110, 270, 230, 12), rr(d, 215, 100, 295, 140, 16)), lambda d: (rr(d, 380, 100, 410, 230, 12), ell(d, 395, 110, 36, 26)), lambda d: (rr(d, 500, 100, 530, 230, 12), poly(d, [(480, 100), (550, 100), (515, 150)]))):
        shape(img, out, draw, depth=2, shade=0.0)                                                                                  # tool outlines
    shape(img, mix(PAL['sky'], PAL['ivory'], 0.25), lambda d: rr(d, 700, 60, 960, 250, 24), depth=10, light=0.4)                 # window
    shape(img, mix(PAL['wood'], PAL['ivory'], 0.4), lambda d: (rr(d, 822, 60, 838, 250, 6), rr(d, 700, 148, 960, 162, 6)), depth=3, shade=0.1); cloud(img, 790, 120, 0.35)
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, mix(BENCH, PAL['ivory'], 0.55)))   # the workbench top
    edge, d = new_mask(w, h); d.rectangle(P(0, 288, w, 304), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.85))
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(BENCH, PAL['ivory'], 0.35)))   # drawers below
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    for x in (170, 512, 854): shape(img, mix(BENCH, PAL['ivory'], 0.15), lambda d: rr(d, x - 60, 1012, x + 60, 1026, 7), depth=2, shade=0.0)   # drawer handles at the very top edge, clear of the tray
    B.finish(img, w, h, 'robot_bg')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
THINGS = {'obj_antenna': antenna_L, 'obj_wheels': wheels_L, 'robot_blueprint': blueprint_L, 'robot_button': button_L, 'robot_spanner': spanner_L,
          'obj_bulb': bulb_L, 'obj_oilcan': oilcan_L, 'obj_spring': lambda: spring_L(METAL, METAL2, METAL2), 'obj_wheel': wheel_L,
          'workshop_button': lambda: button_L(PAL['turquoise']), 'workshop_cloth': cloth_L, 'workshop_music': lambda: music_L(mix(PAL['sky'], PAL['ivory'], 0.35)), 'workshop_screwdriver': screwdriver_L}
BUTTONS = ('robot_blueprint', 'robot_button', 'robot_spanner', 'workshop_button', 'workshop_cloth', 'workshop_music', 'workshop_screwdriver')
GAME = {n: ('buildARobot' if n in ('obj_antenna', 'obj_wheels') or n.startswith('robot_') else 'robotWorkshop') for n in THINGS}
NOTE = {'workshop_button': ' (the power button with a turquoise rim, robot_button has the lavender one)', 'obj_spring': ' (the batch 35 spring in silver metal)', 'workshop_music': ' (the batch 37 notes on a sky-blue pill)'}
FILES = {'robot_bg': ('buildARobot', D + ' (pegboard with tool outlines and a window in the top third, plain workbench, plain drawers strip)'),
         'workshop_bg': ('robotWorkshop', D + ' (shelves of spare-part boxes and a round window in the top third, plain floor, plain strip)')}
FILES |= {n: (GAME[n], D + NOTE.get(n, '') + (BIG if n in BUTTONS else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 5; cell = 260; rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 160)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 38 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch38.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 120)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 160); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    robot_bg(); workshop_bg(); contact_sheet()

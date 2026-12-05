#!/usr/bin/env python3
"""Artwork batch 26, CANDIDATES: the sixteen non-character pictures Little Animal Doctor and Animal Fashion Studio
still need (briefs: art/specs/animalDoctor-art.md, art/specs/animalFashionStudio-art.md). Both covers show animals and
are left for supplied artwork, as are all pets. Drawn here with Pillow/numpy in the approved palette; no generation
service, no downloads, no third-party art, no text. Nothing looks painful (no needle, no blood); the thermometer has
no numbers; the cupped hands are a pair of hands only, no person. The patient pictures bring their own vet table, so
the doctor scenery keeps the briefed play area (rows 300-950) plain and calm. The six button pictures are drawn at
1024×1024 (the pipeline needs 1024), not 512. Things are single subjects on flat mint #8ED5A8 with no shadow.
Writes art/review/batch26/<name>.png only.
Usage: python3 scripts/compose_art_batch26.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import cut
from compose_art_batch12 import GOLD, star_pts
OUT = os.path.join(B.ROOT, 'art/review/batch26'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); ROSE = (236, 120, 110); PINK = (246, 150, 170); SKIN = mix(PAL['peach'], PAL['cream'], 0.35)
LIGHTWOOD = mix(PAL['wood'], PAL['cream'], 0.35); TIMBER = mix(PAL['wood'], PAL['coral'], 0.2); PLUM = mix(PAL['purple'], B.SHADE, 0.35)
def rot(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))

# ---------- Little Animal Doctor ----------
def heart_pts(cx, cy, r):
    return [(cx + r * 16 * math.sin(t) ** 3 / 16, cy - r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [i * math.pi / 90 for i in range(180)]]
def heart_L():
    L = layer(); shape(L, PINK, lambda d: poly(d, heart_pts(512, 500, 380)), depth=60, light=0.45, shade=0.3, shade_colour=ROSE)
    m, d = new_mask(1024, 1024); d.line([P(250, 520), P(400, 520), P(450, 420), P(520, 640), P(580, 470), P(620, 520), P(774, 520)], fill=255, width=34 * S, joint='curve')
    L.alpha_composite(toy(m, PAL['ivory'], depth=6, shade=0.15, shade_colour=PAL['peach'])); return L                       # the little pulse line, inside the heart
def hand(L, sx):
    shape(L, SKIN, lambda d: (ell(d, 512 + sx * 150, 640, 190, 150), rr(d, min(512 + sx * 40, 512 + sx * 300) - 60, 560, max(512 + sx * 40, 512 + sx * 300) + 60, 760, 90)), depth=40, shade=0.25, shade_colour=PAL['coral'])
    for i in range(4): x = 512 + sx * (90 + i * 62); shape(L, SKIN, lambda d: rr(d, x - 34, 440 + abs(i - 1.5) * 18, x + 34, 600, 34), depth=18, shade=0.22, shade_colour=PAL['coral'])   # fingers curled up
    shape(L, SKIN, lambda d: rr(d, 512 + sx * 290 - 46, 520, 512 + sx * 290 + 46, 690, 46), depth=18, shade=0.22, shade_colour=PAL['coral'])   # thumb
def hug_L():
    L = layer(); hand(L, -1); hand(L, 1)
    shape(L, PINK, lambda d: poly(d, heart_pts(512, 560, 110)), depth=20, shade=0.25, shade_colour=ROSE); return L         # a small heart held in the cupped hands
def torch_L():
    L = layer(); shape(L, PAL['lavender'], lambda d: rr(d, 180, 420, 700, 604, 80), depth=40)                               # the body
    shape(L, PAL['ivory'], lambda d: poly(d, [(680, 400), (860, 300), (860, 724), (680, 624)]), depth=36, shade=0.2, shade_colour=PAL['lavender'])   # the head
    shape(L, mix(PAL['golden'], PAL['ivory'], 0.5), lambda d: ell(d, 860, 512, 60, 210), depth=16, light=0.6, shade=0.1)   # the lens
    shape(L, ROSE, lambda d: rr(d, 380, 380, 470, 440, 20), depth=10)                                                       # the button
    for x in (230, 290): shape(L, mix(PAL['lavender'], PAL['purple'], 0.25), lambda d: rr(d, x, 420, x + 24, 604, 10), depth=3, shade=0.1)   # grip rings
    return L
def stethoscope_L():
    L = layer(); m, d = new_mask(1024, 1024)
    for sx in (-1, 1): d.line([P(512 + sx * 210, 190), P(512 + sx * 200, 400), P(512 + sx * 140, 600), P(512, 690)], fill=255, width=130 * S, joint='curve')   # one chunky U-shaped tube
    d.line([P(512, 680), P(512, 800)], fill=255, width=130 * S); L.alpha_composite(toy(m, mix(PAL['purple'], PAL['lavender'], 0.45), depth=14))   # a lavender-purple tube: turquoise sits too close to the mint backdrop
    for sx in (-1, 1): shape(L, PAL['golden'], lambda d: ell(d, 512 + sx * 210, 170, 96, 96), depth=18, **GOLD)                 # ear tips on the tube ends
    shape(L, mix(PAL['ivory'], PAL['sky'], 0.2), lambda d: ell(d, 512, 830, 170, 140), depth=34, shade=0.25, shade_colour=BLUE)   # chest piece
    shape(L, mix(PAL['sky'], PAL['ivory'], 0.4), lambda d: ell(d, 512, 830, 100, 80), depth=8, light=0.5); return L
def thermometer_L():
    L = layer(); shape(L, PAL['ivory'], lambda d: (rr(d, 420, 120, 604, 780, 92), ell(d, 512, 800, 140, 140)), depth=40, shade=0.22, shade_colour=PAL['lavender'])
    shape(L, ROSE, lambda d: (ell(d, 512, 800, 92, 92), rr(d, 482, 420, 542, 800, 30)), depth=14)                           # the coloured bulb: no numbers, no marks
    shape(L, PAL['sky'], lambda d: rr(d, 420, 120, 604, 220, 70), depth=16); return rot(L, -30)
def bandage_L():
    L = layer(); c = mix(PAL['peach'], PAL['cream'], 0.3)
    shape(L, c, lambda d: rr(d, 100, 380, 924, 644, 132), depth=40, shade=0.25, shade_colour=PAL['coral'])
    shape(L, mix(PAL['cream'], PAL['ivory'], 0.5), lambda d: rr(d, 372, 400, 652, 624, 40), depth=16, light=0.3, shade=0.15, shade_colour=PAL['peach'])   # the soft pad
    for x in (190, 250, 774, 834):
        for y in (470, 554): shape(L, mix(c, PAL['coral'], 0.35), lambda d: ell(d, x, y, 12, 12), depth=2, shade=0.0)      # little air holes
    shape(L, PINK, lambda d: poly(d, heart_pts(512, 520, 60)), depth=8, shade=0.2, shade_colour=ROSE); return rot(L, 20)
def cotton_L():
    L = layer()
    for x, y, r in ((400, 560, 200), (620, 540, 210), (512, 420, 210), (512, 640, 200), (330, 440, 140), (700, 420, 150)):
        shape(L, PAL['ivory'], lambda d: ell(d, x, y, r, r * 0.9), depth=r * 0.35, light=0.2, shade=0.3, shade_colour=mix(PAL['lavender'], PAL['sky'], 0.4))
    return L

# ---------- Animal Fashion Studio ----------
def twirl_L():
    L = layer(); m, d = new_mask(1024, 1024)
    pts = [(170 + 1.75 * t + 120 * math.sin(t * math.pi / 60), 500 + 150 * math.cos(t * math.pi / 60)) for t in range(0, 361, 3)]   # a ribbon looping through the air
    d.line([P(*p) for p in pts], fill=255, width=96 * S, joint='curve'); L.alpha_composite(toy(m, PINK, depth=18, shade=0.3, shade_colour=ROSE))
    shape(L, LIGHTWOOD, lambda d: poly(d, [(770, 630), (830, 600), (950, 870), (895, 900)]), depth=12)                       # the stick, joined to the ribbon end
    shape(L, PAL['golden'], lambda d: ell(d, 925, 890, 40, 40), depth=10, **GOLD); return L
def camera_L():
    L = layer(); shape(L, PAL['turquoise'], lambda d: rr(d, 130, 330, 894, 820, 90), depth=50)
    shape(L, PAL['turquoise'], lambda d: rr(d, 300, 250, 560, 360, 40), depth=24)                                           # the top bump
    shape(L, PAL['ivory'], lambda d: ell(d, 512, 590, 190, 190), depth=36, shade=0.25, shade_colour=PAL['lavender'])
    shape(L, mix(PAL['lavender'], BLUE, 0.4), lambda d: ell(d, 512, 590, 130, 130), depth=20, light=0.5)                   # lens
    shape(L, PAL['ivory'], lambda d: ell(d, 470, 545, 34, 28), depth=4, shade=0.0)
    shape(L, ROSE, lambda d: rr(d, 690, 270, 800, 340, 26), depth=12)                                                       # the button
    shape(L, PAL['golden'], lambda d: poly(d, star_pts(800, 210, 110)), depth=14, **GOLD); return L                        # the flash star, touching the camera
def mirror_L():
    L = layer(); shape(L, TIMBER, lambda d: (rr(d, 300, 840, 724, 920, 40), rr(d, 482, 700, 542, 860, 20)), depth=24)       # foot and post
    shape(L, PAL['golden'], lambda d: ell(d, 512, 420, 270, 330), depth=40, **GOLD)                                          # the frame
    shape(L, mix(PAL['sky'], PAL['ivory'], 0.45), lambda d: ell(d, 512, 420, 210, 270), depth=14, light=0.5, shade=0.15, shade_colour=BLUE)   # the glass
    for dx, dy, w in ((-70, -120, 26), (-10, -150, 18)): shape(L, PAL['ivory'], lambda d: rr(d, 512 + dx, 420 + dy, 512 + dx + w, 420 + dy + 160, w / 2), depth=3, shade=0.0)   # shine
    return L
def glasses_L():
    L = layer(); m, d = new_mask(1024, 1024)
    for x in (320, 704): d.ellipse(P(x - 170, 370, x + 170, 710), fill=255)
    d.rectangle(P(470, 470, 554, 520), fill=255); d.line([P(150, 520), P(70, 470)], fill=255, width=40 * S); d.line([P(874, 520), P(954, 470)], fill=255, width=40 * S)
    frame = m.copy(); dd = ImageDraw.Draw(m)
    for x in (320, 704): dd.ellipse(P(x - 120, 420, x + 120, 660), fill=0)
    L.alpha_composite(toy(m, PLUM, depth=16))                                                                                 # plum frames, never black
    for x in (320, 704): shape(L, mix(PAL['sky'], PAL['ivory'], 0.35), lambda d: ell(d, x, 540, 120, 120), depth=10, light=0.55, shade=0.1)   # tinted lenses, so nothing is holed
    return L
def crown_L():
    L = layer(); shape(L, PAL['golden'], lambda d: poly(d, [(160, 780), (160, 380), (330, 560), (512, 280), (694, 560), (864, 380), (864, 780)]), depth=50, **GOLD)
    for x, y in ((160, 380), (512, 280), (864, 380)): shape(L, PAL['golden'], lambda d: ell(d, x, y, 50, 50), depth=14, **GOLD)
    shape(L, mix(PAL['golden'], PAL['amber'], 0.4), lambda d: rr(d, 150, 700, 874, 800, 40), depth=16, **GOLD)
    for x, c in ((300, ROSE), (512, PAL['turquoise']), (724, PAL['lavender'])): shape(L, c, lambda d: ell(d, x, 620, 50, 50), depth=14, light=0.5)   # jewels
    return L
def cape_L():
    L = layer(); shape(L, PAL['purple'], lambda d: poly(d, [(380, 210), (644, 210), (900, 880), (124, 880)]), depth=60, shade=0.3)   # the cape falls in soft folds
    for x in (330, 512, 694): shape(L, mix(PAL['purple'], PAL['lavender'], 0.3), lambda d: poly(d, [(x - 10, 320), (x + 10, 320), (x + 50, 860), (x - 50, 860)]), depth=10, light=0.3, shade=0.1)
    shape(L, PAL['golden'], lambda d: rr(d, 110, 840, 914, 900, 30), depth=14, **GOLD)                                       # golden hem
    shape(L, PAL['ivory'], lambda d: rr(d, 340, 160, 684, 260, 50), depth=24, shade=0.2, shade_colour=PAL['lavender'])       # collar
    shape(L, PAL['golden'], lambda d: poly(d, star_pts(512, 220, 60)), depth=8, **GOLD); return L                          # a star clasp
def boot(L, x):
    shape(L, PAL['golden'], lambda d: (rr(d, x - 120, 180, x + 90, 800, 60), rr(d, x - 120, 640, x + 220, 860, 100)), depth=40, **GOLD)   # a yellow rain boot
    shape(L, mix(PAL['golden'], PAL['ivory'], 0.5), lambda d: rr(d, x - 135, 160, x + 105, 240, 36), depth=16, **GOLD)                   # cuff
    shape(L, mix(PAL['golden'], PAL['amber'], 0.5), lambda d: rr(d, x - 120, 830, x + 220, 880, 24), depth=10, **GOLD)                   # sole
def boots_L(): L = layer(); boot(L, 290); boot(L, 600); return L                                                             # a pair, touching

# ---------- scenery ----------
def doctor_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.55)), (0.2, mix(PAL['sky'], PAL['ivory'], 0.72)), (1, PAL['ivory'])])
    shape(img, LIGHTWOOD, lambda d: rr(d, 640, 60, 900, 250, 24), depth=12); shape(img, mix(PAL['sky'], PAL['ivory'], 0.25), lambda d: rr(d, 662, 82, 878, 228, 14), depth=6, light=0.3)   # window
    B.cloud(img, 760, 160, 0.3, 0.9)
    shape(img, PAL['ivory'], lambda d: rr(d, 120, 40, 230, 270, 20), depth=8, shade=0.15, shade_colour=PAL['lavender'])    # height chart: paw prints, no numbers
    for i, y in enumerate((80, 140, 200, 250)):
        x = 160 + (i % 2) * 34; shape(img, PINK, lambda d: (ell(d, x, y, 18, 15), ell(d, x - 18, y - 20, 7, 7), ell(d, x, y - 26, 7, 7), ell(d, x + 18, y - 20, 7, 7)), depth=3, shade=0.1)
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['mint'], PAL['ivory'], 0.72)))   # plain floor where the patient sits
    edge, d = new_mask(w, h); d.rectangle(P(0, 286, w, 306), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.9))
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['lavender'], PAL['ivory'], 0.62)))   # the cupboard front, plain, for the tray
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1008), fill=255); img.alpha_composite(solid(blur(edge, 3), LIGHTWOOD, 0.8))
    B.finish(img, w, h, 'doctor_bg')
def fashion_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['peach'], PAL['ivory'], 0.55)), (0.2, mix(PAL['lavender'], PAL['ivory'], 0.7)), (1, PAL['ivory'])])
    shape(img, PAL['golden'], lambda d: ell(d, 790, 150, 120, 140), depth=12, **GOLD); shape(img, mix(PAL['sky'], PAL['ivory'], 0.45), lambda d: ell(d, 790, 150, 92, 112), depth=6, light=0.4)   # the big mirror frame
    shape(img, LIGHTWOOD, lambda d: (rr(d, 80, 80, 560, 100, 10), rr(d, 80, 80, 100, 270, 10), rr(d, 540, 80, 560, 270, 10)), depth=8)   # the clothes rail
    for x in (170, 270, 370, 470):
        m, d = new_mask(w, h); d.arc(P(x - 16, 92, x + 16, 124), 180, 360, fill=255, width=5 * S); d.line([P(x, 108), P(x - 50, 150), P(x + 50, 150), P(x, 108)], fill=255, width=6 * S)
        img.alpha_composite(toy(m, mix(PAL['lavender'], PAL['purple'], 0.3), depth=2))                                                                  # plain hangers
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['peach'], PAL['ivory'], 0.7)))   # plain floor
    edge, d = new_mask(w, h); d.rectangle(P(0, 286, w, 306), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.9))
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['lavender'], PAL['ivory'], 0.58)))   # plain strip for the tray
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    B.finish(img, w, h, 'fashion_bg')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
DOC = {'doctor_heart': heart_L, 'doctor_hug': hug_L, 'doctor_torch': torch_L, 'obj_stethoscope': stethoscope_L, 'obj_thermometer': thermometer_L, 'obj_bandage': bandage_L, 'obj_cotton': cotton_L}
FAS = {'fashion_twirl': twirl_L, 'fashion_camera': camera_L, 'fashion_mirror': mirror_L, 'obj_glasses': glasses_L, 'obj_crown': crown_L, 'obj_cape': cape_L, 'obj_boots': boots_L}
THINGS = DOC | FAS
BUTTONS = ('doctor_heart', 'doctor_hug', 'doctor_torch', 'fashion_twirl', 'fashion_camera', 'fashion_mirror')
FILES = {'doctor_bg': ('animalDoctor', D + ' (window, paw-print height chart without numbers, plain floor, plain cupboard strip)'),
         'fashion_bg': ('animalFashionStudio', D + ' (clothes rail with plain hangers, mirror frame, plain floor, plain strip)')}
FILES |= {n: ('animalDoctor' if n in DOC else 'animalFashionStudio', D + (BIG if n in BUTTONS else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 8; cell = 240; rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 150)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 26 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch26.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 110)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 150); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    doctor_bg(); fashion_bg(); contact_sheet()

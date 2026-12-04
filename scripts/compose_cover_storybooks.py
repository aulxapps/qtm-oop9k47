#!/usr/bin/env python3
"""Composes cover_livingStorybooks (1024×1024, no text) from OWNED layers only: the approved room art
(village_interior) softened as the backdrop, an open storybook drawn here, and the approved ant, apple and
alligator cut-outs. No generation service, no downloads. Writes a candidate to art/review/ (not the bundle).
Usage: python3 scripts/compose_cover_storybooks.py"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda p: os.path.join(ROOT, 'PoopMachine/Art', p)
S = 2; N = 1024 * S                                      # draw at 2×, downsample at the end
P = lambda *v: tuple(x * S for x in v)

def bezier(p0, c, p1, n=40): return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in np.linspace(0, 1, n)]
def radial(size, centre, radius, colour, power=2.0):
    yy, xx = np.mgrid[:size, :size]; d = np.clip(np.hypot(xx - centre[0], yy - centre[1]) / radius, 0, 1)
    a = ((1 - d) ** power * 255).astype(np.uint8)
    return Image.merge('RGBA', [Image.new('L', (size, size), c) for c in colour] + [Image.fromarray(a)])
def shadow(canvas, box, alpha=110, blur=18):
    sh = Image.new('RGBA', canvas.size); ImageDraw.Draw(sh).ellipse(box, fill=(120, 80, 110, alpha))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur * S)))

# 1. backdrop: the approved room, softened and warmed so the book reads in front of it
room = Image.open(A('Scenes/village_interior.jpg')).convert('RGB')
w, h = room.size; side = w; top = int(h * 0.10)                 # keep the window, shelves and rafters in view
bg = room.crop((0, top, side, top + side)).resize((N, N), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.2 * S))
bg = ImageEnhance.Brightness(bg).enhance(1.04).convert('RGBA')
bg.alpha_composite(radial(N, P(512, 560), 900 * S, (255, 232, 190), 1.2))                     # warm light in the middle
vig = Image.new('RGBA', (N, N), (113, 54, 184, 0)); va = 255 - np.asarray(radial(N, P(512, 520), 820 * S, (0, 0, 0), 0.9))[..., 3]
vig.putalpha(Image.fromarray((va * 0.22).astype(np.uint8))); bg.alpha_composite(vig)            # soft royal-purple vignette
img = bg

# 2. the open storybook (drawn here)
def page(side):                                           # side = -1 left, +1 right; spine at x 512
    m = lambda x, y: P(512 + side * x, y)
    topc = bezier(m(0, 650), m(200, 540), m(410, 600)); bot = bezier(m(468, 912), m(230, 876), m(0, 962))
    return topc + bot
def offset(poly, d, cx=512 * S, cy=790 * S): return [(x + (x - cx) / max(1, math.hypot(x - cx, y - cy)) * d * S, y + (y - cy) / max(1, math.hypot(x - cx, y - cy)) * d * S) for x, y in poly]
shadow(img, P(30, 850, 994, 1010), alpha=150, blur=24)
book = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(book)
for s in (-1, 1):                                         # cover: royal purple with a lighter lavender rim
    d.polygon([(x, y + 16 * S) for x, y in offset(page(s), 30)], fill=(84, 38, 140, 255))          # cover thickness
    d.polygon(offset(page(s), 30), fill=(113, 54, 184, 255)); d.polygon(offset(page(s), 21), fill=(181, 154, 233, 255))
for k in range(6, 0, -1):                                 # page stack under the top sheet
    for s in (-1, 1): d.polygon([(x, y + k * 5 * S) for x, y in offset(page(s), 8 - k)], fill=(246 - k * 4, 230 - k * 5, 200 - k * 6, 255) if k % 2 else (226 - k * 4, 204 - k * 5, 170 - k * 6, 255))
img.alpha_composite(book)
for s in (-1, 1):                                         # top sheets, shaded toward the spine and the outer curl
    mask = Image.new('L', (N, N), 0); ImageDraw.Draw(mask).polygon(page(s), fill=255)
    xx = np.tile(np.arange(N), (N, 1)); t = np.clip(np.abs(xx - 512 * S) / (430 * S), 0, 1)
    shade = np.clip(0.80 + 0.26 * np.sin(np.clip(t * 1.25, 0, 1) * math.pi * 0.62) - 0.10 * t ** 6, 0, 1.04)
    col = np.dstack([np.clip(255 * shade, 0, 255), np.clip(248 * shade, 0, 255), np.clip(234 * shade, 0, 255)]).astype(np.uint8)
    img.paste(Image.fromarray(col, 'RGB'), (0, 0), mask.filter(ImageFilter.GaussianBlur(S)))
    hi = Image.new('RGBA', (N, N)); hd = ImageDraw.Draw(hi); c = 512 + s * 250                 # paper sheen (no marks, no text)
    hd.polygon([P(c - 70, 600), P(c + 40, 590), P(c + 10, 930), P(c - 110, 930)], fill=(255, 255, 255, 120))
    hi = hi.filter(ImageFilter.GaussianBlur(26 * S)); hi.putalpha(ImageChops.multiply(hi.getchannel('A'), mask)); img.alpha_composite(hi)
    edge = Image.new('RGBA', (N, N)); ImageDraw.Draw(edge).line(bezier(P(512 + s * 468, 912), P(512 + s * 230, 876), P(512, 962)), fill=(255, 255, 255, 200), width=3 * S)
    img.alpha_composite(edge.filter(ImageFilter.GaussianBlur(S)))
gut = Image.new('RGBA', (N, N)); ImageDraw.Draw(gut).polygon([P(504, 668), P(520, 668), P(516, 948), P(508, 948)], fill=(170, 125, 100, 190))
img.alpha_composite(gut.filter(ImageFilter.GaussianBlur(5 * S)))                               # the fold
rib = Image.new('RGBA', (N, N)); rd = ImageDraw.Draw(rib)                                      # coral ribbon bookmark
rd.polygon([P(498, 940), P(526, 940), P(532, 1010), P(512, 992), P(494, 1010)], fill=(233, 148, 91, 255))
img.alpha_composite(rib)

# 3. story magic rising from the fold: a light cone, a glow and warm sparkles (all behind the characters)
cone = Image.new('RGBA', (N, N)); ImageDraw.Draw(cone).polygon([P(470, 700), P(554, 700), P(900, 60), P(124, 60)], fill=(255, 236, 170, 95))
cm = np.asarray(radial(N, P(512, 640), 620 * S, (0, 0, 0), 1.1))[..., 3].astype(np.float32) / 255
ca = (np.asarray(cone.filter(ImageFilter.GaussianBlur(85 * S)))[..., 3] * cm).astype(np.uint8); cone.putalpha(Image.fromarray(ca)); img.alpha_composite(cone)
img.alpha_composite(radial(N, P(512, 660), 460 * S, (255, 222, 120), 1.5))
img.alpha_composite(radial(N, P(512, 380), 300 * S, (255, 247, 210), 1.7))
sp = Image.new('RGBA', (N, N)); sd = ImageDraw.Draw(sp); random.seed(11)
def star(c, r, col):
    pts = []
    for i in range(8):
        a = i * math.pi / 4; rr = r if i % 2 == 0 else r * 0.26; pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    sd.polygon(pts, fill=col)
for i in range(30):                                      # two arms of a swirl around the apple
    a = i * 0.55 + (math.pi if i % 2 else 0); rad = 190 + i * 9.5
    c = P(512 + rad * math.cos(a) * 1.0, 400 + rad * math.sin(a) * 0.72)
    if c[1] > 640 * S: continue                          # none over the pages or the characters' feet
    star(c, random.uniform(10, 26) * S, random.choice([(255, 250, 225, 255), (255, 222, 120, 255), (255, 255, 255, 255)]))
halo = sp.filter(ImageFilter.GaussianBlur(9 * S)); img.alpha_composite(halo); img.alpha_composite(halo); img.alpha_composite(sp)

# 4. the approved characters, stepping out of the pages
def place(name, width, centre, angle=0, flip=False, sh=None):
    im = Image.open(A(f'Objects/{name}.png')).convert('RGBA')
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    k = width * S / im.width; im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    if angle: im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    if sh: shadow(img, P(*sh), alpha=125, blur=9)
    img.alpha_composite(im, (round(centre[0] * S - im.width / 2), round(centre[1] * S - im.height / 2)))
place('obj_alligator', 520, (748, 668), angle=3, flip=True, sh=(560, 772, 960, 838))             # faces the apple
place('obj_ant', 350, (258, 676), angle=-3, sh=(105, 778, 400, 836))
place('obj_apple', 270, (512, 352), angle=8)

out = img.convert('RGB').resize((1024, 1024), Image.LANCZOS)
dst = os.path.join(ROOT, 'art/review/cover_livingStorybooks_candidate.png'); out.save(dst)
print('wrote', os.path.relpath(dst, ROOT), out.size, out.mode)

# contact sheet: candidate beside the two approved covers, with the owned source layers underneath
from PIL import ImageFont
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
except OSError: F = ImageFont.load_default()
sheet = Image.new('RGB', (1024 + 16 + 500, 1024 + 250), (244, 240, 252)); d = ImageDraw.Draw(sheet)
d.text((10, 8), 'CANDIDATE cover_livingStorybooks (composed locally from approved layers; not owner-approved)', font=F, fill=(160, 40, 60))
sheet.paste(out, (0, 40))
for k, n in enumerate(['cover_alphabetVillage', 'cover_carWash']):
    d.text((1040, 40 + k * 530), f'approved: {n}', font=F, fill=(60, 40, 90)); sheet.paste(Image.open(A(f'Covers/{n}.jpg')).resize((500, 500), Image.LANCZOS), (1040, 66 + k * 530))
x = 10; d.text((10, 1072), 'owned source layers:', font=F, fill=(60, 40, 90))
for n in ['Scenes/village_interior.jpg', 'Objects/obj_ant.png', 'Objects/obj_apple.png', 'Objects/obj_alligator.png']:
    im = Image.open(A(n)).convert('RGBA'); im.thumbnail((230, 165)); tile = Image.new('RGBA', im.size, (255, 255, 255, 255)); tile.alpha_composite(im)
    sheet.paste(tile.convert('RGB'), (x, 1100)); d.text((x, 1100 + im.height + 2), os.path.basename(n), font=F, fill=(60, 40, 90)); x += im.width + 24
d.text((x + 10, 1110), 'drawn in this script: open book, light, sparkles', font=F, fill=(60, 40, 90))
sheet.save(os.path.join(ROOT, 'art/review/cover_livingStorybooks_contact_sheet.png')); print('wrote art/review/cover_livingStorybooks_contact_sheet.png', sheet.size)

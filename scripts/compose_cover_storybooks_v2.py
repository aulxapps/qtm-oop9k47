#!/usr/bin/env python3
"""Version B of cover_livingStorybooks (1024×1024, no text). Same OWNED layers as version A
(scripts/compose_cover_storybooks.py): approved room, ant, apple and alligator. Adds: a floor under the book, a
thick page block and cover board, shadows cast from each character's own silhouette, light from the fold falling on
the characters, and the apple lifted in the cone of light from the fold. No generation service, no downloads.
Writes art/review/cover_livingStorybooks_B.png and the A/B contact sheet (not the bundle).
Usage: python3 scripts/compose_cover_storybooks_v2.py"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda p: os.path.join(ROOT, 'PoopMachine/Art', p)
S = 2; N = 1024 * S
P = lambda *v: tuple(x * S for x in v)
blur = lambda im, r: im.filter(ImageFilter.GaussianBlur(r * S))

def bezier(p0, c, p1, n=48): return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in np.linspace(0, 1, n)]
def radial(centre, radius, colour, power=2.0, peak=1.0):
    yy, xx = np.mgrid[:N, :N]; d = np.clip(np.hypot(xx - centre[0], yy - centre[1]) / radius, 0, 1)
    return Image.merge('RGBA', [Image.new('L', (N, N), c) for c in colour] + [Image.fromarray(((1 - d) ** power * 255 * peak).astype(np.uint8))])
def layer(): return Image.new('RGBA', (N, N))
def masked(im, mask): im.putalpha(ImageChops.multiply(im.getchannel('A'), mask)); return im

# ---- 1. room: wall and window from the top of the approved art, its floor and rug under the book ----
room = Image.open(A('Scenes/village_interior.jpg')).convert('RGB'); rw, rh = room.size
wall = room.crop((0, int(rh * 0.07), rw, int(rh * 0.07) + int(rw * 0.74))).resize((N, int(N * 0.74)), Image.LANCZOS)
floor = room.crop((0, int(rh * 0.70), rw, rh)).resize((N, int(N * 0.45)), Image.LANCZOS)
bg = Image.new('RGB', (N, N)); bg.paste(blur(wall, 2.6), (0, 0))
seam = Image.new('L', (N, floor.height), 0); ImageDraw.Draw(seam).rectangle([0, 60 * S, N, floor.height], fill=255)
bg.paste(blur(floor, 1.6), (0, N - floor.height), blur(seam, 26))                    # the join sits behind the book
img = ImageEnhance.Brightness(bg).enhance(1.02).convert('RGBA')
dark = layer(); da = 255 - np.asarray(radial(P(512, 600), 760 * S, (0, 0, 0), 0.8))[..., 3]
dark = Image.merge('RGBA', [Image.new('L', (N, N), c) for c in (96, 52, 150)] + [Image.fromarray((da * 0.34).astype(np.uint8))]); img.alpha_composite(dark)   # the room falls away
img.alpha_composite(radial(P(512, 150), 420 * S, (255, 250, 225), 2.0, 0.55))        # daylight from the round window

# ---- 2. open storybook with real thickness ----
def edge_top(s): return bezier(P(512, 652), P(512 + s * 205, 548), P(512 + s * 418, 606))
def edge_bot(s): return bezier(P(512 + s * 474, 898), P(512 + s * 232, 862), P(512, 950))
def page(s): return edge_top(s) + edge_bot(s)
def grow(poly, d, c=P(512, 790)): return [(x + (x - c[0]) / max(1, math.hypot(x - c[0], y - c[1])) * d * S, y + (y - c[1]) / max(1, math.hypot(x - c[0], y - c[1])) * d * S) for x, y in poly]
down = lambda poly, d: [(x, y + d * S) for x, y in poly]
BLOCK = 30                                                # page block height (px at 1×)
sh = layer(); ImageDraw.Draw(sh).ellipse(P(-10, 880, 1034, 1040), fill=(70, 40, 90, 190)); img.alpha_composite(blur(sh, 26))   # book on the floor
sh = layer(); ImageDraw.Draw(sh).ellipse(P(60, 930, 964, 1010), fill=(60, 30, 80, 170)); img.alpha_composite(blur(sh, 9))
book = layer(); d = ImageDraw.Draw(book)
for s in (-1, 1):
    board = grow(page(s), 30)
    d.polygon(down(board, BLOCK + 18), fill=(70, 30, 122, 255))                       # underside of the cover board
    d.polygon(down(board, BLOCK + 8), fill=(113, 54, 184, 255))                       # board edge
    d.polygon(down(grow(page(s), 24), BLOCK + 4), fill=(160, 120, 222, 255))          # lit bevel
    d.polygon(down(grow(page(s), 19), BLOCK + 4), fill=(125, 66, 196, 255))           # inside of the cover
for k in range(BLOCK, 0, -1):                             # the page block: many thin sheets, lighter toward the top
    t = k / BLOCK; stripe = (k // 2) % 2
    base = (250 - 52 * t - 14 * stripe, 236 - 60 * t - 14 * stripe, 208 - 70 * t - 14 * stripe)
    for s in (-1, 1): d.polygon(down(grow(page(s), 9 - 5 * t), k), fill=tuple(int(v) for v in base) + (255,))
img.alpha_composite(book)
xx = np.tile(np.arange(N), (N, 1)); yy = xx.T
for s in (-1, 1):                                         # top sheets: curved paper, shaded into the fold and the far corner
    mask = Image.new('L', (N, N), 0); ImageDraw.Draw(mask).polygon(page(s), fill=255); mask = blur(mask, 0.6)
    t = np.clip(np.abs(xx - 512 * S) / (470 * S), 0, 1); v = np.clip((yy - 560 * S) / (400 * S), 0, 1)
    shade = 0.70 + 0.34 * np.sin(np.clip(t * 1.18, 0, 1) * math.pi * 0.60) - 0.09 * t ** 5 + 0.05 * (v - 0.5)
    col = np.dstack([np.clip(255 * shade, 0, 255), np.clip(247 * shade, 0, 255), np.clip(230 * shade, 0, 255)]).astype(np.uint8)
    img.paste(Image.fromarray(col, 'RGB'), (0, 0), mask)
    hi = layer(); c = 512 + s * 235                       # sheen along the crest of the page
    ImageDraw.Draw(hi).polygon([P(c - 60, 585), P(c + 46, 578), P(c + 8, 915), P(c - 104, 915)], fill=(255, 255, 255, 135)); img.alpha_composite(masked(blur(hi, 24), mask))
    lip = layer(); ImageDraw.Draw(lip).line(edge_bot(s), fill=(255, 255, 255, 235), width=3 * S); img.alpha_composite(blur(lip, 0.8))     # front lip of the sheet
    far = layer(); ImageDraw.Draw(far).line(edge_top(s), fill=(214, 190, 160, 200), width=4 * S); img.alpha_composite(blur(far, 1.2))
gut = layer(); ImageDraw.Draw(gut).polygon([P(496, 652), P(528, 652), P(522, 950), P(502, 950)], fill=(150, 104, 86, 215)); img.alpha_composite(blur(gut, 9))      # deep fold
gut = layer(); ImageDraw.Draw(gut).line([P(512, 654), P(512, 948)], fill=(120, 80, 70, 200), width=2 * S); img.alpha_composite(blur(gut, 1.2))
rib = layer(); rd = ImageDraw.Draw(rib)
rd.polygon([P(497, 946), P(527, 946), P(534, 1016), P(512, 998), P(492, 1016)], fill=(214, 122, 70, 255)); rd.polygon([P(497, 946), P(521, 946), P(526, 1008), P(512, 996), P(494, 1010)], fill=(240, 160, 104, 255))
img.alpha_composite(rib)
page_mask = Image.new('L', (N, N), 0)
for s in (-1, 1): ImageDraw.Draw(page_mask).polygon(page(s), fill=255)

# ---- 3. story light from the fold ----
pool = masked(radial(P(512, 800), 330 * S, (255, 226, 130), 1.3, 0.85), page_mask); img.alpha_composite(pool)          # light pooling on the paper
cone = layer(); ImageDraw.Draw(cone).polygon([P(478, 720), P(546, 720), P(860, 120), P(164, 120)], fill=(255, 238, 176, 80))
cm = np.asarray(radial(P(512, 660), 640 * S, (0, 0, 0), 1.0))[..., 3].astype(np.float32) / 255
cone.putalpha(Image.fromarray((np.asarray(blur(cone, 110))[..., 3] * cm).astype(np.uint8))); img.alpha_composite(cone)
img.alpha_composite(radial(P(512, 690), 420 * S, (255, 220, 118), 1.6, 0.9))
# the trail the apple rides: a ribbon of light spiralling up out of the fold
trail = layer(); td = ImageDraw.Draw(trail)
path = bezier(P(512, 760), P(470, 700), P(512, 640), 30) + bezier(P(512, 640), P(556, 590), P(512, 540), 30)        # straight up out of the fold to the apple
for i, (x, y) in enumerate(path):
    r = (26 - 16 * i / len(path)) * S; td.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(255, 238, 170, 150))
# (the ribbon itself is not drawn: over the bright light pool it read as a grey smear; the apple rides the light cone)
img.alpha_composite(radial(P(492, 396), 250 * S, (255, 246, 205), 1.6, 0.95))         # halo behind the apple
random.seed(5); sp = layer(); sd = ImageDraw.Draw(sp)
def star(c, r, col):
    sd.polygon([(c[0] + (r if i % 2 == 0 else r * 0.26) * math.cos(i * math.pi / 4), c[1] + (r if i % 2 == 0 else r * 0.26) * math.sin(i * math.pi / 4)) for i in range(8)], fill=col)
keep_out = [P(70, 560, 440, 880), P(480, 520, 1024, 880), P(380, 250, 640, 540), P(440, 540, 590, 780)]        # ant, alligator, apple
placed = []
while len(placed) < 30:
    a = random.uniform(0, 2 * math.pi); rad = random.uniform(175, 430) * (0.6 + 0.4 * random.random())
    c = P(512 + rad * math.cos(a) * 1.05, 420 + rad * math.sin(a) * 0.80)
    if not (40 * S < c[0] < 984 * S and 60 * S < c[1] < 640 * S): continue
    if any(k[0] < c[0] < k[2] and k[1] < c[1] < k[3] for k in keep_out): continue
    if any(math.dist(c, q) < 62 * S for q in placed): continue
    placed.append(c); near = 1 - min(1, math.dist(c, P(512, 420)) / (430 * S))
    star(c, (7 + 20 * near * random.uniform(0.6, 1)) * S, random.choice([(255, 250, 225, 255), (255, 222, 120, 255), (255, 255, 255, 255)]))
halo = blur(sp, 9); img.alpha_composite(halo); img.alpha_composite(halo); img.alpha_composite(sp)

# ---- 4. approved characters: shadows cast from their own silhouettes, light from the fold falling on them ----
def load(name, width, angle=0, flip=False):
    im = Image.open(A(f'Objects/{name}.png')).convert('RGBA')
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    k = width * S / im.width; im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im = im.rotate(angle, resample=Image.BICUBIC, expand=True) if angle else im
    return im.crop(im.getbbox())                          # tight to the outline: the bottom row is the feet
def lit(im, light):                                       # light: 'left' | 'right' | 'below' (direction the story light comes from)
    w, h = im.size; a = np.asarray(im)[..., 3].astype(np.float32) / 255
    gx, gy = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h))
    g = {'right': gx, 'left': 1 - gx, 'below': gy}[light] * (0.55 + 0.45 * gy)       # stronger low down, nearer the page
    edge = a - np.asarray(im.getchannel('A').filter(ImageFilter.GaussianBlur(7 * S)), np.float32) / 255     # rim only
    out = im.copy()
    warm = Image.merge('RGBA', [Image.new('L', (w, h), c) for c in (255, 228, 140)] + [Image.fromarray(np.clip((g ** 1.6 * 0.30 + np.clip(edge, 0, 1) * g * 0.9) * a * 255, 0, 255).astype(np.uint8))])
    cool = Image.merge('RGBA', [Image.new('L', (w, h), c) for c in (104, 62, 150)] + [Image.fromarray(np.clip(((1 - g) ** 2.2 * 0.20) * a * 255, 0, 255).astype(np.uint8))])
    out.alpha_composite(cool); out.alpha_composite(warm); out.putalpha(im.getchannel('A')); return out
def cast_shadow(im, x0, y0, lean, on_page=True):
    """Shadow from the character's own silhouette: flattened onto the page, leaning away from the light, tight and
    dark at the feet (contact), wide and soft further out."""
    w, h = im.size; al = im.getchannel('A')
    flat = al.resize((w, max(1, int(h * 0.16))), Image.LANCZOS)
    flat = flat.transform(flat.size, Image.AFFINE, (1, lean, -lean * flat.height, 0, 1, 0), resample=Image.BICUBIC)
    base_y = y0 + h - int(flat.height * 0.80)                              # under the body, ending just past the feet
    for rad, alpha in ((14, 0.30), (4, 0.40)):
        m = Image.new('L', (N, N), 0); m.paste(flat, (x0, base_y)); m = blur(m, rad)
        if on_page: m = ImageChops.multiply(m, Image.eval(page_mask, lambda v: 60 + v * 195 // 255))
        s_ = Image.merge('RGBA', [Image.new('L', (N, N), c) for c in (92, 58, 84)] + [m.point(lambda v: int(v * alpha))]); img.alpha_composite(s_)
    feet = Image.new('L', (N, N), 0); strip = al.crop((0, h - int(h * 0.07), w, h)).resize((w, max(1, int(h * 0.030))), Image.LANCZOS)
    feet.paste(strip, (x0, y0 + h - int(strip.height * 0.75)))
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', (N, N), c) for c in (70, 40, 62)] + [blur(feet, 2.6).point(lambda v: int(v * 0.70))]))     # contact line
def place(im, centre): x0, y0 = round(centre[0] * S - im.width / 2), round(centre[1] * S - im.height / 2); return x0, y0

ant = load('obj_ant', 352, angle=-5); ax, ay = place(ant, (256, 690))
gat = load('obj_alligator', 528, angle=4, flip=True); gx_, gy_ = place(gat, (752, 676))
cast_shadow(ant, ax, ay, lean=0.22); cast_shadow(gat, gx_, gy_, lean=-0.22)
img.alpha_composite(lit(ant, 'right'), (ax, ay)); img.alpha_composite(lit(gat, 'left'), (gx_, gy_))
app = load('obj_apple', 248, angle=7); px, py = place(app, (492, 388))
glow = layer(); glow.paste(Image.new('RGBA', app.size, (255, 232, 150, 255)), (px, py), app.getchannel('A')); img.alpha_composite(blur(glow, 16).point(lambda v: v)); 
ash = Image.new('L', (N, N), 0); ImageDraw.Draw(ash).ellipse(P(430, 790, 590, 830), fill=46); ash = ImageChops.multiply(blur(ash, 20), page_mask)
img.alpha_composite(Image.merge('RGBA', [Image.new('L', (N, N), c) for c in (120, 84, 70)] + [ash]))          # the apple's soft shadow on the fold
img.alpha_composite(lit(app, 'below'), (px, py))
# ---- 5. finish: gentle bloom and a touch of contrast so the lighting reads as one scene ----
rgb = img.convert('RGB'); bloom = ImageEnhance.Brightness(blur(rgb, 22)).enhance(1.05)
rgb = ImageChops.screen(rgb, bloom.point(lambda v: int(max(0, v - 150) * 0.55)))
rgb = ImageEnhance.Contrast(rgb).enhance(1.06); rgb = ImageEnhance.Color(rgb).enhance(1.08)
out = rgb.resize((1024, 1024), Image.LANCZOS)
dst = os.path.join(ROOT, 'art/review/cover_livingStorybooks_B.png'); out.save(dst); print('wrote', os.path.relpath(dst, ROOT), out.size, out.mode)

# ---- A/B contact sheet ----
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
except OSError: F = ImageFont.load_default()
apath = os.path.join(ROOT, 'art/review/cover_livingStorybooks_A.png')
if os.path.exists(apath):
    T = 760; sheet = Image.new('RGB', (T * 2 + 60 + 380, T + 120), (244, 240, 252)); d = ImageDraw.Draw(sheet)
    d.text((16, 10), 'cover_livingStorybooks — internal candidates, composed locally from approved layers. NOT owner-approved. No text, no outside art.', font=F, fill=(160, 40, 60))
    for k, (label, im) in enumerate((('A  (previous candidate)', Image.open(apath)), ('B  (this version)', out))):
        d.text((16 + k * (T + 20), 46), label, font=F, fill=(60, 40, 90)); sheet.paste(im.convert('RGB').resize((T, T), Image.LANCZOS), (16 + k * (T + 20), 78))
    x = 16 + 2 * (T + 20); d.text((x, 46), 'approved reference', font=F, fill=(60, 40, 90))
    for k, n in enumerate(['cover_alphabetVillage', 'cover_carWash']): sheet.paste(Image.open(A(f'Covers/{n}.jpg')).resize((370, 370), Image.LANCZOS), (x, 78 + k * 390))
    sheet.save(os.path.join(ROOT, 'art/review/cover_livingStorybooks_AB_contact_sheet.png')); print('wrote art/review/cover_livingStorybooks_AB_contact_sheet.png', sheet.size)

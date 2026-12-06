#!/usr/bin/env python3
"""DRAFT App Store screenshot storyboard for OOPSY (iPhone 6.9" 1320×2868 and iPad 13" 2064×2752), composed from
in-app art files. These are MOCKUPS, not device captures: every image carries a visible "DRAFT MOCKUP" band, and the
art shown is candidate art still pending the owner's approval. Never upload these; replace with native captures of
the tested release build. Output: appstore/drafts/mockups/{iphone,ipad}/*.jpg + contact sheet.
Usage: python3 scripts/compose_store_mockups.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
OUT = R('appstore/drafts/mockups')
INK, SUB, CREAM, SKY, MINT, WHITE, SILVER = (255, 255, 255), (255, 240, 250), (26, 178, 189), (120, 150, 225), (178, 148, 250), (255, 255, 255), (158, 128, 242)
PINK, MAG = (255, 214, 232), (219, 31, 143)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def f(n): return ImageFont.truetype(FONT, n)
A = lambda n: R('PoopMachine/Art/' + n)
SLOTS = [  # headline (from the owner-approved directions in SCREENSHOT_STORY.md), art, caption
    ('Little Minds.\nBig Adventures.', [A('Oopsy/oopsy_home_plate.jpg')], 'Pick the Fun door or the Learning door'),
    ('Oops! Learning\nIs Fun!', [A('Covers/cover_whatHappensNext.jpg')], 'Mistakes are part of learning'),
    ('Discover\nABC & 123', [A('Covers/cover_phonicsExpress.jpg'), A('Covers/cover_numberIsland.jpg')], 'Letters, sounds and numbers'),
    ('Explore Colours\n& Shapes', [A('Covers/cover_colourLab.jpg'), A('Covers/cover_shapeFactory.jpg')], 'Mix, match and sort'),
    ('Meet Adorable\nAnimal Friends', [A('Covers/cover_happyFarm.jpg')], 'Care, play and giggle'),
    ('Play, Think\n& Discover', [A('Covers/cover_patternRailway.jpg'), A('Covers/cover_puzzleKingdom.jpg')], 'Patterns, puzzles and more'),
    ('Giggles in\nEvery Game', [A('Covers/cover_bubbleUniverse.jpg')], 'Silly sounds and surprises'),
    ('Made for\nLittle Learners', [A('Covers/' + c) for c in ['cover_alphabetVillage.jpg', 'cover_seedToFlower.jpg', 'cover_oceanLab.jpg',
                                   'cover_feelingsVillage.jpg', 'cover_myLittleDragon.jpg', 'cover_littleBakery.jpg']], 'A grown-ups lock guards settings'),
]

def cover_fit(im, w, h):
    k = max(w / im.width, h / im.height); im = im.resize((int(im.width * k + 1), int(im.height * k + 1)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))

def rounded(im, r):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=255); return m

def screen_content(arts, w, h):
    if len(arts) == 1: return cover_fit(Image.open(arts[0]).convert('RGB'), w, h)
    base = Image.new('RGB', (w, h), CREAM)
    cols = 1 if (len(arts) <= 2 and h > w) else 2; rows = -(-len(arts) // cols); gap = int(w * 0.04)
    cw, ch = (w - gap * (cols + 1)) // cols, (h - gap * (rows + 1)) // rows
    for i, a in enumerate(arts):
        tile = cover_fit(Image.open(a).convert('RGB'), cw, ch)
        x, y = gap + (i % cols) * (cw + gap), gap + (i // cols) * (ch + gap)
        base.paste(tile, (x, y), rounded(tile, int(cw * 0.08)))
    return base

def slot(kind, n, head, arts, cap):
    W, H = (1320, 2868) if kind == 'iphone' else (2064, 2752)
    bg = Image.new('RGB', (W, H), CREAM); d = ImageDraw.Draw(bg)
    for y in range(H):  # rich turquoise → candy blue → lilac (Oopsy 3D direction)
        t = y / H; a, b = (CREAM, SKY) if t < .5 else (SKY, MINT); u = (t % .5) * 2
        d.line([(0, y), (W, y)], fill=tuple(int(a[i] * (1 - u) + b[i] * u) for i in range(3)))
    for cx, cy, sc in [(.15, .06, 1), (.85, .12, .8), (.08, .55, .9), (.92, .62, .8)]:   # pink clouds
        for dx, dy, rr in [(-.06, 0, .05), (0, -.025, .065), (.06, 0, .05)]:
            r = rr * W * sc; d.ellipse([W * (cx + dx * sc) - r, H * cy + dy * W - r, W * (cx + dx * sc) + r, H * cy + dy * W + r], fill=PINK)
    hs = int(W * (0.085 if kind == 'iphone' else 0.06))
    d.multiline_text((W // 2, int(H * 0.035) + 5), head, font=f(hs), fill=(102, 69, 189), anchor='ma', align='center', spacing=int(hs * 0.15))
    d.multiline_text((W // 2, int(H * 0.035)), head, font=f(hs), fill=INK, anchor='ma', align='center', spacing=int(hs * 0.15))
    d.text((W // 2, int(H * 0.035) + int(hs * 2.45)), cap, font=f(int(hs * 0.42)), fill=SUB, anchor='ma')
    top = int(H * 0.20); band = int(H * 0.055)
    dw = int(W * (0.80 if kind == 'iphone' else 0.84)); dh = H - top - band - int(H * 0.03)
    if kind == 'iphone': dh = min(dh, int(dw * 2.17))
    dx = (W - dw) // 2; r = int(dw * (0.12 if kind == 'iphone' else 0.05)); bez = int(dw * 0.025)
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle([dx + 10, top + 24, dx + dw + 10, top + dh + 24], r, fill=70)
    bg.paste((180, 190, 210), (0, 0), sh.filter(ImageFilter.GaussianBlur(24)))
    d.rounded_rectangle([dx, top + 14, dx + dw, top + dh + 14], r, fill=(110, 80, 200)); d.rounded_rectangle([dx, top, dx + dw, top + dh], r, fill=(236, 226, 255), outline=WHITE, width=6)
    sw, shh = dw - 2 * bez, dh - 2 * bez
    scr = screen_content(arts, sw, shh); bg.paste(scr, (dx + bez, top + bez), rounded(scr, r - bez))
    if kind == 'iphone': d.rounded_rectangle([W // 2 - int(dw * .14), top + bez + 22, W // 2 + int(dw * .14), top + bez + 22 + int(dw * .07)], 40, fill=(70, 70, 82))
    by = H - band; d.rectangle([0, by, W, H], fill=(255, 236, 170))
    msg, fs = 'DRAFT LAYOUT · candidate art · not a device capture · replace with native screenshots', int(band * 0.40)
    while d.textlength(msg, font=f(fs)) > W * 0.92: fs -= 2
    d.text((W // 2, by + band // 2), msg, font=f(fs), fill=(110, 80, 20), anchor='mm')
    os.makedirs(os.path.join(OUT, kind), exist_ok=True)
    p = os.path.join(OUT, kind, f'{kind}-{n}.jpg'); bg.save(p, quality=86, optimize=True); return p

paths = {k: [slot(k, i + 1, *s) for i, s in enumerate(SLOTS)] for k in ('iphone', 'ipad')}
# storyboard contact sheet
th = 330; sheet = Image.new('RGB', (40 + 8 * (th // 2 + 30), 2 * (th + 40) + 70), CREAM); d = ImageDraw.Draw(sheet)
d.text((20, 18), 'OOPSY store storyboard — DRAFT MOCKUPS (top: iPhone 6.9", bottom: iPad 13")', font=f(24), fill=INK)
for row, k in enumerate(('iphone', 'ipad')):
    for i, p in enumerate(paths[k]):
        im = Image.open(p); im.thumbnail((th // 2 + 10, th)); sheet.paste(im, (20 + i * (th // 2 + 30), 70 + row * (th + 40)))
sheet.save(os.path.join(OUT, 'storyboard.jpg'), quality=88)
print('mockups:', sum(len(v) for v in paths.values()), 'images +', os.path.join(OUT, 'storyboard.jpg'))

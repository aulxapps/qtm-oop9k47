#!/usr/bin/env python3
"""Storyboard of the OOPSY first-launch + Premium flow for review. These are MOCKUPS drawn with PIL to mirror the SwiftUI
layout (same headlines, art, palette and dimensional pieces); they are NOT simulator captures. Prices shown are the
owner's planned AU prices as an example of what StoreKit would localise. Output: art/review/onboarding/storyboard/*.png
and storyboard_all.jpg. Usage: python3 scripts/compose_onboarding_storyboard.py"""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
OUT = R('art/review/onboarding/storyboard'); os.makedirs(OUT, exist_ok=True)
W, H = 640, 1386
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def f(n): return ImageFont.truetype(F, n)
TURQ, TEAL, LILAC, VIOLET, MINT, CORAL, GOLD, BLUE, MAG, INK = (26, 178, 189), (60, 150, 190), (178, 148, 250), (102, 69, 189), (128, 230, 194), (255, 140, 122), (255, 204, 77), (107, 189, 255), (230, 40, 145), (51, 26, 92)
ENA = {'mint': ((179, 247, 219), (92, 214, 179)), 'lav': ((224, 204, 255), (158, 128, 242)), 'gold': ((255, 237, 140), (245, 173, 41)),
       'mag': ((255, 102, 184), (219, 31, 143)), 'coral': ((255, 189, 163), (250, 120, 107)), 'sky': ((158, 219, 255), (82, 158, 250))}
def art(name, h):
    for d in ['Onboarding', 'Characters', 'Objects', 'Oopsy', 'Home']:
        p = R(f'PoopMachine/Art/{d}/{name}.png')
        if os.path.exists(p):
            im = Image.open(p).convert('RGBA'); k = h / im.height; return im.resize((int(im.width * k), h), Image.LANCZOS)
    return None
def paste(c, im, cx, cy):
    if im: c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def darker(c, k=0.72): return tuple(int(v * k) for v in c)
def grad(c, box, top, bot, r=30, shape='round'):
    x0, y0, x1, y1 = box; g = Image.new('RGBA', (x1 - x0, y1 - y0))
    for y in range(y1 - y0):
        t = y / max(1, y1 - y0 - 1); ImageDraw.Draw(g).line([(0, y), (x1 - x0, y)], fill=tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3)) + (255,))
    m = Image.new('L', g.size, 0); dd = ImageDraw.Draw(m)
    (dd.rounded_rectangle if shape == 'round' else dd.ellipse)([0, 0, g.width - 1, g.height - 1], **({'radius': r} if shape == 'round' else {}), fill=255)
    c.paste(g, (x0, y0), m)
def slab(c, box, face, depth=10, r=30, sel=False, shape='round'):
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(c)
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    (sd.rounded_rectangle if shape == 'round' else sd.ellipse)([x0, y0 + depth + 8, x1, y1 + depth + 12], **({'radius': r} if shape == 'round' else {}), fill=(0, 0, 0, 70))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    top, bot = ENA[face]
    (d.rounded_rectangle if shape == 'round' else d.ellipse)([x0, y0 + depth, x1, y1 + depth], **({'radius': r} if shape == 'round' else {}), fill=darker(bot))
    grad(c, box, top, bot, r, shape)
    (d.rounded_rectangle if shape == 'round' else d.ellipse)([x0 + 6, y0 + 5, x1 - 6, y0 + (y1 - y0) // 2], **({'radius': r} if shape == 'round' else {}), outline=(255, 255, 255, 150), width=4)
    (d.rounded_rectangle if shape == 'round' else d.ellipse)(box, **({'radius': r} if shape == 'round' else {}), outline=(245, 173, 41) if sel else (255, 255, 255), width=6 if sel else 3)
def text(c, xy, s, size, fill=(255, 255, 255), anchor='mm', shadow=True):
    d = ImageDraw.Draw(c)
    if shadow: d.text((xy[0], xy[1] + 3), s, font=f(size), fill=darker(VIOLET, 0.8), anchor=anchor)
    d.text(xy, s, font=f(size), fill=fill, anchor=anchor)
def sky(tint=0):
    c = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(c)
    cols = [(TURQ, (120, 150, 225), LILAC), (VIOLET, LILAC, TURQ), (TEAL, BLUE, LILAC)][tint % 3]
    for y in range(H):
        t = y / H; a, b = (cols[0], cols[1]) if t < .5 else (cols[1], cols[2]); u = (t % .5) * 2
        d.line([(0, y), (W, y)], fill=tuple(int(a[i] * (1 - u) + b[i] * u) for i in range(3)) + (255,))
    for i, col in enumerate([CORAL, GOLD, MINT, BLUE, LILAC]):                          # rainbow arc
        r = 330 - i * 20; d.arc([W / 2 - r, 820 - r, W / 2 + r, 820 + r], 180, 360, fill=col + (230,), width=18)
    for x0 in (8, W - 92):                                                               # rainbow waterfalls
        for i, col in enumerate([CORAL, GOLD, MINT, BLUE, LILAC]):
            d.rounded_rectangle([x0 + i * 17, 320, x0 + i * 17 + 17, 1250], 8, fill=col + (130,))
    for k in range(30):
        x, y = (k * 73) % W, (k * 37) % 700; d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255, 200))
    for cx, cy, s in [(120, 170, 1), (500, 260, .8), (330, 120, .7), (90, 600, .9), (560, 700, .7)]:  # pink clouds
        for dx, dy, rr in [(-40, 0, 34), (0, -18, 44), (42, 0, 34)]:
            d.ellipse([cx + dx * s - rr * s, cy + dy * s - rr * s, cx + dx * s + rr * s, cy + dy * s + rr * s], fill=(255, 214, 232, 235))
    return c
def tile(c, cx, cy, g, col, s=80):
    slab(c, (cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2), col, depth=7, r=22); text(c, (cx, cy), g, int(s * .55), shadow=False)
def button(c, y, label, face='mag'):
    slab(c, (60, y, W - 60, y + 70), face, depth=10, r=35); text(c, (W / 2, y + 35), label, 28, shadow=False)
def logo(c, cy, size=86):
    x = W / 2 - size * 1.55
    for i, (ch, col) in enumerate(zip('OOPSY', ['coral', 'gold', 'mint', 'sky', 'mag'])):
        top, bot = ENA[col]
        for k in range(6, 0, -1): ImageDraw.Draw(c).text((x, cy + k), ch, font=f(size), fill=darker(bot), anchor='mm')
        ImageDraw.Draw(c).text((x, cy), ch, font=f(size), fill=top, anchor='mm'); x += size * .78
    text(c, (W / 2, cy + size * .75), "Oops! I'm learning!", int(size * .3))
def mockband(c, n, title):
    d = ImageDraw.Draw(c); d.rectangle([0, H - 46, W, H], fill=(255, 236, 170, 255))
    d.text((W / 2, H - 23), f'{n:02d} {title} · MOCKUP, not a capture', font=f(18), fill=(110, 80, 20), anchor='mm')
def head(c, y, lead, accent, s=50):
    text(c, (W / 2, y), lead, s); text(c, (W / 2, y + s * 1.15), accent, int(s * 1.08), fill=GOLD)
def dots(c, k):
    d = ImageDraw.Draw(c)
    for i in range(4):
        w = 30 if i == k else 12; x = W / 2 - 60 + i * 34
        d.rounded_rectangle([x, 70, x + w, 82], 6, fill=GOLD if i == k else (255, 255, 255, 140))
    text(c, (40, 76), '‹', 40, shadow=False)

screens = []
def save(c, n, t): mockband(c, n, t); p = os.path.join(OUT, f'{n:02d}_{t.replace(" ", "_")}.png'); c.convert('RGB').save(p, optimize=True); screens.append(p)
# 1-3 welcome
c = sky(0); logo(c, 190); paste(c, art('onb_oopsy_peek_wave', 470), W / 2, 560); head(c, 900, 'Little minds.', 'Big wonders.'); button(c, 1200, 'Next'); save(c, 1, 'welcome')
c = sky(1)
for i, (g, col, a, w) in enumerate([('A', 'coral', 'obj_apple', 'apple'), ('3', 'sky', 'obj_star', 'three stars'), ('▲', 'mint', None, 'triangle')]):
    x = 120 + i * 200; tile(c, x, 380, g, col, 110); paste(c, art(a, 120) if a else None, x, 560); text(c, (x, 660), w, 24)
head(c, 880, 'Turn curiosity', 'into confidence.', 46); button(c, 1200, 'Next'); save(c, 2, 'welcome')
c = sky(2); paste(c, art('oopsy_doorway_fun', 420), 175, 500); paste(c, art('oopsy_doorway_learning', 420), 465, 500)
text(c, (175, 740), 'FUN', 34); text(c, (465, 740), 'LEARN', 34); head(c, 880, 'A whole new world', 'awaits.', 46); button(c, 1200, "Let's set up"); save(c, 3, 'welcome')
# 4 age: balloons
c = sky(0); dots(c, 0); paste(c, art('onb_oopsy_peek', 150), W / 2, 200); text(c, (W / 2, 330), 'How old is your little one?', 30); text(c, (W / 2, 375), 'For a grown-up to answer.', 20)
for i, (n, col) in enumerate(zip('2345', ['coral', 'gold', 'mint', 'sky'])):
    x, y = 110 + i * 140, 560 + (20 if i % 2 else 0); top, bot = ENA[col]
    slab(c, (x - 58, y - 70, x + 58, y + 70), col, depth=4, r=0, shape='ellipse', sel=(n == '3'))
    ImageDraw.Draw(c).line([(x, y + 74), (x + 8, y + 150)], fill=(255, 255, 255, 220), width=3); text(c, (x, y), n, 56)
paste(c, art('panda_wave', 190), 120, 860); paste(c, art('obj_dinosaur', 190), 520, 860)
slab(c, (200, 820, 440, 890), 'lav', depth=7, r=30); text(c, (320, 855), 'Another age', 24, fill=INK, shadow=False); button(c, 1200, 'Continue'); save(c, 4, 'age balloons')
# 5 nickname
c = sky(1); dots(c, 1); text(c, (590, 76), 'Skip', 24, shadow=False); text(c, (W / 2, 200), 'What should Oopsy call them?', 28); text(c, (W / 2, 245), 'Optional. Saved only on this device.', 20)
paste(c, art('obj_bunny', 300), W / 2, 470); slab(c, (90, 600, 550, 820), 'gold', depth=12, r=36)
text(c, (W / 2, 640), '★ NAMEPLATE ★', 20, fill=VIOLET, shadow=False); slab(c, (130, 680, 510, 780), 'lav', depth=5, r=24); text(c, (W / 2, 730), 'Mia', 44, fill=INK, shadow=False)
text(c, (W / 2, 880), 'Never shared, never uploaded.', 20); button(c, 1200, 'Continue'); save(c, 5, 'nickname bunny')
# 6 interests
c = sky(2); dots(c, 2); text(c, (W / 2, 200), 'What do they love?', 34); text(c, (W / 2, 245), 'Pick as many as you like.', 20)
paste(c, art('panda_laugh', 150), 90, 360); paste(c, art('obj_dinosaur', 150), 550, 360)
for i, (t, col, g, sel) in enumerate([('Letters & words', 'mint', 'Ab', True), ('Numbers & shapes', 'lav', '1▲', False), ('Creativity', 'mint', '✎', True), ('Memory & puzzles', 'lav', '?', False)]):
    x, y = 40 + (i % 2) * 290, 470 + (i // 2) * 250
    slab(c, (x, y, x + 270, y + 220), col, depth=10, r=32, sel=sel); tile(c, x + 135, y + 80, g, 'coral' if i % 2 == 0 else 'sky', 90); text(c, (x + 135, y + 175), t, 22, fill=INK, shadow=False)
button(c, 1200, 'Continue'); save(c, 6, 'interests toys')
# 7 stepping stones
c = sky(0); dots(c, 3); text(c, (W / 2, 200), 'Where are they now?', 34); text(c, (W / 2, 245), "We'll start at the right level.", 20)
for i, (t, col) in enumerate([('Just starting', 'mint'), ('Exploring', 'sky'), ('Confident', 'lav')]):
    x = 120 + i * 200; hgt = 60 + i * 80; ytop = 900 - hgt
    ImageDraw.Draw(c).rounded_rectangle([x - 80, ytop + 20, x + 80, 980], 40, fill=darker(ENA[col][1]))
    slab(c, (x - 85, ytop - 30, x + 85, ytop + 40), col, depth=3, r=0, shape='ellipse', sel=(i == 1)); text(c, (x, ytop - 90), t, 22)
    if i == 1: paste(c, art('onb_oopsy_reference_front', 160), x, ytop - 200)
button(c, 1200, 'Continue'); save(c, 7, 'skill stepping stones')
# 8 celebration + portal
c = sky(1); d = ImageDraw.Draw(c)
for i, col in enumerate([CORAL, GOLD, MINT, BLUE, LILAC, MAG]): r = 210 - i * 26; d.ellipse([W / 2 - r, 420 - r, W / 2 + r, 420 + r], outline=col, width=16)
d.ellipse([W / 2 - 60, 360, W / 2 + 60, 480], fill=(255, 250, 220))
paste(c, art('onb_oopsy_reference_front', 270), W / 2, 420); paste(c, art('panda_laugh', 140), 110, 560); paste(c, art('obj_bunny', 140), 530, 560)
for k in range(70): x, y = (k * 97) % W, (k * 53) % 900; d.rectangle([x, y, x + 10, y + 6], fill=[CORAL, GOLD, MINT, BLUE, LILAC][k % 5])
head(c, 690, "Mia's world", 'is ready!', 44)
for i, (t, col) in enumerate([('ABC Party', 'mint'), ('Count Along', 'mint'), ('Finger Paint', 'lav'), ('Shape Catcher', 'lav')]):
    slab(c, (80, 840 + i * 80, W - 80, 900 + i * 80), col, depth=6, r=30); text(c, (W / 2, 870 + i * 80), t, 24, fill=INK, shadow=False)
button(c, 1200, 'Through the portal'); save(c, 8, 'portal celebration')
# 9 gate
c = Image.new('RGBA', (W, H), (40, 30, 80, 255)); d0 = ImageDraw.Draw(c); d0.arc([W / 2 - 40, 230, W / 2 + 40, 320], 180, 360, fill=GOLD, width=14); d0.rounded_rectangle([W / 2 - 60, 275, W / 2 + 60, 360], 18, fill=GOLD); text(c, (W / 2, 420), 'Grown-ups only', 38); text(c, (W / 2, 480), 'What is 14 + 7?', 30)
for i, k in enumerate(['1', '2', '3', '4', '5', '6', '7', '8', '9', '⌫', '0', '✓']):
    x, y = 150 + (i % 3) * 170, 600 + (i // 3) * 130; slab(c, (x - 60, y - 45, x + 60, y + 45), 'lav', depth=6, r=24); text(c, (x, y), k, 36, fill=INK, shadow=False)
save(c, 9, 'grown-up gate')
# 10 paywall
c = sky(1); text(c, (590, 70), '✕', 34, shadow=False); logo(c, 150, 74); paste(c, art('onb_oopsy_peek_wave', 210), W / 2, 380)
head(c, 520, 'Unlock every game', 'OOPSY Premium', 36); text(c, (W / 2, 625), 'All LEARN and FUN games. No ads.', 20)
slab(c, (40, 680, W - 40, 850), 'mint', depth=12, r=34, sel=True); text(c, (70, 730), '3 months', 34, fill=INK, anchor='lm', shadow=False)
text(c, (70, 775), 'A$38.99 every 3 months', 24, fill=INK, anchor='lm', shadow=False); text(c, (70, 815), '3-day free trial', 22, fill=MAG, anchor='lm', shadow=False)
slab(c, (200, 660, 440, 700), 'gold', depth=4, r=8); text(c, (320, 680), 'BEST VALUE', 20, fill=(115, 64, 5), shadow=False)
slab(c, (500, 620, 610, 730), 'gold', depth=4, r=0, shape='ellipse'); text(c, (555, 660), 'SAVE', 16, fill=(115, 64, 5), shadow=False); text(c, (555, 692), '57%', 30, fill=(115, 64, 5), shadow=False)
slab(c, (40, 880, W - 40, 990), 'lav', depth=8, r=34); text(c, (70, 915), 'Weekly', 30, fill=INK, anchor='lm', shadow=False); text(c, (70, 958), 'A$6.99 every week', 24, fill=INK, anchor='lm', shadow=False)
slab(c, (40, 1015, W - 40, 1120), 'lav', depth=5, r=22)
for i, line in enumerate(['Free for 3 days, then A$38.99 every 3 months. Charged to', 'your Apple ID when the trial ends. Renews automatically unless', 'cancelled at least 24 hours before the end of the period.']):
    ImageDraw.Draw(c).text((W / 2, 1040 + i * 26), line, font=f(15), fill=INK, anchor='mm')
button(c, 1150, 'Start 3-day free trial'); text(c, (W / 2, 1268), 'Restore purchases   ·   Terms of Use', 20, fill=INK, shadow=False)
save(c, 10, 'paywall')
# 11 processing
c = sky(2); d = ImageDraw.Draw(c)
for k in range(14): a = k * 2 * math.pi / 14; x, y = W / 2 + math.cos(a) * 230, 560 + math.sin(a) * 190; text(c, (x, y), '★', 30, fill=[GOLD, (255, 255, 255), MINT, LILAC][k % 4], shadow=False)
paste(c, art('onb_oopsy_reference_front', 330), W / 2, 560); d.line([(470, 560), (540, 430)], fill=VIOLET, width=10); text(c, (548, 420), '★', 60, fill=GOLD, shadow=False)
text(c, (W / 2, 860), 'Asking the App Store…', 34); text(c, (W / 2, 910), 'Please follow the steps on screen.', 20); save(c, 11, 'processing wand')
# 12 success (only after a new verified activation)
c = sky(0); d = ImageDraw.Draw(c)
for k in range(120): x, y = (k * 61) % W, (k * 37) % 1100; d.rectangle([x, y, x + 12, y + 7], fill=[CORAL, GOLD, MINT, BLUE, LILAC, (255, 255, 255)][k % 6])
paste(c, art('onb_oopsy_reference_front', 420).rotate(8, expand=True, resample=Image.BICUBIC), W / 2, 560); head(c, 850, 'Hooray, Mia!', "Let's play!", 46)
button(c, 1200, 'Open the doors'); save(c, 12, 'oopsy wiggle success')
# 13 recoverable states
c = sky(1); paste(c, art('onb_oopsy_peek', 230), W / 2, 330); text(c, (W / 2, 520), 'Waiting for approval', 36)
for i, line in enumerate(["The purchase needs a grown-up's approval", '(for example Ask to Buy). Games stay locked', 'until it is approved.']): text(c, (W / 2, 590 + i * 34), line, 22)
button(c, 1200, 'OK'); save(c, 13, 'pending state')
# contact sheet
th = [Image.open(p) for p in screens]; cols = 7; tw, thh = 240, 520
sheet = Image.new('RGB', (cols * (tw + 16) + 16, 2 * (thh + 16) + 70), (60, 40, 110)); dd = ImageDraw.Draw(sheet)
dd.text((16, 20), 'OOPSY first launch + Premium — storyboard MOCKUPS (PIL renderings of the SwiftUI layout, not captures)', font=f(24), fill=(255, 230, 150))
for i, im in enumerate(th):
    sheet.paste(im.resize((tw, thh)), (16 + (i % cols) * (tw + 16), 66 + (i // cols) * (thh + 16)))
sheet.save(os.path.join(OUT, 'storyboard_all.jpg'), quality=86)
print('storyboard:', len(screens), 'screens')

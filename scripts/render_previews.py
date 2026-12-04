#!/usr/bin/env python3
"""Reviewable LOCAL previews (not simulator/device screenshots): composites the approved art using the same layout
maths as the Swift code (via the check_* mirrors). Output: art/review/*_local_composite.png
Usage: python3 scripts/render_previews.py"""
import os, json, runpy, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    lay = runpy.run_path(P('scripts/check_carwash_layout.py')); sur = runpy.run_path(P('scripts/check_carwash.py'))
    vil = runpy.run_path(P('scripts/check_village_layout.py'))
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15); FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 40)
except OSError: F = FB = ImageFont.load_default()
INK = (115, 84, 179)
bgimg = Image.open(P('PoopMachine/Art/Scenes/carwash_bg.jpg')).convert('RGBA')
panda = Image.open(P('PoopMachine/Art/Characters/panda_front.png')).convert('RGBA')

def back_button(d, ins):
    t, b, l, r = ins; x0, y0 = l + 14, t + 10
    d.ellipse([x0, y0, x0 + 72, y0 + 72], fill=(255, 255, 255, 235), outline=INK, width=5); d.text((x0 + 22, y0 + 24), 'back', font=F, fill=INK)

def carwash(W, H, ins, n=1):
    m = json.load(open(P(f'PoopMachine/Art/Vehicles/vehicle_{n}.json'))); aspect = m['size'][1] / m['size'][0]
    L = lay['compute'](W, H, ins, car_aspect=aspect); I = lambda x, y: (x + W / 2, H / 2 - y)
    out = Image.new('RGBA', (W, H)); gY = L['ground']
    tw, th = bgimg.size; gy = th * 1180 / 1536; arch = th * 330 / 1536
    vert = max((H / 2 - gY) / gy, (gY + H / 2) / (th - gy)); cover = max(W / tw, vert); keep = max((H / 2 - gY) / (gy - arch), .6 * W / tw)
    sc = max(vert, min(cover, keep)) * 1.005
    if tw * sc < W - 1:
        cs = cover * 1.02; B = bgimg.resize((round(tw * cs), round(th * cs))).filter(ImageFilter.GaussianBlur(22))
        x0, y0 = I(-tw * cs / 2, gY + (gy - th / 2) * cs + th * cs / 2); out.alpha_composite(B, (round(x0), round(y0)))
    B = bgimg.resize((round(tw * sc), round(th * sc))); x0, y0 = I(-tw * sc / 2, gY + (gy - th / 2) * sc + th * sc / 2); out.alpha_composite(B, (round(x0), round(y0)))
    body = Image.open(P(f'PoopMachine/Art/Vehicles/vehicle_{n}_body.png')); wheel = Image.open(P(f'PoopMachine/Art/Vehicles/vehicle_{n}_wheel.png'))
    k = L['carW'] / m['size'][0]; bw, bh = round(L['carW']), round(m['size'][1] * k)
    s, _ = sur['surface_for'](n); s.make_muddy(17)                      # real mud grid; one soaped + scrubbed stripe
    for vv in np.linspace(.1, .9, 9): s.apply('soap', .3, vv, .1, .5); s.apply('brush', .3, vv, .1, .7)
    mud, foam = s.mud.reshape(s.rows, s.cols)[::-1], s.foam.reshape(s.rows, s.cols)[::-1]
    a1 = np.minimum(.92, mud * .95); a2 = np.minimum(.95, foam * .9); a = a2 + a1 * (1 - a2)
    rgb = (np.array([.62, .46, .33])[None, None] * (a1 * (1 - a2))[..., None] + a2[..., None]) / np.maximum(a, 1e-3)[..., None]
    ov = Image.fromarray(np.dstack([np.clip(rgb, 0, 1) * 255, a * 255]).astype(np.uint8), 'RGBA').resize((bw, bh), Image.BILINEAR)
    bd = body.resize((bw, bh)); ov.putalpha(Image.fromarray((np.asarray(ov)[..., 3] * (np.asarray(bd)[..., 3] / 255)).astype(np.uint8)))
    bx, by = I(-L['carW'] / 2, gY + m['ground_y'] * k); out.alpha_composite(bd, (round(bx), round(by)))
    for w in m['wheels']:
        Wh = wheel.resize((round(wheel.width * k),) * 2); cx, cy = I((w['x'] - m['size'][0] / 2) * k, gY + (m['ground_y'] - w['y']) * k)
        out.alpha_composite(Wh, (round(cx - Wh.width / 2), round(cy - Wh.height / 2)))
    out.alpha_composite(ov, (round(bx), round(by)))
    d = ImageDraw.Draw(out); r = 44 * L['scale']
    for i, (x, y) in enumerate(L['tools']):
        px, py = I(x, y); d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 246, 199) if i == 0 else (255, 255, 255), outline=(158, 209, 255), width=4)
        d.text((px - 5, py - 9), 'SBWDPC'[i], font=F, fill=(100, 130, 200))
    if L['guide']:
        g = L['guide']; gh = g[3] - g[1]; Pn = panda.resize((round(panda.width * gh / panda.height), round(gh)))
        gx, gy2 = I(g[0], g[3]); out.alpha_composite(Pn, (round(gx), round(gy2)))
    back_button(d, ins)
    return out

def aroom(W, H, ins):
    L = vil['compute'](W, H, ins); I = lambda x, y: (x + W / 2, H / 2 - y)
    out = Image.new('RGBA', (W, H), (255, 248, 236, 255)); d = ImageDraw.Draw(out)
    p = L['panel']; x0, y1 = I(p[0], p[1]); x1, y0 = I(p[2], p[3]); pr = (x0, y0, x1, y1); pw, ph = x1 - x0, y1 - y0
    art = Image.open(P('PoopMachine/Art/Scenes/village_interior.jpg')).convert('RGBA')
    k = max(pw / art.width, ph / art.height); A = art.resize((round(art.width * k), round(art.height * k)))
    mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).rounded_rectangle(pr, 40, fill=255)
    layer = Image.new('RGBA', (W, H)); layer.alpha_composite(A, (round(x0 + (pw - A.width) / 2), round(y1 - A.height))); out.paste(layer, (0, 0), mask)
    s = L['obj']; floor = y1 - ph * .12
    for i, w in enumerate(['apple', 'aeroplane', 'ant', 'alligator']):
        im = Image.open(P(f'PoopMachine/Art/Objects/obj_{w}.png')).convert('RGBA'); ar = im.width / im.height
        ow, oh = s * min(1.4, ar), s / max(1, ar); im = im.resize((round(ow), round(oh)))
        cx = x0 + pw * (i + .5) / 4; cy = (y0 + ph * .42) if w == 'aeroplane' else floor - oh / 2
        out.alpha_composite(im, (round(cx - ow / 2), round(cy - oh / 2)))
    tx, ty = I(*L['title']); ts = L['title_scale']
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', round(52 * ts)) if FB is not F else FB
    d.text((tx, ty), 'A a', font=f, fill=INK, anchor='mm')
    ex, ey = I(*L['exit']); er = 42 * L['exit_scale']
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill='white', outline=INK, width=6); d.text((ex, ey), 'exit', font=F, fill=INK, anchor='mm')
    back_button(d, ins)
    return out

def sheet(name, shots, sc=.6):
    ims = [(t, fn(*a)) for t, fn, a in shots]
    Ht = max(round(im.height * sc) for _, im in ims) + 60; Wt = sum(round(im.width * sc) + 24 for _, im in ims)
    sh = Image.new('RGB', (Wt, Ht), (244, 240, 252)); d = ImageDraw.Draw(sh); x = 0
    d.text((8, 4), 'LOCAL COMPOSITE: approved art + the app layout maths. NOT a simulator or device screenshot.', font=F, fill=(160, 40, 60))
    for t, im in ims:
        sh.paste(im.convert('RGB').resize((round(im.width * sc), round(im.height * sc))), (x, 48)); d.text((x + 2, 28), t[:max(8, round(im.width * sc / 8.5))], font=F, fill=(60, 40, 90)); x += round(im.width * sc) + 24
    sh.save(P(f'art/review/{name}_local_composite.png')); print(f'wrote art/review/{name}_local_composite.png {sh.size}')

if __name__ == '__main__':
    sheet('carwash', [('van · iPhone 402×874', carwash, (402, 874, (62, 34, 0, 0))), ('van · iPhone landscape 874×402', carwash, (874, 402, (0, 21, 62, 62))),
                      ('van · iPhone Duo inner 900×860', carwash, (900, 860, (24, 20, 24, 0))), ('van · Split View 320×1032', carwash, (320, 1032, (24, 20, 0, 0)))])
    sheet('aroom', [('A room · iPhone 402×874', aroom, (402, 874, (62, 34, 0, 0))), ('A room · iPhone landscape 874×402', aroom, (874, 402, (0, 21, 62, 62))),
                    ('A room · iPad landscape 1376×1032', aroom, (1376, 1032, (24, 20, 0, 0))), ('A room · Split View 320×1032', aroom, (320, 1032, (24, 20, 0, 0)))], sc=.5)

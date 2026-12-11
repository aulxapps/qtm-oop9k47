"""Comparative mock-ups: approved square plate (current app) vs the two candidates, placed by the mirror of
OopsyPlateLayout.compute (scripts/check_oopsy.py) with the garden fill and feathered inner edges, plus hit-box sheets."""
import runpy, io, contextlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
REPO = '/home/claude/poop-machine/'
with contextlib.redirect_stdout(io.StringIO()):
    C = runpy.run_path(REPO + 'scripts/check_oopsy.py', run_name='mirror')
layout, comps = C['layout'], {'square': C['_sq'], 'portrait': C['_comp']('portrait'), 'landscape': C['_comp']('landscape')}
ART = {'square': REPO + 'PoopMachine/Art/Oopsy/oopsy_home_plate.jpg',
       'portrait': REPO + 'art/review/oopsy/candidates/oopsy_home_portrait.png',
       'landscape': REPO + 'art/review/oopsy/candidates/oopsy_home_landscape.png'}
garden = Image.open(REPO + 'PoopMachine/Art/Oopsy/oopsy_home_bg.jpg').convert('RGB')
gw, gh = garden.size
SKY = garden.crop((round(gw * .28), 0, round(gw * .72), round(gh * .30)))
LAWN = garden.crop((0, round(gh * .66), gw, gh))

def cover(img, w, h, bottom=False):
    k = max(w / img.width, h / img.height); im = img.resize((max(1, round(img.width * k)), max(1, round(img.height * k))), Image.LANCZOS)
    x = (im.width - w) // 2; y = im.height - h if bottom else (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def render(kind, W, H, ins, sc):
    t, b, l, r = ins; c = comps[kind]
    ox, oy, aw, ah, k = layout(c, W, H, t, b, l, r)
    PW, PH = round(W * sc), round(H * sc)
    can = cover(garden, PW, PH).filter(ImageFilter.GaussianBlur(6 * sc))
    fw = min(aw, ah) * .07
    span = ox <= 1 and ox + aw >= W - 1
    if span and oy > 1: can.paste(cover(SKY, PW, round((oy + fw) * sc)), (0, 0))
    if span and oy + ah < H - 1:
        hh = round((H - oy - ah + fw) * sc); can.paste(cover(LAWN, PW, hh, True), (0, PH - hh))
    can = Image.blend(can, Image.new('RGB', can.size, 'white'), .10)
    art = Image.open(ART[kind]).convert('RGB').resize((round(aw * sc), round(ah * sc)), Image.LANCZOS)
    A = np.ones((art.height, art.width), np.float32); f = max(1, round(fw * sc))
    ramp = np.linspace(0, 1, f)
    if ox > 1: A[:, :f] *= ramp[None]
    if ox + aw < W - 1: A[:, -f:] *= ramp[::-1][None]
    if oy > 1: A[:f] *= ramp[:, None]
    if oy + ah < H - 1: A[-f:] *= ramp[::-1][:, None]
    can.paste(art, (round(ox * sc), round(oy * sc)), Image.fromarray((A * 255).astype(np.uint8)))
    return can, (ox, oy, k)

def overlay(img, kind, geo, W, H, ins, sc):
    """Safe area (dashed white), keep region (green), door / Oopsy / corner touch areas (blue), play buttons (yellow)."""
    ox, oy, k = geo; c = comps[kind]; d = ImageDraw.Draw(img, 'RGBA'); t, b, l, r = ins
    R = lambda x, y, w, h: [(ox + x * k) * sc, (oy + y * k) * sc, (ox + (x + w) * k) * sc, (oy + (y + h) * k) * sc]
    d.rectangle([l * sc, t * sc, (W - r) * sc, (H - b) * sc], outline=(255, 255, 255, 230), width=max(2, round(sc)))
    d.rectangle(R(*c['keep']), outline=(70, 200, 120, 255), width=max(3, round(2 * sc)))
    for key in ('fun', 'learn', 'oopsy'): d.rectangle(R(*c[key]), outline=(60, 140, 255, 255), fill=(60, 140, 255, 40), width=max(2, round(1.5 * sc)))
    for p in ('funPlay', 'learnPlay'):
        x, y = c[p]; rr = c['pr'] * k * sc; cx, cy = (ox + x * k) * sc, (oy + y * k) * sc
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 210, 60, 255), width=max(2, round(sc)))
    bx = (max(ox, l), max(oy, t), min(ox + c['px'][0] * k, W - r), min(oy + c['px'][1] * k, H - b))
    for p in (c['gu'], c['st']):
        dd = max(48, c['cr'] * 2 * k); cx, cy = ox + p[0] * k, oy + p[1] * k
        x0 = min(max(cx - dd / 2, bx[0]), bx[2] - dd); y0 = min(max(cy - dd / 2, bx[1]), bx[3] - dd)
        d.rectangle([x0 * sc, y0 * sc, (x0 + dd) * sc, (y0 + dd) * sc], outline=(60, 140, 255, 255), fill=(60, 140, 255, 40), width=max(2, round(1.5 * sc)))

def frame(img, rad, island=None):
    B = 18; W, H = img.size
    f = Image.new('RGB', (W + 2 * B, H + 2 * B), (238, 244, 248)); d = ImageDraw.Draw(f)
    d.rounded_rectangle([0, 0, f.width - 1, f.height - 1], rad + B, fill=(224, 229, 233), outline=(190, 198, 205), width=3)
    m = Image.new('L', img.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, W - 1, H - 1], rad, fill=255); f.paste(img, (B, B), m)
    if island == 'p': d.rounded_rectangle([B + W / 2 - W * .16, B + 10, B + W / 2 + W * .16, B + 10 + W * .085], W, fill=(20, 20, 24))
    if island == 'l': d.rounded_rectangle([B + 10, B + H / 2 - H * .16, B + 10 + H * .085, B + H / 2 + H * .16], H, fill=(20, 20, 24))
    return f

DEV = [  # name, W, H, insets (t, b, l, r), screen radius, island
    ('iPhone portrait', 402, 874, (62, 34, 0, 0), 55, 'p'), ('iPhone landscape', 874, 402, (0, 21, 62, 62), 55, 'l'),
    ('iPad portrait', 834, 1194, (24, 20, 0, 0), 18, None), ('iPad landscape', 1194, 834, (24, 20, 0, 0), 18, None)]

def sheet(over, out):
    from PIL import ImageFont
    tiles = []
    for name, W, H, ins, rad, isl in DEV:
        sc = 520 / max(W, H)
        cand = 'portrait' if H >= W else 'landscape'
        row = []
        for kind in ('square', cand):
            img, geo = render(kind, W, H, ins, sc)
            if over: overlay(img, kind, geo, W, H, ins, sc)
            row.append(frame(img, rad * sc, isl))
        tiles.append((name, row))
    colw = max(t.width for _, r in tiles for t in r); rowh = [max(t.height for t in r) for _, r in tiles]
    S = Image.new('RGB', (2 * colw + 60, sum(rowh) + 70 * len(tiles) + 60), 'white'); d = ImageDraw.Draw(S)
    y = 40
    d.text((20, 10), 'LEFT: approved square plate (what the app shows today)    RIGHT: ChatGPT candidate for this orientation (review only)', fill=(40, 60, 70), font_size=18)
    for (name, row), h in zip(tiles, rowh):
        d.text((20, y + 8), name, fill=(40, 60, 70), font_size=22); y += 40
        for i, t in enumerate(row): S.paste(t, (20 + i * (colw + 20), y))
        y += h + 30
    S.save(out, quality=88)

sheet(False, '/tmp/cand/OOPSY home candidates compared.jpg')
sheet(True, '/tmp/cand/OOPSY home candidates hit boxes.jpg')
print('ok')

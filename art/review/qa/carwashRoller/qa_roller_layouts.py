#!/usr/bin/env python3
"""Composition check for the carwash_brush_roller candidate (read-only; app code unchanged).

The app does not load this art yet (the bundled carwash_bg backplate paints the bay's brushes), so this checks a
PROPOSED placement against the real Car Wash layout (scripts/check_carwash_layout.compute: car, tools, paint pots,
drive button, back button, guide, safe area) in the same 14 iPhone / iPad / Split View / Duo windows:
  A: two rollers flank the car, bottom on its ground line, 0.6-1.15 x car height, tucked 30 % behind its sides;
  B (if A has no room): two rollers stand behind the car at 36 % of its width either side of centre, 0.8-1.3 x
  car height, drawn under the car like a wash bay. Neither may leave the safe area or cover a control.
When the side room is too small (portrait phones) the rollers shrink to a minimum of 44 pt wide; if even that does
not fit, the window is reported as 'no room' (the art would need a different placement there, e.g. behind the car).
Writes contact sheets to the given folder. Usage: python3 qa_roller_layouts.py <candidate_dir> <out_dir>"""
import importlib.util
import os
import sys

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
spec = importlib.util.spec_from_file_location('cwl', os.path.join(ROOT, 'scripts/check_carwash_layout.py'))
cwl = importlib.util.module_from_spec(spec); spec.loader.exec_module(cwl)
cand, out = sys.argv[1], sys.argv[2]
roller = Image.open(os.path.join(cand, 'carwash_brush_roller.png')).convert('RGBA')
bbox = roller.getbbox(); RA = roller.height / roller.width          # canvas aspect 1.5
fill_w = (bbox[2] - bbox[0]) / roller.width                         # visible fraction of the canvas width
bg = Image.open(os.path.join(ROOT, 'PoopMachine/Art/Scenes/carwash_bg.jpg')).convert('RGB')
car_img = Image.open(os.path.join(ROOT, 'PoopMachine/Art/Vehicles/vehicle_0_body.png')).convert('RGBA')


def rect_of(cx, bottom, w, h): return (cx - w / 2, bottom, cx + w / 2, bottom + h)


results, sheets = [], []
for name, (W, H, ins) in cwl.WINDOWS.items():
    L = cwl.compute(W, H, ins)
    car = L['car']; carH = car[3] - car[1]
    obstacles = [L['back']] + [(x - L['hit'], y - L['hit'], x + L['hit'], y + L['hit']) for x, y in L['tools']]
    obstacles += [(x - 34, y - 34, x + 34, y + 34) for x, y in L['pots']]
    dx, dy = L['drive']; obstacles.append((dx - 105, dy - 40, dx + 105, dy + 40))
    if L.get('guide'): obstacles.append(L['guide'])
    placed = None
    for scale in [1.15, 1.0, 0.9, 0.8, 0.7, 0.6]:
        h = carH * scale; w = h / RA; vis = w * fill_w
        if vis < 44: break
        rs = []
        for side in (-1, 1):
            edge = car[2] if side > 0 else car[0]
            cx = edge + side * (vis / 2 - 0.30 * vis)
            rs.append(rect_of(cx, car[1], vis, h))
        ok = all(cwl.inside(r, L['safe']) for r in rs) and not any(cwl.inter(r, o) for r in rs for o in obstacles)
        if ok: placed = (scale, w, h, rs, 'beside'); break
    if not placed:                       # B: behind the car (drawn under it), standing at its two ends like a wash bay
        for scale in [1.30, 1.15, 1.0, 0.9, 0.8]:
            h = carH * scale; w = h / RA; vis = w * fill_w
            rs = [rect_of(side * L['carW'] * 0.36, car[1], vis, h) for side in (-1, 1)]
            ok = all(cwl.inside(r, L['safe']) for r in rs) and not any(cwl.inter(r, o) for r in rs for o in obstacles)
            if ok and vis >= 44: placed = (scale, w, h, rs, 'behind'); break
    results.append((name, W, H, L['carW'], placed))
    # mock (half size): backplate aspect-fill, rollers behind the car, car on its ground line
    k = 0.5; Wi, Hi = int(W * k), int(H * k)
    s = max(Wi / bg.width, Hi / bg.height); b = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1))
    img = b.crop(((b.width - Wi) // 2, (b.height - Hi) // 2, (b.width - Wi) // 2 + Wi, (b.height - Hi) // 2 + Hi)).convert('RGBA')
    to_px = lambda x, y: (int((x + W / 2) * k), int((H / 2 - y) * k))
    if placed:
        scale, w, h, rs, mode = placed
        for r in rs:
            cxp, _ = to_px((r[0] + r[2]) / 2, 0); _, topp = to_px(0, r[3])
            ri = roller.resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS)
            img.alpha_composite(ri, (cxp - ri.width // 2, topp))
    cw, ch = int(L['carW'] * k), int(carH * k)
    ci = car_img.resize((cw, ch), Image.LANCZOS); x0, y0 = to_px(car[0], car[3]); img.alpha_composite(ci, (x0, y0))
    sheets.append((name, img.convert('RGB')))

os.makedirs(out, exist_ok=True)
for i in range(0, len(sheets), 7):
    part = sheets[i:i + 7]; hmax = max(im.height for _, im in part)
    sheet = Image.new('RGB', (sum(im.width for _, im in part) + 12 * len(part), hmax), (255, 255, 255)); x = 0
    for _, im in part: sheet.paste(im, (x, 0)); x += im.width + 12
    sheet.save(os.path.join(out, f'roller_layouts_{i // 7 + 1}.jpg'), quality=85)
for name, W, H, carW, placed in results:
    if placed:
        scale, w, h, rs, mode = placed
        print(f'{name:38} {W}x{H}: rollers fit {mode} the car at {scale:.2f} x car height ({w * fill_w:.0f} x {h:.0f} pt)')
    else:
        print(f'{name:38} {W}x{H}: NO ROOM beside the car without covering a control or leaving the safe area')
print(f"{sum(1 for r in results if r[4] and r[4][4] == 'beside')} of {len(results)} windows fit beside the car, "
      f"{sum(1 for r in results if r[4] and r[4][4] == 'behind')} more fit behind it, {sum(1 for r in results if not r[4])} have no room")

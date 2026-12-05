#!/usr/bin/env python3
"""Owner review of visual-differentiation ALTERNATIVES in art/review/optional/variants/ (nothing is bundled, swapped
or approved by this script). For every alternative it:
 1. runs the SAME scene or cover gates the live candidates passed (scripts/artcheck.py rules: nothing dark, no strong
    red, the brief's calm zones, white cards readable, header ink readable; covers: quiet crop strips, not dark), plus
    the Pattern Railway rail rule (rail top on row 520) where it applies;
 2. measures the look-alike metrics the audit uses against every OTHER game's current scene or cover: mean-colour
    distance (audit flags < 6), shared dominant colours (of 4) and a 16x16 structure-hash distance (of 240, low =
    similar layout), for the current file and for the alternative;
 3. writes side-by-side sheets (current | alternative) and REVIEW.md / review.json in the same folder.
Exports FAILS (an alternative that fails a gate) for scripts/check_logic.py. Usage: python3 scripts/variant_review.py"""
import os, json, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VD = os.path.join(ROOT, 'art/review/optional/variants')
V = json.load(open(os.path.join(ROOT, 'art/handoff/visual_identity.json')))['games']
files = {os.path.splitext(f)[0]: os.path.join(d, f) for d, _, fs in os.walk(os.path.join(ROOT, 'PoopMachine/Art')) for f in fs if f.lower().endswith(('.png', '.jpg'))}
FLOOR2 = [((100, 330, 924, 930), 8), ((0, 1030, 1024, 1500), 8)]
# alternative -> (game, kind, the file it would replace or sit beside, calm zones, made by)
TARGETS = {
 'poopmachine_bg': ('ultimatePoopMachine', 'scene', 'machine_bg', FLOOR2, 'Claude (scripts/compose_art_variants1.py)'),
 'railway_bg_v2': ('patternRailway', 'scene', 'railway_bg', [((0, 620, 1024, 1500), 8)], 'Claude (scripts/compose_art_variants1.py)'),
 'phonics_bg_v2': ('phonicsExpress', 'scene', 'phonics_bg', [((0, 480, 1024, 1500), 8)], 'Claude (scripts/compose_art_variants1.py)'),
 'train_bg_v2': ('trainJourney', 'scene', 'train_bg', [((0, 480, 1024, 1500), 8)], 'Claude (scripts/compose_art_variants1.py)'),
 'cover_patternRailway_v2': ('patternRailway', 'cover', 'cover_patternRailway', None, 'Claude (scripts/compose_art_variants1.py)'),
 'cover_phonicsExpress_v2': ('phonicsExpress', 'cover', 'cover_phonicsExpress', None, 'Claude (scripts/compose_art_variants1.py)'),
 'cover_trainJourney_v2': ('trainJourney', 'cover', 'cover_trainJourney', None, 'Claude (scripts/compose_art_variants1.py)'),
 'poopmachine_bg_codex': ('ultimatePoopMachine', 'scene', 'machine_bg', FLOOR2, 'Codex (supplied 5 Dec 19:40, sha256 6fa2705a…)'),
 'bubbles_bg_codex': ('bubbleUniverse', 'scene', 'bubbles_bg', FLOOR2, 'Codex (supplied 5 Dec 19:34, sha256 09ca4407…)'),
 'garden_bg_codex': ('writingGarden', 'scene', 'garden_bg', [((160, 380, 864, 1200), 8)], 'Codex (supplied 5 Dec 19:36, sha256 a1606a6e…)'),
 'bubbles_bg_v2': ('bubbleUniverse', 'scene', 'bubbles_bg', FLOOR2, 'Claude (scripts/compose_art_variants2.py)'),
 'garden_bg_v2': ('writingGarden', 'scene', 'garden_bg', [((160, 380, 864, 1200), 8)], 'Claude (scripts/compose_art_variants2.py)'),
 'spa_bg_v2': ('animalSpa', 'scene', 'spa_bg', [((100, 340, 924, 920), 8), ((0, 1050, 1024, 1500), 12)], 'Claude (scripts/compose_art_variants2.py)'),
 'colourlab_bg_v2': ('colourLab', 'scene', 'colourlab_bg', [((150, 540, 874, 850), 8), ((0, 950, 1024, 1500), 12)], 'Claude (scripts/compose_art_variants2.py)'),
 'potty_bg_v2': ('pottyAdventure', 'scene', 'potty_bg', [((120, 360, 904, 900), 8), ((0, 1050, 1024, 1500), 12)], 'Claude (scripts/compose_art_variants2.py)'),
}
lum = lambda a: 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
def rel(a):
    c = a / 255.0; c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
def gates(a, kind, calm, name):
    bad = []
    if kind == 'scene':
        if a.shape[:2] != (1536, 1024): bad.append('scene must be 1024×1536')
        if np.percentile(lum(a), 0.1) < 120: bad.append(f'dark areas ({np.percentile(lum(a), 0.1):.0f})')
        if ((a[..., 0] > 200) & (a[..., 1] < 110) & (a[..., 2] < 110)).mean() > 0: bad.append('strong red present')
        for (x0, y0, x1, y1), limit in calm or []:
            sd = float(lum(a[y0:y1, x0:x1]).std())
            if sd > limit: bad.append(f'zone {(x0, y0, x1, y1)} not calm ({sd:.1f} > {limit})')
        zone = a[790:1500, 150:874]; plate = zone * 0.08 + 255 * 0.92; ratio = (rel(plate) + 0.05) / (rel(zone) + 0.05)
        if (ratio >= 1.15).mean() < 0.95: bad.append('white cards would not stand out')
        ink = np.array([115, 84, 179], np.float32); head = a[60:260]; r2 = np.maximum((rel(head) + 0.05) / (rel(ink[None, None]) + 0.05), 1.05 / (rel(head) + 0.05))
        if np.percentile(r2, 5) < 2.0: bad.append('header dots and buttons would be weak')
        if name == 'railway_bg_v2':
            rail = np.array([159, 124, 218]); rows = [y for y in range(480, 560) if np.abs(a[y] - rail).max(axis=1).mean() < 40]
            if not rows or abs(rows[0] - 520) > 3: bad.append(f'rail top must be on row 520 (found {rows[:1]})')
    else:
        if a.shape[:2] != (1024, 1024): bad.append('cover must be 1024×1024')
        for side in (a[:, :51], a[:, 973:]):
            if lum(side).std() > 34: bad.append(f'busy crop strip ({lum(side).std():.0f})')
        if np.percentile(lum(a), 50) < 150: bad.append('cover dark overall')
    return bad
def mean_c(path): return np.asarray(Image.open(path).convert('RGB').resize((64, 64))).reshape(-1, 3).astype(float).mean(0)
def pal(path):
    a = np.asarray(Image.open(path).convert('RGB').resize((96, 96))).reshape(-1, 3); q = (a // 32) * 32 + 16; v, c = np.unique(q, axis=0, return_counts=True); return {tuple(x) for x in v[np.argsort(-c)[:4]]}
def dh(path): a = np.asarray(Image.open(path).convert('L').resize((17, 16))).astype(int); return (a[:, 1:] > a[:, :-1]).flatten()
def nearest(path, game, kind):
    """The closest OTHER game by mean colour, with the two other metrics for that pair."""
    m = mean_c(path); best = None
    for g, r in V.items():
        if g == game or not r.get(kind) or r[kind] not in files: continue
        other = files[r[kind]]
        if os.path.abspath(other) == os.path.abspath(path): continue
        d = float(np.linalg.norm(m - mean_c(other)))
        if best is None or d < best[1]: best = (g, d, other)
    g, d, other = best
    return dict(game=g, mean_colour_distance=round(d, 1), shared_colours=len(pal(path) & pal(other)), structure_distance=int((dh(path) != dh(other)).sum()),
                flagged=sum(1 for gg, r in V.items() if gg != game and r.get(kind) in files and os.path.abspath(files[r[kind]]) != os.path.abspath(path) and float(np.linalg.norm(m - mean_c(files[r[kind]]))) < 6))
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
except OSError: font = ImageFont.load_default()
FAILS, rows = [], []
for name, (game, kind, current, calm, who) in TARGETS.items():
    p = os.path.join(VD, name + '.png')
    if not os.path.exists(p): continue
    a = np.asarray(Image.open(p).convert('RGB')).astype(np.float32); bad = gates(a, kind, calm, name)
    FAILS += [f'variant {name}: {b}' for b in bad]
    old = files[current]; before = nearest(old, game, kind); after = nearest(p, game, kind)
    if game == 'ultimatePoopMachine': before = dict(game='wonderMachine', mean_colour_distance=0.0, shared_colours=4, structure_distance=0, flagged=1 + before['flagged'])   # today the very same file
    rows.append(dict(alternative=name, game=game, kind=kind, current=current, made_by=who, sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), gates='pass' if not bad else '; '.join(bad), before=before, after=after))
    tw, th = (300, 450) if kind == 'scene' else (360, 360)
    sheet = Image.new('RGB', (2 * tw + 30, th + 90), (250, 248, 240)); d = ImageDraw.Draw(sheet)
    for i, (label, path) in enumerate((('current: ' + current, old), ('alternative: ' + name, p))):
        im = Image.open(path).convert('RGB'); im.thumbnail((tw, th)); sheet.paste(im, (10 + i * (tw + 10), 40)); d.text((10 + i * (tw + 10), 12), label, fill=(60, 40, 100), font=font)
    d.text((10, th + 48), f"nearest other game: {before['game']} {before['mean_colour_distance']} -> {after['game']} {after['mean_colour_distance']} (flag < 6); flagged pairs {before['flagged']} -> {after['flagged']}", fill=(20, 20, 20), font=font)
    sheet.save(os.path.join(VD, f'compare_{name}.png'), optimize=True)
json.dump(rows, open(os.path.join(VD, 'review.json'), 'w'), indent=1)
md = ['# Visual differentiation alternatives (owner review only)', '', 'Nothing here is bundled, swapped or approved. Generated by `scripts/variant_review.py`. Gates are the same rules the live candidates passed. Metrics are against every OTHER game\'s current scene or cover: mean-colour distance (the audit flags < 6), dominant colours shared (of 4) and layout-structure distance (of 240; low = similar). "Flagged" counts how many other games sit under the flag line.', '',
      '| Alternative | Game | Replaces / beside | Made by | Gates | Nearest before (distance, shared, structure) | Nearest after | Flagged pairs before -> after |', '|---|---|---|---|---|---|---|---|']
for r in rows:
    b, a = r['before'], r['after']
    md.append(f"| `{r['alternative']}` | {r['game']} | `{r['current']}` | {r['made_by']} | {r['gates']} | {b['game']} ({b['mean_colour_distance']}, {b['shared_colours']}/4, {b['structure_distance']}) | {a['game']} ({a['mean_colour_distance']}, {a['shared_colours']}/4, {a['structure_distance']}) | {b['flagged']} -> {a['flagged']} |")
open(os.path.join(VD, 'REVIEW.md'), 'w').write('\n'.join(md) + '\n')
print(f'Variant review: {len(rows)} alternatives, ' + ', '.join(f"{r['alternative']} {r['before']['flagged']}->{r['after']['flagged']}" for r in rows) + ('; all pass the scene/cover gates' if not FAILS else f'; {len(FAILS)} gate failures'))

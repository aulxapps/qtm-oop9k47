#!/usr/bin/env python3
"""Final art choices for the owner: every bundled art file of the 63 premium games plus the approved baseline, as
contact-sheet pages (one row per game, characters first) and a decision CSV with sha256 and an empty decision column.
Approved files are outlined green and labelled APPROVED; everything else is a CANDIDATE awaiting the owner. Nothing
is approved, moved or overwritten by this script. Output: art/handoff/final_choices/*.png + final_choices.csv
Usage: python3 scripts/final_choices_sheet.py"""
import csv, hashlib, json, os, collections
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
OUT = R('art/handoff/final_choices'); os.makedirs(OUT, exist_ok=True)
rows = list(csv.DictReader(open(R('art/handoff/pending_art.csv'), encoding='utf-8')))
approved = json.load(open(R('art/approved_baseline.json')))
appr_names = {os.path.basename(p) for p in approved}
games = json.load(open(R('art/manifest.json')))['games']
by_game = collections.OrderedDict((g, []) for g in sorted(games, key=lambda g: (games[g]['world'], g)))
for r in rows:
    for g in r['games'].replace(';', ' ').split():
        g = g.strip()
        if g in by_game: by_game[g].append(r)
INDEX = {}
for d, _, fs in os.walk(R('PoopMachine/Art')):
    for f in sorted(fs):
        if f.endswith(('.png', '.jpg')): INDEX.setdefault(f.rsplit('.', 1)[0], os.path.join(d, f))
def path(r):
    stem = r['file'].rsplit('.', 1)[0]
    if stem in INDEX: return INDEX[stem]
    parts = sorted(k for k in INDEX if k.startswith(stem + '_'))   # a vehicle drawn in layers: show its paint layer
    return INDEX[parts[0]] if parts else R(os.path.join('PoopMachine', r['bundled_as'], r['file']))
def font(n):
    for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if os.path.exists(f): return ImageFont.truetype(f, n)
    return ImageFont.load_default()
F, FS, FT = font(22), font(13), font(30)
TH, PAD, PER_ROW, ROWS_PER_PAGE = 112, 8, 16, 6
CREAM, INK, GREEN, GREY = (252, 249, 240), (88, 70, 140), (60, 170, 110), (170, 170, 185)

out_csv = csv.writer(open(os.path.join(OUT, 'final_choices.csv'), 'w', newline='', encoding='utf-8'))
out_csv.writerow(['game', 'world', 'file', 'status', 'character', 'kind', 'sha256', 'description', 'decision (keep / redo / alternate)', 'notes'])
blocks = []  # (game, world, [(img, label, approved)])
missing = []
for g, items in by_game.items():
    items = sorted(items, key=lambda r: (r['character'] != 'yes', r['kind'] != 'cover', r['file']))
    cells = []
    for r in items:
        p = path(r)
        if not os.path.exists(p): missing.append(r['file']); continue
        sha = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        st = 'APPROVED' if r['file'] in appr_names or r['status'] == 'approved' else 'CANDIDATE'
        out_csv.writerow([g, games[g]['world'], r['file'], st, r['character'], r['kind'], sha, r['description'], '', ''])
        im = Image.open(p).convert('RGBA'); im.thumbnail((TH, TH)); cells.append((im, r['file'].rsplit('.', 1)[0], st == 'APPROVED'))
    blocks.append((g, games[g]['world'], cells))

def lines_for(cells): return max(1, -(-len(cells) // PER_ROW))
pages, cur, used = [], [], 0
for b in blocks:
    n = lines_for(b[2])
    if cur and used + n > ROWS_PER_PAGE: pages.append(cur); cur, used = [], 0
    cur.append(b); used += n
if cur: pages.append(cur)
W = PAD + PER_ROW * (TH + PAD) + 210
for i, page in enumerate(pages, 1):
    H = 70 + sum(30 + lines_for(c) * (TH + 22 + PAD) for _, _, c in page) + PAD
    sheet = Image.new('RGB', (W, H), CREAM); d = ImageDraw.Draw(sheet)
    d.text((PAD, 14), f'OOPSY final art choices — page {i}/{len(pages)}   (green = APPROVED, grey = CANDIDATE awaiting owner)', fill=INK, font=FT)
    y = 70
    for g, world, cells in page:
        d.text((PAD, y), f'{g}  ·  {world.upper()}  ·  {len(cells)} files', fill=INK, font=F); y += 30
        for k, (im, label, ok) in enumerate(cells):
            x = PAD + (k % PER_ROW) * (TH + PAD); yy = y + (k // PER_ROW) * (TH + 22 + PAD)
            d.rectangle([x - 2, yy - 2, x + TH + 1, yy + TH + 1], outline=GREEN if ok else GREY, width=4 if ok else 1)
            sheet.paste(im, (x + (TH - im.width) // 2, yy + (TH - im.height) // 2), im)
            d.text((x, yy + TH + 3), label[:17], fill=INK, font=FS)
        y += lines_for(cells) * (TH + 22 + PAD)
    sheet.convert('P', palette=Image.ADAPTIVE, colors=255).save(os.path.join(OUT, f'final_choices_{i:02d}.png'), optimize=True)
# the approved baseline on its own page (all variants), so it is easy to see what is already locked
ap = [p for p in approved if p.endswith('.png') and os.path.exists(R(p))]
cols = 10; Hh = 70 + -(-len(ap) // cols) * (TH + 30)
sheet = Image.new('RGB', (PAD + cols * (TH + 40), Hh), CREAM); d = ImageDraw.Draw(sheet)
d.text((PAD, 14), f'Approved baseline — {len(ap)} files (locked; hashes in art/approved_baseline.json)', fill=INK, font=FT)
for k, p in enumerate(ap):
    im = Image.open(R(p)).convert('RGBA'); im.thumbnail((TH, TH)); x = PAD + (k % cols) * (TH + 40); y = 70 + (k // cols) * (TH + 30)
    d.rectangle([x - 2, y - 2, x + TH + 1, y + TH + 1], outline=GREEN, width=4); sheet.paste(im, (x, y), im)
    d.text((x, y + TH + 3), os.path.basename(p)[:18], fill=INK, font=FS)
sheet.save(os.path.join(OUT, 'final_choices_00_approved.png'), optimize=True)
total = sum(len(c) for _, _, c in blocks)
print(f'Final choices: {len(blocks)} games, {total} files on {len(pages)} pages + approved page ({len(ap)}); missing {len(missing)}')
if missing: print('MISSING', missing[:20])

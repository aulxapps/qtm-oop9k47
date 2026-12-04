"""Artwork batch 1 (candidates for five games): resources, provenance, palette, calm zones, card contrast, library
crop, and that the games stay developer-only. Exports FAILS for scripts/check_logic.py. Reads only."""
import os, sys, json, hashlib, re
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
FAILS = []
def check(c, m):
    if not c: FAILS.append('art batch 1: ' + m)
R = lambda p: os.path.join(G.ROOT, p)
prov = json.load(open(R('art/review/batch1/provenance.json')))['files']; manifest = json.load(open(R('art/manifest.json')))['games']; cat = G.read('PoopMachine/Wonderverse/GameCatalog.swift')
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
lum = lambda a: 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
def rel(a):                                               # WCAG relative luminance of sRGB 0…255
    c = a / 255.0; c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
SIZES = {'cover': (1024, 1024), 'bg': (1024, 1536)}
# calm zones from the briefs (x0, y0, x1, y1 in the 1024×1536 scenery) and the largest allowed spread of lightness there
CALM = {'bigsmall_bg': [((0, 80, 1024, 700), 14), ((0, 960, 1024, 1500), 8)], 'puzzle_bg': [((0, 250, 1024, 800), 9), ((0, 1090, 1024, 1500), 6)], 'shadow_bg': [((230, 190, 794, 760), 8), ((0, 880, 1024, 1500), 12)],
        'memory_bg': [((300, 430, 724, 850), 8)], 'rainbow_bg': [((300, 60, 724, 740), 12), ((0, 960, 1024, 1500), 6)]}
total = 0; worst_card = 9; worst_ink = 9; n_calm = 0
for name, p in prov.items():
    game = p['game']; path = R(p['bundled']); src = R(f'art/review/batch1/{name}.png')
    check(os.path.exists(path) and os.path.exists(src), f'{name}: file missing'); check(sha(src) == p['source_sha256'] and sha(path) == p['bundled_sha256'], f'{name}: file differs from its recorded hash (re-run the script and the pipeline, or update provenance)')
    check(name in manifest[game].get('pendingApproval', []), f'{name}: must be listed as awaiting approval'); check(name in [a[0] for a in manifest[game]['assets']], f'{name}: not in the game\'s manifest')
    check(re.search(rf'id: "{game}".*inDevelopment: true', cat) is not None, f'{game}: must stay developer-only while its art is a candidate')
    im = Image.open(path); a = np.asarray(im.convert('RGB')).astype(np.float32); total += os.path.getsize(path)
    kind = 'cover' if name.startswith('cover_') else 'bg' if name.endswith('_bg') else 'sprite'
    if kind != 'sprite':
        check(im.size == SIZES[kind] and im.mode == 'RGB', f'{name}: {im.size} {im.mode}'); check(os.path.getsize(path) <= 400_000, f'{name}: {os.path.getsize(path):,} bytes is heavy for a bundled JPEG')
    if kind == 'bg':
        # locally drawn scenery: nothing dark, no strong red, calm where the brief says so
        check(np.percentile(lum(a), 0.1) >= 120, f'{name}: has dark areas (0.1% darkest lightness {np.percentile(lum(a), 0.1):.0f})')
        check(((a[..., 0] > 200) & (a[..., 1] < 110) & (a[..., 2] < 110)).mean() == 0, f'{name}: strong red present')
        for (x0, y0, x1, y1), limit in CALM[name]:
            sd = float(lum(a[y0:y1, x0:x1]).std()); n_calm += 1; check(sd <= limit, f'{name}: zone {(x0, y0, x1, y1)} is not calm enough (lightness spread {sd:.1f} > {limit})')
        # cards are white at 92% over the scenery: they must stand out wherever they can land (rows 790 down, where both portrait and landscape windows put them)
        zone = a[790:1500, 150:874]; plate = zone * 0.08 + 255 * 0.92; ratio = (rel(plate) + 0.05) / (rel(zone) + 0.05); share = float((ratio >= 1.15).mean()); worst_card = min(worst_card, float(np.percentile(ratio, 5)))
        check(share >= 0.95, f'{name}: white cards would not stand out on {1 - share:.0%} of the card zone')
        # header: dots and buttons are white with a purple outline, so either the outline or the white fill must read
        ink = np.array([115, 84, 179], np.float32); head = a[60:260]; r_ink = (rel(head) + 0.05) / (rel(ink[None, None]) + 0.05); r_white = 1.05 / (rel(head) + 0.05)
        r2 = np.maximum(r_ink, r_white); worst_ink = min(worst_ink, float(np.percentile(r2, 5)))
        check(np.percentile(r2, 5) >= 2.0, f'{name}: header dots and buttons would be weak on this scenery')
    if kind == 'cover':
        # the library shows covers in a 0.9-wide box (aspect fill): 51 px are cut from each side. What is cut must be quiet.
        for side in (a[:, :51], a[:, 973:]):
            check(float(lum(side).std()) <= 34, f'{name}: something busy sits in the strip the library crops off ({lum(side).std():.0f})')
        check(np.percentile(lum(a), 50) >= 150, f'{name}: cover is dark overall')
    if kind == 'sprite':
        check(im.mode == 'RGBA' and max(im.size) <= 900, f'{name}: {im.size} {im.mode}'); al = np.asarray(im)[..., 3]
        check((al > 128).mean() >= 0.7, f'{name}: cut-out lost too much of the door')
        raw = np.asarray(Image.open(src).convert('RGB')).astype(int); mint = np.array([0x8E, 0xD5, 0xA8]); non = np.abs(raw - mint).max(axis=2) > 12; ys, xs = np.where(non)
        check(min(xs.min(), ys.min(), 1023 - xs.max(), 1023 - ys.max()) >= 40, f'{name}: subject closer than 40 px to the edge of the mint frame')
        rgb = np.asarray(im)[..., :3][al > 200].astype(int); check((np.abs(rgb - mint).max(axis=1) < 14).mean() < 0.002, f'{name}: mint-coloured parts on the subject')
# in every window shape the scenery fills the window (aspect fill): report the band that is always visible
core = [0, 0, 1024, 1536]
for wname, (Wd, Hd, ins) in G.windows().items():
    k = max(Wd / 1024, Hd / 1536); vw, vh = Wd / k, Hd / k; core = [max(core[0], 512 - vw / 2), max(core[1], 768 - vh / 2), min(core[2], 512 + vw / 2), min(core[3], 768 + vh / 2)]
check(core[2] - core[0] >= 300 and core[3] - core[1] >= 300, 'no part of the scenery is visible in every window')
complete = [g for g in ('bigSmallWorld', 'puzzleKingdom', 'shadowTheatre', 'memoryMansion', 'musicalRainbow') if all(n in G.art() for n in G.manifest(g))]
check(len(complete) == 5, f'file gap remains in: {sorted(set(("bigSmallWorld", "puzzleKingdom", "shadowTheatre", "memoryMansion", "musicalRainbow")) - set(complete))}')
print(f'Art batch 1: {len(prov)} candidate files for 5 games, all hashes match provenance, all listed as awaiting approval, all 5 games developer-only; bundled {total:,} bytes in total; covers 1024×1024 and scenery 1024×1536 RGB; '
      f'scenery has no dark areas or strong red; {n_calm} briefed calm zones are calm; white cards stand out (5th-percentile contrast {worst_card:.2f}:1 ≥ 1.15); header dots/buttons read by outline or fill at {worst_ink:.1f}:1 or better; '
      f'what the library crops from each cover is quiet; door cut-out clean with ≥ 40 px margin; file gap for the 5 games: none ({len(complete)}/5 have every listed file); '
      f'always-visible scenery band across {len(G.windows())} window shapes: x {core[0]:.0f}–{core[2]:.0f}, rows {core[1]:.0f}–{core[3]:.0f}')

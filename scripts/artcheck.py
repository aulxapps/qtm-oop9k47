"""Shared checks for locally drawn artwork batches (candidates): provenance hashes, pending status, developer-only
gates, sizes, palette, calm zones, card and header contrast, library crop, clean cut-outs. Reads only."""
import os, sys, json, hashlib, re
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
lum = lambda a: 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
def rel(a):                                               # WCAG relative luminance of sRGB 0…255
    c = a / 255.0; c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
SIZES = {'cover': (1024, 1024), 'bg': (1024, 1536)}; MINT = np.array([0x8E, 0xD5, 0xA8])
def run(batch, calm, complete_games=(), min_fill=0.7, min_overlap=0.95):
    """Returns (FAILS, evidence line). calm: {scenery name: [((x0, y0, x1, y1), largest lightness spread)]}."""
    FAILS = []
    def check(c, m):
        if not c: FAILS.append(f'art {batch}: ' + m)
    R = lambda p: os.path.join(G.ROOT, p); sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    prov = json.load(open(R(f'art/review/{batch}/provenance.json')))['files']
    BASE = json.load(open(R('art/approved_baseline.json')))
    sup = json.load(open(R('art/review/superseded.json')))['files'] if os.path.exists(R('art/review/superseded.json')) else {}
    prov = {n: p for n, p in prov.items() if n not in sup or sup[n]['now_batch'] == batch}      # a superseded candidate is checked in its new batch only (old record kept for rollback)
    manifest = json.load(open(R('art/manifest.json')))['games']; cat = G.read('PoopMachine/Wonderverse/GameCatalog.swift')
    total = 0; worst_card = worst_ink = 9.0; n_calm = n_cut = 0; games = sorted({p['game'] for p in prov.values()})
    for name, p in prov.items():
        game = p['game']; path = R(p['bundled']); src = R(f'art/review/{batch}/{name}.png')
        check(os.path.exists(path) and os.path.exists(src), f'{name}: file missing')
        if not (os.path.exists(path) and os.path.exists(src)): continue
        check(sha(src) == p['source_sha256'] and sha(path) == p['bundled_sha256'], f'{name}: file differs from its recorded hash (re-run the script and the pipeline, or update provenance)')
        approved = p['bundled'] in BASE                    # owner-approved (art/approved_baseline.json, hash-locked)
        if approved: check(BASE[p['bundled']] == sha(path), f'{name}: approved file changed')
        else: check(name in manifest[game].get('pendingApproval', []), f'{name}: must be listed as awaiting approval')
        check(name in [a[0] for a in manifest[game]['assets']], f'{name}: not in the game\'s manifest')
        if not approved: check(re.search(rf'id: "{game}".*inDevelopment: true', cat) is not None, f'{game}: must stay developer-only while its art is a candidate')
        im = Image.open(path); a = np.asarray(im.convert('RGB')).astype(np.float32); total += os.path.getsize(path)
        kind = 'cover' if name.startswith('cover_') else 'bg' if name.endswith('_bg') else 'sprite'
        if kind != 'sprite':
            check(im.size == SIZES[kind] and im.mode == 'RGB', f'{name}: {im.size} {im.mode}'); check(os.path.getsize(path) <= 400_000, f'{name}: {os.path.getsize(path):,} bytes is heavy for a bundled JPEG')
        if kind == 'bg':
            # locally drawn scenery: nothing dark, no strong red, calm where the brief says so
            check(np.percentile(lum(a), 0.1) >= 120, f'{name}: has dark areas (0.1% darkest lightness {np.percentile(lum(a), 0.1):.0f})')
            check(((a[..., 0] > 200) & (a[..., 1] < 110) & (a[..., 2] < 110)).mean() == 0, f'{name}: strong red present')
            for (x0, y0, x1, y1), limit in calm.get(name, []):
                sd = float(lum(a[y0:y1, x0:x1]).std()); n_calm += 1; check(sd <= limit, f'{name}: zone {(x0, y0, x1, y1)} is not calm enough (lightness spread {sd:.1f} > {limit})')
            # cards are white at 92% over the scenery: they must stand out wherever they can land (rows 790 down, where both portrait and landscape windows put them)
            zone = a[790:1500, 150:874]; plate = zone * 0.08 + 255 * 0.92; ratio = (rel(plate) + 0.05) / (rel(zone) + 0.05); share = float((ratio >= 1.15).mean()); worst_card = min(worst_card, float(np.percentile(ratio, 5)))
            check(share >= 0.95, f'{name}: white cards would not stand out on {1 - share:.0%} of the card zone')
            # header: dots and buttons are white with a purple outline, so either the outline or the white fill must read
            ink = np.array([115, 84, 179], np.float32); head = a[60:260]; r2 = np.maximum((rel(head) + 0.05) / (rel(ink[None, None]) + 0.05), 1.05 / (rel(head) + 0.05)); worst_ink = min(worst_ink, float(np.percentile(r2, 5)))
            check(np.percentile(r2, 5) >= 2.0, f'{name}: header dots and buttons would be weak on this scenery')
        if kind == 'cover':
            # the library shows covers in a 0.9-wide box (aspect fill): 51 px are cut from each side. What is cut must be quiet.
            for side in (a[:, :51], a[:, 973:]): check(float(lum(side).std()) <= 34, f'{name}: something busy sits in the strip the library crops off ({lum(side).std():.0f})')
            check(np.percentile(lum(a), 50) >= 150, f'{name}: cover is dark overall')
        if kind == 'sprite':
            n_cut += 1; check(im.mode == 'RGBA' and max(im.size) <= 900, f'{name}: {im.size} {im.mode}'); al = np.asarray(im)[..., 3]
            check((al > 128).mean() >= min_fill, f'{name}: cut-out kept only {(al > 128).mean():.0%} of its box')
            raw = np.asarray(Image.open(src).convert('RGB')).astype(int); check(raw.shape[:2] == (1024, 1024), f'{name}: source must be 1024×1024 on mint'); non = np.abs(raw - MINT).max(axis=2) > 12; ys, xs = np.where(non)
            check(np.abs(raw[:4].reshape(-1, 3) - MINT).max() <= 4, f'{name}: backdrop is not the flat mint'); check(min(xs.min(), ys.min(), 1023 - xs.max(), 1023 - ys.max()) >= 40, f'{name}: subject closer than 40 px to the edge of the mint frame')
            rgb = np.asarray(im)[..., :3][al > 200].astype(int); check((np.abs(rgb - MINT).max(axis=1) < 10).mean() < 0.004, f'{name}: mint-coloured parts on the subject ({(np.abs(rgb - MINT).max(axis=1) < 10).mean():.1%})')
            # the cut-out must be the drawn subject, not a holed one: its outline is compared with the non-mint part of the source
            want = Image.fromarray((non[ys.min():ys.max() + 1, xs.min():xs.max() + 1] * 255).astype(np.uint8)).resize(im.size, Image.LANCZOS); wa = np.asarray(want) > 128; got = al > 128
            iou = (wa & got).sum() / max(1, (wa | got).sum()); check(iou >= min_overlap, f'{name}: cut-out differs from the drawn subject (overlap {iou:.0%})')
    core = [0, 0, 1024, 1536]
    for wname, (Wd, Hd, ins) in G.windows().items():
        k = max(Wd / 1024, Hd / 1536); vw, vh = Wd / k, Hd / k; core = [max(core[0], 512 - vw / 2), max(core[1], 768 - vh / 2), min(core[2], 512 + vw / 2), min(core[3], 768 + vh / 2)]
    done = [g for g in complete_games if all(n in G.art() for n in G.manifest(g))]
    check(len(done) == len(complete_games), f'file gap remains in: {sorted(set(complete_games) - set(done))}')
    gaps = {g: sorted(n for n in G.manifest(g) if n not in G.art()) for g in games}
    line = (f'{len(prov)} candidate files for {len(games)} games, all hashes match provenance, all listed as awaiting approval, all {len(games)} games developer-only; bundled {total:,} bytes in total; covers 1024×1024 and scenery 1024×1536 RGB; '
            f'scenery has no dark areas or strong red; {n_calm} briefed calm zones are calm; white cards stand out (5th-percentile contrast {worst_card:.2f}:1 ≥ 1.15); header dots/buttons read by outline or fill at {worst_ink:.1f}:1 or better; '
            f'what the library crops from each cover is quiet; {n_cut} cut-outs clean (flat mint, ≥ 40 px margin, nothing holed); remaining file gaps: ' + ('; '.join(f'{g}: {", ".join(v) if v else "none"}' for g, v in gaps.items()))
            + f'; always-visible scenery band across {len(G.windows())} window shapes: x {core[0]:.0f}–{core[2]:.0f}, rows {core[1]:.0f}–{core[3]:.0f}')
    return FAILS, line

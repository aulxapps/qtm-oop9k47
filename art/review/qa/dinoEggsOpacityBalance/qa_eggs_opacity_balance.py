#!/usr/bin/env python3
"""Offline QA for the opaque-shell, size-balanced Dinosaur Nursery egg candidates and their regenerated wobble groups.

Compares the new stills (art/review/proposals/dino_eggs_opacity_balance/stills) with the exact a225b62 sources, checks
the regenerated wobble groups (…/wobble/<egg>/), runs the unchanged checker scripts/check_flagship_candidates.py from
commit 8a38a65 (read-only, with its own CSV) wherever it applies, and renders before/after composites in the 14 adaptive
windows of scripts/check_carwash_layout.py. Offline image/static QA only: no build, simulator, XCTest or device.
Writes results.json, qa_output.txt (stdout), before_after_contact.jpg, layouts_before_after_1/2.jpg and wobble_contact.jpg.
Usage: python3 qa_eggs_opacity_balance.py <repo> <out_dir>"""
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_erosion, binary_dilation, distance_transform_edt, laplace

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(out, exist_ok=True)
EGGS = ['spotty', 'stripy', 'dotty']
SRC, CHECKER, BASE = 'a225b62', '8a38a65', '49326ac'
P = os.path.join(repo, 'art/review/proposals/dino_eggs_opacity_balance')
W, H, M = 640, 820, 24
lum = lambda p: 0.2126 * p[..., 0] + 0.7152 * p[..., 1] + 0.0722 * p[..., 2]
sha = lambda b: hashlib.sha256(b).hexdigest()
git = lambda *a: subprocess.check_output(['git', '-C', repo, *a])
R = {'scope': 'offline static/image QA only; no build, simulator, XCTest, device or native test', 'checks': {}}
FAILS = []


def check(name, ok, detail=None):
    R['checks'][name] = {'pass': bool(ok), **({'detail': detail} if detail is not None else {})}
    if not ok: FAILS.append(name)
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f'  {detail}' if detail is not None else ''))


def arr(b): return np.asarray(Image.open(io.BytesIO(b)).convert('RGBA'))


def box(a):
    ys, xs = np.nonzero(a[..., 3] > 8); return int(xs.min()), int(ys.min()), int(xs.max() + 1), int(ys.max() + 1)


def shell_interior(a):
    """the egg body: alpha >= 240, eroded 3 px (away from the outline ramp)"""
    return binary_erosion(a[..., 3] >= 240, iterations=3)


def edge_stats(a):
    a = a.astype(float); al = a[..., 3]; rgb = a[..., :3]
    op = rgb[al >= 217]; edge = (al > 8) & (al < 153)
    fr = float((lum(rgb[edge]) < lum(op).min() - 5).mean() * 100)
    _, idx = distance_transform_edt(al < 240, return_indices=True)
    rel = float(np.median(lum(rgb[edge]) - lum(rgb[idx[0], idx[1]])[edge]))
    return fr, rel, int(rgb[al == 0].max(initial=0))


def hist(a):
    op = a[..., 3] >= 240
    return np.histogramdd(a[op][:, :3] // 32, bins=(8, 8, 8), range=((0, 8),) * 3)[0].ravel() / op.sum()


def detail(a):
    m = binary_erosion(a[..., 3] >= 240, iterations=4); L = laplace(lum(a.astype(float))); return float(L[m].var())


# ---- checker (unchanged, read-only) ----
tmp = tempfile.mkdtemp(prefix='eggob_'); croot = os.path.join(tmp, 'checker')
for p in ('scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'art/approved_baseline.json'):
    os.makedirs(os.path.dirname(os.path.join(croot, p)), exist_ok=True); open(os.path.join(croot, p), 'wb').write(git('show', f'{CHECKER}:{p}'))
spec = importlib.util.spec_from_file_location('cfc', os.path.join(croot, 'scripts/check_flagship_candidates.py'))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
R['checker'] = {'commit': git('rev-parse', CHECKER).decode().strip(), 'sha256': sha(git('show', f'{CHECKER}:scripts/check_flagship_candidates.py')),
                'csv_identical_to_base': git('show', f'{CHECKER}:art/handoff/flagship_assets.csv') == git('show', f'{BASE}:art/handoff/flagship_assets.csv')}

# ---- A. stills: before vs after ----
before = {e: git('show', f'{SRC}:art/review/flagships/dinoNursery/dino_egg_{e}.png') for e in EGGS}
after = {e: open(os.path.join(P, 'stills', f'dino_egg_{e}.png'), 'rb').read() for e in EGGS}
B = {e: arr(b) for e, b in before.items()}; A_ = {e: arr(b) for e, b in after.items()}
rs = C.run(os.path.join(P, 'stills'), 'dinoNursery')
R['checker']['stills'] = {'pass': rs['ok'], 'fail': rs['fails']}
check('checker 8a38a65 on the new stills folder: 3 pass, 0 fail', len(rs['ok']) == 3 and not rs['fails'] and R['checker']['csv_identical_to_base'],
      f"{len(rs['ok'])} pass, {len(rs['fails'])} fail")
man = json.load(open(os.path.join(P, 'stills', 'manifest.json')))
src_man = {e['file']: e['sha256'] for e in json.loads(git('show', f'{SRC}:art/review/flagships/dinoNursery/manifest.json'))['files']}
check('stills: SHA-256 manifest matches; sources are the exact a225b62 stills recorded in its manifest',
      [f['sha256'] for f in man['files']] == [sha(after[e]) for e in EGGS] and all(src_man[f'dino_egg_{e}.png'] == sha(before[e]) for e in EGGS))
st = {}
for e in EGGS:
    b, a = B[e], A_[e]
    bb, ab = box(b), box(a)
    sib, sia = shell_interior(b), shell_interior(a)
    ring_b = (b[..., 3] > 0) & (b[..., 3] < 240); ring_a = (a[..., 3] > 0) & (a[..., 3] < 240)
    fb, rb, _ = edge_stats(b); fa, ra, ca = edge_stats(a)
    st[e] = {'size_mode': Image.open(io.BytesIO(after[e])).size == (W, H) and Image.open(io.BytesIO(after[e])).mode == 'RGBA',
             'margin_band_alpha_max': int(max(a[:M, :, 3].max(), a[-M:, :, 3].max(), a[:, :M, 3].max(), a[:, -M:, 3].max())),
             'box_before': bb, 'box_after': ab, 'content_before': [bb[2] - bb[0], bb[3] - bb[1]], 'content_after': [ab[2] - ab[0], ab[3] - ab[1]],
             'aspect_before': round((bb[2] - bb[0]) / (bb[3] - bb[1]), 4), 'aspect_after': round((ab[2] - ab[0]) / (ab[3] - ab[1]), 4),
             'bottom_row_after': ab[3] - 1, 'centre_x_after': (ab[0] + ab[2]) / 2,
             'shell_alpha255_pct_before': round(float((b[..., 3][sib] == 255).mean() * 100), 2),
             'shell_alpha255_pct_after': round(float((a[..., 3][sia] == 255).mean() * 100), 2),
             'shell_alpha_before_range': [int(b[..., 3][sib].min()), int(b[..., 3][sib].max())],
             'outline_partial_px_before': int(ring_b.sum()), 'outline_partial_px_after': int(ring_a.sum()),
             'fringe_pct_before': round(fb, 2), 'fringe_pct_after': round(fa, 2), 'edge_rel_before': round(rb, 1), 'edge_rel_after': round(ra, 1),
             'clear_px_colour_after': ca,
             'rgb_identical_where_visible': bool(np.array_equal(b[..., :3][b[..., 3] > 0], a[..., :3][b[..., 3] > 0])) if e != 'stripy' else None,
             'alpha_changed_only_where_source_ge_240': bool(np.all((b[..., 3] == a[..., 3]) | (b[..., 3] >= 240))) if e != 'stripy' else None,
             'palette_distance_to_source': round(0.5 * float(np.abs(hist(a) - hist(b)).sum()), 3),
             'detail_ratio_to_source': round(detail(a) / detail(b), 3)}
R['stills'] = st
check('640x820 RGBA, 24 px band fully clear (alpha 0), bottom on the 24 px line (row 795), centred within 3 %',
      all(v['size_mode'] and v['margin_band_alpha_max'] == 0 and v['bottom_row_after'] == H - 1 - M and abs(v['centre_x_after'] - W / 2) <= 0.03 * W for v in st.values()),
      {e: (v['box_after'], v['margin_band_alpha_max']) for e, v in st.items()})
check('shells solid: 100 % of each shell interior is alpha 255 (was 0 %); outline keeps an antialiased ramp',
      all(v['shell_alpha255_pct_after'] == 100 and v['outline_partial_px_after'] > 0 for v in st.values()),
      {e: (v['shell_alpha255_pct_before'], v['shell_alpha255_pct_after'], v['outline_partial_px_before'], v['outline_partial_px_after']) for e, v in st.items()})
check('spotty/dotty: RGB byte-identical wherever visible, alpha changed only where the source was >= 240 (pastel shading and patterns untouched)',
      all(st[e]['rgb_identical_where_visible'] and st[e]['alpha_changed_only_where_source_ge_240'] for e in ('spotty', 'dotty')))
check('stripy proportions kept (content aspect within 0.5 %), colours kept (palette distance < 0.03)',
      abs(st['stripy']['aspect_after'] / st['stripy']['aspect_before'] - 1) < 0.005 and st['stripy']['palette_distance_to_source'] < 0.03,
      (st['stripy']['aspect_before'], st['stripy']['aspect_after'], st['stripy']['palette_distance_to_source'], st['stripy']['detail_ratio_to_source']))
hb = [st[e]['content_before'][1] for e in EGGS]; ha = [st[e]['content_after'][1] for e in EGGS]
wb = [st[e]['content_before'][0] for e in EGGS]; wa = [st[e]['content_after'][0] for e in EGGS]
R['size_balance'] = {'heights_before': dict(zip(EGGS, hb)), 'heights_after': dict(zip(EGGS, ha)), 'widths_before': dict(zip(EGGS, wb)), 'widths_after': dict(zip(EGGS, wa)),
                     'height_spread_before_pct': round((max(hb) / min(hb) - 1) * 100, 1), 'height_spread_after_pct': round((max(ha) / min(ha) - 1) * 100, 1),
                     'stripy_scale': round(ha[1] / hb[1], 4)}
check('size balance: the tallest-to-shortest content height spread is within 3 % (was ' + f"{R['size_balance']['height_spread_before_pct']} %)",
      R['size_balance']['height_spread_after_pct'] <= 3.0, R['size_balance'])
check('straight alpha: no new fringe, colourless clear pixels, edges no darker than the source (3-level tolerance)',
      all(v['fringe_pct_after'] <= max(1.0, v['fringe_pct_before'] + 0.2) and v['clear_px_colour_after'] == 0 and v['edge_rel_after'] >= v['edge_rel_before'] - 3 for v in st.values()),
      {e: (v['fringe_pct_before'], v['fringe_pct_after'], v['edge_rel_before'], v['edge_rel_after']) for e, v in st.items()})

# ---- B. wobble groups ----
wob = {}
for e in EGGS:
    d = os.path.join(P, 'wobble', e)
    r = C.run(d, 'dinoNursery')
    names = sorted(os.listdir(d))
    m = json.load(open(os.path.join(d, 'manifest.json')))
    bs = [open(os.path.join(d, f'dino_egg_wobble_{i:02d}.png'), 'rb').read() for i in range(6)]
    fr = [arr(b) for b in bs]
    rows = []
    for a in fr:
        al = a[..., 3] > 8; ys, xs = np.nonzero(al); bot = ys.max(); base = np.nonzero(al[bot - 20:bot + 1].any(axis=0))[0]
        rows.append((int(bot), float((base.min() + base.max()) / 2)))
    es = [edge_stats(a) for a in fr]
    def step(i, j):
        mm = (fr[i][..., 3] >= 240) & (fr[j][..., 3] >= 240)
        return float(np.abs(fr[i].astype(int) - fr[j].astype(int))[..., :3][mm].mean())
    steps = [step(i, i + 1) for i in range(5)]; seam = step(5, 0)
    wob[e] = {'checker': {'pass': len(r['ok']), 'fail': r['fails']},
              'exact_files': names == sorted([f'dino_egg_wobble_{i:02d}.png' for i in range(6)] + ['manifest.json']),
              'hashes_match_manifest': [f['sha256'] for f in m['files']] == [sha(b) for b in bs],
              'frame00_is_new_still': bs[0] == after[e],
              'margin_band_alpha_max': int(max(max(a[:M, :, 3].max(), a[-M:, :, 3].max(), a[:, :M, 3].max(), a[:, -M:, 3].max()) for a in fr)),
              'bottom_rows': [x[0] for x in rows], 'base_centre_x': [round(x[1], 1) for x in rows],
              'shell_alpha255_pct': [round(float((a[..., 3][shell_interior(a)] == 255).mean() * 100), 2) for a in fr],
              'fringe_pct': [round(x[0], 2) for x in es], 'edge_rel': [round(x[1], 1) for x in es], 'clear_px_colour_max': max(x[2] for x in es),
              'distinct_frames': len({a.tobytes() for a in fr}), 'steps': [round(x, 2) for x in steps], 'seam_05_to_00': round(seam, 2),
              'palette_distance': [round(0.5 * float(np.abs(hist(a) - hist(A_[e])).sum()), 3) for a in fr]}
R['wobble'] = wob
check('checker 8a38a65 on each regenerated wobble subfolder: 6 pass, 0 fail',
      all(v['checker']['pass'] == 6 and not v['checker']['fail'] for v in wob.values()), {e: v['checker']['pass'] for e, v in wob.items()})
check('wobble groups: exactly dino_egg_wobble_00..05 + manifest, hashes match, frame 00 byte-identical to the new still (continuity)',
      all(v['exact_files'] and v['hashes_match_manifest'] and v['frame00_is_new_still'] for v in wob.values()))
check('wobble frames: 24 px band fully clear; base steady (bottom within 3 px, centre within 2 px); shells 100 % solid in every frame',
      all(v['margin_band_alpha_max'] == 0 and max(v['bottom_rows']) - min(v['bottom_rows']) <= 3 and max(v['base_centre_x']) - min(v['base_centre_x']) <= 2
          and min(v['shell_alpha255_pct']) == 100 for v in wob.values()),
      {e: (v['bottom_rows'], v['base_centre_x'], min(v['shell_alpha255_pct'])) for e, v in wob.items()})
check('wobble alpha/loop: no new fringe, colourless clear pixels, edges within 3 levels of the still; 6 unique frames; 05->00 inside the step range; palette < 0.05',
      all(max(v['fringe_pct'][1:]) <= max(1.0, v['fringe_pct'][0] + 0.2) and v['clear_px_colour_max'] == 0 and min(v['edge_rel']) >= v['edge_rel'][0] - 3
          and v['distinct_frames'] == 6 and v['seam_05_to_00'] <= max(v['steps']) and max(v['palette_distance']) < 0.05 for v in wob.values()),
      {e: (v['steps'], v['seam_05_to_00']) for e, v in wob.items()})
# naming limitation (unchanged checker): per-egg names in one folder are not in the CSV
d = os.path.join(tmp, 'collide'); os.mkdir(d)
for e in EGGS:
    for i in range(6): shutil.copy(os.path.join(P, 'wobble', e, f'dino_egg_wobble_{i:02d}.png'), os.path.join(d, f'dino_egg_{e}_wobble_{i:02d}.png'))
rr = C.run(d, 'dinoNursery'); nic = [f for f in rr['fails'] if 'not in flagship_assets.csv' in f]
R['naming_limitation'] = {'csv': 'dino_egg_wobble_00..05 (6 f per egg): one shared clip name; the checker validates one egg per folder',
                          'proposed_names_in_one_folder': {'pass': len(rr['ok']), 'not_in_csv': len(nic)}}
check('naming limitation (reported, not changed): the 18 proposed per-egg names are rejected as not in the CSV', len(rr['ok']) == 0 and len(nic) == 18,
      f"{len(rr['ok'])} pass, {len(nic)} rejected")

# ---- C. 14-window composites, before vs after ----
spec2 = importlib.util.spec_from_file_location('cwl', os.path.join(repo, 'scripts/check_carwash_layout.py'))
cwl = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(cwl)
bg = Image.open(io.BytesIO(git('show', f'{BASE}:PoopMachine/Art/Scenes/dinonursery_bg.jpg'))).convert('RGB')
EAR = Image.open(io.BytesIO(git('show', f'{BASE}:PoopMachine/Art/Objects/obj_egg.png'))).size; EAR = EAR[0] / EAR[1]
lay, shots = [], []
for name, (Wn, Hn, ins) in cwl.WINDOWS.items():
    L = cwl.compute(Wn, Hn, ins); sz = min(Wn, Hn) * 0.17
    ew, eh = sz * min(1.4, EAR), sz / max(1, EAR)
    slots = [(-Wn * 0.3 + k * sz * 1.1 - ew / 2, -Hn * 0.02 - eh / 2, -Wn * 0.3 + k * sz * 1.1 + ew / 2, -Hn * 0.02 + eh / 2) for k in range(3)]
    row = {'window': name, 'egg_sprite_pt': [round(ew, 1), round(eh, 1)]}
    for label, S in (('before', B), ('after', A_)):
        hts, rects = [], []
        for k, e in enumerate(EGGS):
            bx = box(S[e]); spr = slots[k]
            c = (spr[0] + bx[0] / W * ew, spr[3] - bx[3] / H * eh, spr[0] + bx[2] / W * ew, spr[3] - bx[1] / H * eh)
            rects.append(c); hts.append(c[3] - c[1])
        tub = (Wn * 0.12, -Hn * 0.43, Wn * 0.48, -Hn * 0.30)
        row[label] = {'egg_heights_pt': [round(h, 1) for h in hts], 'stripy_vs_mean_others_pct': round((hts[1] / ((hts[0] + hts[2]) / 2) - 1) * 100, 1),
                      'in_safe': all(cwl.inside(c, L['safe']) for c in rects), 'overlaps': any(cwl.inter(c, r_) for c in rects for r_ in (L['back'], tub))
                      or any(cwl.inter(rects[i], rects[j]) for i in range(3) for j in range(i + 1, 3))}
    lay.append(row)
    k_ = 0.5; Wi, Hi = int(Wn * k_), int(Hn * k_)
    s_ = max(Wi / bg.width, Hi / bg.height); bb = bg.resize((int(bg.width * s_) + 1, int(bg.height * s_) + 1))
    base = bb.crop(((bb.width - Wi) // 2, (bb.height - Hi) // 2, (bb.width - Wi) // 2 + Wi, (bb.height - Hi) // 2 + Hi)).convert('RGBA')
    pair = []
    for S in (B, A_):
        img = base.copy(); to = lambda x, y: (int((x + Wn / 2) * k_), int((Hn / 2 - y) * k_))
        for kk, e in enumerate(EGGS):
            spr = slots[kk]; (x0, y1), (x1, y0) = to(spr[0], spr[1]), to(spr[2], spr[3])
            img.alpha_composite(Image.fromarray(S[e], 'RGBA').resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
        dd = ImageDraw.Draw(img); (x0, y1), (x1, y0) = to(L['back'][0], L['back'][1]), to(L['back'][2], L['back'][3]); dd.rectangle((x0, y0, x1, y1), outline=(90, 140, 230, 255), width=2)
        pair.append(img.convert('RGB'))
    sh = Image.new('RGB', (pair[0].width * 2 + 6, pair[0].height), (255, 255, 255)); sh.paste(pair[0], (0, 0)); sh.paste(pair[1], (pair[0].width + 6, 0))
    shots.append(sh)
R['layouts'] = lay
check('14 adaptive windows, before and after: all eggs inside the safe area, clear of the back button, tub and each other',
      all(r_[s]['in_safe'] and not r_[s]['overlaps'] for r_ in lay for s in ('before', 'after')),
      f"stripy apparent height vs the mean of the other two: before {lay[0]['before']['stripy_vs_mean_others_pct']} %, after {lay[0]['after']['stripy_vs_mean_others_pct']} % (same in every window)")
for i in range(0, len(shots), 7):
    part = shots[i:i + 7]; hmax = max(s.height for s in part)
    sh = Image.new('RGB', (sum(s.width for s in part) + 16 * len(part), hmax), (255, 255, 255)); x = 0
    for s in part: sh.paste(s, (x, 0)); x += s.width + 16
    sh.save(os.path.join(out, f'layouts_before_after_{i // 7 + 1}.jpg'), quality=84)

# ---- contact sheets ----
tw, th, pad = 160, 205, 8
img = Image.new('RGB', (pad + 6 * (tw + pad), 18 + pad + 2 * (th + pad)), (255, 255, 255)); dr = ImageDraw.Draw(img)
for rr_, (bgc) in enumerate(((243, 239, 231), (52, 78, 120))):
    for j, (lab, e) in enumerate([(s, e) for e in EGGS for s in ('before', 'after')]):
        t = Image.new('RGBA', (tw, th), bgc + (255,)); t.alpha_composite(Image.fromarray((B if lab == 'before' else A_)[e], 'RGBA').resize((tw, th), Image.LANCZOS))
        img.paste(t.convert('RGB'), (pad + j * (tw + pad), 18 + pad + rr_ * (th + pad)))
        if rr_ == 0: dr.text((pad + j * (tw + pad) + 3, 3), f'{e} {lab}', fill=(60, 60, 60))
img.save(os.path.join(out, 'before_after_contact.jpg'), quality=88)
img = Image.new('RGB', (pad + 6 * (tw + pad), pad + 3 * (th + pad)), (243, 239, 231))
for r_, e in enumerate(EGGS):
    for i in range(6):
        t = Image.new('RGBA', (tw, th), (243, 239, 231, 255)); t.alpha_composite(Image.open(os.path.join(P, 'wobble', e, f'dino_egg_wobble_{i:02d}.png')).convert('RGBA').resize((tw, th), Image.LANCZOS))
        img.paste(t.convert('RGB'), (pad + i * (tw + pad), pad + r_ * (th + pad)))
img.save(os.path.join(out, 'wobble_contact.jpg'), quality=88)

R['result'] = 'pass' if not FAILS else 'CHECK'; R['failed_checks'] = FAILS
json.dump(R, open(os.path.join(out, 'results.json'), 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print('RESULT:', R['result'], f'({len(R["checks"]) - len(FAILS)}/{len(R["checks"])} checks pass)')

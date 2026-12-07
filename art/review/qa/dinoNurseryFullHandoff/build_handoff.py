#!/usr/bin/env python3
"""Dinosaur Nursery integration-readiness HANDOFF (documentation and offline evidence only; nothing is integrated).

Reads every file with `git show` from pinned commits (nothing is checked out, copied into production, merged or
changed), so the handoff is reproducible from any clone that has these commits:
  base     premium/wonderverse 49326ac (scene code, bundled stills, CSV, AssetManifest, art baseline)
  checker  claude/flagship-checker-clip-groups 8a38a65 (unchanged, read-only)
  eggs a225b62, nest f576884, tub 3a0bd82 (ChatGPT review branches), egg wobble edb03a1,
  baby clips dc28765 065f901 c4c7d58 046ed10 9eca9a9 e0efe07, consolidated baby QA 686dbdc.
Writes into <out>: inventory.json, inventory.csv (one row per file), decisions.json (gap/decision matrix),
contact_all_candidates.jpg, placement_14_windows_1.jpg / _2.jpg and build_output.txt (stdout).
Offline static/image evidence only: no build, simulator, XCTest, device or native test was run.
Usage: python3 build_handoff.py <repo> <out>"""
import csv
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(out, exist_ok=True)
BASE, CHECKER = '49326ac', '8a38a65'
REFS = {'premium/wonderverse': BASE, 'claude/flagship-checker-clip-groups': CHECKER,
        'chatgpt/dino-eggs-tier1': 'a225b62', 'chatgpt/dino-nest-tier1': 'f576884', 'chatgpt/dino-tub-tier1': '3a0bd82',
        'claude/dino-egg-wobble-candidate': 'edb03a1',
        'claude/dino-nursery-candidate-01': 'dc28765', 'claude/dino-nursery-candidate-02': '065f901',
        'claude/dino-nursery-candidate-03': 'c4c7d58', 'claude/dino-nursery-candidate-04': '046ed10',
        'claude/dino-nursery-candidate-05': '9eca9a9', 'claude/dino-nursery-candidate-06': 'e0efe07',
        'claude/dino-nursery-consolidated-qa': '686dbdc'}
BABY = {'baby_longneck_happy': 'dc28765', 'baby_longneck_eat': '065f901', 'baby_trex_happy': 'c4c7d58',
        'baby_trex_eat': '046ed10', 'baby_triceratops_happy': '9eca9a9', 'baby_triceratops_eat': 'e0efe07'}
EGGS = ['spotty', 'stripy', 'dotty']
sha = lambda b: hashlib.sha256(b).hexdigest()
J = lambda o: o.item() if hasattr(o, 'item') else str(o)     # numpy scalars -> plain JSON values


def git(*a):
    return subprocess.check_output(['git', '-C', repo, *a])


def show(c, p):
    return git('show', f'{c}:{p}')


def img_info(b):
    im = Image.open(io.BytesIO(b)); a = np.asarray(im.convert('RGBA'))[..., 3]
    ys, xs = np.nonzero(a > 8)
    return {'size': f'{im.size[0]}x{im.size[1]}', 'mode': im.mode,
            'margins_ltrb': [int(xs.min()), int(ys.min()), int(im.size[0] - 1 - xs.max()), int(im.size[1] - 1 - ys.max())] if len(xs) else None}


out_lines = []
def say(s=''):
    print(s); out_lines.append(s)


# ---- refs ----
refs = {name: git('rev-parse', c).decode().strip() for name, c in REFS.items()}
say('Pinned refs (full SHA):'); [say(f'  {n:40} {v}') for n, v in refs.items()]

# ---- checker (unchanged, read-only) ----
tmp = tempfile.mkdtemp(prefix='dinohandoff_'); croot = os.path.join(tmp, 'checker')
for p in ('scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'art/approved_baseline.json'):
    os.makedirs(os.path.dirname(os.path.join(croot, p)), exist_ok=True); open(os.path.join(croot, p), 'wb').write(show(CHECKER, p))
spec = importlib.util.spec_from_file_location('cfc', os.path.join(croot, 'scripts/check_flagship_candidates.py'))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
SPEC = {e['name']: e for e in C.load_spec('dinoNursery', os.path.join(croot, 'art/handoff/flagship_assets.csv'))}
csv_same = show(CHECKER, 'art/handoff/flagship_assets.csv') == show(BASE, 'art/handoff/flagship_assets.csv')
say(f'\nchecker 8a38a65 sha256 {sha(show(CHECKER, "scripts/check_flagship_candidates.py"))}; its CSV identical to base: {csv_same}; '
    f'dinoNursery expects {len(SPEC)} files')


def run_checker(files, manifest_bytes=None):
    """files: {name: bytes}. Runs the unchanged checker on a temp folder holding exactly these files (+ manifest)."""
    d = tempfile.mkdtemp(dir=tmp)
    for n, b in files.items(): open(os.path.join(d, n), 'wb').write(b)
    if manifest_bytes is not None: open(os.path.join(d, 'manifest.json'), 'wb').write(manifest_bytes)
    r = C.run(d, 'dinoNursery')
    return {'pass': len(r['ok']), 'fail': r['fails'], 'notes': r['notes']}


# ---- bundled stills (base) ----
am = show(BASE, 'PoopMachine/Wonderverse/AssetManifest.swift').decode()
am_list = re.findall(r'"(\w+)"', re.search(r'"dinoNursery": \[(.*?)\]', am).group(1))
baseline = json.loads(show(BASE, 'art/approved_baseline.json'))
tree = git('ls-tree', '-r', '--name-only', BASE, 'PoopMachine/Art').decode().split()
bundled = []
for n in am_list:
    p = next((t for t in tree if re.search(rf'/{n}\.(png|jpg)$', t)), None)
    row = {'name': n, 'path': p, 'in_AssetManifest_dinoNursery': True, 'in_art_approved_baseline': p in baseline if p else False}
    if p:
        b = show(BASE, p); row.update(sha256=sha(b), **img_info(b))
        row['first_added_in'] = git('log', '--diff-filter=A', '--format=%h', BASE, '--', p).decode().split()[-1]
    bundled.append(row)
say('\nBundled Dino Nursery stills (base 49326ac, listed in AssetManifest.swift):')
for r_ in bundled:
    say(f"  {r_['name']:22} {r_.get('path')} {r_.get('size')} sha {r_.get('sha256', '')[:16]} added {r_.get('first_added_in')} "
        f"in approved_baseline.json: {r_['in_art_approved_baseline']}")

# ---- candidate groups ----
rows, groups = [], {}


def add_group(gid, ref, commit, folder, names, target_of, manifest_path, extra=None):
    man = json.loads(show(commit, manifest_path))
    rec = {e['file']: e['sha256'] for e in man['files']}
    files = {}
    for n in names:
        b = show(commit, f'{folder}/{n}'); files[n] = b
        info = img_info(b)
        rows.append({'group': gid, 'ref': ref, 'commit': refs[ref], 'source_path': f'{folder}/{n}', 'file': n, 'sha256': sha(b),
                     'manifest_sha256_match': rec.get(n) == sha(b), **info, 'proposed_target_path': target_of(n),
                     'status': 'review-only candidate (not bundled)', **(extra or {})})
    return files, man, rec


# 1. eggs
egg_names = [f'dino_egg_{e}.png' for e in EGGS]
f_eggs, m_eggs, _ = add_group('eggs (repaired)', 'chatgpt/dino-eggs-tier1', 'a225b62', 'art/review/flagships/dinoNursery', egg_names,
                              lambda n: SPEC[n[:-4]]['path'], 'art/review/flagships/dinoNursery/manifest.json',
                              {'scene_loads_today': 'yes, by name when bundled (FunGames.swift:311)'})
groups['eggs'] = {'checker': run_checker(f_eggs, show('a225b62', 'art/review/flagships/dinoNursery/manifest.json')), 'expected': 3}
# 2. nest, 3. tub
for gid, ref, c, n in (('nest', 'chatgpt/dino-nest-tier1', 'f576884', 'dino_nest.png'), ('tub', 'chatgpt/dino-tub-tier1', '3a0bd82', 'dino_tub.png')):
    fs, _, _ = add_group(gid, ref, c, 'art/review/flagships/dinoNursery', [n], lambda x: SPEC[x[:-4]]['path'],
                         'art/review/flagships/dinoNursery/manifest.json',
                         {'scene_loads_today': 'no: the scene draws an SKShapeNode ' + ('ellipse (FunGames.swift:287)' if gid == 'nest' else 'rounded rect (FunGames.swift:290)')})
    groups[gid] = {'checker': run_checker(fs, show(c, 'art/review/flagships/dinoNursery/manifest.json')), 'expected': 1}
# 4. egg wobble (one subfolder per egg; the CSV's shared name collides across eggs)
groups['egg_wobble'] = {'expected': '6 per egg (CSV: one shared clip name dino_egg_wobble_00..05)', 'checker': {}}
for e in EGGS:
    folder = f'art/review/proposals/dino_egg_wobble/{e}'
    names = [f'dino_egg_wobble_{i:02d}.png' for i in range(6)]
    fs, _, _ = add_group(f'egg wobble ({e})', 'claude/dino-egg-wobble-candidate', 'edb03a1', folder, names,
                         lambda n, e=e: f"{SPEC['dino_egg_wobble_00']['path'].rsplit('/', 1)[0]}/{n}  (COLLIDES across eggs; proposed: dino_egg_{e}_wobble_{n[-6:-4]}.png)",
                         f'{folder}/manifest.json', {'scene_loads_today': 'no: egg taps run a coded rotation (Playground.swift:298)'})
    groups['egg_wobble']['checker'][e] = run_checker(fs, show('edb03a1', f'{folder}/manifest.json'))
# 5. baby clips (strict = CSV; fit = review-only proposal on the still's canvas)
groups['baby_clips'] = {'strict': {}, 'fit': {}}
for clip, c in BABY.items():
    ref = [k for k, v in REFS.items() if v == c][0]
    names = [f'{clip}_{i:02d}.png' for i in range(8)]
    fs, _, _ = add_group(f'{clip} strict', ref, c, 'art/review/flagships/dinoNursery', names, lambda n: SPEC[n[:-4]]['path'],
                         'art/review/flagships/dinoNursery/manifest.json', {'scene_loads_today': 'yes, by name when bundled (FunGames.swift:321/335/341)'})
    groups['baby_clips']['strict'][clip] = run_checker(fs, show(c, 'art/review/flagships/dinoNursery/manifest.json'))
    folder = f'art/review/proposals/{clip}_fit'
    fs, _, _ = add_group(f'{clip} fit (proposal)', ref, c, folder, names, lambda n: SPEC[n[:-4]]['path'] + '  (fit canvas; rejected by current rules)',
                         f'{folder}/manifest.json', {'scene_loads_today': 'yes, by name when bundled (FunGames.swift:321/335/341)'})
    groups['baby_clips']['fit'][clip] = run_checker(fs, show(c, f'{folder}/manifest.json'))

say('\nCandidate groups, unchanged checker 8a38a65 (each group in its own temp folder with its committed manifest):')
say(f"  eggs (a225b62):   {groups['eggs']['checker']['pass']}/3 pass, fails {groups['eggs']['checker']['fail']}")
say(f"  nest (f576884):   {groups['nest']['checker']['pass']}/1 pass, fails {groups['nest']['checker']['fail']}")
say(f"  tub  (3a0bd82):   {groups['tub']['checker']['pass']}/1 pass, fails {groups['tub']['checker']['fail']}")
for e, v in groups['egg_wobble']['checker'].items(): say(f"  egg wobble {e:7} (edb03a1): {v['pass']}/6 pass, {len(v['fail'])} fail")
for k in ('strict', 'fit'):
    for clip, v in groups['baby_clips'][k].items(): say(f"  {clip:23} {k:6}: {v['pass']}/8 pass, {len(v['fail'])} fail")

# completeness against the 59 expected names
supplied = {}
for r_ in rows:
    nm = r_['file'][:-4]
    if 'fit' in r_['group']: continue
    supplied.setdefault(nm, []).append(r_['group'])
missing = sorted(n for n in SPEC if n not in supplied)
collide = sorted(n for n, g in supplied.items() if len(g) > 1)
say(f'\nCompleteness vs the CSV (59 expected dinoNursery files): {len(SPEC) - len(missing)} supplied by a candidate, '
    f'{len(missing)} not supplied {missing}; names supplied by more than one group (collisions): {collide}')
mismatch = [r_['source_path'] for r_ in rows if not r_['manifest_sha256_match']]
say(f'Manifests: {len(rows)} candidate files, every SHA-256 matches its committed manifest: {not mismatch} {mismatch}')

# ---- inventory files ----
inv = {'scope': 'offline static/image evidence only; no build, simulator, XCTest, device or native test; nothing integrated',
       'refs': refs, 'checker': {'commit': refs['claude/flagship-checker-clip-groups'], 'csv_identical_to_base': csv_same},
       'bundled_stills': bundled, 'candidate_files': rows, 'checker_results': groups,
       'completeness': {'expected': len(SPEC), 'not_supplied': missing, 'collisions': collide, 'manifest_mismatches': mismatch}}
json.dump(inv, open(os.path.join(out, 'inventory.json'), 'w'), indent=1, default=J)
with open(os.path.join(out, 'inventory.csv'), 'w', newline='') as f:
    cols = ['group', 'ref', 'commit', 'file', 'size', 'sha256', 'manifest_sha256_match', 'source_path', 'proposed_target_path', 'status', 'scene_loads_today']
    w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader()
    for r_ in rows: w.writerow({**r_, 'commit': r_['commit'][:7]})

# ---- measured facts for the decision matrix ----
cqa = json.loads(show('686dbdc', 'art/review/qa/dinoNurseryConsolidated/results.json'))
jumps = {b: {'strict_width_pct': v['strict']['width_pct'], 'strict_height_pct': v['strict']['height_pct'],
             'strict_width_pt_max': v['strict']['width_pt_range'][1], 'fit_pct': 0.0} for b, v in cqa['scale_jump'].items()}
nest_b = show('f576884', 'art/review/flagships/dinoNursery/dino_nest.png'); tub_b = show('3a0bd82', 'art/review/flagships/dinoNursery/dino_tub.png')
nest_i, tub_i = img_info(nest_b), img_info(tub_b)

# ---- contact sheet ----
def tile(b, tw, th, bg=(243, 239, 231)):
    f = Image.open(io.BytesIO(b)).convert('RGBA'); f.thumbnail((tw, th), Image.LANCZOS)
    t = Image.new('RGBA', (tw, th), bg + (255,)); t.alpha_composite(f, ((tw - f.width) // 2, th - f.height)); return t.convert('RGB')
pad = 6; sheet = Image.new('RGB', (pad + 18 * (96 + pad), 6 * (124 + pad) + 40), (255, 255, 255)); d = ImageDraw.Draw(sheet)
y = pad
d.text((pad, y), 'eggs a225b62 | nest f576884 | tub 3a0bd82', fill=(80, 80, 80)); y += 14
x = pad
for n in egg_names: sheet.paste(tile(f_eggs[n], 96, 124), (x, y)); x += 96 + pad
for b in (nest_b, tub_b): sheet.paste(tile(b, 2 * 96 + pad, 124), (x, y)); x += 2 * (96 + pad)
y += 124 + pad
d.text((pad, y), 'egg wobble edb03a1: spotty 00-05 | stripy 00-05 | dotty 00-05', fill=(80, 80, 80)); y += 14
x = pad
for e in EGGS:
    for i in range(6): sheet.paste(tile(show('edb03a1', f'art/review/proposals/dino_egg_wobble/{e}/dino_egg_wobble_{i:02d}.png'), 96, 124), (x, y)); x += 96 + pad
y += 124 + pad
for b_ in ('baby_longneck', 'baby_trex', 'baby_triceratops'):
    x = pad
    for s in ('happy', 'eat'):
        c = BABY[f'{b_}_{s}']
        for i in range(8):
            sheet.paste(tile(show(c, f'art/review/proposals/{b_}_{s}_fit/{b_}_{s}_{i:02d}.png'), 96, 124, (243, 239, 231) if s == 'happy' else (233, 243, 236)), (x, y)); x += 96 + pad
    y += 124 + pad
d.text((pad, y + 2), 'baby rows: fit proposals (no-jump), happy 00-07 cream | eat 00-07 mint; strict sets: see 686dbdc contact_strict_760x900.jpg', fill=(80, 80, 80))
sheet.save(os.path.join(out, 'contact_all_candidates.jpg'), quality=86)

# ---- placement review: 14 windows ----
spec2 = importlib.util.spec_from_file_location('cwl', os.path.join(repo, 'scripts/check_carwash_layout.py'))
cwl = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(cwl)
bgi = Image.open(io.BytesIO(show(BASE, 'PoopMachine/Art/Scenes/dinonursery_bg.jpg'))).convert('RGB')
egg_aspect = Image.open(io.BytesIO(show(BASE, 'PoopMachine/Art/Objects/obj_egg.png'))).size
EAR = egg_aspect[0] / egg_aspect[1]
nest_im = Image.open(io.BytesIO(nest_b)).convert('RGBA'); tub_im = Image.open(io.BytesIO(tub_b)).convert('RGBA')
foods = {n: Image.open(io.BytesIO(show(BASE, f'PoopMachine/Art/Objects/obj_{n}.png'))).convert('RGBA') for n in ('leaves', 'melon', 'ball')}
eggs_im = [Image.open(io.BytesIO(f_eggs[n])).convert('RGBA') for n in egg_names]
place, shots = [], []
def fit_into(im, r):
    """aspect-fit the image's CONTENT box into rect r (bottom-centre); returns content rect"""
    a = np.asarray(im)[..., 3] > 8; ys, xs = np.nonzero(a); cw, ch = xs.max() + 1 - xs.min(), ys.max() + 1 - ys.min()
    s = min((r[2] - r[0]) / cw, (r[3] - r[1]) / ch); w, h = cw * s, ch * s; cx = (r[0] + r[2]) / 2
    return (cx - w / 2, r[1], cx + w / 2, r[1] + h), (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
for name, (W, H, ins) in cwl.WINDOWS.items():
    L = cwl.compute(W, H, ins); sz = min(W, H) * 0.17
    nest_rect = (-W * 0.1 - W * 0.3, -H * 0.05 - H * 0.05, -W * 0.1 + W * 0.3, -H * 0.05 + H * 0.05)
    tub_rect = (W * 0.12, -H * 0.43, W * 0.48, -H * 0.30)
    ew, eh = sz * min(1.4, EAR), sz / max(1, EAR)
    eggs_r = [(-W * 0.3 + k * sz * 1.1 - ew / 2, -H * 0.02 - eh / 2, -W * 0.3 + k * sz * 1.1 + ew / 2, -H * 0.02 + eh / 2) for k in range(3)]
    food_r = []
    for i, n in enumerate(('leaves', 'melon', 'leaves')):
        o = foods[n]; ar = o.size[0] / o.size[1]; w_, h_ = sz * 0.6 * min(1.4, ar), sz * 0.6 / max(1, ar)
        food_r.append((n, (-W * 0.4 + i * sz * 0.7 - w_ / 2, -H * 0.3 - h_ / 2, -W * 0.4 + i * sz * 0.7 + w_ / 2, -H * 0.3 + h_ / 2)))
    o = foods['ball']; ar = o.size[0] / o.size[1]; w_, h_ = sz * 0.6 * min(1.4, ar), sz * 0.6 / max(1, ar)
    ball_r = (W * 0.3 - w_ / 2, H * 0.2 - h_ / 2, W * 0.3 + w_ / 2, H * 0.2 + h_ / 2)
    nest_c, nbox = fit_into(nest_im, nest_rect); tub_c, tbox = fit_into(tub_im, tub_rect)
    def stretch(im, box, r):   # what drawing the texture AT the shape's size would do to its aspect
        return ((r[2] - r[0]) / (r[3] - r[1])) / ((box[2] - box[0]) / (box[3] - box[1]))
    row = {'window': name, 'W': W, 'H': H,
           'nest_drawn_pt': [round(W * 0.6, 1), round(H * 0.1, 1)], 'nest_texture_aspect_fit_pt': [round(nest_c[2] - nest_c[0], 1), round(nest_c[3] - nest_c[1], 1)],
           'nest_stretch_if_drawn_at_shape_size': round(stretch(nest_im, nbox, nest_rect), 2),
           'tub_drawn_pt': [round(W * 0.36, 1), round(H * 0.13, 1)], 'tub_texture_aspect_fit_pt': [round(tub_c[2] - tub_c[0], 1), round(tub_c[3] - tub_c[1], 1)],
           'tub_stretch_if_drawn_at_shape_size': round(stretch(tub_im, tbox, tub_rect), 2),
           'egg_sprite_pt': [round(ew, 1), round(eh, 1)],
           'egg_row_pt': round(2 * sz * 1.1 + ew, 1),
           'nest_narrower_than_egg_row': bool((nest_c[2] - nest_c[0]) < 2 * sz * 1.1 + ew),
           'in_safe': {'nest': cwl.inside(nest_c, L['safe']), 'tub': cwl.inside(tub_c, L['safe']), 'eggs': all(cwl.inside(r_, L['safe']) for r_ in eggs_r)},
           'overlaps': {'tub_vs_back': cwl.inter(tub_c, L['back']), 'tub_vs_food': any(cwl.inter(tub_c, fr) for _, fr in food_r),
                        'tub_vs_ball': cwl.inter(tub_c, ball_r), 'nest_vs_back': cwl.inter(nest_c, L['back']),
                        'eggs_vs_back': any(cwl.inter(r_, L['back']) for r_ in eggs_r),
                        'eggs_sit_on_nest': all(cwl.inter(r_, nest_rect) for r_ in eggs_r)}}
    place.append(row)
    k = 0.5; Wi, Hi = int(W * k), int(H * k)
    s_ = max(Wi / bgi.width, Hi / bgi.height); bb = bgi.resize((int(bgi.width * s_) + 1, int(bgi.height * s_) + 1))
    img = bb.crop(((bb.width - Wi) // 2, (bb.height - Hi) // 2, (bb.width - Wi) // 2 + Wi, (bb.height - Hi) // 2 + Hi)).convert('RGBA')
    to = lambda x, y_: (int((x + W / 2) * k), int((H / 2 - y_) * k))
    def rect(r_): (x0, y1), (x1, y0) = to(r_[0], r_[1]), to(r_[2], r_[3]); return (x0, y0, x1, y1)
    def put(im, r_, box=None):
        if box is not None: im = im.crop(box)
        x0, y0, x1, y1 = rect(r_); img.alpha_composite(im.resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
    put(nest_im, nest_c, nbox); put(tub_im, tub_c, tbox)
    for im_, r_ in zip(eggs_im, eggs_r): put(im_, r_)
    for n, r_ in food_r: put(foods[n], r_)
    put(foods['ball'], ball_r)
    dd = ImageDraw.Draw(img); dd.rectangle(rect(L['back']), outline=(90, 140, 230, 255), width=2)
    dd.ellipse(rect(nest_rect), outline=(200, 160, 90, 255), width=1); dd.rounded_rectangle(rect(tub_rect), radius=8, outline=(120, 170, 220, 255), width=1)
    shots.append(img.convert('RGB'))
for i in range(0, len(shots), 7):
    part = shots[i:i + 7]; hmax = max(s.height for s in part)
    sh = Image.new('RGB', (sum(s.width for s in part) + 12 * len(part), hmax), (255, 255, 255)); x = 0
    for s in part: sh.paste(s, (x, 0)); x += s.width + 12
    sh.save(os.path.join(out, f'placement_14_windows_{i // 7 + 1}.jpg'), quality=84)
inv['placement'] = place
json.dump(inv, open(os.path.join(out, 'inventory.json'), 'w'), indent=1, default=J)
ns = sorted({r_['nest_stretch_if_drawn_at_shape_size'] for r_ in place}); ts = sorted({r_['tub_stretch_if_drawn_at_shape_size'] for r_ in place})
say(f"\nPlacement (14 windows; nest/tub textures aspect-fitted into the shapes the scene draws today):")
say(f"  nest/tub/eggs inside the safe area: {sum(all(r_['in_safe'].values()) for r_ in place)}/14; "
    f"tub clear of back/food/ball: {sum(not (r_['overlaps']['tub_vs_back'] or r_['overlaps']['tub_vs_food'] or r_['overlaps']['tub_vs_ball']) for r_ in place)}/14; "
    f"nest clear of back: {sum(not r_['overlaps']['nest_vs_back'] for r_ in place)}/14; eggs clear of back: {sum(not r_['overlaps']['eggs_vs_back'] for r_ in place)}/14; "
    f"eggs sit on the nest: {sum(r_['overlaps']['eggs_sit_on_nest'] for r_ in place)}/14")
say(f"  drawing the textures at the shapes' own sizes would change their aspect ratio by: nest {ns[0]}-{ns[-1]}x, tub {ts[0]}-{ts[-1]}x "
    f"(so integration must aspect-fit, not fill)")

narrow = [r_['window'] for r_ in place if r_['nest_narrower_than_egg_row']]
say(f"  aspect-fitted nest narrower than the row of three eggs in {len(narrow)}/14 windows: {narrow}")
narrow_s = ', '.join(narrow)

# ---- decision matrix ----
D = [
 {'id': 'D1', 'topic': 'Baby clip canvas: strict vs fit',
  'facts': f'strict sets (CSV 760x900/24 px) pass 48/48 but jump at clip start: {jumps}; fit sets (each still\'s own canvas) have 0 % jump but fail the current rule (0/8 each).',
  'options': ['A (recommended in 686dbdc): owner-approved scoped rule "clips of existing stills use the still\'s own canvas and margin" + CSV row edit + checker change with tests; fit sets then pass as delivered',
              'B: change scene code to resize the sprite during clips (app-code change, native tests)',
              'C: re-canvas approved stills (owner declined)', 'D: ship strict (owner: unacceptable, up to 30 pt jump)'],
  'decision_needed_from': 'owner', 'blocking': 'bundling of any baby clip'},
 {'id': 'D2', 'topic': 'Egg wobble per-egg filename collision',
  'facts': 'CSV row: "dino_egg_wobble_00..05 (6 f per egg)" = one shared name for three eggs; the checker validates one egg per folder (edb03a1: 6/6 per subfolder); proposed per-egg names fail closed as not in the CSV.',
  'options': ['A (proposed): dino_egg_<style>_wobble_00..05 (= <egg texture>_wobble, the scene\'s <texture>_<clip> pattern) + CSV row edit + checker expansion + loader call',
              'B: one shared wobble clip for all eggs (loses each egg\'s pattern; not recommended)', 'C: no wobble clips; keep the coded rotation'],
  'decision_needed_from': 'owner', 'blocking': 'any egg wobble bundling'},
 {'id': 'D3', 'topic': 'Egg tap: current coded rotation vs proposed clip playback',
  'facts': 'Today an egg tap runs SKAction rotate +0.25/-0.25/0 rad (Playground.swift:298); no ArtLoader.play for eggs. Clips would need e.g. ArtLoader.play("\\(eggTexture)_wobble") with the rotation kept as fallback when no frames exist (same pattern as the baby _eat fallback).',
  'options': ['A: keep rotation only (no change; wobble frames unused)', 'B: play the egg clip, fall back to rotation when absent (code change + native test)',
              'C: play clip and rotation together (check the combined motion stays gentle)'],
  'decision_needed_from': 'owner, then code review', 'blocking': 'egg wobble having any effect'},
 {'id': 'D4', 'topic': 'Nest and tub textures are not loaded',
  'facts': f'The scene draws the nest as an SKShapeNode ellipse W*0.6 x H*0.1 and the tub as a rounded rect W*0.36 x H*0.13 (also the bath drop target); no code loads dino_nest ({nest_i["size"]}) or dino_tub ({tub_i["size"]}). '
           f'Drawn at the shapes\' sizes the textures\' aspect ratio would change by {ns[0]}-{ns[-1]}x (nest) and {ts[0]}-{ts[-1]}x (tub) across windows (1 = undistorted); aspect-fitted (limited by the drawn shape\'s height) they stay inside the safe area and clear of controls in all 14 windows, but the fitted nest is narrower than the row of three eggs in {len(narrow)}/14 windows ({narrow_s}), so the nest\'s drawn size needs a sizing decision at integration.',
  'options': ['A: load each texture when bundled, aspect-fit and bottom-anchor it in the existing shape\'s rect, keep the shape as fallback; keep the bath PlayTarget rect unchanged', 'B: keep the drawn shapes'],
  'decision_needed_from': 'owner, then code review', 'blocking': 'nest/tub art appearing in the game'},
 {'id': 'D5', 'topic': 'Repaired egg stills (ChatGPT) approval',
  'facts': 'a225b62: 3/3 pass the checker; slightly translucent (interior alpha 250-254, no pixel at 255); stripy is a smaller egg (68 px side margins vs 24 px). The scene loads them by name once bundled.',
  'options': ['approve as is', 'ask ChatGPT for fully opaque interiors / a matched stripy size first'], 'decision_needed_from': 'owner', 'blocking': 'bundling eggs (and the wobble derived from them)'},
 {'id': 'D6', 'topic': 'Asset gates for any bundling',
  'facts': 'AssetManifest.swift dinoNursery lists only the 10 bundled names (no dino_* or clips); art/approved_baseline.json contains none of the Dino Nursery files.',
  'options': ['on approval: copy approved files to their target paths, add names to AssetManifest, extend the art baseline, run art gates (check_art_isolation, check_flagship_candidates)'],
  'decision_needed_from': 'owner', 'blocking': 'release'},
 {'id': 'D7', 'topic': 'Native verification and release gates',
  'facts': 'All evidence here is offline (git objects, images, static code reading, layout model). No native build, simulator, XCTest or device run was done for any Dino asset. Hosted builds are paused (Codemagic free minutes exhausted; owner keeps A$0).',
  'options': ['after approval + integration on a branch: native build, scene UI test of hatch/feed/bath/egg tap, visual check on iPhone/iPad/Split View/Duo, then internal TestFlight only with owner approval'],
  'decision_needed_from': 'owner (spend/approval)', 'blocking': 'any user-facing release'},
]
json.dump({'refs': refs, 'decisions': D}, open(os.path.join(out, 'decisions.json'), 'w'), indent=1, default=J)
say(f'\nDecision matrix: {len(D)} items written to decisions.json')
open(os.path.join(out, 'build_output.txt'), 'w').write('\n'.join(out_lines) + '\n')

#!/usr/bin/env python3
"""Contract audit: village_door_open naming and margin/geometry (review only; stdlib + Pillow; offline).

Two verified inconsistencies at production 49326ac:
  D1 naming   the sheet row literal (village_door_open_00..05.png), next_3d_batch.csv and the loader
              (WonderKit.frames: "<clip>_%02d") need zero-padded _00.._05; the checker's numbered-range parser
              builds range(int('00'), int('05') + 1) and so expects _0.._5 (padding lost; the "6 f" clip column is not a
              clip pattern, so the six frames are also checked as unrelated stills, not as one whole clip);
  D2 margin   the same row asks for a 24 px clear margin AND the same canvas/anchor as village_door.png, whose own
              content reaches 4 px from the edges (content box 4,4-714,851).
Everything is read from exact commits with `git show` into DISPOSABLE folders; nothing in the repo is written except
this audit's outputs. Three checker configurations run as subprocesses in disposable roots:
  C0 current    production checker + production sheet (unchanged);
  C1 checker    PROPOSED checker patch + production sheet       (naming fix only; margin rule unchanged);
  C2 both       PROPOSED checker patch + PROPOSED sheet wording  (naming fix + still-matched geometry, policy A).
The independent contract model (no checker code) evaluates every fixture under policy A (still geometry, frame 00
byte-identical) and policy B (24 px margin), with a loader simulation. The patches are written as files, NOT applied.
Usage: python3 audit_door_contract.py <repo> <out_dir>"""
import difflib
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

BASE = '49326ac4a5487c8433b36b064008bad874e7e2ce'; CLIP_REF = '7eee1a8357837c5caafa59bbc0dfc08583909d16'
P_CHK, P_CSV, P_TEST = 'scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'scripts/test_flagship_candidates.py'
P_BASELINE, P_LOADER, P_STILL = 'art/approved_baseline.json', 'PoopMachine/Wonderverse/Kit/WonderKit.swift', 'PoopMachine/Art/Sprites/village_door.png'
P_BATCH = 'art/handoff/next_3d_batch.csv'; CLIP_DIR = 'art/review/flagships/alphabetVillage'
PINS = {P_CHK: 'f85f4fc9005ae027c788362a08c4400dcb52775cefbb116d4d13d774fd7de724', P_CSV: '7b59601078833205b6b3ba5661e3870d7acb9395ab12a33ad1943cff15b85d42',
        P_TEST: '8a8f51cef27120c51bc09cbbaea2f1f9ac997166b6aa38cb037ac52328be37cd', P_STILL: '9ee8cb9a15cce2427a7b91983ead23d4cefef64c78e6c559ba48bd3a7839143a',
        P_LOADER: '2a431cafa861598203061d4f45547236528ec6a9d837f20dde08cf823a2ea07a', P_BASELINE: 'aa426a3e3a9303092d5b4c7406569efd69a2702ffc5a007596bb65b7d3cfc677'}
CLIP_SHA = {'village_door_open_00.png': '9ee8cb9a15cce2427a7b91983ead23d4cefef64c78e6c559ba48bd3a7839143a',
            'village_door_open_01.png': 'bba016b846fc060ea72281a88c7ff5f4e90b84abb4629774df4fc8bf657d2512',
            'village_door_open_02.png': '56668eeb5c1cc227a8d701f14eb65400b1e40e8ae798cbe3bcfb5107eb40a7a5',
            'village_door_open_03.png': '345a4a652669dfd6956be19492225dab7e9629661c9247351f578b7d0b5145e5',
            'village_door_open_04.png': '3f5b17399a3355716739c8479f39079834cc350797cc3432f0845c04517ca31a',
            'village_door_open_05.png': 'fa4dce3dcca15753aa6f094cdfd11f4c39e79148a9bf70ae60eaa5a3882e3ea2'}
CANDIDATES = [('ultimatePoopMachine', BASE), ('carWash', 'f34b7df'), ('counting', 'd259919'), ('dinoNursery', 'fb156ce'),
              ('dinoNursery', 'e0efe07'), ('alphabetVillage', 'adbbc33'), ('alphabetVillage', CLIP_REF)]
repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
ENV = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0', PYTHONHASHSEED='0')
git = lambda *a: subprocess.check_output(['git', '-C', repo, *a], stderr=subprocess.DEVNULL, env=ENV)
show = lambda ref, p: git('show', f'{ref}:{p}')
sha = lambda b: hashlib.sha256(b).hexdigest()
W = tempfile.mkdtemp(prefix='doorcontract_'); lines, R = [], {}
def say(s=''): print(s); lines.append(s.replace(W, '<tmp>'))

# ---------------- pins ----------------
src = {p: show(BASE, p) for p in PINS}; src[P_BATCH] = show(BASE, P_BATCH)
pin_ok = {p: sha(src[p]) == h for p, h in PINS.items()}
clip = {n: show(CLIP_REF, f'{CLIP_DIR}/{n}') for n in CLIP_SHA}; clip_ok = all(sha(b) == CLIP_SHA[n] for n, b in clip.items())
row = next(l for l in src[P_CSV].decode().splitlines() if 'village_door_open' in l)
batch_names = re.findall(r'village_door_open_\d+\.png', src[P_BATCH].decode())
loader_fmt = '"%@_%02d"' in src[P_LOADER].decode() or "%@_%02d" in src[P_LOADER].decode()
R['pins'] = {'sources': {p: {'sha256': sha(src[p]), 'pinned_ok': pin_ok.get(p, True)} for p in src}, 'clip_ref': CLIP_REF, 'clip_frames_ok': clip_ok,
             'sheet_row': row, 'next_3d_batch_names': batch_names, 'loader_uses_%02d': loader_fmt}
say(f'pins: all sources match {all(pin_ok.values())}; clip @ {CLIP_REF[:7]} 6/6 frames match {clip_ok}; loader "<clip>_%02d" {loader_fmt}; '
    f'next_3d_batch names {batch_names[0]}..{batch_names[-1]}')
assert all(pin_ok.values()) and clip_ok, 'pinned source mismatch'

# ---------------- proposed patches (built in memory, written as files, NOT applied) ----------------
chk = src[P_CHK].decode(); csv_text = src[P_CSV].decode()
EDITS = [
    ("""            names = ([f'{m.group(1)}{k}' for k in range(int(m.group(2)), int(m.group(3)) + 1)] if m else
                     [ml.group(1) + chr(c) for c in range(ord(ml.group(2)), ord(ml.group(3)) + 1)] if ml else [stem])
            for n in names:
                e = dict(name=n, ext=ext.lower(), path=os.path.join(os.path.dirname(p), n + ext), size=(w, h),
                         kind='scene' if ext.lower() in ('.jpg', '.jpeg') else 'sprite', anchor=anchor, clip=None)
                out.append(e); bases.append(e)""",
     """            pad = len(m.group(2)) if m and len(m.group(2)) > 1 and m.group(2).startswith('0') else 0   # '00..05' keeps its padding (loader: <clip>_%02d)
            names = ([f'{m.group(1)}{k:0{pad}d}' for k in range(int(m.group(2)), int(m.group(3)) + 1)] if m else
                     [ml.group(1) + chr(c) for c in range(ord(ml.group(2)), ord(ml.group(3)) + 1)] if ml else [stem])
            as_clip = bool(pad) and re.match(r'\\s*\\d+\\s*f\\b', r['animation clip (frames)'] or '')   # padded range + 'N f' = one whole clip
            same_as = re.search(r'silhouette as (\\w+\\.png)', r['format'])
            for n in names:
                e = dict(name=n, ext=ext.lower(), path=os.path.join(os.path.dirname(p), n + ext), size=(w, h),
                         kind='scene' if ext.lower() in ('.jpg', '.jpeg') else 'sprite', anchor=anchor, clip=None)
                if as_clip:
                    e.update(kind='frame', anchor=None, clip=m.group(1).rstrip('_'), frame=int(n[len(m.group(1)):]), last=int(m.group(3)),
                             same_as=same_as.group(1) if same_as else None)
                out.append(e); bases.append(e)"""),
    ("""    l, t, r, b = box                                  # r, b exclusive
    if l < MARGIN or t < MARGIN or r > W - MARGIN or b > H - MARGIN:
        errs.append(f'picture enters the {MARGIN} px clear margin (content box {l},{t}–{r},{b})')""",
     """    l, t, r, b = box                                  # r, b exclusive
    ref = os.path.join(ROOT, os.path.dirname(e['path']), e['same_as']) if e.get('same_as') else None
    if ref and os.path.exists(ref):                   # spec: same canvas, anchor and silhouette as a bundled still (its own edge)
        sb = Image.open(ref).getchannel('A').point(lambda v: 255 if v > ALPHA_CLEAR else 0).getbbox()
        if box != sb: errs.append(f'content box {l},{t}–{r},{b} differs from {e["same_as"]} {sb[0]},{sb[1]}–{sb[2]},{sb[3]} (size jump)')
        if e.get('frame') == 0 and open(p, 'rb').read() != open(ref, 'rb').read(): errs.append(f'frame 00 is not byte-identical to {e["same_as"]}')
    elif l < MARGIN or t < MARGIN or r > W - MARGIN or b > H - MARGIN:
        errs.append(f'picture enters the {MARGIN} px clear margin (content box {l},{t}–{r},{b})')""")]
chk2 = chk
for old, new in EDITS:
    assert chk2.count(old) == 1, 'patch anchor not unique'; chk2 = chk2.replace(old, new)
OLD_FMT = 'trimmed with 24 px clear margin, same canvas/anchor as village_door.png'
NEW_FMT = ('same canvas, anchor and silhouette as village_door.png (keeps that still\'s own 4 px edge instead of the 24 px '
           'margin; frame 00 byte-identical to it)')
assert csv_text.count(OLD_FMT) == 1
csv2 = csv_text.replace(OLD_FMT, NEW_FMT)
diff = lambda a, b, p: ''.join(difflib.unified_diff(a.splitlines(True), b.splitlines(True), f'a/{p}', f'b/{p}'))
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'proposed_checker.patch'), 'w').write(diff(chk, chk2, P_CHK))
open(os.path.join(out, 'proposed_sheet.patch'), 'w').write(diff(csv_text, csv2, P_CSV))
changed_rows = [i + 1 for i, (a, b) in enumerate(zip(csv_text.splitlines(), csv2.splitlines())) if a != b]
R['patches'] = {'checker_patch_sha256': sha(open(os.path.join(out, 'proposed_checker.patch'), 'rb').read()),
                'sheet_patch_sha256': sha(open(os.path.join(out, 'proposed_sheet.patch'), 'rb').read()),
                'sheet_rows_changed': changed_rows, 'applied_to_repo': False}
say(f"patches written, not applied: checker +{chk2.count(chr(10)) - chk.count(chr(10))} lines, sheet file lines changed {changed_rows} (the door row only)")

# ---------------- disposable checker roots ----------------
def root(name, checker, csv_):
    r = os.path.join(W, name); os.makedirs(os.path.join(r, 'scripts')); os.makedirs(os.path.join(r, 'art/handoff'))
    os.makedirs(os.path.join(r, 'PoopMachine/Art/Sprites'))
    open(os.path.join(r, P_CHK), 'w').write(checker); open(os.path.join(r, P_CSV), 'w').write(csv_)
    open(os.path.join(r, P_TEST), 'wb').write(src[P_TEST]); open(os.path.join(r, P_BASELINE), 'wb').write(src[P_BASELINE])
    open(os.path.join(r, P_STILL), 'wb').write(src[P_STILL]); return r
ROOTS = {'C0': root('C0', chk, csv_text), 'C1': root('C1', chk2, csv_text), 'C2': root('C2', chk2, csv2)}
# the patches really apply to the pinned files with `patch`
pt = os.path.join(W, 'patchcheck'); os.makedirs(os.path.join(pt, 'scripts')); os.makedirs(os.path.join(pt, 'art/handoff'))
open(os.path.join(pt, P_CHK), 'w').write(chk); open(os.path.join(pt, P_CSV), 'w').write(csv_text)
applies = all(subprocess.run(['patch', '-p1', '--dry-run', '-s', '-d', pt, '-i', os.path.join(out, f)], capture_output=True).returncode == 0
              for f in ('proposed_checker.patch', 'proposed_sheet.patch'))
R['patches']['apply_cleanly_dry_run'] = applies
def checker(cfg, d, game='alphabetVillage'):
    r = subprocess.run([sys.executable, '-I', os.path.join(ROOTS[cfg], P_CHK), d, '--game', game, '--json'], capture_output=True, text=True, env=ENV)
    try:
        j = json.loads(r.stdout)
    except ValueError:
        return {'exit': r.returncode, 'error': (r.stderr.strip().splitlines() or [''])[-1]}
    door = lambda xs: sorted(x.replace(d, '<dir>') for x in xs if 'village_door' in x)
    return {'exit': r.returncode, 'ok': sorted(x for x in j['ok'] if 'village_door' in x), 'fails': door(j['fails']), 'notes': door(j['notes']), 'missing': door(j['missing']),
            'all': {k: sorted(str(x).replace(d, '<dir>') for x in j[k]) for k in ('ok', 'fails', 'missing', 'notes')}}
tests = {c: subprocess.run([sys.executable, '-I', os.path.join(ROOTS[c], P_TEST)], capture_output=True, text=True, env=ENV).stdout.strip().splitlines()[-1] for c in ROOTS}
R['existing_checker_tests'] = tests
say(f"patches apply cleanly (patch --dry-run): {applies}; production checker tests under C0/C1/C2: " + ' | '.join(f'{c}: {t}' for c, t in tests.items()))

# ---------------- independent contract model ----------------
STILL = Image.open(io.BytesIO(src[P_STILL])); SBOX = STILL.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
def contract(d, policy):
    """findings (empty = conforms) for a candidate folder holding village_door_open frames."""
    f = []; names = sorted(n for n in os.listdir(d) if n.startswith('village_door_open_'))
    want = [f'village_door_open_{i:02d}.png' for i in range(6)]
    stems = {}
    for n in names: stems.setdefault(int(re.search(r'_(\d+)\.', n).group(1)), []).append(n)
    if any(len(v) > 1 for v in stems.values()): f.append('duplicate frame index (padded and unpadded spellings)')
    if any(n not in want for n in names): f.append('name not <clip>_%02d in 00..05: ' + ', '.join(n for n in names if n not in want))
    if [n for n in want if n not in names]: f.append('missing ' + ', '.join(n for n in want if n not in names))
    try:
        man = json.load(open(os.path.join(d, 'manifest.json')))
        mm = {e['file']: e['sha256'] for e in man['files']}
        if any(mm.get(n) != sha(open(os.path.join(d, n), 'rb').read()) for n in names): f.append('manifest sha256 mismatch')
    except (OSError, ValueError, KeyError):
        f.append('manifest missing or unreadable')
    for n in [n for n in want if n in names]:
        b = open(os.path.join(d, n), 'rb').read(); im = Image.open(io.BytesIO(b))
        if im.size != STILL.size or im.mode != 'RGBA': f.append(f'{n}: {im.size[0]}x{im.size[1]} {im.mode} (want 718x855 RGBA)'); continue
        box = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
        if policy == 'A':
            if box != SBOX:
                jw = 100 * (1 - (box[2] - box[0]) / (SBOX[2] - SBOX[0])); jh = 100 * (1 - (box[3] - box[1]) / (SBOX[3] - SBOX[1]))
                f.append(f'{n}: content box {box} != still {SBOX} (jump {jw:.1f}% w, {jh:.1f}% h)')
            if n.endswith('_00.png') and b != src[P_STILL]: f.append(f'{n}: not byte-identical to village_door.png')
        else:
            if box[0] < 24 or box[1] < 24 or box[2] > 718 - 24 or box[3] > 855 - 24: f.append(f'{n}: inside the 24 px margin {box}')
    return f
def loader_frames(d):
    k = 0
    while os.path.exists(os.path.join(d, f'village_door_open_{k:02d}.png')): k += 1
    return k

# ---------------- fixtures ----------------
def fixture(name, mutate):
    d = os.path.join(W, 'fx', name); os.makedirs(d)
    for n, b in clip.items(): open(os.path.join(d, n), 'wb').write(b)
    mutate(d)
    files = sorted(n for n in os.listdir(d) if n.endswith('.png'))
    if not os.path.exists(os.path.join(d, 'manifest.json')):
        json.dump({'files': [{'file': n, 'sha256': sha(open(os.path.join(d, n), 'rb').read())} for n in files]}, open(os.path.join(d, 'manifest.json'), 'w'), indent=1)
    return d
def ren(a, b): return lambda d: os.rename(os.path.join(d, a), os.path.join(d, b))
def unpad(d):
    for i in range(6): os.rename(os.path.join(d, f'village_door_open_{i:02d}.png'), os.path.join(d, f'village_door_open_{i}.png'))
def dup(d): shutil.copy(os.path.join(d, 'village_door_open_02.png'), os.path.join(d, 'village_door_open_2.png'))
def extra(d): shutil.copy(os.path.join(d, 'village_door_open_05.png'), os.path.join(d, 'village_door_open_06.png'))
def recode00(d):
    p = os.path.join(d, 'village_door_open_00.png'); Image.open(p).save(p, format='PNG', compress_level=1)
def pix00(d):
    p = os.path.join(d, 'village_door_open_00.png'); im = Image.open(p); px = im.getpixel((360, 500)); im.putpixel((360, 500), ((px[0] + 9) % 256,) + px[1:]); im.save(p)
def remargin(d):  # frame 03 shrunk so its content clears 24 px: the in-game sprite would visibly shrink (jump)
    p = os.path.join(d, 'village_door_open_03.png'); im = Image.open(p); s = min((718 - 48) / 710, (855 - 48) / 847)
    sm = im.crop(SBOX).resize((round(710 * s), round(847 * s)), Image.LANCZOS); c = Image.new('RGBA', (718, 855)); c.paste(sm, ((718 - sm.width) // 2, 855 - 24 - sm.height)); c.save(p)
def remargin_all(d):
    for i in range(6):
        p = os.path.join(d, f'village_door_open_{i:02d}.png'); im = Image.open(p); s = min((718 - 48) / 710, (855 - 48) / 847)
        sm = im.crop(SBOX).resize((round(710 * s), round(847 * s)), Image.LANCZOS); c = Image.new('RGBA', (718, 855)); c.paste(sm, ((718 - sm.width) // 2, 855 - 24 - sm.height)); c.save(p)
def canvas(d):
    p = os.path.join(d, 'village_door_open_03.png'); im = Image.open(p); c = Image.new('RGBA', (760, 900)); c.paste(im, (21, 22)); c.save(p)
def edge(d):
    p = os.path.join(d, 'village_door_open_04.png'); im = Image.open(p); im.putpixel((1, 400), (60, 200, 190, 255)); im.save(p)
def still_only(d):
    for n in list(clip)[1:]: os.remove(os.path.join(d, n))
def badman(d):
    json.dump({'files': [{'file': n, 'sha256': ('0' * 64 if n.endswith('01.png') else sha(b))} for n, b in clip.items()]}, open(os.path.join(d, 'manifest.json'), 'w'))
FX = [  # id, description, mutate, contract-A should conform?, loader frames expected
    ('X0', 'exact 7eee1a8 clip, _00.._05', lambda d: None, True, 6),
    ('X1', 'same frames renamed unpadded _0.._5', unpad, False, 0),
    ('X2', 'mixed padding: _02 spelled _2', ren('village_door_open_02.png', 'village_door_open_2.png'), False, 2),
    ('X3', 'missing _03', lambda d: os.remove(os.path.join(d, 'village_door_open_03.png')), False, 3),
    ('X4', 'duplicate: _02 and _2 both present', dup, False, 6),
    ('X5', 'extra frame _06', extra, False, 7),
    ('X6', 'frame 00 re-encoded (same pixels, different bytes)', recode00, False, 6),
    ('X7', 'frame 00 one pixel changed', pix00, False, 6),
    ('X8', 'frame 03 re-margined to 24 px (canvas/anchor jump)', remargin, False, 6),
    ('X9', 'all frames re-margined to 24 px (policy B shape; frame 00 no longer the still)', remargin_all, False, 6),
    ('X10', 'frame 03 on a 760x900 canvas', canvas, False, 6),
    ('X11', 'frame 04 visible pixel at x=1 (outside the still edge)', edge, False, 6),
    ('X12', 'production still alone as _00 (partial clip)', still_only, False, 1),
    ('X13', 'manifest hash wrong for _01', badman, False, 6)]
say('-- fixtures: independent contract (policy A = still geometry, B = 24 px margin), loader frames, checkers C0/C1/C2')
rows = []
for fid, desc, mut, conform, lf in FX:
    d = fixture(fid, mut); ca, cb = contract(d, 'A'), contract(d, 'B'); ld = loader_frames(d)
    res = {c: checker(c, d) for c in ROOTS}
    def verdict(r):
        if 'error' in r: return 'ERROR'
        if r['fails']: return 'FAIL'
        return 'PASS' if len(r['ok']) == 6 else ('NOT-CHECKED' if r['notes'] else 'INCOMPLETE')
    v = {c: verdict(r) for c, r in res.items()}
    agrees = (v['C2'] == 'PASS') == (not ca)
    row_ = dict(id=fid, case=desc, expected_contract_A='conforms' if conform else 'violates', contract_A=ca or ['conforms'], contract_B=cb or ['conforms'],
                loader_frames=ld, loader_expected=lf, C0=v['C0'], C1=v['C1'], C2=v['C2'], C2_agrees_with_contract_A=agrees,
                detail={c: {k: r.get(k) for k in ('exit', 'fails', 'missing', 'notes', 'ok', 'error') if r.get(k)} for c, r in res.items()},
                ok=(not ca) == conform and ld == lf and agrees)
    rows.append(row_)
    say(f"{fid:4} {'ok  ' if row_['ok'] else 'MISS'} {desc[:58]:58} | A {'conforms' if not ca else 'violates':8} B {'conforms' if not cb else 'violates':8} "
        f"| loader {ld} | C0 {v['C0']:11} C1 {v['C1']:11} C2 {v['C2']}")
R['fixtures'] = rows

# ---------------- unrelated rows: no hidden parser regression ----------------
spec_code = """import sys, json; sys.path.insert(0, sys.argv[1] + '/scripts'); import check_flagship_candidates as C
print(json.dumps({g: C.load_spec(g, sys.argv[1] + '/art/handoff/flagship_assets.csv') for g in sys.argv[2:]}, default=str))"""
games = ['ultimatePoopMachine', 'carWash', 'counting', 'dinoNursery', 'alphabetVillage']
specs = {c: json.loads(subprocess.run([sys.executable, '-c', spec_code, ROOTS[c], *games], capture_output=True, text=True, env=ENV).stdout) for c in ROOTS}
spec_diff = {}
for c in ('C1', 'C2'):
    for g in games:
        a = {e['name']: e for e in specs['C0'][g]}; b = {e['name']: e for e in specs[c][g]}
        changed = sorted(n for n in set(a) | set(b) if a.get(n) != b.get(n))
        spec_diff[f'{c}:{g}'] = changed
nondoor = {k: [n for n in v if 'village_door_open' not in n] for k, v in spec_diff.items()}
padded_rows = [l.split(',')[2] for l in csv_text.splitlines()[1:] if re.search(r'_0\d\.\.\d+\.', l.split(',')[2] if l.count(',') > 2 else '')]
unpadded_kept = all(n in {e['name'] for e in specs['C2']['counting']} for n in ('count_number_0', 'count_number_10')) and \
                all(f'carwash_mud_{i}' in {e['name'] for e in specs['C2']['carWash']} for i in range(3))
R['spec_regression'] = {'changed_names_by_config_and_game': spec_diff, 'non_door_changes': nondoor, 'padded_range_rows_in_sheet': padded_rows,
                        'unpadded_ranges_unchanged (count_number_0..10, carwash_mud_0..2)': unpadded_kept}
say(f"spec parse, every game: non-door entries changed by the patch: {sum(len(v) for v in nondoor.values())}; padded-range rows in the sheet: {padded_rows}; "
    f"unpadded ranges kept: {unpadded_kept}; door names C0 {[e['name'] for e in specs['C0']['alphabetVillage'] if 'door_open' in e['name']][:2]}.. "
    f"C2 {[e['name'] for e in specs['C2']['alphabetVillage'] if 'door_open' in e['name']][:2]}..")
cand_rows = []
for g, ref in CANDIDATES:
    d = os.path.join(W, 'cand', f'{g}_{ref[:7]}'); os.makedirs(d)
    folder = f'art/review/flagships/{g}'
    for n in git('ls-tree', '--name-only', ref, folder + '/').decode().split():
        open(os.path.join(d, os.path.basename(n)), 'wb').write(show(ref, n))
    res = {c: checker(c, d, g) for c in ROOTS}
    strip = lambda r: {k: [x for x in r['all'][k] if 'village_door' not in x] for k in r['all']}
    same_nondoor = strip(res['C0']) == strip(res['C1']) == strip(res['C2'])
    cand_rows.append(dict(game=g, ref=ref[:7], files=len(os.listdir(d)), exits={c: r['exit'] for c, r in res.items()},
                          ok={c: len(r['all']['ok']) for c, r in res.items()}, fails={c: len(r['all']['fails']) for c, r in res.items()},
                          door_lines={c: {k: r[k] for k in ('ok', 'fails', 'missing', 'notes') if r[k]} for c, r in res.items()}, non_door_identical=same_nondoor))
    say(f"cand {g:20} @{ref[:7]}: files {len(os.listdir(d)):3}; exits {[r['exit'] for r in res.values()]}; pass {[len(r['all']['ok']) for r in res.values()]}; "
        f"fails {[len(r['all']['fails']) for r in res.values()]}; non-door results identical C0=C1=C2: {same_nondoor}")
R['existing_candidates'] = cand_rows

# ---------------- classification ----------------
R['classification'] = {
    'confirmed_defects': [
        'D1 checker: numbered-range parser drops zero padding (village_door_open_00..05 -> _0.._5), contradicting the sheet literal, next_3d_batch.csv and the loader; a correct _00.._05 delivery is never checked (C0: notes only), a loader-invisible _0.._5 delivery is what the checker evaluates',
        'D1b checker: the "6 f" clip column is not parsed as a clip, so partial, gapped or extra door frames are not failed as a clip (C0 X3/X5 never FAIL on clip continuity)',
        'D2 sheet: the door row is self-contradictory (24 px margin vs the same canvas/anchor as village_door.png, whose content reaches 4 px); no delivery can satisfy both'],
    'documented_limitations': [
        'loader WonderKit.frames stops at the first gap (documented in its comment): a gapped or unpadded clip silently plays fewer frames or none',
        'the proposed same-silhouette rule compares content boxes (alpha > 8), not every alpha value; frame-by-frame alpha identity stays a QA-script check',
        'proposed patch is against production 49326ac; unmerged branch claude/flagship-checker-clip-groups (8a38a65) edits the same load_spec and needs a rebase'],
    'owner_policy_choices': [
        'D2 policy A (proposed wording): the door clip keeps village_door.png canvas, anchor and silhouette (its 4 px edge) with frame 00 byte-identical - zero in-game jump, matches 7eee1a8',
        'D2 policy B: keep the 24 px margin - requires re-rendering village_door.png itself (not owner-approved yet) or accepting a visible size jump when the clip starts (fixtures X8/X9)',
        'whether frame 00 must be byte-identical to the still (proposed: yes, as for the Dino clips)']}

# ---------------- determinism of this audit (inputs fully pinned) ----------------
ok_all = all(r['ok'] for r in rows) and all(c['non_door_identical'] for c in cand_rows) and not any(nondoor.values()) and applies and unpadded_kept \
         and all('0 fails' in t for t in tests.values())
R['result'] = 'pass' if ok_all else 'see MISS'
say(f"RESULT: {R['result']} ({sum(r['ok'] for r in rows)}/{len(rows)} fixtures as expected; non-door spec/candidate results unchanged; patches apply; checker tests pass under C0/C1/C2)")
open(os.path.join(out, 'audit_results.json'), 'w').write(json.dumps(R, indent=1).replace(W, '<tmp>') + '\n')
open(os.path.join(out, 'audit_output.txt'), 'w').write('\n'.join(lines) + '\n')
shutil.rmtree(W)

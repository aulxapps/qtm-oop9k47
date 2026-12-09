#!/usr/bin/env python3
"""Adversarial mutation/property validation of proposed_checker.patch (claude/village-door-contract-audit @ 14d888f).

Review only; stdlib + Pillow (existing dependency); offline. The proposal is applied ONLY to disposable copies with
`patch`; production files are read with `git show` and never written. Compared for every case:
  CUR  production scripts/check_flagship_candidates.py @ 49326ac (pinned sha256)
  PRO  the same + proposed_checker.patch @ 14d888f (pinned sha256), applied in a temp folder
  MOD  an independent model of the sheet's range notation (written here, no checker code):
       * a range literal <A>..<B> at the end of a file stem names A..B; it is zero-padded to len(A) when A has a leading
         zero and more than one digit, unpadded otherwise; mismatched widths (00..5, 0..05, 00..100), reversed ranges,
         non-digit tokens and digits that run into the prefix without a separator are AMBIGUOUS (recorded, not scored);
       * a padded path range whose clip column is an "N f" count is ONE clip (frames 0..n-1, clip = prefix without the
         trailing '_'); a count different from the range length is AMBIGUOUS;
       * a clip-column range "<stem>_<A>..<B> (...)" names frames of that clip with the same padding rule;
       * parenthesised notes are not names; other columns (format, purpose) never create names;
  LDR  the production loader WonderKit.frames: "<clip>_%02d" from 00 upward, first gap stops, exact ".png", case-sensitive.
Fails closed: any CUR or PRO mismatch against MOD on a non-ambiguous case that is not an already-documented current
defect (D1 padding / D1b clip) is a FAIL. Mutants of the proposal must each be killed by at least one case.
Usage: python3 adversarial_patch_harness.py <repo> <out_dir>"""
import csv
import hashlib
import io
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

BASE = '49326ac4a5487c8433b36b064008bad874e7e2ce'; AUDIT = '14d888fa79f4f2e09df41701ea7d32f315edac4d'
P_CHK, P_CSV, P_TEST = 'scripts/check_flagship_candidates.py', 'art/handoff/flagship_assets.csv', 'scripts/test_flagship_candidates.py'
P_LOADER, P_BASELINE, P_STILL = 'PoopMachine/Wonderverse/Kit/WonderKit.swift', 'art/approved_baseline.json', 'PoopMachine/Art/Sprites/village_door.png'
P_PATCH = 'art/review/qa/villageDoorContractAudit/proposed_checker.patch'
PINS = {(BASE, P_CHK): 'f85f4fc9005ae027c788362a08c4400dcb52775cefbb116d4d13d774fd7de724', (BASE, P_CSV): '7b59601078833205b6b3ba5661e3870d7acb9395ab12a33ad1943cff15b85d42',
        (BASE, P_TEST): '8a8f51cef27120c51bc09cbbaea2f1f9ac997166b6aa38cb037ac52328be37cd', (BASE, P_LOADER): '2a431cafa861598203061d4f45547236528ec6a9d837f20dde08cf823a2ea07a',
        (BASE, P_BASELINE): 'aa426a3e3a9303092d5b4c7406569efd69a2702ffc5a007596bb65b7d3cfc677', (BASE, P_STILL): '9ee8cb9a15cce2427a7b91983ead23d4cefef64c78e6c559ba48bd3a7839143a',
        (AUDIT, P_PATCH): '5466654ba9ee3f0e1d0a91c752519fe6081bf43fdca0bdea939a4ce2cbaadb53'}
SEED = 20261209
CANDIDATES = [('ultimatePoopMachine', BASE), ('carWash', 'f34b7df'), ('counting', 'd259919'), ('dinoNursery', 'fb156ce'),
              ('dinoNursery', 'e0efe07'), ('alphabetVillage', 'adbbc33'), ('alphabetVillage', '7eee1a8')]
repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
ENV = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0', PYTHONHASHSEED='0')
git = lambda *a: subprocess.check_output(['git', '-C', repo, *a], stderr=subprocess.DEVNULL, env=ENV)
show = lambda ref, p: git('show', f'{ref}:{p}')
sha = lambda b: hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()
W = tempfile.mkdtemp(prefix='doorpatchadv_'); lines, R = [], {'seed': SEED}
def say(s=''): print(s); lines.append(s.replace(W, '<tmp>'))

# ---------------- pins ----------------
src = {k: show(*k) for k in PINS}
pin_ok = {f'{k[0][:7]}:{k[1]}': sha(src[k]) == v for k, v in PINS.items()}
R['pins'] = {f'{k[0][:7]}:{k[1]}': {'sha256': sha(src[k]), 'ok': sha(src[k]) == v} for k, v in PINS.items()}
loader = src[(BASE, P_LOADER)].decode(); loader_fmt = 'String(format: "%@_%02d", clip, i)' in loader and 'else { break }' in loader
say(f'pins: {sum(pin_ok.values())}/{len(pin_ok)} match; loader is "<clip>_%02d" from 0 with first-gap stop: {loader_fmt}')
if not all(pin_ok.values()) or not loader_fmt:
    raise SystemExit('FAIL CLOSED: pinned source mismatch')
CHK, CSVT, PATCH = src[(BASE, P_CHK)], src[(BASE, P_CSV)].decode(), src[(AUDIT, P_PATCH)]

# ---------------- apply the proposal (and tampered copies) in disposable folders ----------------
def apply(patch_bytes, tag):
    d = os.path.join(W, 'apply_' + tag); os.makedirs(os.path.join(d, 'scripts'))
    open(os.path.join(d, P_CHK), 'wb').write(CHK); open(os.path.join(d, 'p.patch'), 'wb').write(patch_bytes)
    r = subprocess.run(['patch', '-p1', '-s', '--no-backup-if-mismatch', '-d', d, '-i', 'p.patch'], capture_output=True, text=True)
    return (open(os.path.join(d, P_CHK), 'rb').read() if r.returncode == 0 else None), r.returncode
PRO_B, rc = apply(PATCH, 'pro'); assert rc == 0, 'proposal does not apply'
PRO_SHA = sha(PRO_B)
tamper = {}
t1 = PATCH.replace(b"m.group(2).startswith('0')", b"m.group(2).startswith('1')", 1)
b1, r1 = apply(t1, 't1'); tamper['T1 one-token edit inside a + line'] = {'patch_sha_matches_pin': sha(t1) == PINS[(AUDIT, P_PATCH)], 'applies': r1 == 0,
                                                                     'result_sha_equals_reviewed': b1 is not None and sha(b1) == PRO_SHA}
t2 = PATCH[:len(PATCH) // 2]
b2, r2 = apply(t2, 't2'); tamper['T2 truncated patch'] = {'patch_sha_matches_pin': sha(t2) == PINS[(AUDIT, P_PATCH)], 'applies': r2 == 0, 'result_sha_equals_reviewed': False}
t3 = CHK.replace(b"MARGIN = 24", b"MARGIN = 20", 1)
d3 = os.path.join(W, 'apply_t3'); os.makedirs(os.path.join(d3, 'scripts')); open(os.path.join(d3, P_CHK), 'wb').write(t3); open(os.path.join(d3, 'p.patch'), 'wb').write(PATCH)
r3 = subprocess.run(['patch', '-p1', '-s', '--no-backup-if-mismatch', '-d', d3, '-i', 'p.patch'], capture_output=True, text=True).returncode
tamper['T3 drifted base checker (MARGIN edited) + genuine patch'] = {'base_sha_matches_pin': sha(t3) == PINS[(BASE, P_CHK)], 'applies': r3 == 0,
                                                                    'note': 'patch still applies; only the base-checker pin catches the drift'}
tamper_ok = all(not v.get('patch_sha_matches_pin', True) for k, v in tamper.items() if k[:2] in ('T1', 'T2')) and not tamper['T3 drifted base checker (MARGIN edited) + genuine patch']['base_sha_matches_pin']
R['proposal'] = {'patched_checker_sha256': PRO_SHA, 'tamper': tamper, 'tamper_detected_by_pins': tamper_ok}
say(f'proposal applied in a temp folder only: patched checker sha256 {PRO_SHA[:16]}…; tamper T1/T2/T3 rejected by pins: {tamper_ok} '
    f'(T1 applies {r1 == 0} but differs, T2 applies {r2 == 0}, T3 applies {r3 == 0} -> pins are what fail closed)')

# mutants of the proposal: the suite must kill each one
PRO = PRO_B.decode()
MUTANTS = {
    'M1 padding never kept (= current)': ("pad = len(m.group(2)) if m and len(m.group(2)) > 1 and m.group(2).startswith('0') else 0", "pad = 0"),
    'M2 padding to len(B)': ("pad = len(m.group(2)) if m and len(m.group(2)) > 1 and m.group(2).startswith('0') else 0", "pad = len(m.group(3)) if m else 0"),
    'M3 any padded range is a clip': ("as_clip = bool(pad) and re.match(r'\\s*\\d+\\s*f\\b', r['animation clip (frames)'] or '')", "as_clip = bool(pad)"),
    'M4 clip count without word boundary': ("re.match(r'\\s*\\d+\\s*f\\b',", "re.match(r'\\s*\\d+\\s*f',"),
    'M5 frame index from the last digit only': ("frame=int(n[len(m.group(1)):])", "frame=int(n[-1])"),
    'M6 clip name keeps the trailing underscore': ("clip=m.group(1).rstrip('_')", "clip=m.group(1)"),
}
MUT_SRC = {}
for k, (a, b) in MUTANTS.items():
    assert PRO.count(a) == 1, k; MUT_SRC[k] = PRO.replace(a, b)
CONFIGS = {'CUR': CHK.decode(), 'PRO': PRO, **MUT_SRC}

def mkroot(name, checker_text, csv_text=CSVT):
    r = os.path.join(W, 'root_' + re.sub(r'\W+', '_', name)); os.makedirs(os.path.join(r, 'scripts')); os.makedirs(os.path.join(r, 'art/handoff'))
    os.makedirs(os.path.join(r, 'PoopMachine/Art/Sprites'))
    open(os.path.join(r, P_CHK), 'w').write(checker_text); open(os.path.join(r, P_CSV), 'w').write(csv_text)
    open(os.path.join(r, P_TEST), 'wb').write(src[(BASE, P_TEST)]); open(os.path.join(r, P_BASELINE), 'wb').write(src[(BASE, P_BASELINE)])
    open(os.path.join(r, P_STILL), 'wb').write(src[(BASE, P_STILL)]); return r
ROOTS = {k: mkroot(k, v) for k, v in CONFIGS.items()}

SPEC_CODE = r'''import sys, json; sys.path.insert(0, sys.argv[1] + '/scripts'); import check_flagship_candidates as C
q = json.load(open(sys.argv[2])); out = {}
for cid, (game, path) in q.items():
    try:
        out[cid] = [{k: e.get(k) for k in ('name', 'ext', 'kind', 'clip', 'frame', 'same_as')} for e in C.load_spec(game, path)]
    except Exception as x:
        out[cid] = {'error': type(x).__name__ + ': ' + str(x)[:80]}
print(json.dumps(out))'''
def specs(cfg, queries):
    qf = os.path.join(W, f'q_{re.sub(chr(92) + "W+", "_", cfg)}.json'); json.dump(queries, open(qf, 'w'))
    r = subprocess.run([sys.executable, '-I', '-c', SPEC_CODE, ROOTS[cfg], qf], capture_output=True, text=True, env=ENV)
    return json.loads(r.stdout)

# ---------------- independent model ----------------
NOTE = re.compile(r'\s*\([^)]*\)')
FOLDER = re.compile(r'(?:PoopMachine/)?(?:[A-Z][A-Za-z]*/)*')
def model_range(stem, clipcol):
    """(names, kind_if_clip, ambiguity, padded) for a stem containing '..'."""
    if stem.count('..') != 1 or '...' in stem: return None, None, 'malformed dots in the range', False
    left, right = stem.split('..')
    ml = re.match(r'^(.*?)(\d+)$', left); ll = re.match(r'^(.*?_)([a-z])$', left)
    if ll and re.fullmatch(r'[a-z]', right):
        if ll.group(2) > right: return [], None, 'reversed letter range (current and proposed both name nothing, silently)', False
        return [ll.group(1) + chr(c) for c in range(ord(ll.group(2)), ord(right) + 1)], None, None, False
    if not ml or not right.isdigit(): return None, None, f'non-numeric range token {left[-3:]!r}..{right!r}', False
    pre, a, b = ml.group(1), ml.group(2), right; amb = []
    if pre and pre[-1] not in '_-.': amb.append('digits run into the prefix without a separator')
    if int(a) > int(b): return [], None, 'reversed range (current and proposed both name nothing, silently)', False
    padded = len(a) > 1 and a[0] == '0'
    if padded and len(b) != len(a): amb.append(f'mismatched widths {a}..{b}')
    if not padded and len(b) > 1 and b[0] == '0': amb.append(f'unpadded start with padded end {a}..{b}')
    names = [f'{pre}{k:0{len(a) if padded else 0}d}' for k in range(int(a), int(b) + 1)]
    cm = re.match(r'\s*(\d+)\s*f\b', clipcol or '')
    if padded and cm:
        if int(cm.group(1)) != len(names): amb.append(f'clip column says {cm.group(1)} f, range has {len(names)}')
        return names, (pre.rstrip('_'), int(a)), '; '.join(amb) or None, True
    if not padded and cm: amb.append('"N f" clip declared on an unpadded range (loader needs %02d)')
    return names, None, '; '.join(amb) or None, padded
def model_row(r):
    """every entry the row should name: {name: (ext, kind, clip, frame)}, ambiguities, uses_padded_path_range."""
    exp, amb, padded_any = {}, [], False
    for tok in [x.strip() for x in re.split(r' / | \+ ', r['path or key'])]:
        if re.search(r'\(exists?\)', tok) or tok == 'clips': continue
        tok = NOTE.sub('', tok); rest = tok[FOLDER.match(tok).end():]
        stem, ext = os.path.splitext(rest); kind = 'scene' if ext.lower() in ('.jpg', '.jpeg') else 'sprite'
        if '..' in rest and '..' not in stem: amb.append(f'range not at the end of the stem: {rest}'); continue
        if '..' in stem:
            names, clip, a, padded = model_range(stem, r['animation clip (frames)'])
            padded_any |= padded
            if a: amb.append(a)
            if names is None: continue
            for i, n in enumerate(names):
                exp[n] = (ext.lower(), 'frame', clip[0], clip[1] + i) if clip else (ext.lower(), kind, None, None)
            continue
        if '/' in stem:
            head, *alts = stem.split('/'); base = head.rsplit('_', 1)[0] + '_'
            for n in [head] + [base + x for x in alts]: exp[n] = (ext.lower(), kind, None, None)
            continue
        exp[stem] = (ext.lower(), kind, None, None)
    cc = r['animation clip (frames)'] or ''
    if '|' in cc and '..' in cc:
        amb.append('grouped clip notation (not parsed at 49326ac; handled by unmerged 8a38a65)')
    else:
        m = re.match(r'"?([a-z]\w*?)_(\d+)\.\.(\d+)', cc)
        if m:
            w = len(m.group(2))
            for k in range(int(m.group(2)), int(m.group(3)) + 1): exp[f'{m.group(1)}_{k:0{w}d}'] = ('.png', 'frame', m.group(1), k)
    return exp, amb, padded_any
def loader_ok(names, clip):
    return names == [f'{clip}_{k:02d}' for k in range(len(names))]

# ---------------- cases: real rows + generated rows ----------------
HEAD = 'game,kind,path or key,pixels,format,animation clip (frames),purpose / prompt'
FMT = '"Pre-rendered 3D, sRGB, transparent PNG (RGBA), trimmed with 24 px clear margin"'
cases = {}
rows = list(csv.DictReader(io.StringIO(CSVT)))
raw_rows = CSVT.splitlines()[1:]
for i, (r, raw) in enumerate(zip(rows, raw_rows), start=2):
    if r['kind'] != 'art': continue
    if '..' in r['path or key'] or '..' in (r['animation clip (frames)'] or ''):
        cases[f'real:L{i}'] = dict(source='real', game=r['game'], line=raw)
    elif i in (2, 5, 9, 12, 13, 18, 20, 21):
        cases[f'unrelated:L{i}'] = dict(source='real-unrelated', game=r['game'], line=raw)
def gen(cid, path, clipcol='', fmt=FMT, purpose='synthetic', pixels='128x128'):
    q = lambda s: '"' + s.replace('"', '""') + '"' if (',' in s or '"' in s) else s
    cases[cid] = dict(source='generated', game='synthGame', line=f'synthGame,art,{q(path)},{pixels},{fmt},{q(clipcol)},{q(purpose)}')
for w in (1, 2, 3):
    for n in (1, 2, 6, 10, 11):
        for s in (0, 1):
            a, b = (str(s), str(s + n - 1)) if w == 1 else (f'{s:0{w}d}', f'{s + n - 1:0{w}d}')
            for cc in ('', f'{n} f'):
                gen(f'gen:w{w}:n{n}:s{s}:{"clip" if cc else "still"}', f'PoopMachine/Art/Sprites/syn_seq_{a}..{b}.png', cc)
SPECIAL = [
    ('num-token gear2', 'PoopMachine/Art/Sprites/syn_gear2_00..05.png', '6 f'), ('num-token x10', 'PoopMachine/Art/Sprites/syn_x10_00..05.png', '6 f'),
    ('num-token a1b2c3', 'PoopMachine/Art/Sprites/syn_a1b2c3_0..3.png', ''), ('num-token run-in', 'PoopMachine/Art/Sprites/synx10..12.png', ''),
    ('num-token 2024 year', 'PoopMachine/Art/Sprites/syn_2024_00..05.png', '6 f'),
    ('multi-dot prefix', 'PoopMachine/Art/Sprites/syn.v2_00..05.png', '6 f'), ('multi-dot suffix', 'PoopMachine/Art/Sprites/syn_00..05.final.png', '6 f'),
    ('double ext', 'PoopMachine/Art/Sprites/syn_00..05.png.png', '6 f'),
    ('ext upper', 'PoopMachine/Art/Sprites/syn_up_00..05.PNG', '6 f'), ('ext jpg', 'PoopMachine/Art/Scenes/syn_scene_00..02.jpg', ''),
    ('malformed 00..5', 'PoopMachine/Art/Sprites/syn_m1_00..5.png', '6 f'), ('malformed 0..05', 'PoopMachine/Art/Sprites/syn_m2_0..05.png', '6 f'),
    ('malformed 00..100', 'PoopMachine/Art/Sprites/syn_m3_00..100.png', ''), ('malformed triple dot', 'PoopMachine/Art/Sprites/syn_m4_00...05.png', '6 f'),
    ('reversed 05..00', 'PoopMachine/Art/Sprites/syn_m5_05..00.png', '6 f'), ('letter-digit a..05', 'PoopMachine/Art/Sprites/syn_m6_a..05.png', ''),
    ('empty start ..05', 'PoopMachine/Art/Sprites/syn_m7_..05.png', ''), ('reversed letters z..a', 'PoopMachine/Art/Sprites/syn_m8_z..a.png', ''),
    ('notes "6 frames"', 'PoopMachine/Art/Sprites/syn_n1_00..05.png', '6 frames'), ('notes "approx 6 f"', 'PoopMachine/Art/Sprites/syn_n2_00..05.png', 'approx 6 f'),
    ('notes "(6 f)"', 'PoopMachine/Art/Sprites/syn_n3_00..05.png', '(6 f)'), ('notes "6f"', 'PoopMachine/Art/Sprites/syn_n4_00..05.png', '6f'),
    ('notes "6 f per egg"', 'PoopMachine/Art/Sprites/syn_n5_00..05.png', '6 f per egg'), ('count mismatch 8 f', 'PoopMachine/Art/Sprites/syn_n6_00..05.png', '8 f'),
    ('clip col is its own range', 'PoopMachine/Art/Sprites/syn_base.png', 'syn_other_00..05 (6 f)'),
    ('path note mentions range', 'PoopMachine/Art/Sprites/syn_still_n7.png (not syn_x_00..05)', ''),
    ('unpadded range + N f', 'PoopMachine/Art/Sprites/syn_u_0..5.png', '6 f'),
]
for name, p, cc in SPECIAL: gen(f'special:{name}', p, cc)
gen('special:silhouette text on unpadded row', 'PoopMachine/Art/Sprites/syn_s_0..2.png', '3 f', fmt='"same canvas, anchor and silhouette as other.png"')
gen('special:purpose mentions 00..05', 'PoopMachine/Art/Sprites/syn_p.png', '', purpose='frames syn_p_00..05 later')
gen('unrelated:alternatives', 'PoopMachine/Art/Sprites/syn_a.png / syn_b.png', '', pixels='128x128 / 64x64')
gen('unrelated:slash group', 'PoopMachine/Art/Sprites/syn_egg_x/y/z.png', '')
gen('unrelated:exists + new', 'PoopMachine/Art/Objects/syn_old.png (exists) + syn_new.png', '')
gen('unrelated:background', 'PoopMachine/Art/Scenes/syn_bg.jpg', '', fmt='"JPG q90, opaque"', pixels='2048x3072')
rng = random.Random(SEED); TOK = ['syn_r_', 'syn_r2_', 'syn_rx10_', 'syn_r.v_', 'syn_r_9_']; CC = ['', '{n} f', '{n} f, loop', '{n} frames', 'approx {n} f', '{m} f']
for k in range(48):
    w = rng.choice([1, 2, 3]); n = rng.choice([1, 2, 6, 10, 11]); s = rng.choice([0, 1, 2]); tok = rng.choice(TOK); cc = rng.choice(CC).format(n=n, m=n + 2)
    a, b = (str(s), str(s + n - 1)) if w == 1 else (f'{s:0{w}d}', f'{s + n - 1:0{w}d}')
    gen(f'seeded:{k:02d}', f'PoopMachine/Art/Sprites/{tok}{a}..{b}.png', cc)
for cid, c in cases.items():
    p = os.path.join(W, 'cases', re.sub(r'\W+', '_', cid) + '.csv'); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w').write(HEAD + '\n' + c['line'] + '\n'); c['csv'] = p
    c['row'] = next(csv.DictReader(io.StringIO(HEAD + '\n' + c['line'] + '\n')))
say(f"cases: {sum(c['source'] == 'real' for c in cases.values())} real range rows, {sum(c['source'] == 'real-unrelated' for c in cases.values())} real unrelated rows, "
    f"{sum(c['source'] == 'generated' for c in cases.values())} generated (seed {SEED}, 48 seeded)")

# ---------------- run: spec discovery per configuration ----------------
Q = {cid: (c['game'], c['csv']) for cid, c in cases.items()}
SP = {cfg: specs(cfg, Q) for cfg in CONFIGS}
matrix = []; mismatch = []
for cid, c in cases.items():
    exp, amb, padded_any = model_row(c['row'])
    got, res = {}, {}
    for cfg in CONFIGS:
        e = SP[cfg][cid]
        if isinstance(e, dict): got[cfg] = e; res[cfg] = 'error'; continue
        got[cfg] = {x['name']: (x['ext'], x['kind'], x['clip'], x['frame']) for x in e}
        res[cfg] = 'match' if {k: tuple(v) for k, v in got[cfg].items()} == exp else 'differs'
    clips = {}
    for n, (_, k, cl, fr) in exp.items():
        if k == 'frame': clips.setdefault(cl, []).append((fr, n))
    ldr = {cl: loader_ok([n for _, n in sorted(v)], cl) for cl, v in clips.items()}
    same_cur_pro = got['CUR'] == got['PRO']
    if amb:
        verdict, status = 'ambiguous', ('CUR = PRO' if same_cur_pro else 'PRO differs from CUR')
    else:
        verdict = 'scored'; status = 'ok'
        if res['PRO'] != 'match': status = 'FAIL: PRO != model'
        elif res['CUR'] != 'match' and not padded_any: status = 'FAIL: CUR != model (unexplained)'
    first = lambda g: (sorted(g)[:2] + ([f'… n={len(g)}'] if len(g) > 2 else [])) if 'error' not in g else g
    matrix.append(dict(id=cid, source=c['source'], line=c['line'], model=first(exp), ambiguity=amb, CUR=res['CUR'], PRO=res['PRO'],
                       cur_note='documented current defect D1/D1b (padded path range)' if res['CUR'] != 'match' and padded_any else '',
                       loader_loads_whole_clip=ldr, status=status, verdict=verdict, CUR_names=first(got['CUR']), PRO_names=first(got['PRO']),
                       mutants={k: res[k] for k in MUTANTS}))
    if status.startswith('FAIL'): mismatch.append(cid)
scored = [r for r in matrix if r['verdict'] == 'scored']
say(f"spec discovery: {len(scored)} scored cases: PRO == model {sum(r['PRO'] == 'match' for r in scored)}/{len(scored)}; "
    f"CUR == model {sum(r['CUR'] == 'match' for r in scored)}/{len(scored)} (all CUR misses are the documented padding defect: "
    f"{all(r['CUR'] == 'match' or r['cur_note'] for r in scored)}); ambiguous {len(matrix) - len(scored)}; unexplained mismatches {len(mismatch)}")
killed = {}
for k in MUTANTS:
    kills = [r['id'] for r in scored if r['mutants'][k] != r['PRO']]
    killed[k] = kills[:4] + ([f'+{len(kills) - 4} more'] if len(kills) > 4 else [])
say('mutants killed: ' + '; '.join(f"{k.split(' ')[0]} {'yes' if v else 'NO'} ({len(v)} shown)" for k, v in killed.items()))
amb_rows = [r for r in matrix if r['verdict'] == 'ambiguous']
say('ambiguous inputs (recorded, CUR vs PRO): ' + '; '.join(f"{r['id']} [{r['ambiguity'][0][:46]}] {r['status']}" for r in amb_rows[:40]))

# ---------------- run(): file discovery with whole-folder fixtures ----------------
def png(p, size=(128, 128)):
    im = Image.new('RGBA', size, (0, 0, 0, 0)); im.paste((200, 180, 240, 255), (30, 30, 98, 98)); im.save(p, format='PNG')
FX_ROW = 'synthGame,art,PoopMachine/Art/Sprites/syn_clip_00..05.png,128x128,' + FMT + ',6 f,synthetic'
FX_ROW1 = 'synthGame,art,PoopMachine/Art/Sprites/syn_clip_01..06.png,128x128,' + FMT + ',6 f,synthetic'
fx_csv = {'00': os.path.join(W, 'fx00.csv'), '01': os.path.join(W, 'fx01.csv')}
open(fx_csv['00'], 'w').write(HEAD + '\n' + FX_ROW + '\n'); open(fx_csv['01'], 'w').write(HEAD + '\n' + FX_ROW1 + '\n')
def fx(name, files, row='00'):
    d = os.path.join(W, 'fx', name); os.makedirs(d)
    for f in files: png(os.path.join(d, f))
    json.dump({'files': [{'file': f, 'sha256': sha(open(os.path.join(d, f), 'rb').read())} for f in sorted(files)]}, open(os.path.join(d, 'manifest.json'), 'w'))
    return d, row
P = lambda ks, fmt='{:02d}', ext='.png', pre='syn_clip_': [f'{pre}{fmt.format(k)}{ext}' for k in ks]
FX = {
    'F0 exact _00.._05': (P(range(6)), True), 'F1 unpadded _0.._5': (P(range(6), '{}'), False), 'F2 mixed (_2)': (P([0, 1, 3, 4, 5]) + ['syn_clip_2.png'], False),
    'F3 gap (no _03)': (P([0, 1, 2, 4, 5]), False), 'F4 duplicate _02 + _2': (P(range(6)) + ['syn_clip_2.png'], False), 'F5 extra after (_06)': (P(range(7)), False),
    'F6 upper-case extension _03.PNG': (P([0, 1, 2, 4, 5]) + ['syn_clip_03.PNG'], False), 'F7 wrong ext _03.jpg': (P([0, 1, 2, 4, 5]) + ['syn_clip_03.jpg'], False),
    'F8 upper-case name SYN_CLIP_03': (P([0, 1, 2, 4, 5]) + ['SYN_CLIP_03.png'], False), 'F9 multi-dot _03.final.png': (P([0, 1, 2, 4, 5]) + ['syn_clip_03.final.png'], False),
    'F10 width 3 (_000.._005)': (P(range(6), '{:03d}'), False), 'F11 only _00': (P([0]), False),
}
RUN_CODE = r'''import sys, json; sys.path.insert(0, sys.argv[1] + '/scripts'); import check_flagship_candidates as C
q = json.load(open(sys.argv[2])); out = {}
for k, (d, csvp) in q.items():
    r = C.run(d, 'synthGame', csv_path=csvp); out[k] = {x: sorted(r[x]) for x in ('ok', 'fails', 'missing', 'notes')}
print(json.dumps(out))'''
fq = {}
for name, (files, conform) in FX.items():
    d, rowk = fx(name.split(' ')[0], files); fq[name] = (d, fx_csv[rowk])
d, _ = fx('F12', P(range(1, 7)), '01'); fq['F12 range 01..06 with extra before (_00)'] = (d, fx_csv['01'])
os.makedirs(os.path.join(W, 'fx', 'F12b')); [png(os.path.join(W, 'fx', 'F12b', f)) for f in P(range(0, 7))]
json.dump({'files': [{'file': f, 'sha256': sha(open(os.path.join(W, 'fx', 'F12b', f), 'rb').read())} for f in P(range(0, 7))]}, open(os.path.join(W, 'fx', 'F12b', 'manifest.json'), 'w'))
fq['F13 range 01..06 with extra before _00 and in-range _01.._06'] = (os.path.join(W, 'fx', 'F12b'), fx_csv['01'])
FX['F12 range 01..06 with extra before (_00)'] = (P(range(1, 7)), True); FX['F13 range 01..06 with extra before _00 and in-range _01.._06'] = (P(range(0, 7)), False)
fx_csv['u'] = os.path.join(W, 'fxu.csv'); open(fx_csv['u'], 'w').write(HEAD + '\n' + 'synthGame,art,PoopMachine/Art/Sprites/syn_u_0..5.png,128x128,' + FMT + ',,synthetic\n')
d, _ = fx('F14', P(range(5), '{}', pre='syn_u_') + ['syn_u_5.PNG'], 'u'); fq['F14 unpadded still row with syn_u_5.PNG (pre-existing case check)'] = (d, fx_csv['u'])
FX['F14 unpadded still row with syn_u_5.PNG (pre-existing case check)'] = (P(range(5), '{}', pre='syn_u_') + ['syn_u_5.PNG'], False)
qf = os.path.join(W, 'runq.json'); json.dump(fq, open(qf, 'w'))
RUNS = {cfg: json.loads(subprocess.run([sys.executable, '-I', '-c', RUN_CODE, ROOTS[cfg], qf], capture_output=True, text=True, env=ENV).stdout) for cfg in ('CUR', 'PRO')}
def verdict(r):
    if r['fails']: return 'FAIL'
    return 'PASS' if r['ok'] and not r['missing'] else 'INCOMPLETE'
def ldr_frames(files):
    k = 0
    while f'syn_clip_{k:02d}.png' in files: k += 1
    return k if any(f.startswith('syn_clip_') for f in files) else None
fx_rows = []
for name, (files, conform) in FX.items():
    v = {cfg: verdict(RUNS[cfg][name]) for cfg in RUNS}
    model_ok = conform
    ok_ = (v['PRO'] == 'PASS') == model_ok
    note = ''
    if 'F6' in name or 'F14' in name: note = 'checker lower-cases extensions; the bundle lookup is case-sensitive on device (pre-existing, CUR and PRO alike)'
    if 'F12' in name and 'before' in name and conform: note = 'range starts at 01: the loader (from _00) finds 0 frames; sheet notation allows it, loader does not'
    fx_rows.append(dict(id=name, files=len(files), model='conforms' if conform else 'violates', CUR=v['CUR'], PRO=v['PRO'], loader_frames=ldr_frames(set(files)),
                        PRO_matches_model=ok_, note=note, PRO_fails=RUNS['PRO'][name]['fails'][:2], CUR_fails=RUNS['CUR'][name]['fails'][:2]))
say('file discovery (run()): ' + '; '.join(f"{r['id'].split(' ')[0]} model {r['model'][:4]} CUR {r['CUR']} PRO {r['PRO']} ldr {r['loader_frames']}{'' if r['PRO_matches_model'] else ' <MISMATCH>'}" for r in fx_rows))

# ---------------- production tests, candidates, future permanent test ----------------
tests = {cfg: subprocess.run([sys.executable, '-I', os.path.join(ROOTS[cfg], P_TEST)], capture_output=True, text=True, env=ENV).stdout.strip().splitlines()[-1] for cfg in ('CUR', 'PRO')}
cand = []
for g, ref in CANDIDATES:
    d = os.path.join(W, 'cand', f'{g}_{ref[:7]}'); os.makedirs(d)
    for n in git('ls-tree', '--name-only', ref, f'art/review/flagships/{g}/').decode().split(): open(os.path.join(d, os.path.basename(n)), 'wb').write(show(ref, n))
    res = {}
    for cfg in ('CUR', 'PRO'):
        r = subprocess.run([sys.executable, '-I', os.path.join(ROOTS[cfg], P_CHK), d, '--game', g, '--json'], capture_output=True, text=True, env=ENV)
        j = json.loads(r.stdout); res[cfg] = {k: sorted(str(x).replace(d, '<dir>') for x in j[k]) for k in ('ok', 'fails', 'missing', 'notes')}
    nd = lambda r: {k: [x for x in v if 'village_door' not in x] for k, v in r.items()}
    cand.append(dict(game=g, ref=ref[:7], non_door_identical=nd(res['CUR']) == nd(res['PRO']), CUR_ok=len(res['CUR']['ok']), PRO_ok=len(res['PRO']['ok']),
                     door_PRO={k: len([x for x in v if 'village_door' in x]) for k, v in res['PRO'].items()}))
test_src = src[(BASE, P_TEST)].decode()
anchor = "print(f'Flagship candidate preflight (synthetic fixtures, 13 rule groups): {len(FAILS)} fails')"
assert test_src.count(anchor) == 1
addition = '''# 14. zero-padded path ranges keep their padding; a padded range with an 'N f' clip column is one whole clip
door = [e for e in C.load_spec('alphabetVillage', CSV) if e['name'].startswith('village_door_open_')]
check([e['name'] for e in door] == [f'village_door_open_{k:02d}' for k in range(6)], f"door frames are _00.._05 ({[e['name'] for e in door]})")
check(all(e['kind'] == 'frame' and e['clip'] == 'village_door_open' and e['frame'] == k for k, e in enumerate(door)), 'door range is one clip')
check([e['name'] for e in C.load_spec('counting', CSV) if e['kind'] == 'sprite' and e['name'].startswith('count_number_')] ==
      [f'count_number_{k}' for k in range(11)], 'unpadded ranges stay unpadded')
with tempfile.TemporaryDirectory() as b:
    sheet = P(b, 'sheet.csv'); d = P(b, 'cand'); os.makedirs(d)
    open(sheet, 'w').write('game,kind,path or key,pixels,format,animation clip (frames),purpose / prompt\\n'
                           'synthGame,art,PoopMachine/Art/Sprites/syn_clip_00..05.png,128x128,"transparent PNG (RGBA), trimmed with 24 px clear margin",6 f,t\\n')
    for k in (0, 1, 2, 4, 5): sprite(P(d, f'syn_clip_{k:02d}.png'), (128, 128), (30, 30, 98, 98))
    manifest(d); r = C.run(d, 'synthGame', csv_path=sheet)
    check(any('a clip is delivered whole' in f for f in r['fails']), f"partial padded clip fails whole ({r['fails']})")
    sprite(P(d, 'syn_clip_03.png'), (128, 128), (30, 30, 98, 98)); sprite(P(d, 'syn_clip_3.png'), (128, 128), (30, 30, 98, 98)); manifest(d)
    r = C.run(d, 'synthGame', csv_path=sheet)
    check(any('syn_clip_3.png' in f and 'beyond' in f for f in r['fails']), f"unpadded spelling beside the padded clip fails ({r['fails']})")

'''
test_new = test_src.replace(anchor, addition + anchor.replace('13 rule groups', '14 rule groups'))
import difflib  # noqa: E402
future = ''.join(difflib.unified_diff(test_src.splitlines(True), test_new.splitlines(True), f'a/{P_TEST}', f'b/{P_TEST}'))
os.makedirs(out, exist_ok=True); open(os.path.join(out, 'future_permanent_test.patch'), 'w').write(future)
rg = {}
for cfg in ('CUR', 'PRO'):
    rr = os.path.join(W, f'rg_{cfg}'); shutil.copytree(ROOTS[cfg], rr)
    pr = subprocess.run(['patch', '-p1', '-s', '--no-backup-if-mismatch', '-d', rr, '-i', os.path.join(out, 'future_permanent_test.patch')], capture_output=True).returncode
    t = subprocess.run([sys.executable, '-I', os.path.join(rr, P_TEST)], capture_output=True, text=True, env=ENV)
    rg[cfg] = {'applies': pr == 0, 'exit': t.returncode, 'summary': (t.stdout.strip().splitlines() or [''])[-1] if t.stdout else t.stderr.strip().splitlines()[-1]}
red_green = rg['CUR']['exit'] != 0 and rg['PRO']['exit'] == 0 and rg['CUR']['applies'] and rg['PRO']['applies']
say(f"production checker tests: CUR [{tests['CUR']}] PRO [{tests['PRO']}]")
say('existing candidates non-door identical CUR vs PRO: ' + ', '.join(f"{c_['game']}@{c_['ref']} {c_['non_door_identical']} ({c_['CUR_ok']}/{c_['PRO_ok']} ok)" for c_ in cand))
say(f"future permanent test (NOT applied): red under CUR {rg['CUR']['exit'] != 0} [{rg['CUR']['summary'][:70]}], green under PRO {rg['PRO']['exit'] == 0} [{rg['PRO']['summary'][:70]}]")

# ---------------- verdict ----------------
fx_ok = all(r['PRO_matches_model'] for r in fx_rows if r['id'].split(' ')[0] not in ('F6', 'F12', 'F14'))
case_pre_existing = next(r for r in fx_rows if r['id'].startswith('F14'))['CUR'] == 'PASS'
R['upper_case_extension_accepted_by_current_checker'] = case_pre_existing
all_killed = all(killed.values())
R.update(matrix=matrix, mismatches=mismatch, mutants_killed=killed, file_discovery=fx_rows, production_tests=tests, candidates=cand, future_test=rg)
findings = {
    'confirmed_regressions_introduced_by_the_patch': [] if not mismatch and all(c_['non_door_identical'] for c_ in cand) and 'PRO' in tests and '0 fails' in tests['PRO'] else mismatch,
    'parser_ambiguities_pre_existing_CUR_and_PRO_alike': [
        'reversed ranges (05..00, z..a) silently name nothing (no failure, no note)',
        'malformed literals (00...05, a..05, ..05, 00..05.final.png, 00..05.png.png) silently become one literal file name or nothing',
        'digits running into the range (synx10..12) are read greedily as 10..12',
        'the checker lower-cases extensions (.PNG accepted; shown for the CURRENT checker by fixture F14) while the iOS bundle lookup on device is case-sensitive'],
    'ambiguities_specific_to_the_patch': [
        'mismatched widths (00..5, 00..100) are padded to len(A); 0..05 stays unpadded',
        'the "N f" count is not compared with the range length (00..05 with "8 f" is still a 6-frame clip)',
        'padding widths other than 2 (000..005) and ranges not starting at 00 are accepted although the loader (%02d from 00) can never load them',
        'an "N f" clip column on an unpadded range (0..5) is not a clip, so continuity is not enforced there'],
    'not_ambiguous_verified': ['"6 frames", "approx 6 f", "(6 f)" are not clips; "6f" and "6 f per egg" are; format/purpose/note text never creates names']}
R['findings'] = findings
ok_all = not mismatch and all_killed and fx_ok and case_pre_existing and red_green and all(c_['non_door_identical'] for c_ in cand) and all('0 fails' in t for t in tests.values()) and tamper_ok
R['result'] = 'pass' if ok_all else 'FAIL'
say(f"RESULT: {R['result']} (unexplained mismatches {len(mismatch)}; mutants killed {sum(bool(v) for v in killed.values())}/{len(killed)}; file discovery as modelled {fx_ok}; "
    f"red/green {red_green}; candidates identical {all(c_['non_door_identical'] for c_ in cand)}; tamper caught {tamper_ok})")
open(os.path.join(out, 'adversarial_results.json'), 'w').write(json.dumps(R, indent=1, default=list).replace(W, '<tmp>') + '\n')
open(os.path.join(out, 'adversarial_output.txt'), 'w').write('\n'.join(lines) + '\n')
shutil.rmtree(W)
if not ok_all: sys.exit(1)

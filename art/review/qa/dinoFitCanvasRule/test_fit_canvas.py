#!/usr/bin/env python3
"""Tests for check_fit_canvas.py on DISPOSABLE copies only (offline; reads refs with `git show`; never touches the repo).

1. every pinned fit clip (6 primary + 3 alternates) is extracted to a temp folder with the bundled still -> must PASS
   with pins (R1-R8), and its decoded contact must agree with Pillow;
2. reject tests on copies of the T-rex happy clip (the clip with the largest strict jump), each expected to FAIL on
   the named rule: wrong dimensions, missing frame, extra frame, frame 00 swapped (+ manifest rehashed), inconsistent
   base hash, pixel tamper with manifest rehashed (pins only), contact drift, wrong still, the strict 760x900 set of
   the same clip, unsupported PNG, visible pixel in the margin band, wrong manifest still hash;
3. cross-check: the recorded 14-window placement lines of the original QA runs for each pinned ref.
Pillow is used only to re-encode tampered copies and for the agreement check (an existing dependency); the checker
itself is stdlib-only. Usage: python3 test_fit_canvas.py <repo> <out_dir>"""
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
HERE = os.path.dirname(os.path.abspath(__file__))
CHK = os.path.join(HERE, 'check_fit_canvas.py'); PINS = os.path.join(HERE, 'fit_clip_pins.json')
git = lambda *a: subprocess.check_output(['git', '-C', repo, *a], stderr=subprocess.DEVNULL)
sha = lambda b: hashlib.sha256(b).hexdigest()
pins = json.load(open(PINS)); PROD = pins['production_ref']
lines, R = [], {'pinned': {}, 'rejects': [], 'placement': {}}
def say(s=''): print(s); lines.append(s)
work = tempfile.mkdtemp(prefix='fitcanvas_')
stills = {}
for c in ('longneck', 'trex', 'triceratops'):
    p = os.path.join(work, f'obj_baby_{c}.png'); open(p, 'wb').write(git('show', f'{PROD}:PoopMachine/Art/Objects/obj_baby_{c}.png')); stills[c] = p
def extract(pin, dest):
    os.makedirs(dest)
    for n in pin['frames']: open(os.path.join(dest, n), 'wb').write(git('show', f"{pin['ref']}:{pin['folder']}/{n}"))
    open(os.path.join(dest, 'manifest.json'), 'wb').write(git('show', f"{pin['ref']}:{pin['folder']}/manifest.json"))
def run(d, clip, still, pin_id=None):
    cmd = [sys.executable, '-I', CHK, d, still, clip] + (['--pins', PINS, '--pin', pin_id] if pin_id else [])
    r = subprocess.run(cmd, capture_output=True, text=True); return r.returncode, r.stdout.strip().splitlines()
def contact_pil(p):
    a = np.asarray(Image.open(p).convert('RGBA'))[..., 3] > 8; b = int(np.flatnonzero(a.any(1))[-1]); xs = np.flatnonzero(a[b]); return [b, int(xs[0]), int(xs[-1]), int(xs.size)]

say('1. pinned fit clips (disposable copies, rules R1-R8):')
for cid, pin in pins['clips'].items():
    d = os.path.join(work, cid); extract(pin, d); char = pin['clip'].split('_')[1]
    rc, outl = run(d, pin['clip'], stills[char], cid)
    agree = all(contact_pil(os.path.join(d, n)) == contact_pil(stills[char]) for n in pin['frames'])
    R['pinned'][cid] = {'ref': pin['ref'], 'role': pin['role'], 'rc': rc, 'result': outl[-1], 'pillow_contact_agrees': agree}
    say(f"   {cid:28} {pin['ref'][:7]} {pin['canvas']:8} rc {rc} | {outl[-1][:60]} | Pillow contact agrees: {agree}")

say('2. reject tests on copies of trex_happy (each must FAIL on the named rule):')
base_pin = pins['clips']['trex_happy']; clip = base_pin['clip']
def fresh(name):
    d = os.path.join(work, 'rej_' + name); extract(base_pin, d); return d
def rehash(d, fname, also_base=False):
    mp = os.path.join(d, 'manifest.json'); m = json.load(open(mp)); h = sha(open(os.path.join(d, fname), 'rb').read())
    for e in m['files']:
        if e['file'] == fname:
            e['sha256'] = h
            if also_base:
                for k in ('base_sha256', 'original_sha256'):
                    if k in e: e[k] = h
    json.dump(m, open(mp, 'w'), indent=1)
def edit_png(p, fn, mode='RGBA'):
    a = np.asarray(Image.open(p).convert('RGBA')).copy(); a = fn(a); Image.fromarray(a, 'RGBA').convert(mode).save(p)
F = lambda d, i: os.path.join(d, f'{clip}_{i:02d}.png')
def t_wrong_dims(d):
    im = Image.open(F(d, 3)).convert('RGBA'); c = Image.new('RGBA', (760, 900)); c.alpha_composite(im, (75, 8)); c.save(F(d, 3)); rehash(d, F(d, 3).split('/')[-1]); return None
def t_missing(d): os.remove(F(d, 5))
def t_extra(d): shutil.copy(F(d, 1), os.path.join(d, f'{clip}_08.png'))
def t_swap00(d): shutil.copy(F(d, 1), F(d, 0)); rehash(d, f'{clip}_00.png', also_base=True)
def t_base(d):
    mp = os.path.join(d, 'manifest.json'); m = json.load(open(mp)); m['files'][0]['base_sha256'] = '0' * 64; json.dump(m, open(mp, 'w'))
def t_pixel(d):
    edit_png(F(d, 2), lambda a: (a.__setitem__((300, 300, 0), (int(a[300, 300, 0]) + 7) % 256), a)[1]); rehash(d, f'{clip}_02.png')
def t_contact(d):
    def f(a):                                          # copy the contact row's most opaque pixel 12 px further left
        b = 879; src = a[b, int(np.argmax(a[b, :, 3])), :].copy(); a[b, 218:230, :] = src; return a
    edit_png(F(d, 4), f); rehash(d, f'{clip}_04.png')
def t_band(d):
    edit_png(F(d, 6), lambda a: (a.__setitem__((300, 1), (255, 200, 120, 255)), a)[1]); rehash(d, f'{clip}_06.png')
def t_unsupported(d): edit_png(F(d, 2), lambda a: a, mode='RGB'); rehash(d, f'{clip}_02.png')
def t_still_hash(d):
    mp = os.path.join(d, 'manifest.json'); m = json.load(open(mp)); m['still'] = 'PoopMachine/Art/Objects/obj_baby_trex.png sha256 ' + 'f' * 64; json.dump(m, open(mp, 'w'))
TESTS = [('wrong dimensions (frame 03 re-canvassed to 760x900, rehashed)', t_wrong_dims, 'R3', True),
         ('missing frame 05', t_missing, 'R1', True),
         ('extra frame 08', t_extra, 'R1', True),
         ('frame 00 swapped for frame 01, manifest + base rehashed', t_swap00, 'R4', True),
         ('inconsistent base_sha256 on frame 00', t_base, 'R7', True),
         ('one body pixel changed in frame 02, manifest rehashed (no pins)', t_pixel, None, False),
         ('one body pixel changed in frame 02, manifest rehashed (with pins)', t_pixel, 'R8', True),
         ('contact drift: foot widened in frame 04, rehashed', t_contact, 'R5', True),
         ('visible pixel in the 4 px band of frame 06, rehashed', t_band, 'R6', True),
         ('frame 02 re-saved as RGB (unsupported), rehashed', t_unsupported, 'R2', True),
         ('manifest "still" hash wrong', t_still_hash, 'R7', True)]
for i, (label, fn, rule, use_pins) in enumerate(TESTS):
    d = fresh(f'{i:02d}'); fn(d); rc, outl = run(d, clip, stills['trex'], 'trex_happy' if use_pins else None)
    expect_fail = rule is not None
    ok = (rc == 1 and any(l.startswith(f'FAIL {rule}') for l in outl)) if expect_fail else rc == 0
    R['rejects'].append({'test': label, 'expected': f'FAIL {rule}' if expect_fail else 'PASS (R1-R7 cannot see a consistently rehashed pixel edit)', 'rc': rc, 'first': outl[0], 'ok': ok})
    say(f"   {'ok  ' if ok else 'MISS'} {label}: expected {'FAIL ' + rule if expect_fail else 'PASS'} -> rc {rc} | {outl[0][:95]}")
# wrong still and strict set
d = os.path.join(work, 'rej_wrongstill'); extract(base_pin, d); rc, outl = run(d, clip, stills['longneck'], 'trex_happy')
ok = rc == 1 and any(l.startswith('FAIL R3') for l in outl); R['rejects'].append({'test': 'longneck still given for the T-rex clip', 'expected': 'FAIL R3', 'rc': rc, 'first': outl[0], 'ok': ok})
say(f"   {'ok  ' if ok else 'MISS'} longneck still given for the T-rex clip: expected FAIL R3 -> rc {rc} | {outl[0][:95]}")
d = os.path.join(work, 'rej_strict'); os.makedirs(d)
for n in base_pin['frames']: open(os.path.join(d, n), 'wb').write(git('show', f"713b25c658ff5088888b3e2c344fece966fdc993:art/review/proposals/baby_trex_happy_expression/spec/{n}"))
open(os.path.join(d, 'manifest.json'), 'wb').write(git('show', '713b25c658ff5088888b3e2c344fece966fdc993:art/review/proposals/baby_trex_happy_expression/spec/manifest.json'))
rc, outl = run(d, clip, stills['trex'])
ok = rc == 1 and sum(l.startswith('FAIL R3') for l in outl) == 8; R['rejects'].append({'test': 'strict 760x900 set of the same clip', 'expected': 'FAIL R3 x8', 'rc': rc, 'first': outl[0], 'ok': ok})
say(f"   {'ok  ' if ok else 'MISS'} strict 760x900 set of the same clip (713b25c spec): expected FAIL R3 x8 -> rc {rc} | {sum(l.startswith('FAIL R3') for l in outl)} x R3")

say('3. recorded 14-window placement (original QA of each pinned ref):')
QAOUT = {'longneck_happy': 'art/review/qa/dinoLongneckHappyExpression/layouts/qa_happy_output.txt',
         'longneck_eat': 'art/review/qa/dinoLongneckEatExactContact/layouts/qa_eat_output.txt',
         'trex_happy': 'art/review/qa/dinoTrexHappyExpression/layouts/qa_trex_happy_output.txt',
         'trex_eat': 'art/review/qa/dinoTrexEatExactContact/layouts/qa_trex_eat_output.txt',
         'triceratops_happy': 'art/review/qa/dinoTrikeHappyExpression/layouts/qa_trike_happy_output.txt',
         'triceratops_eat': 'art/review/qa/dinoTrikeEatExactContact/layouts/qa_trike_eat_output.txt',
         'longneck_happy_repaired': 'art/review/qa/dinoLongneckHappy/qa_happy_output.txt',
         'trex_happy_repaired': 'art/review/qa/dinoTrexHappy/qa_trex_happy_output.txt',
         'triceratops_happy_repaired': 'art/review/qa/dinoTrikeHappyExactContact/layouts/qa_trike_happy_output.txt'}
for cid, p in QAOUT.items():
    t = git('show', f"{pins['clips'][cid]['ref']}:{p}").decode()
    pl = [l for l in t.splitlines() if l.startswith('placement:')]; fp = [l for l in t.splitlines() if l.startswith('fit proposal')]
    R['placement'][cid] = {'file': p, 'placement': pl[0] if pl else None, 'fit_line': fp[0] if fp else None, 'result_pass': 'RESULT: pass' in t}
    say(f"   {cid:28} {(pl[0] if pl else 'MISSING')[11:83]} | fit size jump 0 %: {'size jump 0 %' in (fp[0] if fp else '')} | RESULT pass: {'RESULT: pass' in t}")
allok = all(v['rc'] == 0 and v['pillow_contact_agrees'] for v in R['pinned'].values()) and all(x['ok'] for x in R['rejects']) and \
        all(v['placement'] and 'on screen 14/14, inside safe area 14/14, overlap-free 14/14' in v['placement'] and 'size jump 0 %' in (v['fit_line'] or '') and v['result_pass'] for v in R['placement'].values())
R['result'] = 'pass' if allok else 'see failures'
say(f"RESULT: {R['result']} ({len(R['pinned'])} pinned clips PASS, {sum(x['ok'] for x in R['rejects'])}/{len(R['rejects'])} reject tests as expected, {len(R['placement'])} placement records 14/14 with fit jump 0 %)")
os.makedirs(out, exist_ok=True)
json.dump(R, open(os.path.join(out, 'test_results.json'), 'w'), indent=1)
open(os.path.join(out, 'test_output.txt'), 'w').write('\n'.join(lines) + '\n')
shutil.rmtree(work)

#!/usr/bin/env python3
"""Tests for scripts/check_flagship_candidates.py with synthetic fixtures only (temporary folders; no real art,
nothing in the repo is written). Each rule is shown to pass a correct file and to fail a wrong one."""
import hashlib
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_flagship_candidates as C  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

FAILS = []


def check(ok, msg):
    if not ok: FAILS.append(msg)


def sprite(path, size, box, shape='rect', mode='RGBA'):
    """Transparent canvas with one opaque shape filling box (l, t, r, b exclusive)."""
    im = Image.new(mode, size, (0, 0, 0, 0) if mode == 'RGBA' else (255, 255, 255))
    d = ImageDraw.Draw(im); l, t, r, b = box
    (d.ellipse if shape == 'ellipse' else d.rectangle)([l, t, r - 1, b - 1], fill=(240, 220, 200, 255) if mode == 'RGBA' else (200, 200, 200))
    im.save(path, 'PNG')


def scene(path, size=(2048, 3072), fmt='JPEG', mode='RGB'):
    Image.new(mode, size, (250, 246, 236) if mode == 'RGB' else (250, 246, 236, 255)).save(path, fmt, quality=90)


def manifest(d, skip=(), override=None):
    files = {}
    for f in sorted(os.listdir(d)):
        if f == 'manifest.json' or f in skip: continue
        files[f] = hashlib.sha256(open(os.path.join(d, f), 'rb').read()).hexdigest()
    files.update(override or {})
    json.dump({'game': 'ultimatePoopMachine', 'files': [{'file': k, 'sha256': v, 'source': 'synthetic'} for k, v in files.items()]},
              open(os.path.join(d, 'manifest.json'), 'w'))


def good_set(d):
    scene(os.path.join(d, 'upm_bg.jpg'))
    sprite(os.path.join(d, 'upm_machine_body.png'), (1024, 1200), (212, 300, 812, 1176))          # bottom at 1200-24, centred
    for k in range(12):                                                                              # whole wobble clip
        sprite(os.path.join(d, f'upm_machine_wobble_{k:02d}.png'), (1024, 1200), (212 + k, 300, 812 + k, 1176))
    sprite(os.path.join(d, 'upm_gear_big.png'), (384, 384), (24, 24, 360, 360), 'ellipse')         # circular, centred
    sprite(os.path.join(d, 'upm_crank.png'), (384, 384), (100, 60, 284, 324))                       # centre pivot
    sprite(os.path.join(d, 'upm_hopper_lid.png'), (512, 320), (24, 100, 400, 296))                  # hinge bottom-left
    sprite(os.path.join(d, 'upm_poop_0.png'), (384, 384), (60, 60, 324, 324))
    manifest(d)


def run(d, **kw):
    return C.run(d, 'ultimatePoopMachine', **kw)


def fresh():
    t = tempfile.TemporaryDirectory(); good_set(t.name); return t


# 1. nothing delivered: every name listed as missing, nothing fails
with tempfile.TemporaryDirectory() as d:
    r = run(d)
    check(not r['fails'], f'empty folder must not fail: {r["fails"]}')
    check(len(r['missing']) == 16 and r['expected'] == 52, f'empty folder: 16 missing entries / 52 files ({len(r["missing"])}, {r["expected"]})')
    check('upm_machine_body.png' in r['missing'] and 'upm_toilet_swirl_00..11 (12 frames)' in r['missing'], 'missing names are exact')
r = run('/nonexistent/folder/for/test')
check(not r['fails'] and len(r['missing']) == 16, 'an absent folder is "nothing delivered", not a failure')

# 2. a correct partial delivery passes; what is not there yet is listed, not failed
t = fresh(); r = run(t.name)
check(not r['fails'], f'correct candidates must pass: {r["fails"]}')
check(len(r['ok']) == 18, f'18 files pass ({len(r["ok"])})')
check('upm_machine_wobble_00..11 (12 frames)' not in r['missing'] and 'upm_toilet.png' in r['missing'], 'missing list reflects the delivery')
t.cleanup()


def expect_fail(label, mutate, needle, **kw):
    t = fresh(); mutate(t.name); r = run(t.name, **kw)
    check(any(needle in f for f in r['fails']), f'{label}: expected a failure containing {needle!r}, got {r["fails"]}')
    t.cleanup()


P = os.path.join
# 3. exact size
expect_fail('wrong size', lambda d: (sprite(P(d, 'upm_crank.png'), (400, 400), (100, 60, 300, 340)), manifest(d)), 'expected 384x384')
expect_fail('scene size', lambda d: (scene(P(d, 'upm_bg.jpg'), (1024, 1536)), manifest(d)), 'expected 2048x3072')
# 4. formats and modes
expect_fail('PNG without alpha', lambda d: (sprite(P(d, 'upm_poop_0.png'), (384, 384), (60, 60, 324, 324), mode='RGB'), manifest(d)), 'expected RGBA')
expect_fail('scene not JPEG', lambda d: (scene(P(d, 'upm_bg.jpg'), fmt='PNG'), manifest(d)), 'expected JPEG')
expect_fail('scene with alpha', lambda d: (scene(P(d, 'upm_bg.jpg'), fmt='PNG', mode='RGBA'), manifest(d)), 'expected opaque RGB')
expect_fail('undecodable', lambda d: (open(P(d, 'upm_poop_0.png'), 'wb').write(b'not a png'), manifest(d)), 'cannot be decoded')
# 5. margin and emptiness
expect_fail('margin', lambda d: (sprite(P(d, 'upm_poop_0.png'), (384, 384), (10, 60, 324, 324)), manifest(d)), '24 px clear margin')
expect_fail('empty', lambda d: (Image.new('RGBA', (384, 384), (0, 0, 0, 0)).save(P(d, 'upm_poop_0.png')), manifest(d)), 'fully transparent')
# 6. anchors
expect_fail('floating body', lambda d: (sprite(P(d, 'upm_machine_body.png'), (1024, 1200), (212, 200, 812, 1000)), manifest(d)), 'bottom-centre anchor: content bottom')
expect_fail('off-centre body', lambda d: (sprite(P(d, 'upm_machine_body.png'), (1024, 1200), (24, 300, 624, 1176)), manifest(d)), 'content centred at x=')
expect_fail('oval gear', lambda d: (sprite(P(d, 'upm_gear_big.png'), (384, 384), (24, 80, 360, 304), 'ellipse'), manifest(d)), 'not circular')
expect_fail('off-pivot crank', lambda d: (sprite(P(d, 'upm_crank.png'), (384, 384), (24, 24, 200, 200)), manifest(d)), 'centre pivot')
expect_fail('hinge', lambda d: (sprite(P(d, 'upm_hopper_lid.png'), (512, 320), (100, 100, 480, 296)), manifest(d)), 'hinge bottom-left')
# 7. clips: gaps, extras, canvas
expect_fail('clip gap', lambda d: ([os.remove(P(d, f'upm_machine_wobble_{k:02d}.png')) for k in range(6, 12)], manifest(d)), 'missing upm_machine_wobble_06')
expect_fail('clip extra frame', lambda d: (sprite(P(d, 'upm_machine_wobble_12.png'), (1024, 1200), (212, 300, 812, 1176)), manifest(d)), 'beyond the 12-frame clip')
expect_fail('clip canvas', lambda d: (sprite(P(d, 'upm_machine_wobble_03.png'), (1000, 1200), (212, 300, 812, 1176)), manifest(d)), 'upm_machine_wobble_03.png: is 1000x1200')
expect_fail('clip frame no alpha', lambda d: (sprite(P(d, 'upm_machine_wobble_04.png'), (1024, 1200), (212, 300, 812, 1176), mode='RGB'), manifest(d)), 'upm_machine_wobble_04.png: mode RGB')
# 8. manifest
expect_fail('no manifest', lambda d: os.remove(P(d, 'manifest.json')), 'manifest.json missing')
expect_fail('sha mismatch', lambda d: manifest(d, override={'upm_crank.png': '0' * 64}), 'upm_crank.png: SHA-256 differs')
expect_fail('unlisted file', lambda d: manifest(d, skip=('upm_crank.png',)), 'upm_crank.png: not listed in manifest.json')
expect_fail('listed but absent', lambda d: (manifest(d), os.remove(P(d, 'upm_poop_0.png'))), 'lists upm_poop_0.png, which is not in the folder')
# 9. names
expect_fail('duplicate extension', lambda d: (scene(P(d, 'upm_bg.jpeg')), manifest(d)), 'duplicate name')
expect_fail('duplicate case', lambda d: (sprite(P(d, 'UPM_CRANK.png'), (384, 384), (100, 60, 284, 324)), manifest(d)), 'duplicate name')
expect_fail('unknown upm file', lambda d: (sprite(P(d, 'upm_rocket.png'), (384, 384), (60, 60, 324, 324)), manifest(d)), 'upm_rocket.png: not in flagship_assets.csv')
expect_fail('wrong extension', lambda d: (os.rename(P(d, 'upm_poop_0.png'), P(d, 'upm_poop_0.jpg')), manifest(d)), 'expected upm_poop_0.png')
t = fresh(); open(P(t.name, 'notes.txt'), 'w').write('x'); manifest(t.name); r = run(t.name)
check(not r['fails'] and any('notes.txt' in n for n in r['notes']), 'an unrelated file is a note, not a failure')
t.cleanup()
# 10. never replaces an owner-approved file
with tempfile.TemporaryDirectory() as b:
    base = P(b, 'approved.json'); json.dump({'PoopMachine/Art/Sprites/upm_crank.png': 'a' * 64}, open(base, 'w'))
    expect_fail('approved replacement', lambda d: None, 'would replace the owner-approved PoopMachine/Art/Sprites/upm_crank.png', baseline_path=base)
# 11. the real baseline holds no upm_* file today (so nothing approved can be replaced by this delivery)
real = json.load(open(os.path.join(C.ROOT, 'art/approved_baseline.json')))
check(not any('/upm_' in k for k in real), 'approved baseline unexpectedly contains upm_* files')
# 12. identical frames are a note, never a failure
t = fresh()
import shutil  # noqa: E402
shutil.copy(P(t.name, 'upm_machine_wobble_00.png'), P(t.name, 'upm_machine_wobble_05.png')); manifest(t.name); r = run(t.name)
check(not r['fails'] and any('identical bytes' in n for n in r['notes']), f'held frame: note only ({r["fails"]})')
t.cleanup()

# 13. the real sheet's other flagship rows parse to exact files (alternatives, letter ranges, '(exists)' skipped)
CSV = os.path.join(C.ROOT, 'art/handoff/flagship_assets.csv')
dino = {e['name']: e for e in C.load_spec('dinoNursery', CSV)}
check(all(dino.get(n, {}).get('size') == (640, 820) and dino[n]['anchor'] == 'bottom-centre' for n in ('dino_egg_spotty', 'dino_egg_stripy', 'dino_egg_dotty')),
      'dino eggs: three 640x820 bottom-centre files')
check('obj_egg_cracked' not in dino and not any(n.startswith('obj_baby_') for n in dino), "'(exists)' rows are not expected again")
cw = {e['name']: e for e in C.load_spec('carWash', CSV)}
check(cw.get('carwash_drop', {}).get('size') == (64, 128) and 'Sprites' not in cw, 'carwash_drop 64x128; folder names never become files')
abc = [n for n in C.load_spec('alphabetVillage', CSV) if n['name'].startswith('abc_block_') and n['kind'] == 'sprite']
check(len(abc) == 26, f'abc_block_a..z = 26 files ({len(abc)})')

print(f'Flagship candidate preflight (synthetic fixtures, 13 rule groups): {len(FAILS)} fails')
if __name__ == '__main__':                      # check_logic loads this with runpy and reads FAILS: never exit there
    for f in FAILS: print('FAIL', f)
    sys.exit(1 if FAILS else 0)

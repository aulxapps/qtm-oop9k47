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

# 14. grouped clip notation ('a|b|c + _happy_00..07 and _eat_00..07'): exact expansion, fail-closed parsing, and
#     complete / missing / unexpected / duplicate / malformed / wrong-size frames (synthetic fixtures only)
REAL_CSV = os.path.join(C.ROOT, 'art/handoff/flagship_assets.csv')
dino = C.load_spec('dinoNursery', REAL_CSV)
grp = [e for e in dino if e.get('group')]
want = {f'{b}_{s}_{k:02d}' for b in ('baby_longneck', 'baby_trex', 'baby_triceratops') for s in ('happy', 'eat') for k in range(8)}
check({e['name'] for e in grp} == want and len(grp) == 48, f'14: real sheet should give the 48 baby clip frames, got {len(grp)}')
check(all(tuple(e['size']) == (760, 900) and e['path'].startswith('PoopMachine/Art/Objects/') and e['kind'] == 'frame' for e in grp),
      '14: baby clip frames should be 760x900 in Art/Objects')
check(len(dino) == 59 and {'dino_egg_spotty', 'dino_nest', 'dino_tub', 'dino_egg_wobble_05'} <= {e['name'] for e in dino},
      '14: the egg/nest/tub/wobble rows must stay as before')
check(not any(e['name'].startswith('obj_baby') for e in dino), "14: the '(exist)' stills must not be expected")

HDR = 'game,kind,path or key,pixels,format,animation clip (frames),purpose / prompt\n'
# the real egg row first, as in the sheet: it makes 'dino_' the game prefix, so unknown baby_* files are judged by the
# grouped-clip rule (fail closed), not by the prefix rule
EGG = ('dinoNursery,art,PoopMachine/Art/Objects/obj_egg_cracked.png (exists) + dino_egg_spotty/stripy/dotty.png,640x820,'
       '"sRGB, transparent PNG (RGBA), trimmed with 24 px clear margin, bottom-centre anchor",dino_egg_wobble_00..05 (6 f per egg),eggs\n')
ROW = ('dinoNursery,art,PoopMachine/Art/Objects/obj_baby_longneck/trex/triceratops (exist) + clips,760x900,'
       '"Pre-rendered 3D, sRGB, transparent PNG (RGBA), trimmed with 24 px clear margin, bottom-centre anchor, same canvas as the stills",'
       '"{clip}",babies\n')


def mini_csv(d, clip='baby_longneck|baby_trex|baby_triceratops + _happy_00..07 and _eat_00..07 (8 f each)', extra=''):
    p = os.path.join(d, 'sheet.csv')
    open(p, 'w', encoding='utf-8').write(HDR + EGG + ROW.format(clip=clip) + extra)
    return p


def frames(d, clip='baby_longneck_happy', n=8, size=(760, 900)):
    W, H = size
    for k in range(n):
        sprite(os.path.join(d, f'{clip}_{k:02d}.png'), size, (100 + k, 60, W - 100 + k, H - 24))   # bottom on the margin line


def drun(d, sheet):
    return C.run(d, 'dinoNursery', csv_path=sheet, baseline_path=os.path.join(d, 'none.json'))


with tempfile.TemporaryDirectory() as root:
    sheet = mini_csv(root)
    # complete clip: eight concrete passes, the other five clips listed as missing, nothing fails
    d = os.path.join(root, 'complete'); os.mkdir(d); frames(d); manifest(d)
    r = drun(d, sheet)
    check(len(r['ok']) == 8 and not r['fails'], f'14 complete: expected 8 pass 0 fail, got {len(r["ok"])} / {r["fails"]}')
    baby_missing = [m for m in r['missing'] if m.startswith('baby_')]
    check(len(baby_missing) == 5 and 'baby_trex_eat_00..07 (8 frames)' in baby_missing, f'14 complete: missing list {r["missing"]}')
    # all six clips complete: 48 passes
    d = os.path.join(root, 'all'); os.mkdir(d)
    for c in sorted({e['clip'] for e in C.load_spec('dinoNursery', sheet) if e.get('group')}): frames(d, c)
    manifest(d); r = drun(d, sheet)
    check(len(r['ok']) == 48 and not r['fails'] and not [m for m in r['missing'] if m.startswith('baby_')],
          f'14 all: expected 48 pass, got {len(r["ok"])} / {r["fails"][:2]}')

    def dcase(label, mutate, needle, sheet_=None):
        d = os.path.join(root, label); os.mkdir(d); frames(d); mutate(d); manifest(d)
        r = drun(d, sheet_ or sheet)
        check(any(needle in f for f in r['fails']), f'14 {label}: expected a fail containing {needle!r}, got {r["fails"]}')
        return r
    # missing frame: a clip is delivered whole
    dcase('missing', lambda d: os.remove(os.path.join(d, 'baby_longneck_happy_03.png')), 'clip baby_longneck_happy: 7/8 frames supplied, missing baby_longneck_happy_03')
    # unexpected: a ninth frame, a stray copy, an unlisted clip of a grouped sprite
    dcase('extra', lambda d: frames(d, n=9), 'baby_longneck_happy_08.png: beyond the 8-frame clip baby_longneck_happy_00..07')
    dcase('copy', lambda d: sprite(os.path.join(d, 'baby_longneck_happy_00 copy.png'), (760, 900), (100, 60, 660, 876)),
          'baby_longneck_happy_00 copy.png: not in flagship_assets.csv')
    dcase('unlisted', lambda d: frames(d, 'baby_longneck_dance', 1), 'baby_longneck_dance_00.png: not in flagship_assets.csv')
    # duplicate: one frame in two spellings
    dcase('duplicate', lambda d: sprite(os.path.join(d, 'baby_longneck_happy_03.PNG'), (760, 900), (100, 60, 660, 876)), 'duplicate name')
    # wrong size / mode / margin / undecodable frame
    dcase('size', lambda d: sprite(os.path.join(d, 'baby_longneck_happy_05.png'), (764, 900), (4, 4, 760, 896)), 'baby_longneck_happy_05.png: is 764x900, expected 760x900')
    dcase('mode', lambda d: Image.new('RGB', (760, 900), (240, 220, 200)).save(os.path.join(d, 'baby_longneck_happy_02.png')), 'expected RGBA')
    dcase('margin', lambda d: sprite(os.path.join(d, 'baby_longneck_happy_06.png'), (760, 900), (4, 4, 756, 896)), 'clear margin')
    dcase('broken', lambda d: open(os.path.join(d, 'baby_longneck_happy_01.png'), 'wb').write(b'not a png'), 'cannot be decoded')
    # malformed notation stops the check (fail closed) instead of silently expecting nothing
    for bad in ('baby_longneck|baby_trex + _happy_00..7', 'baby_longneck + _happy_07..00', 'baby_longneck|baby_longneck + _happy_00..07',
                'baby_longneck + _happy_00..07 and _happy_00..07', 'baby_longneck + _happy_00..07 or _eat_00..07',
                'baby_longneck + happy_00..07', 'happy frames 00..07'):
        try:
            C.load_spec('dinoNursery', mini_csv(root, bad)); check(False, f'14 malformed: {bad!r} should raise')
        except ValueError:
            pass
    try:   # a simple clip on a row with no deliverable base sprite
        C.load_spec('dinoNursery', mini_csv(root, 'baby_longneck_happy_00..07 (8 f)')); check(False, '14: clip without base sprite should raise')
    except ValueError:
        pass
    # descriptive cells without a frame range stay accepted ('(rotated in code)', '6 f')
    check(not [e for e in C.load_spec('dinoNursery', mini_csv(root, '(rotated in code)')) if e['name'].startswith('baby_')],
          '14: descriptive clip cell should expect nothing from that row')

print(f'Flagship candidate preflight (synthetic fixtures, 14 rule groups): {len(FAILS)} fails')
if __name__ == '__main__':                      # check_logic loads this with runpy and reads FAILS: never exit there
    for f in FAILS: print('FAIL', f)
    sys.exit(1 if FAILS else 0)

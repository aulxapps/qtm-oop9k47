#!/usr/bin/env python3
"""Adversarial audit of the draft FIT-canvas checker and pin registry (claude/dino-fit-canvas-rule-proposal @ 5eaf9a3).

Stdlib only. Runs the proposal's own check_fit_canvas.py / make_pins.py from a READ-ONLY checkout of 5eaf9a3 against
DISPOSABLE copies (frames read with `git show`, offline after fetch); nothing in the repo or the checkout is written.
Each case records expected vs actual and a class:
  ok           behaves as the proposal documents;
  limitation   a weakness the proposal itself documents (e.g. R1-R7 cannot see a consistently rehashed edit; pins
               are trusted input);
  gap          something the proposal never claims to check (recorded, not a defect);
  defect       contradicts the proposal's own stated rule or claim.
Usage: python3 audit_fit_canvas.py <proposal_checkout> <repo_with_refs> <out_dir>"""
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

prop, repo, out = (os.path.abspath(p) for p in sys.argv[1:4])
RULE = os.path.join(prop, 'art/review/qa/dinoFitCanvasRule')
CHK, PINS, MKP = (os.path.join(RULE, f) for f in ('check_fit_canvas.py', 'fit_clip_pins.json', 'make_pins.py'))
PROD = '49326ac4a5487c8433b36b064008bad874e7e2ce'
git = lambda *a: subprocess.check_output(['git', '-C', repo, *a], stderr=subprocess.DEVNULL)
sha = lambda b: hashlib.sha256(b).hexdigest()
pins = json.load(open(PINS))
W = tempfile.mkdtemp(prefix='fitaudit_')
rows_out, lines = [], []
def say(s=''): print(s); lines.append(s)

# ---------- stdlib PNG helpers ----------
def chunks(b):
    pos, out_ = 8, []
    while pos < len(b):
        ln, kind = struct.unpack('>I4s', b[pos:pos + 8]); out_.append([kind, b[pos + 8:pos + 8 + ln]]); pos += 12 + ln
    return out_
def build(chs, bad_crc_for=None):
    o = bytearray(b'\x89PNG\r\n\x1a\n')
    for kind, data in chs:
        crc = zlib.crc32(kind + data) & 0xFFFFFFFF
        if kind == bad_crc_for: crc ^= 0xDEADBEEF
        o += struct.pack('>I', len(data)) + kind + data + struct.pack('>I', crc)
    return bytes(o)
def decode(b):
    ch = chunks(b); w, h, d, c, _, _, il = struct.unpack('>IIBBBBB', [x for k, x in ch if k == b'IHDR'][0])
    raw = zlib.decompress(b''.join(x for k, x in ch if k == b'IDAT')); st, bpp = w * 4, 4; prev = bytearray(st); rows = []
    for y in range(h):
        s = y * (st + 1); f = raw[s]; ln = bytearray(raw[s + 1:s + 1 + st])
        if f == 1:
            for i in range(bpp, st): ln[i] = (ln[i] + ln[i - bpp]) & 255
        elif f == 2:
            ln = bytearray((a + p) & 255 for a, p in zip(ln, prev))
        elif f == 3:
            for i in range(st): ln[i] = (ln[i] + (((ln[i - bpp] if i >= bpp else 0) + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(st):
                a = ln[i - bpp] if i >= bpp else 0; p_ = prev[i]; cc = prev[i - bpp] if i >= bpp else 0
                pp = a + p_ - cc; pa, pb, pc = abs(pp - a), abs(pp - p_), abs(pp - cc)
                ln[i] = (ln[i] + (a if pa <= pb and pa <= pc else p_ if pb <= pc else cc)) & 255
        rows.append(ln); prev = ln
    return w, h, rows
def encode(w, h, rows, extra=(), depth=8, level=9):
    if depth == 16:
        raw = b''.join(b'\x00' + bytes(v for x in r for v in (x, x)) for r in rows)
    else:
        raw = b''.join(b'\x00' + bytes(r) for r in rows)
    ihdr = struct.pack('>IIBBBBB', w, h, depth, 6, 0, 0, 0)
    return build([[b'IHDR', ihdr], *[[k, d] for k, d in extra], [b'IDAT', zlib.compress(raw, level)], [b'IEND', b'']])
def px(rows, x, y): return rows[y][x * 4:x * 4 + 4]
def setpx(rows, x, y, rgba): rows[y][x * 4:x * 4 + 4] = bytes(rgba)

# ---------- fixtures ----------
stills = {c: git('show', f'{PROD}:PoopMachine/Art/Objects/obj_baby_{c}.png') for c in ('longneck', 'trex', 'triceratops')}
for c, b in stills.items(): open(os.path.join(W, f'obj_baby_{c}.png'), 'wb').write(b)
STILL = lambda c: os.path.join(W, f'obj_baby_{c}.png')
def extract(cid, dest, rename_to=None):
    p = pins['clips'][cid]; os.makedirs(dest)
    for n in p['frames']:
        open(os.path.join(dest, n if not rename_to else n.replace(p['clip'], rename_to)), 'wb').write(git('show', f"{p['ref']}:{p['folder']}/{n}"))
    m = json.loads(git('show', f"{p['ref']}:{p['folder']}/manifest.json"))
    if rename_to:
        for e in m['files']: e['file'] = e['file'].replace(p['clip'], rename_to)
    json.dump(m, open(os.path.join(dest, 'manifest.json'), 'w'), indent=1)
    return dest
def rehash(d, names=None):
    mp = os.path.join(d, 'manifest.json'); m = json.load(open(mp))
    for e in m['files']:
        f = os.path.join(d, e['file'])
        if os.path.isfile(f) and (names is None or e['file'] in names): e['sha256'] = sha(open(f, 'rb').read())
    json.dump(m, open(mp, 'w'), indent=1)
def run(d, clip, still, pin=None, pins_file=PINS, extra_args=None):
    cmd = [sys.executable, '-I', CHK, d, still, clip] + (['--pins', pins_file, '--pin', pin] if pin else []) + (extra_args or [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    outl = (r.stdout + r.stderr).strip().splitlines()
    return r.returncode, outl
def summary(rc, outl):
    fails = sorted({l.split()[1] for l in outl if l.startswith('FAIL R')})
    other = [l for l in outl if l.startswith('FAIL ') and not l.startswith('FAIL R') and not l.startswith('FAIL:')]
    if rc == 0: return 'PASS'
    if other and not fails: return 'FAIL (' + other[0][5:60] + ')'
    if fails: return 'FAIL ' + ','.join(fails)
    tb = [l for l in outl if 'Error' in l or 'Exception' in l]
    return f'ERROR rc={rc} ({(tb[-1] if tb else outl[-1] if outl else "")[:70]})'
CASES = []
def case(cid, cat, desc, expect, if_differs, fn):
    CASES.append((cid, cat, desc, expect, if_differs, fn))
def F(d, clip, i): return os.path.join(d, f'{clip}_{i:02d}.png')
TH = 'trex_happy'; THC = pins['clips'][TH]['clip']

def pix_edit(d, clip, i, edit, metadata=()):
    p = F(d, clip, i); w, h, rows = decode(open(p, 'rb').read()); edit(rows, w, h); open(p, 'wb').write(encode(w, h, rows, metadata))
def bottom(rows): return max(y for y, r in enumerate(rows) if any(r[3::4][x] > 8 for x in range(len(r) // 4)))

# ---------- A. names / inventory ----------
def A1(d): open(os.path.join(d, '.DS_Store'), 'wb').write(b'x')
case('A1', 'names', 'hidden extra file .DS_Store', 'FAIL R1', 'defect', lambda d: (A1(d), run(d, THC, STILL('trex'))))
case('A2', 'names', 'extra subdirectory', 'FAIL R1', 'defect', lambda d: (os.mkdir(os.path.join(d, 'sub')), run(d, THC, STILL('trex'))))
case('A3', 'names', 'frame 03 renamed with upper-case .PNG', 'FAIL R1', 'defect', lambda d: (os.rename(F(d, THC, 3), F(d, THC, 3)[:-3] + 'PNG'), run(d, THC, STILL('trex'))))
case('A4', 'names', 'frame 03 renamed unpadded _3.png', 'FAIL R1', 'defect', lambda d: (os.rename(F(d, THC, 3), os.path.join(d, f'{THC}_3.png')), run(d, THC, STILL('trex'))))
case('A5', 'names', 'extra frame _08 (copy of 07)', 'FAIL R1', 'defect', lambda d: (shutil.copy(F(d, THC, 7), F(d, THC, 8)), run(d, THC, STILL('trex'))))
case('A6', 'names', 'duplicate content: frame 04 := frame 03, manifest rehashed, no pins', 'PASS', 'limitation',
     lambda d: (shutil.copy(F(d, THC, 3), F(d, THC, 4)), rehash(d), run(d, THC, STILL('trex'))))
case('A7', 'names', 'duplicate content: frame 04 := frame 03, manifest rehashed, with pins', 'FAIL R8', 'defect',
     lambda d: (shutil.copy(F(d, THC, 3), F(d, THC, 4)), rehash(d), run(d, THC, STILL('trex'), TH)))
def swap(d, a, b):
    t = os.path.join(d, 'tmp'); os.rename(F(d, THC, a), t); os.rename(F(d, THC, b), F(d, THC, a)); os.rename(t, F(d, THC, b))
case('A8', 'names', 'reordered: frames 02 and 05 swapped, manifest rehashed, no pins', 'PASS', 'limitation',
     lambda d: (swap(d, 2, 5), rehash(d), run(d, THC, STILL('trex'))))
case('A9', 'names', 'reordered: frames 02 and 05 swapped, manifest rehashed, with pins', 'FAIL R8', 'defect',
     lambda d: (swap(d, 2, 5), rehash(d), run(d, THC, STILL('trex'), TH)))
def shuffle_manifest(d):
    mp = os.path.join(d, 'manifest.json'); m = json.load(open(mp)); m['files'] = m['files'][::-1]; json.dump(m, open(mp, 'w'))
case('A10', 'names', 'manifest entries listed in reverse order (files unchanged)', 'PASS', 'defect', lambda d: (shuffle_manifest(d), run(d, THC, STILL('trex'), TH)))

# ---------- B. PNG metadata / chunks (pixels unchanged) ----------
def recode(d, i, extra=(), level=9):
    p = F(d, THC, i); w, h, rows = decode(open(p, 'rb').read()); open(p, 'wb').write(encode(w, h, rows, extra, level=level))
GAMA = [(b'gAMA', struct.pack('>I', 100000))]                                   # gamma 1.0: not sRGB rendering
ICCP = [(b'iCCP', b'not-srgb\x00\x00' + zlib.compress(b'\x00' * 128))]          # a non-sRGB colour profile chunk
case('B1', 'metadata', 'frame 02 re-encoded (same pixels, different compression), rehashed, no pins', 'PASS', 'defect', lambda d: (recode(d, 2, level=1), rehash(d), run(d, THC, STILL('trex'))))
case('B2', 'metadata', 'frame 02 re-encoded (same pixels), rehashed, with pins', 'FAIL R8', 'defect', lambda d: (recode(d, 2, level=1), rehash(d), run(d, THC, STILL('trex'), TH)))
case('B3', 'metadata', 'frame 02 + tEXt chunk, rehashed, no pins', 'PASS', 'gap', lambda d: (recode(d, 2, [(b'tEXt', b'Comment\x00x')]), rehash(d), run(d, THC, STILL('trex'))))
case('B4', 'metadata', 'frame 02 + gAMA 1.0 chunk (non-sRGB rendering), rehashed, no pins', 'FAIL R2 (spec: sRGB)', 'defect', lambda d: (recode(d, 2, GAMA), rehash(d), run(d, THC, STILL('trex'))))
case('B5', 'metadata', 'frame 02 + non-sRGB iCCP chunk, rehashed, no pins', 'FAIL R2 (spec: sRGB)', 'defect', lambda d: (recode(d, 2, ICCP), rehash(d), run(d, THC, STILL('trex'))))
case('B6', 'metadata', 'frame 02 + gAMA chunk, rehashed, with pins', 'FAIL R8', 'defect', lambda d: (recode(d, 2, GAMA), rehash(d), run(d, THC, STILL('trex'), TH)))
def badcrc(d):
    p = F(d, THC, 2); bad = build(chunks(open(p, 'rb').read()), bad_crc_for=b'IDAT'); open(p, 'wb').write(bad); rehash(d)
case('B7', 'metadata', 'frame 02 with a corrupted IDAT CRC (pixels decode), rehashed, no pins', 'FAIL R2 (invalid PNG)', 'defect', lambda d: (badcrc(d), run(d, THC, STILL('trex'))))
def trailing(d):
    p = F(d, THC, 2); open(p, 'ab').write(b'garbage-after-IEND'); rehash(d)
case('B8', 'metadata', 'frame 02 with bytes after IEND, rehashed, no pins', 'PASS or FAIL (unspecified)', 'gap', lambda d: (trailing(d), run(d, THC, STILL('trex'))))
case('B9', 'metadata', 'frame 02 + acTL chunk (APNG marker), rehashed, no pins', 'PASS or FAIL (unspecified)', 'gap', lambda d: (recode(d, 2, [(b'acTL', struct.pack('>II', 1, 0))]), rehash(d), run(d, THC, STILL('trex'))))
def to16(d):
    p = F(d, THC, 2); w, h, rows = decode(open(p, 'rb').read()); open(p, 'wb').write(encode(w, h, rows, depth=16)); rehash(d)
case('B10', 'metadata', 'frame 02 as 16-bit RGBA, rehashed', 'FAIL R2', 'defect', lambda d: (to16(d), run(d, THC, STILL('trex'))))
def trunc(d):
    p = F(d, THC, 2); ch = chunks(open(p, 'rb').read()); ch = [[k, (v[:len(v) // 2] if k == b'IDAT' else v)] for k, v in ch]; open(p, 'wb').write(build(ch)); rehash(d)
case('B11', 'metadata', 'frame 02 with truncated IDAT stream, rehashed', 'FAIL R2', 'defect', lambda d: (trunc(d), run(d, THC, STILL('trex'))))

# ---------- C. pins / registry ----------
def pins_copy(mut):
    p = os.path.join(W, f'pins_{len(os.listdir(W))}.json'); txt = open(PINS).read(); txt = mut(txt); open(p, 'w').write(txt); return p
case('C1', 'pins', 'pins file is invalid JSON', 'non-zero exit', 'defect', lambda d: run(d, THC, STILL('trex'), TH, pins_copy(lambda t: t[:-20])))
case('C2', 'pins', 'unknown pin id', 'non-zero exit', 'defect', lambda d: run(d, THC, STILL('trex'), 'no_such_clip'))
case('C3', 'pins', '--pins given without --pin', 'non-zero exit', 'defect',
     lambda d: run(d, THC, STILL('trex'), extra_args=['--pins', PINS]))
case('C8', 'pins', '--pin given without --pins (pin check silently skipped?)', 'non-zero exit', 'defect',
     lambda d: run(d, THC, STILL('trex'), extra_args=['--pin', 'trex_eat']))
case('C4', 'pins', 'swapped pin: trex_eat pins used for the trex_happy folder', 'FAIL R8', 'defect', lambda d: run(d, THC, STILL('trex'), 'trex_eat'))
case('C5', 'pins', 'alternate pin (trex_happy_repaired) used for the expression folder', 'FAIL R8', 'defect', lambda d: run(d, THC, STILL('trex'), 'trex_happy_repaired'))
def corrupt_one(t):
    j = json.loads(t); n = f'{THC}_05.png'; j['clips'][TH]['frames'][n] = '0' * 64; return json.dumps(j)
case('C6', 'pins', 'one pinned frame hash corrupted', 'FAIL R8', 'defect', lambda d: run(d, THC, STILL('trex'), TH, pins_copy(corrupt_one)))
def repin_attack(d):
    pix_edit(d, THC, 2, lambda rows, w, h: setpx(rows, 300, 300, [(px(rows, 300, 300)[0] + 9) % 256, *px(rows, 300, 300)[1:]])); rehash(d)
    def mut(t):
        j = json.loads(t); j['clips'][TH]['frames'][f'{THC}_02.png'] = sha(open(F(d, THC, 2), 'rb').read()); return json.dumps(j)
    return run(d, THC, STILL('trex'), TH, pins_copy(mut))
case('C7', 'pins', 'pixel edit + manifest rehash + registry re-pinned to match (attacker controls registry)', 'PASS', 'limitation', repin_attack)

# ---------- D. cross-character ----------
case('D1', 'cross-character', 'T-rex frames checked with the longneck still', 'FAIL R3', 'defect', lambda d: run(d, THC, STILL('longneck')))
case('D2', 'cross-character', 'T-rex frames renamed as baby_longneck_happy with the longneck still', 'FAIL R3', 'defect',
     lambda d: run(extract(TH, d + 'x', rename_to='baby_longneck_happy'), 'baby_longneck_happy', STILL('longneck')))
case('D3', 'cross-character', 'longneck frames renamed as baby_trex_happy with the T-rex still', 'FAIL R3', 'defect',
     lambda d: run(extract('longneck_happy', d + 'x', rename_to='baby_trex_happy'), 'baby_trex_happy', STILL('trex')))
case('D4', 'cross-character', 'triceratops still given for the T-rex clip', 'FAIL R3', 'defect', lambda d: run(d, THC, STILL('triceratops')))
case('D5', 'cross-character', 'unknown character clip name baby_raptor_happy', 'non-zero exit', 'defect', lambda d: run(d, 'baby_raptor_happy', STILL('trex')))

# ---------- E. contact-only tampering, manifest rehashed ----------
def contact_alpha_change(rows, w, h):
    b = bottom(rows); xs = [x for x in range(w) if rows[b][x * 4 + 3] > 8]; x = xs[len(xs) // 2]; p = list(px(rows, x, b)); p[3] = 9 if p[3] > 9 else 200; setpx(rows, x, b, p)
case('E1', 'contact', 'one contact pixel alpha changed but still > 8 (tuple unchanged), rehashed, no pins', 'PASS', 'limitation',
     lambda d: (pix_edit(d, THC, 4, contact_alpha_change), rehash(d), run(d, THC, STILL('trex'))))
case('E2', 'contact', 'same edit with pins', 'FAIL R8', 'defect', lambda d: (pix_edit(d, THC, 4, contact_alpha_change), rehash(d), run(d, THC, STILL('trex'), TH)))
def contact_remove(rows, w, h):
    b = bottom(rows); xs = [x for x in range(w) if rows[b][x * 4 + 3] > 8]; setpx(rows, xs[len(xs) // 2], b, [0, 0, 0, 0])
case('E3', 'contact', 'one interior contact pixel cleared, rehashed, no pins', 'FAIL R5', 'defect', lambda d: (pix_edit(d, THC, 4, contact_remove), rehash(d), run(d, THC, STILL('trex'))))
def contact_lower(rows, w, h):
    b = bottom(rows); x = max(range(w), key=lambda x: rows[b][x * 4 + 3]); setpx(rows, x, b + 1, px(rows, x, b))
case('E4', 'contact', 'one foot pixel added one row lower, rehashed, no pins', 'FAIL R5', 'defect', lambda d: (pix_edit(d, THC, 4, contact_lower), rehash(d), run(d, THC, STILL('trex'))))
def contact_shift(rows, w, h):
    b = bottom(rows); r = bytearray(rows[b]); rows[b][4:] = r[:-4]; rows[b][:4] = b'\x00\x00\x00\x00'
case('E5', 'contact', 'contact row shifted right by 1 px, rehashed, no pins', 'FAIL R5', 'defect', lambda d: (pix_edit(d, THC, 4, contact_shift), rehash(d), run(d, THC, STILL('trex'))))
def above_contact(rows, w, h):
    b = bottom(rows); y = b - 1; x = max(range(w), key=lambda x: rows[y][x * 4 + 3]); p = list(px(rows, x, y)); p[0] = (p[0] + 40) % 256; setpx(rows, x, y, p)
case('E6', 'contact', 'pixel one row above the contact row recoloured, rehashed, no pins', 'PASS', 'limitation', lambda d: (pix_edit(d, THC, 4, above_contact), rehash(d), run(d, THC, STILL('trex'))))
case('E7', 'contact', 'contact row edited in frame 00, rehashed (frame 00 must equal the still)', 'FAIL R4', 'defect',
     lambda d: (pix_edit(d, THC, 0, contact_remove), rehash(d), run(d, THC, STILL('trex'))))

# ---------- F. transparent border / corners ----------
def put(i, x, y, a_):
    return lambda d: (pix_edit(d, THC, i, lambda rows, w, h: setpx(rows, x if x >= 0 else w + x, y if y >= 0 else h + y, [200, 120, 60, a_])), rehash(d), run(d, THC, STILL('trex')))
case('F1', 'border', 'alpha 8 inside the top band (row 1) of frame 06', 'PASS (visible means alpha > 8)', 'defect', put(6, 300, 1, 8))
case('F2', 'border', 'alpha 9 inside the top band (row 1)', 'FAIL R6', 'defect', put(6, 300, 1, 9))
case('F3', 'border', 'alpha 9 in the last band column (x = W-1)', 'FAIL R6', 'defect', put(6, -1, 400, 9))
case('F4', 'border', 'alpha 9 at x = 3 (inner edge of the band)', 'FAIL R6', 'defect', put(6, 3, 400, 9))
case('F5', 'border', 'alpha 255 at x = 4 (first column outside the band)', 'PASS', 'defect', put(6, 4, 400, 255))
case('F6', 'border', 'alpha 9 in the bottom band (y = H-2)', 'FAIL R6 (also R5 if lowest)', 'defect', put(6, 300, -2, 9))
case('F7', 'border', 'corner pixel alpha 1 (top-left)', 'FAIL R6', 'defect', put(6, 0, 0, 1))
case('F8', 'border', 'corner pixel alpha 1 (bottom-right)', 'FAIL R6', 'defect', put(6, -1, -1, 1))

# ---------- G. recorded source / base refs in the manifest ----------
def man_edit(fn):
    def go(d):
        mp = os.path.join(d, 'manifest.json'); m = json.load(open(mp)); fn(m); json.dump(m, open(mp, 'w')); return run(d, THC, STILL('trex'), TH)
    return go
case('G1', 'source/base', 'manifest base_ref names a non-existent commit', 'PASS (not claimed)', 'gap', man_edit(lambda m: m.__setitem__('base_ref', 'claude/none@' + 'f' * 40)))
case('G2', 'source/base', 'moving frame 03 base_sha256 replaced by a random hash', 'PASS (R7 claims frame 00 only)', 'gap',
     man_edit(lambda m: m['files'][3].__setitem__('base_sha256', 'a' * 64)))
case('G3', 'source/base', 'manifest lists an extra entry _08 that does not exist', 'PASS (not claimed)', 'gap',
     man_edit(lambda m: m['files'].append({'file': f'{THC}_08.png', 'sha256': '0' * 64})))
case('G4', 'source/base', 'duplicate manifest entries for frame 03 (first wrong, last right)', 'PASS (not claimed)', 'gap',
     man_edit(lambda m: m['files'].insert(0, {'file': f'{THC}_03.png', 'sha256': '0' * 64})))
case('G5', 'source/base', 'manifest "still" names the longneck still hash', 'FAIL R7', 'defect',
     man_edit(lambda m: m.__setitem__('still', 'PoopMachine/Art/Objects/obj_baby_trex.png sha256 ' + sha(stills['longneck']))))
case('G6', 'source/base', 'frame 00 base_sha256 inconsistent', 'FAIL R7', 'defect', man_edit(lambda m: m['files'][0].__setitem__('base_sha256', 'b' * 64)))
case('G7', 'source/base', 'manifest.json missing', 'FAIL R1,R7', 'defect', lambda d: (os.remove(os.path.join(d, 'manifest.json')), run(d, THC, STILL('trex'), TH)))
def eat_orig(d):
    d2 = extract('trex_eat', d + 'e'); mp = os.path.join(d2, 'manifest.json'); m = json.load(open(mp)); m['files'][0]['original_sha256'] = 'c' * 64; json.dump(m, open(mp, 'w'))
    return run(d2, 'baby_trex_eat', STILL('trex'), 'trex_eat')
case('G8', 'source/base', 'frame 00 original_sha256 inconsistent (eat-repair manifest format)', 'FAIL R7', 'defect', eat_orig)

# ---------- run A-G ----------
say(f'audit of {CHK} (proposal 5eaf9a3, read-only) on disposable copies under {W}')
for cid, cat, desc, expect, if_differs, fn in [c_ for c_ in CASES if not os.environ.get('AUDIT_ONLY') or c_[0] in os.environ['AUDIT_ONLY'].split(',')]:
    d = extract(TH, os.path.join(W, cid))
    res = fn(d); rc, outl = res[-1] if isinstance(res[-1], tuple) else res
    act = summary(rc, outl)
    exp_kind = expect.split()[0]
    if exp_kind in ('PASS', 'FAIL'):
        match = act.split()[0] == exp_kind and (exp_kind == 'PASS' or all(r in act for r in expect.split()[1].split(',')))
    else:
        match = rc != 0
    if 'unspecified' in expect: cls = 'gap'
    elif match: cls = if_differs if if_differs in ('limitation', 'gap') else 'ok'
    else: cls = 'defect' if if_differs == 'defect' else 'ok (stricter than documented)'
    note = ''
    if act.startswith('ERROR'): note = 'exits 1 with a Python traceback (same exit code as FAIL), no FAIL line'
    detail = [l.replace(W, '<tmp>') for l in outl if l.startswith('FAIL ') and not l.startswith('FAIL:')][:3]
    rows_out.append(dict(id=cid, category=cat, case=desc, expected=expect, actual=act, cls=cls, note=note, detail=detail))
    if os.environ.get('AUDIT_DEBUG'): say('     ' + ' | '.join(detail))
    say(f'{cid:4} {cls:10} expected {expect:28} actual {act[:70]}' + (f'  [{note}]' if note else ''))
    for q in (d, d + 'x', d + 'e'):
        shutil.rmtree(q, ignore_errors=True)

# ---------- H. registry / refs ----------
say('-- registry and refs')
import importlib.util
spec = importlib.util.spec_from_file_location('cfc_audit', CHK); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
reg_ok = all(M.STILL_SHA256[c.split('_')[1]] == p['still_sha256'] and M.CANVAS[c.split('_')[1]] == tuple(map(int, p['canvas'].split('x'))) for c, p in
             ((p_['clip'], p_) for p_ in pins['clips'].values()))
frames_ok = all(sha(git('show', f"{p['ref']}:{p['folder']}/{n}")) == h for p in pins['clips'].values() for n, h in p['frames'].items())
still_ok = all(sha(stills[c]) == M.STILL_SHA256[c] for c in stills)
for cid, desc, ok in (('H1', 'registry still hashes and canvases equal the checker constants', reg_ok),
                      ('H2', 'every pinned frame hash equals the file at its pinned ref (72 frames)', frames_ok),
                      ('H3', 'checker still constants equal production 49326ac stills', still_ok)):
    rows_out.append(dict(id=cid, category='registry', case=desc, expected='true', actual=str(ok).lower(), cls='ok' if ok else 'defect', note=''))
    say(f"{cid:4} {'ok' if ok else 'defect':10} {desc}: {ok}")
# missing / inaccessible refs with make_pins.py in tiny disposable repos (offline)
def tiny(name, mode):
    """Disposable local 'origin' + clone (no network). mode: missing (no branches), noobj (branch heads written but
    the commit objects unreachable), ok (heads + objects shared read-only from the real repo via alternates)."""
    o = os.path.join(W, name + '_origin.git'); c = os.path.join(W, name + '_clone')
    subprocess.run(['git', 'init', '-q', '--bare', o], check=True); subprocess.run(['git', 'init', '-q', c], check=True)
    subprocess.run(['git', '-C', c, 'remote', 'add', 'origin', o], check=True)
    if mode != 'missing':
        for p in pins['clips'].values():
            path = os.path.join(o, 'refs', 'heads', *p['branch'].split('/')); os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write(p['ref'] + '\n')
    if mode == 'ok':
        objs = subprocess.check_output(['git', '-C', repo, 'rev-parse', '--path-format=absolute', '--git-common-dir']).decode().strip() + '/objects'
        for r_ in (o + '/objects', c + '/.git/objects'): open(r_ + '/info/alternates', 'w').write(objs + '\n')
    return c
def mkpins(c, outp):
    return subprocess.run([sys.executable, '-I', MKP, c, outp], capture_output=True, text=True)
for cid, desc, mode in (('H4', 'make_pins.py: pinned branches missing on origin', 'missing'), ('H5', 'make_pins.py: branch heads present but commit objects inaccessible', 'noobj')):
    c = tiny(cid, mode); outp = os.path.join(W, cid + '.json'); r = mkpins(c, outp)
    last = [l for l in (r.stderr or r.stdout).splitlines() if l.strip()]
    act = 'PASS (wrote pins)' if r.returncode == 0 else f"ERROR rc={r.returncode} ({(last[-1] if last else '')[:90]})"
    ok = r.returncode != 0 and not os.path.exists(outp)
    note = 'fails closed, but via a Python traceback; the message says "remote head moved" although the branch is absent' if cid == 'H4' and ok else \
           'fails closed via a Python traceback (CalledProcessError)' if ok else ''
    rows_out.append(dict(id=cid, category='refs', case=desc, expected='non-zero exit, no pins written', actual=act, cls='ok' if ok else 'defect', note=note))
    say(f"{cid:4} {'ok' if ok else 'defect':10} {desc}: {act}")
src = open(MKP).read(); doc_off = 'offline' in src.split('import')[0]; uses_net = "ls-remote', 'origin'" in src
rows_out.append(dict(id='H6', category='refs', case='make_pins.py docstring says "offline" but it runs `git ls-remote origin` (network for a real origin)',
                     expected='docstring matches behaviour', actual=f'docstring offline={doc_off}, ls-remote={uses_net}', cls='defect' if doc_off and uses_net else 'ok',
                     note='documentation defect only; the remote check itself is a useful guard'))
say(f"H6   {'defect' if doc_off and uses_net else 'ok':10} make_pins docstring 'offline' vs ls-remote origin")

# ---------- I. determinism ----------
d = extract('trex_eat', os.path.join(W, 'I1'))
outs = [run(d, 'baby_trex_eat', STILL('trex'), 'trex_eat') for _ in range(3)]
det1 = len({(rc, tuple(o)) for rc, o in outs}) == 1
cI = tiny('I2', 'ok'); mk = [mkpins(cI, os.path.join(W, f'mk{i}.json')).returncode for i in range(2)]
det2 = mk == [0, 0] and open(os.path.join(W, 'mk0.json'), 'rb').read() == open(os.path.join(W, 'mk1.json'), 'rb').read() == open(PINS, 'rb').read()
for cid, desc, ok in (('I1', 'checker: 3 repeat runs on the same copy give identical output and exit code', det1),
                      ('I2', 'make_pins.py (offline local origin): 2 repeat runs give byte-identical JSON equal to the committed registry', det2)):
    rows_out.append(dict(id=cid, category='determinism', case=desc, expected='true', actual=str(ok).lower(), cls='ok' if ok else 'defect', note=''))
    say(f"{cid:4} {'ok' if ok else 'defect':10} {desc}: {ok}")

counts = {k: sum(r['cls'] == k for r in rows_out) for k in ('ok', 'limitation', 'gap', 'defect')}
defects = [r for r in rows_out if r['cls'] == 'defect']
say(f"SUMMARY: {len(rows_out)} cases: ok {counts['ok']}, documented limitations {counts['limitation']}, gaps (not claimed) {counts['gap']}, defects {counts['defect']}" +
    (': ' + ', '.join(f"{r['id']} {r['case']}" for r in defects) if defects else ''))
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'audit_results.json'), 'w').write(json.dumps({'proposal': '5eaf9a352163d691bb8cd0798bf165e7ae892ab1', 'checker_sha256': sha(open(CHK, 'rb').read()),
           'pins_sha256': sha(open(PINS, 'rb').read()), 'cases': rows_out, 'counts': counts}, indent=1).replace(W, '<tmp>') + '\n')
open(os.path.join(out, 'audit_output.txt'), 'w').write('\n'.join(l.replace(W, '<tmp>') for l in lines) + '\n')
shutil.rmtree(W)

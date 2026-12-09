#!/usr/bin/env python3
"""Regression tests for the five defects found by the adversarial audit (claude/dino-fit-canvas-audit @ 4868b03).

Stdlib only, offline, DISPOSABLE copies only (frames read with `git show`; nothing in the repo is written).
Each test names the audit case it covers (B4/B5 sRGB, B7/B11 corruption, C1-C3/C8 usage, H4-H6 make_pins) and
also pins the behaviour the audit called correct or an unchanged documented gap, so a fix cannot over-reach.
Usage: python3 test_fit_canvas_regressions.py <repo> <out_dir>"""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
HERE = os.path.dirname(os.path.abspath(__file__))
CHK, PINS, MKP = (os.path.join(HERE, f) for f in ('check_fit_canvas.py', 'fit_clip_pins.json', 'make_pins.py'))
ENV = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0')
git = lambda *a: subprocess.check_output(['git', '-C', repo, *a], stderr=subprocess.DEVNULL, env=ENV)
sha = lambda b: hashlib.sha256(b).hexdigest()
pins = json.load(open(PINS)); PIN = pins['clips']['trex_happy']; CLIP = PIN['clip']
W = tempfile.mkdtemp(prefix='fitregr_')
STILL = os.path.join(W, 'obj_baby_trex.png'); open(STILL, 'wb').write(git('show', f"{pins['production_ref']}:{PIN['still']}"))
results, lines = [], []
def say(s=''): print(s); lines.append(s.replace(W, '<tmp>'))

# ---------- PNG helpers (stdlib) ----------
def chunks(b):
    pos, o = 8, []
    while pos < len(b):
        ln, k = struct.unpack('>I4s', b[pos:pos + 8]); o.append([k, b[pos + 8:pos + 8 + ln]]); pos += 12 + ln
    return o
def build(chs, bad=()):
    o = bytearray(b'\x89PNG\r\n\x1a\n')
    for k, d in chs:
        crc = zlib.crc32(k + d) & 0xFFFFFFFF
        o += struct.pack('>I', len(d)) + k + d + struct.pack('>I', crc ^ (0xDEADBEEF if k in bad else 0))
    return bytes(o)
def with_extra(b, extra, before=b'IDAT'):
    """insert chunks just before the first `before` chunk (pixels untouched)."""
    ch = chunks(b); i = next(j for j, (k, _) in enumerate(ch) if k == before); return build(ch[:i] + [[k, d] for k, d in extra] + ch[i:])

# ---------- fixtures ----------
def fresh(name):
    d = os.path.join(W, name); os.makedirs(d)
    for n in PIN['frames']: open(os.path.join(d, n), 'wb').write(git('show', f"{PIN['ref']}:{PIN['folder']}/{n}"))
    open(os.path.join(d, 'manifest.json'), 'wb').write(git('show', f"{PIN['ref']}:{PIN['folder']}/manifest.json"))
    return d
def rehash(d):
    mp = os.path.join(d, 'manifest.json'); m = json.load(open(mp))
    for e in m['files']:
        p = os.path.join(d, e['file'])
        if os.path.isfile(p): e['sha256'] = sha(open(p, 'rb').read())
    json.dump(m, open(mp, 'w'), indent=1)
F2 = lambda d: os.path.join(d, f'{CLIP}_02.png')
def frame_edit(fn):
    def go(d):
        p = F2(d); b = open(p, 'rb').read(); open(p, 'wb').write(fn(b)); rehash(d)
    return go
def run(args):
    r = subprocess.run([sys.executable, '-I', CHK, *args], capture_output=True, text=True)
    return r.returncode, r.stdout.splitlines(), r.stderr.splitlines()
def record(tid, audit, desc, ok, got):
    results.append(dict(id=tid, audit=audit, case=desc, ok=ok, got=got)); say(f"   {'ok  ' if ok else 'MISS'} {tid:4} [{audit:7}] {desc}: {got}")

# ---------- 1. PNG structure / corruption: expect FAIL R2 (without pins, manifest rehashed) ----------
G = (b'gAMA', struct.pack('>I', 45455)); S = (b'sRGB', b'\x00')
CHRM_SRGB = (b'cHRM', struct.pack('>8I', 31270, 32900, 64000, 33000, 30000, 60000, 15000, 6000))
def trunc_tail(n): return lambda b: b[:-n]
def drop_iend(b): return build([c for c in chunks(b) if c[0] != b'IEND'])
def len_overflow(b): ch = chunks(b); i = next(j for j, (k, _) in enumerate(ch) if k == b'IDAT'); raw = bytearray(build(ch)); pos = 8 + 12 + len(ch[0][1]); raw[pos:pos + 4] = struct.pack('>I', 0x7FFFFFF0); return bytes(raw)
def zlib_incomplete(b): ch = chunks(b); data = b''.join(d for k, d in ch if k == b'IDAT'); return build([[b'IHDR', ch[0][1]], [b'IDAT', data[:len(data) // 2]], [b'IEND', b'']])
def zlib_trailing(b): ch = chunks(b); data = b''.join(d for k, d in ch if k == b'IDAT'); return build([[b'IHDR', ch[0][1]], [b'IDAT', data + b'junk'], [b'IEND', b'']])
def ihdr_not_first(b): ch = chunks(b); return build([[b'tEXt', b'a\x00b']] + ch)
def unknown_critical(b): return with_extra(b, [(b'XyZw', b'1')])
def idat_split(b): ch = chunks(b); ids = [c for c in ch if c[0] == b'IDAT']; return build([ch[0], ids[0], [b'tEXt', b'a\x00b'], *ids[1:], [b'IEND', b'']])
def dup_ihdr(b): ch = chunks(b); return build([ch[0], ch[0]] + ch[1:])
STRUCT = [('S1', 'B7', 'corrupted IDAT CRC (pixels decode)', frame_edit(lambda b: build(chunks(b), bad=(b'IDAT',)))),
          ('S2', 'B7', 'corrupted IHDR CRC', frame_edit(lambda b: build(chunks(b), bad=(b'IHDR',)))),
          ('S3', 'B7', 'corrupted IEND CRC', frame_edit(lambda b: build(chunks(b), bad=(b'IEND',)))),
          ('S4', 'B7', 'corrupted CRC on an ancillary tEXt chunk', frame_edit(lambda b: build(chunks(with_extra(b, [(b'tEXt', b'a\x00b')])), bad=(b'tEXt',)))),
          ('S5', 'B7', 'file cut mid IEND (truncated file)', frame_edit(trunc_tail(5))),
          ('S6', 'B7', 'IEND chunk missing', frame_edit(drop_iend)),
          ('S7', 'B7', 'chunk length beyond end of file', frame_edit(len_overflow)),
          ('S8', 'B11', 'incomplete zlib stream (CRCs valid)', frame_edit(zlib_incomplete)),
          ('S9', 'B7', 'trailing bytes inside the zlib stream', frame_edit(zlib_trailing)),
          ('S10', 'B7', 'IHDR not the first chunk', frame_edit(ihdr_not_first)),
          ('S11', 'B7', 'unknown critical chunk', frame_edit(unknown_critical)),
          ('S12', 'B7', 'IDAT chunks not consecutive', frame_edit(idat_split)),
          ('S13', 'B7', 'duplicate IHDR', frame_edit(dup_ihdr))]
# ---------- 2. sRGB rule ----------
ICCP = (b'iCCP', b'sRGB-ish\x00\x00' + zlib.compress(b'\x00' * 128))
SRGB_REJ = [('K1', 'B4', 'gAMA 1.0 (100000)', [(b'gAMA', struct.pack('>I', 100000))]),
            ('K2', 'B4', 'gAMA 45454 (off by one)', [(b'gAMA', struct.pack('>I', 45454))]),
            ('K3', 'B5', 'iCCP profile', [ICCP]),
            ('K4', 'B5', 'iCCP together with sRGB', [S, ICCP]),
            ('K5', 'B4', 'cHRM with non-sRGB primaries (Display P3-like)', [(b'cHRM', struct.pack('>8I', 31270, 32900, 68000, 32000, 26500, 69000, 15000, 6000))]),
            ('K6', 'B4', 'sRGB chunk with invalid intent 7', [(b'sRGB', b'\x07')]),
            ('K7', 'B4', 'sRGB chunk plus conflicting gAMA 1.0', [S, (b'gAMA', struct.pack('>I', 100000))]),
            ('K8', 'B4', 'cICP non-sRGB (BT.2020 PQ)', [(b'cICP', bytes((9, 16, 0, 1)))]),
            ('K9', 'B4', 'duplicate gAMA chunks', [G, G]),
            ('K10', 'B4', 'gAMA with wrong length', [(b'gAMA', b'\x00\x00\xb1')])]
SRGB_ACC = [('P1', 'B1', 'untagged frame re-encoded with other zlib level', None),
            ('P2', '-', 'sRGB chunk (intent 0)', [S]),
            ('P3', '-', 'gAMA 45455', [G]),
            ('P4', '-', 'sRGB + gAMA 45455 + sRGB cHRM (PNG-spec sRGB set)', [S, G, CHRM_SRGB]),
            ('P5', '-', 'cICP 1,13,0,1 (sRGB)', [(b'cICP', bytes((1, 13, 0, 1)))])]
def recompress(b):
    ch = chunks(b); data = zlib.compress(zlib.decompress(b''.join(d for k, d in ch if k == b'IDAT')), 1)
    return build([[b'IHDR', ch[0][1]], [b'IDAT', data], [b'IEND', b'']])
# ---------- 3. unchanged documented gaps (must still PASS without pins; R8 catches with pins) ----------
GAPS = [('U1', 'B3', 'tEXt chunk', lambda b: with_extra(b, [(b'tEXt', b'Comment\x00x')])),
        ('U2', 'B8', 'bytes after IEND', lambda b: b + b'garbage-after-IEND'),
        ('U3', 'B9', 'acTL chunk', lambda b: with_extra(b, [(b'acTL', struct.pack('>II', 1, 0))]))]

say(f'regression tests for check_fit_canvas.py ({sha(open(CHK, "rb").read())[:12]}…) on disposable copies of trex_happy @ {PIN["ref"][:7]}')
say('1. corrupt / truncated PNGs (no pins, manifest rehashed) -> FAIL R2, exit 1:')
for tid, audit, desc, fn in STRUCT:
    d = fresh(tid); fn(d); rc, o, e = run([d, STILL, CLIP])
    r2 = [l for l in o if l.startswith('FAIL R2')]
    record(tid, audit, desc, rc == 1 and bool(r2) and not e, f'rc {rc} | {(r2 or o or e)[0][:90]}')
say('2a. explicit non-sRGB / conflicting colour tags -> FAIL R2, exit 1:')
for tid, audit, desc, extra in SRGB_REJ:
    d = fresh(tid); frame_edit(lambda b: with_extra(b, extra))(d); rc, o, e = run([d, STILL, CLIP])
    r2 = [l for l in o if l.startswith('FAIL R2')]
    record(tid, audit, desc, rc == 1 and bool(r2) and not e, f'rc {rc} | {(r2 or o or e)[0][:90]}')
say('2b. sRGB-consistent tags and untagged re-encodes -> PASS without pins (exit 0), FAIL R8 with pins:')
for tid, audit, desc, extra in SRGB_ACC:
    d = fresh(tid); frame_edit(recompress if extra is None else (lambda b: with_extra(b, extra)))(d)
    rc, o, e = run([d, STILL, CLIP]); rc8, o8, _ = run([d, STILL, CLIP, '--pins', PINS, '--pin', 'trex_happy'])
    record(tid, audit, desc, rc == 0 and rc8 == 1 and any(l.startswith('FAIL R8') for l in o8), f'no pins rc {rc}; with pins rc {rc8}')
say('3. unchanged documented gaps (not in scope of the fixes) -> still PASS without pins, FAIL R8 with pins:')
for tid, audit, desc, fn in GAPS:
    d = fresh(tid); frame_edit(fn)(d)
    rc, o, e = run([d, STILL, CLIP]); rc8, o8, _ = run([d, STILL, CLIP, '--pins', PINS, '--pin', 'trex_happy'])
    record(tid, audit, desc, rc == 0 and rc8 == 1 and any(l.startswith('FAIL R8') for l in o8), f'no pins rc {rc}; with pins rc {rc8}')

say('4. arguments and error classes (2 = usage, 3 = internal, never a PASS/FAIL line):')
d = fresh('args'); bad_json = os.path.join(W, 'bad.json'); open(bad_json, 'w').write(open(PINS).read()[:-20])
no_frames = os.path.join(W, 'nf.json'); j = json.load(open(PINS)); del j['clips']['trex_happy']['frames']; json.dump(j, open(no_frames, 'w'))
USAGE = [('E1', 'C8', '--pin without --pins', [d, STILL, CLIP, '--pin', 'trex_happy']),
         ('E2', 'C3', '--pins without --pin', [d, STILL, CLIP, '--pins', PINS]),
         ('E3', 'C2', 'unknown pin id', [d, STILL, CLIP, '--pins', PINS, '--pin', 'no_such_clip']),
         ('E4', 'C1', 'pins file is invalid JSON', [d, STILL, CLIP, '--pins', bad_json, '--pin', 'trex_happy']),
         ('E5', 'C1', 'pins file missing', [d, STILL, CLIP, '--pins', os.path.join(W, 'none.json'), '--pin', 'trex_happy']),
         ('E6', '-', 'pin entry without frames', [d, STILL, CLIP, '--pins', no_frames, '--pin', 'trex_happy']),
         ('E7', '-', 'unknown option', [d, STILL, CLIP, '--pinz', PINS]),
         ('E8', '-', 'too few positional arguments', [d, STILL]),
         ('E9', '-', '--pin given twice', [d, STILL, CLIP, '--pins', PINS, '--pin', 'trex_happy', '--pin', 'trex_eat']),
         ('E10', '-', '--pin with no value', [d, STILL, CLIP, '--pins', PINS, '--pin'])]
for tid, audit, desc, args in USAGE:
    rc, o, e = run(args)
    ok = rc == 2 and not o and bool(e) and e[0].startswith('ERROR usage:') and 'Traceback' not in '\n'.join(e)
    record(tid, audit, desc, ok, f'rc {rc} | {(e or o or [""])[0][:90]}')
rc, o, e = run([d, STILL, CLIP, '--pins', PINS, '--pin', 'trex_happy'])
record('E11', '-', 'untouched pinned copy with pins (backward compatible PASS)', rc == 0 and o[-1].startswith('PASS') and not e, f'rc {rc} | {o[-1][:60]}')
os.remove(os.path.join(d, f'{CLIP}_05.png')); rc, o, e = run([d, STILL, CLIP, '--pins', PINS, '--pin', 'trex_happy'])
record('E12', '-', 'candidate failure stays exit 1 with FAIL lines and no ERROR', rc == 1 and o[0].startswith('FAIL R1') and not e, f'rc {rc} | {o[0][:60]}')
rc, o, e = run([d, STILL, CLIP, '--pins', PINS, '--pin', 'trex_eat'])
record('E13', 'C4', 'swapped pin id still FAIL R8 (unchanged)', rc == 1 and any(l.startswith('FAIL R8') for l in o), f'rc {rc}')
spec = importlib.util.spec_from_file_location('cfc_regr', CHK); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
def boom(*a, **k): raise RuntimeError('simulated fault')
M.check = boom; argv, sys.argv = sys.argv, ['check_fit_canvas.py', d, STILL, CLIP]; so, se = io.StringIO(), io.StringIO()
with contextlib.redirect_stdout(so), contextlib.redirect_stderr(se):
    rc = M.main()
sys.argv = argv
record('E14', '-', 'internal fault -> exit 3, ERROR internal, no PASS/FAIL', rc == 3 and not so.getvalue() and se.getvalue().startswith('ERROR internal:'), f'rc {rc} | {se.getvalue().strip()[:60]}')

say('5. make_pins.py offline and missing refs:')
src = open(MKP).read()
record('M1', 'H6', 'no network git verbs in make_pins.py', all(t not in src for t in ("'ls-remote'", "'fetch'", "'pull'", "'remote'")), 'ls-remote/fetch/pull/remote absent')
objs = subprocess.check_output(['git', '-C', repo, 'rev-parse', '--path-format=absolute', '--git-common-dir']).decode().strip() + '/objects'
def clone(name, origin=None, alt=True):
    c = os.path.join(W, name); subprocess.run(['git', 'init', '-q', c], check=True)
    if origin: subprocess.run(['git', '-C', c, 'remote', 'add', 'origin', origin], check=True)
    if alt: open(os.path.join(c, '.git/objects/info/alternates'), 'w').write(objs + '\n')
    return c
def mk(c, name):
    o = os.path.join(W, name); r = subprocess.run([sys.executable, '-I', MKP, c, o], capture_output=True, text=True, env=ENV); return r, o
r, o = mk(clone('m2'), 'm2.json')
record('M2', 'H6', 'no remote configured at all -> registry byte-identical', r.returncode == 0 and open(o, 'rb').read() == open(PINS, 'rb').read(), f'rc {r.returncode}')
r, o = mk(clone('m3', origin='https://invalid.invalid/none.git'), 'm3.json')
record('M3', 'H6', 'origin points at an unreachable host -> still byte-identical (no network use)', r.returncode == 0 and open(o, 'rb').read() == open(PINS, 'rb').read(), f'rc {r.returncode}')
r2, o2 = mk(clone('m3b', origin='https://invalid.invalid/none.git'), 'm3b.json')
record('M4', 'I2', 'repeat run byte-identical', r2.returncode == 0 and open(o2, 'rb').read() == open(o, 'rb').read(), f'rc {r2.returncode}')
for tid, audit, desc, c in (('M5', 'H4', 'pinned refs absent (empty repo, branches absent everywhere)', clone('m5', alt=False)),
                            ('M6', 'H5', 'branch heads on origin but commit objects absent', None)):
    if c is None:
        org = os.path.join(W, 'm6_origin.git'); subprocess.run(['git', 'init', '-q', '--bare', org], check=True)
        for p in pins['clips'].values():
            path = os.path.join(org, 'refs', 'heads', *p['branch'].split('/')); os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write(p['ref'] + '\n')
        c = clone('m6', origin=org, alt=False)
    r, o = mk(c, tid + '.json'); err = r.stderr.strip()
    ok = r.returncode == 2 and err.startswith('ERROR missing ref:') and 'not in the local object store' in err and 'moved' not in err and 'Traceback' not in err and not os.path.exists(o)
    record(tid, audit, desc, ok, f'rc {r.returncode} | {err[:100]}')
spec = importlib.util.spec_from_file_location('mkp_regr', MKP); MP = importlib.util.module_from_spec(spec); spec.loader.exec_module(MP)
MP.repo = repo
try:
    MP.blob(PIN['ref'], 'art/review/no/such/file.png', 'pin trex_happy'); msg = 'no error'
except MP.Missing as e_:
    msg = str(e_)
record('M7', 'H5', 'path absent at a present commit -> Missing names path and ref', 'absent at ' + PIN['ref'] in msg, msg[:100])
r = subprocess.run([sys.executable, '-I', MKP, os.path.join(W, 'not_a_repo'), os.path.join(W, 'm8.json')], capture_output=True, text=True)
record('M8', '-', 'not a git repository -> usage error 2', r.returncode == 2 and r.stderr.startswith('ERROR usage:'), f'rc {r.returncode}')
r = subprocess.run([sys.executable, '-I', MKP, repo], capture_output=True, text=True)
record('M9', '-', 'wrong argument count -> usage error 2', r.returncode == 2 and r.stderr.startswith('ERROR usage:'), f'rc {r.returncode}')

n_ok = sum(x['ok'] for x in results)
say(f"RESULT: {'pass' if n_ok == len(results) else 'see MISS lines'} ({n_ok}/{len(results)} regression tests as expected)")
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'regression_results.json'), 'w').write(json.dumps({'checker_sha256': sha(open(CHK, 'rb').read()), 'make_pins_sha256': sha(src.encode()),
     'tests': results, 'passed': n_ok, 'total': len(results)}, indent=1).replace(W, '<tmp>') + '\n')
open(os.path.join(out, 'regression_output.txt'), 'w').write('\n'.join(lines) + '\n')
shutil.rmtree(W)

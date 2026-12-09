#!/usr/bin/env python3
"""DRAFT review checker for the proposed Dinosaur Nursery still-matched FIT canvas rule (review-only; stdlib only).

It does NOT replace or change scripts/check_flagship_candidates.py or art/handoff/flagship_assets.csv; it implements
the draft rule in SPEC_ADDENDUM_DRAFT.md so the six fit clips can be reviewed against a precise, testable rule.
For one clip folder (baby_<char>_<happy|eat>_00..07.png + manifest.json) and the bundled still, it requires:
  R1 inventory: exactly the 8 ordered frames _00.._07 (plus manifest.json), nothing missing, nothing extra;
  R2 format: every frame is an 8-bit RGBA, non-interlaced PNG (anything else fails closed);
  R3 canvas: every frame is exactly the character's still canvas (longneck 764x900, trex 610x884, triceratops 689x848),
     and the still itself has that canvas and its pinned SHA-256;
  R4 frame 00 is byte-identical to the still;
  R5 exact contact: every frame's (lowest visible row, first x, last x, pixel count) with alpha > 8 equals the still's;
  R6 margins/transparency: in every frame nothing visible (alpha > 8) within the still's own 4 px band, and the four
     corner pixels fully transparent;
  R7 manifest: an entry per frame whose sha256 equals the file; any base_sha256 / original_sha256 on frame 00 equals
     frame 00's hash; any SHA-256 recorded in the manifest's "still" field equals the still's hash;
  R8 pins (optional, --pins): every frame's SHA-256 equals the pinned value for that clip (catches tampering that
     rehashes the manifest).
Exit 0 = PASS, 1 = FAIL (every failure is listed). Usage:
  python3 check_fit_canvas.py <clip_dir> <still_png> <clip_name, e.g. baby_trex_eat> [--pins fit_clip_pins.json --pin <id>]"""
from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
import zlib
from pathlib import Path

CANVAS = {'longneck': (764, 900), 'trex': (610, 884), 'triceratops': (689, 848)}
STILL_SHA256 = {  # premium/wonderverse 49326ac PoopMachine/Art/Objects/obj_baby_<char>.png
    'longneck': 'e329aa02d3518b7636d5da168005152ffd0d6e75caf943951a98cf4cd47ab5d9',
    'trex': '1708db0b8b6b0701e9429b058cd0193a750f91ce7a8bc16320a0634305830c55',
    'triceratops': '2f6283d2c4e1260eda7d19b354b23acfa9d13b5b0093d85f685fab3544ec4934',
}
MARGIN, VISIBLE = 4, 8
HEX = re.compile(r'[0-9a-f]{64}')


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def decode_alpha(data: bytes) -> tuple[int, int, list[bytes]]:
    """(width, height, alpha rows) of an 8-bit RGBA non-interlaced PNG; anything else raises (fail closed)."""
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a PNG')
    pos, idat, ihdr = 8, [], None
    while pos < len(data):
        length, kind = struct.unpack('>I4s', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        if kind == b'IHDR':
            ihdr = struct.unpack('>IIBBBBB', body)
        elif kind == b'IDAT':
            idat.append(body)
        elif kind == b'IEND':
            break
        pos += 12 + length
    if ihdr is None:
        raise ValueError('no IHDR')
    w, h, depth, colour, _, _, interlace = ihdr
    if (depth, colour, interlace) != (8, 6, 0):
        raise ValueError(f'unsupported PNG (depth {depth}, colour type {colour}, interlace {interlace})')
    raw = zlib.decompress(b''.join(idat))
    stride, bpp = w * 4, 4
    if len(raw) != h * (stride + 1):
        raise ValueError('truncated image data')
    prev, rows = bytearray(stride), []
    for y in range(h):
        s = y * (stride + 1); f = raw[s]; line = bytearray(raw[s + 1:s + 1 + stride])
        if f == 1:
            for i in range(bpp, stride): line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif f == 2:
            line = bytearray((a + b) & 0xFF for a, b in zip(line, prev))
        elif f == 3:
            for i in range(stride): line[i] = (line[i] + (((line[i - bpp] if i >= bpp else 0) + prev[i]) >> 1)) & 0xFF
        elif f == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0; b = prev[i]; c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 0xFF
        elif f != 0:
            raise ValueError(f'bad filter {f} on row {y}')
        rows.append(bytes(line[3::4])); prev = line
    return w, h, rows


def measure(rows: list[bytes], w: int, h: int) -> dict:
    vis_rows = [y for y, r in enumerate(rows) if any(v > VISIBLE for v in r)]
    if not vis_rows:
        raise ValueError('nothing visible')
    bot = vis_rows[-1]; xs = [x for x, v in enumerate(rows[bot]) if v > VISIBLE]
    band = max([max(r[:MARGIN] + r[-MARGIN:]) for r in rows] + [max(r) for r in rows[:MARGIN] + rows[-MARGIN:]])
    return {'contact': [bot, xs[0], xs[-1], len(xs)], 'band_max_alpha': band,
            'corners': [rows[0][0], rows[0][-1], rows[-1][0], rows[-1][-1]]}


def check(clip_dir: Path, still: Path, clip: str, pins: dict | None = None) -> list[str]:
    errs: list[str] = []
    m = re.fullmatch(r'baby_(longneck|trex|triceratops)_(happy|eat)', clip)
    if not m:
        return [f'unknown clip name {clip!r}']
    char = m.group(1); W, H = CANVAS[char]
    names = [f'{clip}_{i:02d}.png' for i in range(8)]
    present = sorted(p.name for p in clip_dir.iterdir()) if clip_dir.is_dir() else []
    if present != sorted(names + ['manifest.json']):
        errs.append(f'R1 inventory: folder holds {present}, expected exactly {names} + manifest.json')
    sb = still.read_bytes() if still.is_file() else b''
    if sha(sb) != STILL_SHA256[char]:
        errs.append(f'R3 still: {still} sha256 {sha(sb)[:12]}… is not the pinned obj_baby_{char}.png')
    try:
        sw, shh, srows = decode_alpha(sb); smeas = measure(srows, sw, shh)
        if (sw, shh) != (W, H):
            errs.append(f'R3 still canvas {sw}x{shh} != {W}x{H}')
    except (ValueError, zlib.error, struct.error) as e:
        return errs + [f'R2/R3 still unreadable: {e}']
    frames = {}
    for n in names:
        p = clip_dir / n
        if not p.is_file():
            continue
        b = p.read_bytes(); frames[n] = b
        try:
            w, h, rows = decode_alpha(b)
        except (ValueError, zlib.error, struct.error) as e:
            errs.append(f'R2 {n}: {e}'); continue
        if (w, h) != (W, H):
            errs.append(f'R3 {n}: canvas {w}x{h} != still canvas {W}x{H}'); continue
        try:
            mm = measure(rows, w, h)
        except ValueError as e:
            errs.append(f'R5 {n}: {e}'); continue
        if mm['contact'] != smeas['contact']:
            errs.append(f"R5 {n}: contact {mm['contact']} != still {smeas['contact']}")
        if mm['band_max_alpha'] > VISIBLE:
            errs.append(f"R6 {n}: visible pixel (alpha {mm['band_max_alpha']}) inside the {MARGIN} px band")
        if any(mm['corners']):
            errs.append(f"R6 {n}: corner pixels not transparent {mm['corners']}")
    if names[0] in frames and frames[names[0]] != sb:
        errs.append('R4 frame 00 is not byte-identical to the still')
    mp = clip_dir / 'manifest.json'
    try:
        man = json.loads(mp.read_text(encoding='utf-8'))
        entries = {e.get('file'): e for e in man.get('files', [])}
        for n, b in frames.items():
            e = entries.get(n)
            if e is None:
                errs.append(f'R7 manifest has no entry for {n}')
            elif e.get('sha256') != sha(b):
                errs.append(f'R7 manifest sha256 for {n} does not match the file')
        e0 = entries.get(names[0], {})
        for key in ('base_sha256', 'original_sha256'):
            if key in e0 and names[0] in frames and e0[key] != sha(frames[names[0]]):
                errs.append(f'R7 manifest {key} of frame 00 is inconsistent with frame 00')
        for h_ in HEX.findall(str(man.get('still', ''))):
            if h_ != sha(sb):
                errs.append('R7 manifest "still" hash does not match the still')
    except (OSError, ValueError) as e:
        errs.append(f'R7 manifest unreadable: {e}')
    if pins is not None:
        for n, b in frames.items():
            if pins['frames'].get(n) != sha(b):
                errs.append(f'R8 {n}: sha256 {sha(b)[:12]}… != pinned {str(pins["frames"].get(n))[:12]}… ({pins["ref"][:7]})')
    return errs


def main() -> int:
    a = sys.argv[1:]
    if len(a) < 3:
        print(__doc__); return 2
    pins = None
    if '--pins' in a:
        allp = json.loads(Path(a[a.index('--pins') + 1]).read_text(encoding='utf-8'))
        pins = allp['clips'][a[a.index('--pin') + 1]]
    errs = check(Path(a[0]), Path(a[1]), a[2], pins)
    for e in errs:
        print('FAIL', e)
    print(f"{'PASS' if not errs else 'FAIL'}: {a[2]} in {a[0]} ({len(errs)} failure(s); rules R1-R7{' + R8 pins' if pins else ''})")
    return 0 if not errs else 1


if __name__ == '__main__':
    sys.exit(main())

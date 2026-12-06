#!/usr/bin/env python3
"""Offline preflight for flagship CANDIDATE art (first scope: Ultimate Poop Machine, `upm_*`).

Reads the game's `art` rows of art/handoff/flagship_assets.csv and checks a candidate folder
(default art/review/flagships/<game>/) before Claude even looks at the pictures:
  - exact pixel size per row (scene JPG: JPEG, opaque RGB; sprites: PNG, RGBA);
  - transparent sprites: the 24 px margin is clear, the picture is not empty, and the stated anchor holds
    (bottom-centre, hinge bottom-left, centre pivot, exactly circular);
  - numbered clips: frames named <clip>_00.. with no gap, no extra frame, the base sprite's canvas, RGBA;
  - manifest.json: every supplied image listed with its SHA-256, and every listed file present and matching;
  - duplicate names (the same name in two spellings or extensions) and unknown upm_* files;
  - no candidate would replace an owner-approved file (art/approved_baseline.json).

It decides nothing: it never approves, bundles, copies or changes any gate. Assets not delivered yet are
listed by exact name as MISSING and do not fail; only supplied files that are wrong fail (exit 1).
Usage: python3 scripts/check_flagship_candidates.py [candidate_dir] [--game ultimatePoopMachine] [--json]
"""
import csv
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARGIN = 24
ANCHOR_TOL = 4          # px: where a stated anchor edge must sit (the margin line ± this)
CENTRE_TOL = 0.03       # fraction of the canvas for "centred"
ROUND_TOL = 0.03        # bbox width vs height for "exactly circular"
ALPHA_CLEAR = 8         # alpha at or below this counts as clear


def load_spec(game, csv_path):
    """[{name, ext, size, kind, anchor, frames_of}] for every expected file of the game."""
    out = []
    for r in csv.DictReader(open(csv_path, encoding='utf-8')):
        if r['game'] != game or r['kind'] != 'art':
            continue
        raw = [p.strip() for p in re.split(r' / | \+ ', r['path or key'])]
        sizes = [re.sub(r'\s*\(.*?\)', '', s).strip() for s in r['pixels'].split(' / ')]
        folder = re.match(r'((?:PoopMachine/)?(?:[A-Z][A-Za-z]*/)*)', raw[0]).group(1).rstrip('/')
        paths = []
        for p in raw:                                 # 'x (exists)' is already bundled; 'clips' is described in the clip column
            if p == 'clips' or re.search(r'\(exists?\)', p):
                continue
            p = re.sub(r'\s*\(.*?\)', '', p)
            m = re.match(r'((?:PoopMachine/)?(?:[A-Z][A-Za-z]*/)*)([a-z]\w*_\w+)((?:/[a-z]\w*)+)(\.\w+)$', p)
            if m:                                     # 'dino_egg_spotty/stripy/dotty.png' = three files
                head = m.group(2); stem = head.rsplit('_', 1)[0] + '_'
                paths += [m.group(1) + n + m.group(4) for n in [head] + [stem + a for a in m.group(3).strip('/').split('/')]]
            else:
                paths.append(p)
        if not paths:
            continue
        fmt = r['format'].lower()
        anchor = ('bottom-centre' if 'bottom-centre' in fmt else 'hinge-bottom-left' if 'hinge at bottom-left' in fmt
                  else 'circular' if 'exactly circular' in fmt else 'centre' if 'centre pivot' in fmt or 'pivot at centre' in fmt else None)
        bases = []
        for i, p in enumerate(paths):
            p = p if p.startswith('PoopMachine/') else os.path.join(folder, p)
            w, h = (int(v) for v in sizes[min(i, len(sizes) - 1)].split('x'))
            stem, ext = os.path.splitext(os.path.basename(p))
            m = re.match(r'(.*?)(\d+)\.\.(\d+)$', stem)
            ml = re.match(r'(.*?)([a-z])\.\.([a-z])$', stem)          # 'abc_block_a..z' = 26 files
            names = ([f'{m.group(1)}{k}' for k in range(int(m.group(2)), int(m.group(3)) + 1)] if m else
                     [ml.group(1) + chr(c) for c in range(ord(ml.group(2)), ord(ml.group(3)) + 1)] if ml else [stem])
            for n in names:
                e = dict(name=n, ext=ext.lower(), path=os.path.join(os.path.dirname(p), n + ext), size=(w, h),
                         kind='scene' if ext.lower() in ('.jpg', '.jpeg') else 'sprite', anchor=anchor, clip=None)
                out.append(e); bases.append(e)
        clip = re.match(r'"?(\w+?)_(\d+)\.\.(\d+)', r['animation clip (frames)'] or '')
        if clip:
            base = bases[0]
            digits = len(clip.group(2))
            for k in range(int(clip.group(2)), int(clip.group(3)) + 1):
                n = f'{clip.group(1)}_{k:0{digits}d}'
                out.append(dict(name=n, ext='.png', path=os.path.join(os.path.dirname(base['path']), n + '.png'), size=base['size'],
                                kind='frame', anchor=None, clip=clip.group(1), frame=k, last=int(clip.group(3))))
    return out


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def read_manifest(d):
    p = os.path.join(d, 'manifest.json')
    if not os.path.exists(p):
        return None
    m = json.load(open(p, encoding='utf-8'))
    rows = m.get('files', m) if isinstance(m, dict) else m
    if isinstance(rows, dict):
        return {k: (v if isinstance(v, str) else v.get('sha256')) for k, v in rows.items()}
    return {r['file']: r.get('sha256') for r in rows}


def check_image(p, e):
    """Problems with one supplied file against its spec row (empty list = fine)."""
    from PIL import Image
    errs = []
    try:
        im = Image.open(p); im.load()
    except Exception as x:  # noqa: BLE001 — any decode failure is a finding
        return [f'cannot be decoded ({x.__class__.__name__})']
    W, H = e['size']
    if im.size != (W, H):
        errs.append(f'is {im.size[0]}x{im.size[1]}, expected {W}x{H}')
    if e['kind'] == 'scene':
        if im.format != 'JPEG': errs.append(f'is {im.format}, expected JPEG')
        if im.mode != 'RGB': errs.append(f'mode {im.mode}, expected opaque RGB')
        return errs
    if im.format != 'PNG': errs.append(f'is {im.format}, expected PNG')
    if im.mode != 'RGBA':
        return errs + [f'mode {im.mode}, expected RGBA (transparent PNG)']
    if errs:
        return errs                                   # size wrong: margin/anchor maths would mislead
    a = im.getchannel('A').point(lambda v: 255 if v > ALPHA_CLEAR else 0)
    box = a.getbbox()
    if not box:
        return ['is fully transparent (empty)']
    l, t, r, b = box                                  # r, b exclusive
    if l < MARGIN or t < MARGIN or r > W - MARGIN or b > H - MARGIN:
        errs.append(f'picture enters the {MARGIN} px clear margin (content box {l},{t}–{r},{b})')
    anc = e['anchor']
    if anc == 'bottom-centre':
        if abs(b - (H - MARGIN)) > ANCHOR_TOL: errs.append(f'bottom-centre anchor: content bottom at {b}, expected {H - MARGIN}±{ANCHOR_TOL}')
        if abs((l + r) / 2 - W / 2) > CENTRE_TOL * W: errs.append(f'bottom-centre anchor: content centred at x={(l + r) / 2:.0f}, expected {W / 2:.0f}')
    elif anc == 'hinge-bottom-left':
        if abs(l - MARGIN) > ANCHOR_TOL or abs(b - (H - MARGIN)) > ANCHOR_TOL:
            errs.append(f'hinge bottom-left: content starts at x={l}, bottom {b}; expected {MARGIN}, {H - MARGIN} (±{ANCHOR_TOL})')
    elif anc in ('centre', 'circular'):
        cx, cy = (l + r) / 2, (t + b) / 2
        if abs(cx - W / 2) > CENTRE_TOL * W or abs(cy - H / 2) > CENTRE_TOL * H:
            errs.append(f'centre pivot: content centred at ({cx:.0f},{cy:.0f}), expected ({W / 2:.0f},{H / 2:.0f})')
        if anc == 'circular' and abs((r - l) - (b - t)) > ROUND_TOL * max(r - l, b - t):
            errs.append(f'not circular: content {r - l}x{b - t}')
    return errs


def run(cand_dir, game='ultimatePoopMachine', csv_path=None, baseline_path=None):
    csv_path = csv_path or os.path.join(ROOT, 'art/handoff/flagship_assets.csv')
    baseline_path = baseline_path or os.path.join(ROOT, 'art/approved_baseline.json')
    spec = load_spec(game, csv_path)
    by_name = {e['name']: e for e in spec}
    approved = json.load(open(baseline_path)) if os.path.exists(baseline_path) else {}
    fails, missing, notes, ok = [], [], [], []
    files = sorted(f for f in os.listdir(cand_dir) if not f.startswith('.')) if os.path.isdir(cand_dir) else []
    images = [f for f in files if f.lower() != 'manifest.json']
    prefix = spec[0]['name'].split('_')[0] + '_' if spec else ''

    # duplicate names: same stem in two spellings / extensions
    seen = {}
    for f in images:
        seen.setdefault(os.path.splitext(f)[0].lower(), []).append(f)
    for stem, fs in seen.items():
        if len(fs) > 1: fails.append(f'duplicate name: {", ".join(fs)} (one file per asset)')

    supplied = {}
    for f in images:
        stem, ext = os.path.splitext(f)
        e = by_name.get(stem)
        if e is None:
            (fails if stem.lower().startswith(prefix) else notes).append(f'{f}: not in flagship_assets.csv for {game}')
            continue
        if ext.lower() != e['ext'] and not (e['ext'] in ('.jpg', '.jpeg') and ext.lower() in ('.jpg', '.jpeg')):
            fails.append(f'{f}: expected {e["name"]}{e["ext"]}'); continue
        supplied[stem] = f
        if e['path'] in approved:
            fails.append(f'{f}: would replace the owner-approved {e["path"]}'); continue
        errs = check_image(os.path.join(cand_dir, f), e)
        (fails.extend(f'{f}: {x}' for x in errs) if errs else ok.append(f))

    # clips: continuity, same canvas as the base sprite
    clips = {}
    for e in spec:
        if e['kind'] == 'frame': clips.setdefault(e['clip'], []).append(e)
    for clip, frames in clips.items():
        got = [fr for fr in frames if fr['name'] in supplied]
        extra = [f for f in images if re.match(re.escape(clip) + r'_\d+\.', f) and os.path.splitext(f)[0] not in by_name]
        for f in extra:
            if f'{f}: not in flagship_assets.csv for {game}' in fails:
                fails.remove(f'{f}: not in flagship_assets.csv for {game}')
            fails.append(f'{f}: beyond the {len(frames)}-frame clip {clip}_{frames[0]["frame"]:02d}..{frames[-1]["frame"]:02d}')
        if got and len(got) < len(frames):
            gaps = [fr['name'] for fr in frames if fr['name'] not in supplied]
            fails.append(f'clip {clip}: {len(got)}/{len(frames)} frames supplied, missing {", ".join(gaps)} (a clip is delivered whole)')
        elif not got:
            missing.append(f'{clip}_{frames[0]["frame"]:02d}..{frames[-1]["frame"]:02d} ({len(frames)} frames)')
    for e in spec:
        if e['kind'] != 'frame' and e['name'] not in supplied:
            missing.append(e['name'] + e['ext'])

    # manifest: every supplied image listed with a matching SHA-256; every listed file present
    if images:
        man = read_manifest(cand_dir)
        if man is None:
            fails.append('manifest.json missing (each supplied file needs its SHA-256 and source)')
        else:
            for f in images:
                want = man.get(f)
                if want is None: fails.append(f'{f}: not listed in manifest.json')
                elif want.lower() != sha(os.path.join(cand_dir, f)): fails.append(f'{f}: SHA-256 differs from manifest.json')
            for f in man:
                if f not in images: fails.append(f'manifest.json lists {f}, which is not in the folder')
        hashes = {}
        for f in images:
            hashes.setdefault(sha(os.path.join(cand_dir, f)), []).append(f)
        for fs in hashes.values():
            if len(fs) > 1: notes.append(f'identical bytes: {", ".join(fs)} (fine for a held frame; check it is intended)')

    return dict(game=game, folder=cand_dir, ok=ok, fails=fails, missing=missing, notes=notes,
                expected=len(spec), supplied=len(images))


def main():
    args = sys.argv[1:]
    game = args[args.index('--game') + 1] if '--game' in args else 'ultimatePoopMachine'
    pos = [a for i, a in enumerate(args) if not a.startswith('--') and (i == 0 or args[i - 1] != '--game')]
    d = pos[0] if pos else os.path.join(ROOT, 'art/review/flagships', game)
    r = run(d, game)
    if '--json' in args:
        print(json.dumps(r, indent=2))
    else:
        for f in r['fails']: print('FAIL   ', f)
        for n in r['notes']: print('NOTE   ', n)
        if r['missing']: print('MISSING', ', '.join(r['missing']))
        print(f"{game} candidate art: {r['supplied']} supplied, {len(r['ok'])} pass, {len(r['fails'])} fail, "
              f"{len(r['missing'])} still to deliver ({r['expected']} expected files). Checks only; approval stays with the owner.")
    sys.exit(1 if r['fails'] else 0)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Adversarial audit of the Dino Nursery fit-canvas DECISION PACKET (claude/dino-fit-canvas-decision-packet @ e188c51).

Stdlib + Pillow (existing dependency). Offline: reads exact commit objects with `git show` / `git ls-tree` only
(lazy fetch disabled). The packet is extracted from commit e188c51 into a DISPOSABLE folder; tamper cases run on
disposable copies of it. Nothing in the repo is written. The packet's own generator is NOT imported: every fact is
re-derived here from the pinned source frames, the f3477f2 pin registry/checker/results and the production stills.

verify(packet) runs these detectors and returns the set that fired:
  packet-own (what the packet itself offers a reviewer):
    file-hash    sheet sha256/bytes/size listed in packet_manifest.json
    rebuild      byte comparison with a fresh rebuild by e188c51's own make_packet.py (what its --check does)
    readme-hash  hashes and figures quoted in README.md
  independent (this audit):
    inventory    exactly the 14 committed packet files
    manifest     JSON parses with no duplicate keys; 9 sheet entries; validator/production refs; no-recommendation status
    source-pin   every clip's ref/folder/frame sha256 equals the f3477f2 registry and the bytes at that ref
    clip-facts   72 frames, 8 ordered at ref, frame 00 = still, exact contact, 0 % jump, 14-window layout records
    checker      f3477f2 checker (sha a9c1a0ec...) re-run on all 9 clips with pins, exit 0, matches manifest
    results      f3477f2 committed audit/regression/suite results (hash and counts) match the manifest
    pairs        expression = repaired-only + layer byte-exact; changed-pixel counts/bboxes match the manifest
    png          every sheet an 8-bit RGBA PNG with only IHDR/IDAT/IEND chunks
    geometry     every sheet's size equals the documented grid / band layout
    region       all 171 pasted regions byte-equal to their sources (RGBA incl. fully transparent pixels; no
                 resize, recolour or crop of frames; bands = still-contact-row - 23 .. last row, full width)
    mask         row C equals an independently recomputed A-vs-B difference mask
    label        label strips opaque and only cream/ink-blend colours (no foreign colour)
    background   every pixel outside labels and pastes is (0,0,0,0)
    env          manifest Pillow/FreeType equal the running versions
    language     no recommendation/selection/approval wording outside negated or owner-decision phrasing
Usage: python3 audit_packet.py <repo> <out_dir>"""
import hashlib
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

import PIL
from PIL import Image, ImageChops, ImageDraw, ImageFont, features

PACKET = 'e188c51569e4a544580441fbebe7a0e7b5ab39c6'; VALIDATOR = 'f3477f24f32a3cde366dfe9ac35b9c21542c657b'
PROD = '49326ac4a5487c8433b36b064008bad874e7e2ce'; PDIR = 'art/review/qa/dinoFitCanvasDecisionPacket'; RULE = 'art/review/qa/dinoFitCanvasRule'
CHECKER_SHA = 'a9c1a0ece9f6b91cac269659925282cd58e149beaa079cbf6b05cd094b346c8f'; PINS_SHA = '323957137ce39b706bf08581ef95dc5f0932388fd73e4370f851fb2baea55cd3'
CHARS = ('longneck', 'trex', 'triceratops')
GAP, LABEL_H, SIDE_W, BAND_ABOVE = 16, 30, 440, 23                     # documented geometry
CREAM, INK, MARK = (247, 241, 227), (70, 110, 128), (159, 211, 240, 255)
LAYOUT_OK = 'on screen 14/14, inside safe area 14/14, overlap-free 14/14'
OWN = ('file-hash', 'rebuild', 'readme-hash')
repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
ENV = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0')
git = lambda *a: subprocess.check_output(['git', '-C', repo, *a], stderr=subprocess.DEVNULL, env=ENV)
show = lambda ref, path: git('show', f'{ref}:{path}')
sha = lambda b: hashlib.sha256(b).hexdigest()
rgba = lambda b: Image.open(io.BytesIO(b)).convert('RGBA')
W = tempfile.mkdtemp(prefix='pktaudit_'); lines = []
def say(s=''): print(s); lines.append(s.replace(W, '<tmp>'))

# ---------------- independent facts (computed once) ----------------
pins_b = show(VALIDATOR, f'{RULE}/fit_clip_pins.json'); PINS = json.loads(pins_b)['clips']
stills_b = {c: show(PROD, f'PoopMachine/Art/Objects/obj_baby_{c}.png') for c in CHARS}; STILL = {c: rgba(b) for c, b in stills_b.items()}
def contact(im):
    a = im.getchannel('A').point(lambda v: 255 if v > 8 else 0); y = a.getbbox()[3] - 1
    xs = [x for x, v in enumerate(a.crop((0, y, im.width, y + 1)).tobytes()) if v]; return [y, xs[0], xs[-1], len(xs)]
SC = {c: contact(STILL[c]) for c in CHARS}
FB, FR, FACTS = {}, {}, {}
for cid, p in PINS.items():
    c = p['clip'].split('_')[1]; names = [f"{p['clip']}_{i:02d}.png" for i in range(8)]
    FB[cid] = [show(p['ref'], f"{p['folder']}/{n}") for n in names]; FR[cid] = [rgba(b) for b in FB[cid]]
    listed = sorted(n.decode().rsplit('/', 1)[-1] for n in git('ls-tree', '--name-only', p['ref'], p['folder'] + '/').split())
    QA = {'longneck_happy': 'art/review/qa/dinoLongneckHappyExpression/layouts/qa_happy_output.txt', 'longneck_eat': 'art/review/qa/dinoLongneckEatExactContact/layouts/qa_eat_output.txt',
          'trex_happy': 'art/review/qa/dinoTrexHappyExpression/layouts/qa_trex_happy_output.txt', 'trex_eat': 'art/review/qa/dinoTrexEatExactContact/layouts/qa_trex_eat_output.txt',
          'triceratops_happy': 'art/review/qa/dinoTrikeHappyExpression/layouts/qa_trike_happy_output.txt', 'triceratops_eat': 'art/review/qa/dinoTrikeEatExactContact/layouts/qa_trike_eat_output.txt',
          'longneck_happy_repaired': 'art/review/qa/dinoLongneckHappy/qa_happy_output.txt', 'trex_happy_repaired': 'art/review/qa/dinoTrexHappy/qa_trex_happy_output.txt',
          'triceratops_happy_repaired': 'art/review/qa/dinoTrikeHappyExactContact/layouts/qa_trike_happy_output.txt'}[cid]
    qa = show(p['ref'], QA).decode().splitlines(); pl = next((l for l in qa if l.startswith('placement:')), '')
    FACTS[cid] = dict(pins=all(sha(b) == p['frames'][n] for n, b in zip(names, FB[cid])), ordered=listed == sorted(names + ['manifest.json']),
                      f00=FB[cid][0] == stills_b[c], contact=all(contact(f) == SC[c] for f in FR[cid]), jump=all(f.size == STILL[c].size for f in FR[cid]),
                      layouts=LAYOUT_OK in pl and any(l.startswith('fit proposal') and 'size jump 0 %' in l for l in qa) and 'RESULT: pass' in qa, placement=pl, qa=QA)
def diffmask(a, b):
    d = ImageChops.difference(a, b); m = d.getchannel(0)
    for k in (1, 2, 3): m = ImageChops.lighter(m, d.getchannel(k))
    return m.point(lambda v: 255 if v else 0)
PAIRS = {}
for c in CHARS:
    e, r = PINS[f'{c}_happy'], PINS[f'{c}_happy_repaired']; man = json.loads(show(e['ref'], f"{e['folder']}/manifest.json")); lay = e['folder'].rsplit('/', 1)[0] + '/fit_layers'
    per = []
    for i in range(8):
        A, B = FR[f'{c}_happy'][i], FR[f'{c}_happy_repaired'][i]; m = diffmask(A, B); n = m.histogram()[255]
        d = {'changed': n, 'bbox': list(m.getbbox()) if n else None, 'base_ok': man['files'][i].get('base_sha256') == r['frames'][man['files'][i]['file']]}
        if i:
            L = rgba(show(e['ref'], f'{lay}/expr_{i:02d}.png')); d['comp'] = Image.alpha_composite(B, L).tobytes() == A.tobytes()
            d['under'] = ImageChops.multiply(m, L.getchannel('A').point(lambda v: 0 if v else 255)).getbbox() is None
        per.append(d)
    PAIRS[c] = per
chk_b = show(VALIDATOR, f'{RULE}/check_fit_canvas.py'); RUNS = {}
cd = os.path.join(W, 'chk'); os.makedirs(cd); open(os.path.join(cd, 'c.py'), 'wb').write(chk_b); open(os.path.join(cd, 'p.json'), 'wb').write(pins_b)
for c in CHARS: open(os.path.join(cd, f's_{c}.png'), 'wb').write(stills_b[c])
for cid, p in PINS.items():
    d = os.path.join(cd, cid); os.makedirs(d)
    for n, b in zip(p['frames'], FB[cid]): open(os.path.join(d, n), 'wb').write(b)
    open(os.path.join(d, 'manifest.json'), 'wb').write(show(p['ref'], f"{p['folder']}/manifest.json"))
    RUNS[cid] = subprocess.run([sys.executable, '-I', os.path.join(cd, 'c.py'), d, os.path.join(cd, f"s_{p['clip'].split('_')[1]}.png"), p['clip'], '--pins', os.path.join(cd, 'p.json'), '--pin', cid],
                               capture_output=True, text=True).returncode
RES = {k: show(VALIDATOR, f'{RULE}/{k}') for k in ('audit_after_results.json', 'regression_results.json', 'test_results.json')}
say(f'independent facts: pins sha ok {sha(pins_b) == PINS_SHA}, checker sha ok {sha(chk_b) == CHECKER_SHA}, checker exits {sorted(set(RUNS.values()))}, '
    f'clip facts all true {all(all(v for k, v in f.items() if k not in ("placement", "qa")) for f in FACTS.values())}, '
    f'pairs base/composite/under-layer all true {all(d["base_ok"] and d.get("comp", True) and d.get("under", True) for p in PAIRS.values() for d in p)}')

# ---------------- expected sheet layout (from the documented geometry) ----------------
def layout(name):
    """[(kind, rect, expected_image_or_None)] for every label rect and paste region of a sheet, plus its size."""
    c, kind = name.split('_', 1); kind = kind[:-4]; items = []
    if kind in ('happy_variants', 'eat'):
        rows = [FR[f'{c}_happy'], FR[f'{c}_happy_repaired'], None] if kind == 'happy_variants' else [FR[f'{c}_eat']]
        fw, fh = STILL[c].size; Wd = 8 * fw + 7 * GAP; y = 0
        for row in rows:
            items.append(('label', (0, y, Wd, y + LABEL_H), None)); y += LABEL_H
            for i in range(8):
                x = i * (fw + GAP); items.append(('label', (x, y, x + fw, y + LABEL_H), None))
                if row is None:
                    m = Image.new('RGBA', (fw, fh), (0, 0, 0, 0))
                    if i: m.paste(MARK, (0, 0, fw, fh), diffmask(FR[f'{c}_happy'][i], FR[f'{c}_happy_repaired'][i]))
                    items.append(('mask', (x, y + LABEL_H, x + fw, y + LABEL_H + fh), m))
                else:
                    items.append(('region', (x, y + LABEL_H, x + fw, y + LABEL_H + fh), row[i]))
            y += LABEL_H + fh + GAP
        return items, (Wd, y)
    w, h = STILL[c].size; top = SC[c][0] - BAND_ABOVE; bh = h - top
    srcs = [STILL[c]] + FR[f'{c}_happy'] + FR[f'{c}_happy_repaired'] + FR[f'{c}_eat']
    for j, im in enumerate(srcs):
        y = j * (bh + 6); items.append(('label', (0, y, SIDE_W, y + bh), None)); items.append(('region', (SIDE_W, y, SIDE_W + w, y + bh), im.crop((0, top, w, h))))
    return items, (SIDE_W + w, len(srcs) * (bh + 6))
SHEETS = [f'{c}_{k}.png' for c in CHARS for k in ('happy_variants', 'eat', 'contact_bands')]
FILES14 = sorted(SHEETS + ['README.md', 'build_output.txt', 'make_packet.py', 'packet_manifest.json', 'rebuild_check.txt'])
LO = {n: layout(n) for n in SHEETS}
say(f'documented layout: {sum(k in ("region", "mask") for n in SHEETS for k, _, _ in LO[n][0])} paste regions, {sum(k == "region" for n in SHEETS for k, _, _ in LO[n][0])} source regions + '
    f'{sum(k == "mask" for n in SHEETS for k, _, _ in LO[n][0])} evidence masks')
LO_LO, LO_HI = tuple(min(a, b) for a, b in zip(CREAM, INK)), tuple(max(a, b) for a, b in zip(CREAM, INK))
SHEET_CACHE = {}
def check_sheet(path, name):
    b = open(path, 'rb').read(); key = (name, sha(b))
    if key in SHEET_CACHE: return SHEET_CACHE[key]
    f = set(); n_ok = 0; pos = 8; kinds = []
    while pos < len(b):
        ln, k = struct.unpack('>I4s', b[pos:pos + 8]); kinds.append(k); pos += 12 + ln
    im = Image.open(io.BytesIO(b)); ihdr = struct.unpack('>IIBBBBB', b[16:29])
    if set(kinds) - {b'IHDR', b'IDAT', b'IEND'} or im.mode != 'RGBA' or ihdr[2:4] != (8, 6): f.add('png')
    im = im.convert('RGBA'); items, size = LO[name]
    if im.size != size:
        f.add('geometry'); SHEET_CACHE[key] = (f, 0); return SHEET_CACHE[key]
    cover = Image.new('L', im.size, 0); dr = ImageDraw.Draw(cover)
    for kind, r, exp in items:
        dr.rectangle([r[0], r[1], r[2] - 1, r[3] - 1], fill=255); crop = im.crop(r)
        if kind == 'label':
            cols = crop.getcolors(1 << 20) or []
            if any(col[3] != 255 or any(not (lo <= v <= hi) for v, lo, hi in zip(col[:3], LO_LO, LO_HI)) for _, col in cols): f.add('label')
        elif crop.tobytes() == exp.tobytes(): n_ok += 1
        else: f.add('mask' if kind == 'mask' else 'region')
    rest = im.copy(); rest.paste((0, 0, 0, 0), (0, 0) + im.size, cover)
    if rest.getbbox(alpha_only=False) is not None: f.add('background')
    SHEET_CACHE[key] = (f, n_ok); return SHEET_CACHE[key]

# ---------------- rebuild with e188c51's own generator (twice) ----------------
def rebuild(tag):
    gdir = os.path.join(W, 'gen_' + tag); os.makedirs(gdir); g = os.path.join(gdir, 'make_packet.py'); open(g, 'wb').write(show(PACKET, f'{PDIR}/make_packet.py'))
    o = os.path.join(W, 'rebuild_' + tag); r = subprocess.run([sys.executable, '-I', g, repo, o], capture_output=True, text=True); return o, r.returncode
RB1, rc1 = rebuild('1'); RB2, rc2 = rebuild('2')
rb_names = sorted(os.listdir(RB1))
det = rc1 == rc2 == 0 and rb_names == sorted(os.listdir(RB2)) and all(open(os.path.join(RB1, n), 'rb').read() == open(os.path.join(RB2, n), 'rb').read() for n in rb_names)
say(f'rebuild by e188c51 make_packet.py twice: exits {rc1},{rc2}; files {len(rb_names)}; rebuild 1 == rebuild 2 byte-identical: {det}')
REBUILD = {n: open(os.path.join(RB1, n), 'rb').read() for n in rb_names}

NEG = re.compile(r"\b(no|not|nothing|none|never|neither|without|or reject|pendingApproval|does not|makes no)\b", re.I)
WORDS = re.compile(r'\b(recommend\w*|prefer\w*|select\w*|approv\w*|adopt\w*|choose|chosen|better|best|winner|should use)\b', re.I)
OWNER_CTX = re.compile(r'(owner decision|remaining owner|choose expression happy or repaired-only|adopt or reject|approve or reject|for each character, choose|owner_decisions_open|per character:)', re.I)
def language(texts):
    hits = []
    for src, t in texts:
        for sent in t.splitlines():  # one line / list item = one unit, so an owner-decision item keeps its context
            if WORDS.search(sent) and not NEG.search(sent) and not OWNER_CTX.search(sent): hits.append((src, sent.strip()[:120]))
    return hits

def verify(P, rebuild_ref=REBUILD):
    """detectors that fired on packet folder P (empty set = clean)."""
    f = set(); regions = 0
    names = sorted(os.listdir(P))
    if names != FILES14: f.add('inventory')
    mp = os.path.join(P, 'packet_manifest.json'); man = {}
    def nodup(pairs):
        keys = [k for k, _ in pairs]
        if len(keys) != len(set(keys)): raise ValueError('duplicate key')
        return dict(pairs)
    try:
        man = json.loads(open(mp).read(), object_pairs_hook=nodup)
    except (OSError, ValueError):
        f.add('manifest')
        try: man = json.loads(open(mp).read())
        except (OSError, ValueError): man = {}
    if man.get('validator_ref') != VALIDATOR or man.get('production_ref') != PROD or sorted(man.get('files', {})) != sorted(SHEETS) or \
            'no recommendation' not in man.get('status', '') or man.get('all_checks_pass') is not True or man.get('failed_checks') != []: f.add('manifest')
    for n in SHEETS:
        p = os.path.join(P, n); e = man.get('files', {}).get(n, {})
        if not os.path.isfile(p):
            f.add('file-hash'); continue
        b = open(p, 'rb').read()
        if e.get('sha256') != sha(b) or e.get('bytes') != len(b): f.add('file-hash')
        sf, ok = check_sheet(p, n); f |= sf; regions += ok
        if e.get('size') != list(LO[n][1]): f.add('file-hash')
    ch = man.get('checks', {}); cl = ch.get('clips', {})
    if sorted(cl) != sorted(PINS): f.add('source-pin')
    for cid, p in PINS.items():
        m = cl.get(cid, {}); names8 = list(p['frames'])
        if m.get('ref') != p['ref'] or m.get('folder') != p['folder'] or m.get('frames_sha256') != {n: sha(b) for n, b in zip(names8, FB[cid])} or m.get('frames_sha256') != p['frames']:
            f.add('source-pin')
        F_ = FACTS[cid]; c = p['clip'].split('_')[1]
        if not all(F_[k] for k in ('pins', 'ordered', 'f00', 'contact', 'jump', 'layouts')) or m.get('contact_still') != SC[c] or m.get('size_jump_percent') != 0.0 or \
                not all(m.get(k) is True for k in ('pinned_sha256_match', 'complete_ordered_8_frames', 'frame00_byte_identical_to_still', 'contact_all_frames_equal_still')) or \
                m.get('still_sha256') != sha(stills_b[c]) or m.get('layouts_14', {}).get('placement') != F_['placement'] or m.get('layouts_14', {}).get('ok') is not True:
            f.add('clip-facts')
    v = ch.get('validator', {})
    if v.get('checker_sha256') != CHECKER_SHA or v.get('pins_sha256') != PINS_SHA or any(RUNS[c_] != 0 or v.get('runs', {}).get(c_, {}).get('exit') != 0 for c_ in PINS): f.add('checker')
    cr = v.get('committed_results', {})
    if any(cr.get(k, {}).get('sha256') != sha(b) for k, b in RES.items()) or cr.get('audit_after_results.json', {}).get('counts') != json.loads(RES['audit_after_results.json'])['counts'] or \
            cr.get('regression_results.json', {}).get('passed') != 54 or cr.get('test_results.json', {}).get('result') != 'pass': f.add('results')
    for c in CHARS:
        mp_ = ch.get('happy_pairs', {}).get(c, {}).get('frames', [])
        if len(mp_) != 8 or any(m.get('changed_pixels') != d['changed'] or m.get('changed_bbox') != d['bbox'] and d['changed'] or not d['base_ok'] or not d.get('comp', True)
                                or not d.get('under', True) for m, d in zip(mp_, PAIRS[c])): f.add('pairs')
    if man.get('pillow') != PIL.__version__ or man.get('freetype') != features.version('freetype2'): f.add('env')
    for n in set(rebuild_ref) | {n for n in names if n.endswith(('.png', '.json', '.txt')) and n != 'rebuild_check.txt'}:  # as e188c51 --check does
        p = os.path.join(P, n)
        if n not in rebuild_ref or not os.path.isfile(p) or open(p, 'rb').read() != rebuild_ref[n]: f.add('rebuild')
    rd = os.path.join(P, 'README.md'); readme = open(rd).read() if os.path.isfile(rd) else ''
    quoted = dict(re.findall(r'`([\w.]+\.(?:png|json|txt|py))`[^\n]*?`([0-9a-f]{64})`', readme))
    want = [n for n in SHEETS + ['packet_manifest.json', 'build_output.txt', 'rebuild_check.txt', 'make_packet.py'] if n in names]
    if not readme or any(quoted.get(n) != sha(open(os.path.join(P, n), 'rb').read()) for n in want) or \
            any(f"| {c_disp} | " + ' | '.join(str(d['changed']) for d in PAIRS[c]) + ' |' not in readme for c, c_disp in zip(CHARS, ('longneck', 'T-rex', 'triceratops'))) or '171/171' not in readme:
        f.add('readme-hash')
    texts = [(n, open(os.path.join(P, n)).read()) for n in ('README.md', 'build_output.txt') if os.path.isfile(os.path.join(P, n))]
    def strings(o):
        return [o] if isinstance(o, str) else [x for v in (o.values() if isinstance(o, dict) else o if isinstance(o, list) else []) for x in strings(v)]
    texts.append(('packet_manifest.json', '\n'.join(strings({k: man.get(k) for k in ('status', 'evidence_labels', 'owner_decisions_open', 'display_scale')}))))
    gen = os.path.join(P, 'make_packet.py')
    if os.path.isfile(gen): texts.append(('make_packet.py labels', '\n'.join(re.findall(r'f?["\']([A-Z][^"\'\n]{12,})["\']', open(gen).read()))))
    if language(texts): f.add('language')
    return f, regions

# ---------------- base packet ----------------
BASE = os.path.join(W, 'packet')
os.makedirs(BASE)
for n in FILES14: open(os.path.join(BASE, n), 'wb').write(show(PACKET, f'{PDIR}/{n}'))
bf, regions = verify(BASE)
lang_hits = language([(n, open(os.path.join(BASE, n)).read()) for n in ('README.md', 'build_output.txt')])
rows = [dict(id='V0', case='untouched packet extracted from e188c51', expected='no detector fires; 171/171 regions exact', actual=f"fired {sorted(bf) or 'none'}; regions exact {regions}/171",
             cls='ok' if not bf and regions == 171 else 'defect')]
say(f"V0   {rows[0]['cls']:10} untouched packet: fired {sorted(bf) or 'none'}; regions exact {regions}/171; rebuild == committed: {'rebuild' not in bf}")
facts = [('V1', '9 clips / 72 frames pinned at f3477f2, bytes at each ref match', all(FACTS[c]['pins'] for c in PINS) and sum(len(v) for v in FB.values()) == 72),
         ('V2', '8 ordered frames + manifest at every ref (git ls-tree)', all(FACTS[c]['ordered'] for c in PINS)),
         ('V3', 'frame 00 byte-identical to the 49326ac still (9/9)', all(FACTS[c]['f00'] for c in PINS)),
         ('V4', 'exact contact equal to the still in all 72 frames', all(FACTS[c]['contact'] for c in PINS)),
         ('V5', 'canvas = still canvas, 0 % jump (9/9)', all(FACTS[c]['jump'] for c in PINS)),
         ('V6', '14-window layout records pass (9/9)', all(FACTS[c]['layouts'] for c in PINS)),
         ('V7', 'f3477f2 checker re-run: 9/9 exit 0', all(v == 0 for v in RUNS.values()) and sha(chk_b) == CHECKER_SHA),
         ('V8', 'expression = repaired + layer byte-exact; changes only under layer; base hashes pair', all(d['base_ok'] and d.get('comp', True) and d.get('under', True) for p in PAIRS.values() for d in p)),
         ('V9', 'rebuild by e188c51 generator twice: byte-identical to each other and to all 11 committed outputs', det and 'rebuild' not in bf),
         ('V10', 'no recommendation / selection / approval wording (README, build log, manifest, sheet labels)', not lang_hits and 'language' not in bf)]
for i, d, ok in facts:
    rows.append(dict(id=i, case=d, expected='true', actual=str(ok).lower(), cls='ok' if ok else 'defect')); say(f"{i:4} {'ok' if ok else 'defect':10} {d}: {ok}")

# ---------------- tamper cases on disposable copies ----------------
def copy():
    d = os.path.join(W, 'case'); shutil.rmtree(d, ignore_errors=True); shutil.copytree(BASE, d); return d
def rehash_sheet(d, n):
    mp = os.path.join(d, 'packet_manifest.json'); m = json.load(open(mp)); b = open(os.path.join(d, n), 'rb').read()
    m['files'][n].update(sha256=sha(b), bytes=len(b)); open(mp, 'w').write(json.dumps(m, indent=1) + '\n')
def edit_sheet(d, n, fn):
    p = os.path.join(d, n); im = Image.open(p).convert('RGBA'); fn(im); im.save(p, format='PNG', optimize=False, compress_level=9)
def man_edit(d, fn):
    mp = os.path.join(d, 'packet_manifest.json'); m = json.load(open(mp)); fn(m); open(mp, 'w').write(json.dumps(m, indent=1) + '\n')
def region_rect(n, k):
    return [r for kind, r, _ in LO[n][0] if kind in ('region', 'mask')][k]
def px_edit(n, k, dx, dy, fn):
    def go(im):
        r = region_rect(n, k); x, y = r[0] + dx, r[1] + dy; im.putpixel((x, y), fn(im.getpixel((x, y))))
    return go
def first_transparent(n, k):
    r = region_rect(n, k); im = [e for kind, _, e in LO[n][0] if kind in ('region', 'mask')][k]; a = im.getchannel('A').tobytes()
    i = a.index(0); return i % im.width, i // im.width
TV = 'trex_happy_variants.png'
def t_pixel(d, rehash):
    edit_sheet(d, TV, px_edit(TV, 12, 300, 300, lambda p: ((p[0] + 9) % 256,) + p[1:]))
    if rehash: rehash_sheet(d, TV)
def t_transparent_rgb(d):
    x, y = first_transparent(TV, 9); edit_sheet(d, TV, px_edit(TV, 9, x, y, lambda p: (37, 91, 200, 0))); rehash_sheet(d, TV)
def t_swap(d):
    a, b = os.path.join(d, 'trex_eat.png'), os.path.join(d, 'triceratops_eat.png'); ba, bb = open(a, 'rb').read(), open(b, 'rb').read()
    open(a, 'wb').write(bb); open(b, 'wb').write(ba); rehash_sheet(d, 'trex_eat.png'); rehash_sheet(d, 'triceratops_eat.png')
    man_edit(d, lambda m: (m['files']['trex_eat.png'].__setitem__('size', list(LO['trex_eat.png'][1])), m['files']['triceratops_eat.png'].__setitem__('size', list(LO['triceratops_eat.png'][1]))))
def t_rename(d):
    os.rename(os.path.join(d, 'trex_eat.png'), os.path.join(d, 'trex_eating.png'))
    man_edit(d, lambda m: m['files'].__setitem__('trex_eating.png', m['files'].pop('trex_eat.png')))
def t_crop(d):
    def go(im):
        r = region_rect(TV, 4); src = im.crop((r[0] + 1, r[1], r[2], r[3])); im.paste((0, 0, 0, 0), r); im.paste(src, r[:2])
    edit_sheet(d, TV, go); rehash_sheet(d, TV)
def t_resize(d):
    def go(im):
        r = region_rect(TV, 4); src = im.crop(r); w, h = src.size; sm = src.resize((w * 99 // 100, h * 99 // 100), Image.LANCZOS)
        im.paste((0, 0, 0, 0), r); im.paste(sm, (r[0] + (w - sm.width) // 2, r[1] + (h - sm.height)))
    edit_sheet(d, TV, go); rehash_sheet(d, TV)
def t_band_crop(d):
    n = 'trex_contact_bands.png'
    def go(im):
        r = region_rect(n, 5); src = im.crop((r[0], r[1] + 1, r[2], r[3])); im.paste((0, 0, 0, 0), r); im.paste(src, r[:2])
    edit_sheet(d, n, go); rehash_sheet(d, n)
def t_band_swap(d):
    n = 'trex_contact_bands.png'
    def go(im):
        a, b = region_rect(n, 4), region_rect(n, 20); ia, ib = im.crop(a), im.crop(b); im.paste(ib, a[:2]); im.paste(ia, b[:2])
    edit_sheet(d, n, go); rehash_sheet(d, n)
def label_rect(n, k): return [r for kind, r, _ in LO[n][0] if kind == 'label'][k]
def t_label_same_palette(d):
    def go(im):
        r = label_rect(TV, 0); dr = ImageDraw.Draw(im); dr.rectangle([r[0], r[1], r[2] - 1, r[3] - 1], fill=CREAM + (255,))
        dr.text((r[0] + 6, r[1] + 5), 'A  EXPRESSION happy (edited caption)', font=ImageFont.load_default(size=18), fill=INK + (255,))
    edit_sheet(d, TV, go); rehash_sheet(d, TV)
def t_label_foreign(d):
    edit_sheet(d, TV, lambda im: ImageDraw.Draw(im).rectangle(list(label_rect(TV, 3)[:2]) + [label_rect(TV, 3)[0] + 40, label_rect(TV, 3)[1] + 10], fill=(200, 40, 40, 255))); rehash_sheet(d, TV)
def t_mask(d):
    n = TV; masks = [k for k, (kind, _, _) in enumerate([x for x in LO[n][0] if x[0] in ('region', 'mask')]) if kind == 'mask']
    edit_sheet(d, n, px_edit(n, masks[4], 10, 10, lambda p: MARK)); rehash_sheet(d, n)
def t_background(d):
    edit_sheet(d, TV, lambda im: im.putpixel((im.width - 1, im.height - 1), (0, 0, 0, 1))); rehash_sheet(d, TV)
def t_ref(d): man_edit(d, lambda m: m['checks']['clips']['trex_eat'].__setitem__('ref', PINS['trex_happy']['ref']))
def t_hash(d): man_edit(d, lambda m: m['checks']['clips']['trex_eat']['frames_sha256'].__setitem__('baby_trex_eat_03.png', '0' * 64))
def t_missing(d): os.remove(os.path.join(d, 'triceratops_eat.png'))
def t_dup(d):
    mp = os.path.join(d, 'packet_manifest.json'); t = open(mp).read(); n = '"trex_eat.png": {'
    i = t.index(n); open(mp, 'w').write(t[:i] + '"trex_eat.png": {"sha256": "' + '0' * 64 + '", "bytes": 1, "size": [1, 1]},\n  ' + t[i:])
def t_pillow(d): man_edit(d, lambda m: m.__setitem__('pillow', '12.0.0'))
def t_freetype(d): man_edit(d, lambda m: m.__setitem__('freetype', '2.13.2'))
def t_status(d): man_edit(d, lambda m: m.__setitem__('status', 'review packet; the expression variant is recommended and approved for integration'))
def t_readme_rec(d): open(os.path.join(d, 'README.md'), 'a').write('\nWe recommend the expression happy variant for every character.\n')
def t_readme_benign(d): open(os.path.join(d, 'README.md'), 'a').write('\nReviewer note: sheets were opened in an image viewer.\n')
def t_generator(d): open(os.path.join(d, 'make_packet.py'), 'a').write('\n# local edit\n')
def t_extra(d): shutil.copy(os.path.join(d, 'trex_eat.png'), os.path.join(d, 'trex_eat_copy.png'))
def t_recompress(d):
    p = os.path.join(d, 'trex_eat.png'); Image.open(p).save(p, format='PNG', optimize=False, compress_level=6); rehash_sheet(d, 'trex_eat.png')
def t_nondet_rebuild():
    """a rebuild that is not deterministic: same pixels, different bytes (re-encoded at zlib level 6)"""
    o = io.BytesIO(); Image.open(io.BytesIO(REBUILD['trex_eat.png'])).save(o, format='PNG', optimize=False, compress_level=6)
    return {**REBUILD, 'trex_eat.png': o.getvalue()}
CASES = [
    ('T1', 'sheet pixel edit inside a source region, manifest NOT rehashed', lambda d: t_pixel(d, False), {'file-hash', 'region', 'rebuild'}, 'ok'),
    ('T2', 'sheet pixel edit inside a source region, manifest rehashed consistently', lambda d: t_pixel(d, True), {'region', 'rebuild', 'readme-hash'}, 'ok'),
    ('T3', 'RGB of a fully transparent pixel changed inside a pasted frame (invisible), rehashed', t_transparent_rgb, {'region', 'rebuild'}, 'ok'),
    ('T4', 'swapped sheets: trex_eat <-> triceratops_eat bytes, manifest rehashed', t_swap, {'geometry', 'rebuild'}, 'ok'),
    ('T5', 'renamed sheet trex_eat.png -> trex_eating.png (manifest key renamed)', t_rename, {'inventory', 'manifest', 'rebuild'}, 'ok'),
    ('T6', 'cropped paste: frame shifted 1 px left in its cell, rehashed', t_crop, {'region', 'rebuild'}, 'ok'),
    ('T7', 'resized paste: frame scaled to 99 % in its cell, rehashed', t_resize, {'region', 'rebuild'}, 'ok'),
    ('T8', 'contact strip cropped 1 row, rehashed', t_band_crop, {'region', 'rebuild'}, 'ok'),
    ('T9', 'contact strips swapped between two frames (provenance), rehashed', t_band_swap, {'region', 'rebuild'}, 'ok'),
    ('T10', 'label text altered with the same cream/ink palette, rehashed', t_label_same_palette, {'rebuild'}, 'ok'),
    ('T11', 'label area painted a foreign colour, rehashed', t_label_foreign, {'label', 'rebuild'}, 'ok'),
    ('T12', 'evidence mask (row C) pixel added, rehashed', t_mask, {'mask', 'rebuild'}, 'ok'),
    ('T13', 'one background pixel made alpha 1, rehashed', t_background, {'background', 'rebuild'}, 'ok'),
    ('T14', 'manifest: trex_eat source commit changed', t_ref, {'source-pin', 'rebuild'}, 'ok'),
    ('T15', 'manifest: one trex_eat frame sha256 changed', t_hash, {'source-pin', 'rebuild'}, 'ok'),
    ('T16', 'missing sheet triceratops_eat.png', t_missing, {'inventory', 'file-hash', 'rebuild'}, 'ok'),
    ('T17', 'duplicate manifest entry for trex_eat.png (wrong first, right last)', t_dup, {'manifest', 'rebuild'}, 'ok'),
    ('T18', 'manifest Pillow version changed to 12.0.0', t_pillow, {'env', 'rebuild'}, 'ok'),
    ('T19', 'manifest FreeType version changed to 2.13.2', t_freetype, {'env', 'rebuild'}, 'ok'),
    ('T20', 'manifest status rewritten to recommend/approve a variant', t_status, {'manifest', 'language', 'rebuild'}, 'ok'),
    ('T21', 'README gains a recommendation sentence', t_readme_rec, {'language'}, 'gap'),
    ('T22', 'README gains a neutral sentence (no hash covers README)', t_readme_benign, set(), 'gap'),
    ('T23', 'make_packet.py edited (comment): manifest carries no generator hash', t_generator, {'readme-hash'}, 'ok'),
    ('T24', 'extra unlisted .png in the packet folder', t_extra, {'inventory', 'rebuild'}, 'ok'),
    ('T27', 'extra unlisted notes.md in the packet folder (outside --check file types)', lambda d: open(os.path.join(d, 'notes.md'), 'w').write('notes\n'), {'inventory'}, 'gap'),
    ('T25', 'sheet re-encoded at another zlib level (same pixels), rehashed', t_recompress, {'rebuild', 'readme-hash'}, 'ok'),
]
say('-- tamper cases (disposable copies; "own" = manifest hashes / --check rebuild / README hashes):')
for cid, desc, fn, expect, cls_if_ok in CASES:
    d = copy(); fn(d); fired, _ = verify(d)
    own = sorted(fired & set(OWN)); ind = sorted(fired - set(OWN))
    hit = expect <= fired and bool(fired)
    if cls_if_ok == 'gap':
        cls = 'gap' if not own else 'ok'
        if cid == 'T22': hit = fired == set()
    else:
        cls = 'ok' if own else 'defect'
    rows.append(dict(id=cid, case=desc, expected='detected by ' + (', '.join(sorted(expect)) if expect else 'nothing (unhashed)'), actual=f"own {own or 'none'}; independent {ind or 'none'}", cls=cls, matched=hit))
    say(f"{cid:4} {cls:10} {desc}: own {own or 'none'} | independent {ind or 'none'}{'' if hit else '  (expectation differs)'}")
fired, _ = verify(BASE, t_nondet_rebuild())
ok = 'rebuild' in fired
rows.append(dict(id='T26', case='nondeterministic rebuild (rebuild bytes differ, pixels equal)', expected='rebuild comparison fails', actual=f"fired {sorted(fired)}", cls='ok' if ok else 'defect', matched=ok))
say(f"T26  {'ok' if ok else 'defect':10} nondeterministic rebuild simulated: fired {sorted(fired)}")
shutil.rmtree(os.path.join(W, 'case'), ignore_errors=True)

rows.append(dict(id='L1', case='rebuild determinism under a different Pillow/FreeType version', expected='not testable offline (single installed version); README documents labels may rasterise differently',
                 actual=f'only Pillow {PIL.__version__} / FreeType {features.version("freetype2")} available; frame regions verified pixel-exact independently of label rendering', cls='limitation'))
rows.append(dict(id='L2', case='label wording verified only via rebuild bytes (this audit does no OCR)', expected='same-palette caption edit invisible to independent checks (T10)',
                 actual='caught by the packet-own rebuild comparison and README sheet hashes', cls='limitation'))
say('L1   limitation rebuild determinism checked only under the installed Pillow/FreeType (documented by the packet)')
say('L2   limitation label wording verified by rebuild bytes only (no OCR in this audit; see T10)')
counts = {k: sum(r['cls'] == k for r in rows) for k in ('ok', 'limitation', 'gap', 'defect')}
say(f"SUMMARY: {len(rows)} cases: ok {counts['ok']}, limitations {counts['limitation']}, unclaimed gaps {counts['gap']}, defects {counts['defect']}"
    + (': ' + ', '.join(r['id'] for r in rows if r['cls'] == 'defect') if counts['defect'] else ''))
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'audit_results.json'), 'w').write(json.dumps({'packet': PACKET, 'validator': VALIDATOR, 'pillow': PIL.__version__, 'freetype': features.version('freetype2'),
    'cases': rows, 'counts': counts, 'language_hits_on_untouched_packet': lang_hits}, indent=1).replace(W, '<tmp>') + '\n')
open(os.path.join(out, 'audit_output.txt'), 'w').write('\n'.join(lines) + '\n')
shutil.rmtree(W)

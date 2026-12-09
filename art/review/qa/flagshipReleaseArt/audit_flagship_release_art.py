#!/usr/bin/env python3
"""Release-art readiness audit of five flagships on exact production 49326ac (review only, read-only, deterministic).

Games: ultimatePoopMachine, carWash, dinoNursery, alphabetVillage, counting.
Everything is read from git objects (never the working tree), so the result depends only on the pinned commits:
  * production 49326ac: scene/catalogue/manifest source, the bundled files under PoopMachine/ (ArtLoader loads by flat
    file name), art/approved_baseline.json (owner-approved files), art/review/*/provenance.json (bundled candidates),
    art/handoff/flagship_assets.csv (visual contracts) and scripts/check_flagship_candidates.py (the existing checker,
    imported from the production blob, unchanged);
  * every branch in refs_snapshot.json (git ls-remote, 82 heads): review-only candidate files outside PoopMachine/.
For each game: catalogue gates, the art names production code asks for (each group pinned by a verbatim source line)
with what is bundled / approved / candidate-bundled / fallback, the contract rows with every candidate variant found
(SHA-256, size, the existing checker's image verdict), whole-clip availability per ref, and the existing checker run on
every distinct art/review/flagships/<game>/ folder. Nothing is approved, copied or bundled.
Usage: python3 audit_flagship_release_art.py <repo> <out_dir>"""
import csv
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
HERE = os.path.dirname(os.path.abspath(__file__))
PROD = '49326ac4a5487c8433b36b064008bad874e7e2ce'
GAMES = ['ultimatePoopMachine', 'carWash', 'dinoNursery', 'alphabetVillage', 'counting']
IMG = ('.png', '.jpg', '.jpeg')


def git(*a, raw=False):
    r = subprocess.run(['git', '-C', repo, *a], capture_output=True, check=True)
    return r.stdout if raw else r.stdout.decode()
def show(path, ref=PROD): return git('show', f'{ref}:{path}')
def tree(ref):
    """[(oid, path)] for every blob in the commit."""
    out_ = []
    for ln in git('ls-tree', '-r', '--full-tree', ref).splitlines():
        meta, path = ln.split('\t', 1); _, typ, oid = meta.split()
        if typ == 'blob': out_.append((oid, path))
    return out_
_blob = {}
def blob(oid):
    if oid not in _blob: _blob[oid] = git('cat-file', 'blob', oid, raw=True)
    return _blob[oid]
def sha256(b): return hashlib.sha256(b).hexdigest()
_info = {}
def info(oid):
    """sha256, format, size, mode, alpha content box (>8) and the clear margin around it."""
    if oid in _info: return _info[oid]
    from PIL import Image
    b = blob(oid); d = dict(sha256=sha256(b), bytes=len(b))
    try:
        im = Image.open(io.BytesIO(b)); im.load()
        d.update(format=im.format, size=list(im.size), mode=im.mode)
        if im.mode == 'RGBA':
            box = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
            d['alpha_box'] = list(box) if box else None
            if box: d['min_clear_margin'] = min(box[0], box[1], im.size[0] - box[2], im.size[1] - box[3])
    except Exception as x:  # noqa: BLE001
        d['decode_error'] = x.__class__.__name__
    _info[oid] = d; return d


# ---------------- production snapshot ----------------
SNAP = json.load(open(os.path.join(HERE, 'refs_snapshot.json')))
assert SNAP['refs']['premium/wonderverse'] == PROD, 'snapshot production head is not 49326ac'
PT = tree(PROD)
bundled = {}                                                     # stem -> [(path, oid)]
for oid, p in PT:
    if p.startswith('PoopMachine/') and p.lower().endswith(IMG):
        bundled.setdefault(os.path.splitext(os.path.basename(p))[0], []).append((p, oid))
approved = json.loads(show('art/approved_baseline.json'))
prov = {}
for oid, p in PT:
    if re.fullmatch(r'art/review/[^/]+/provenance\.json', p):
        d = json.loads(blob(oid))
        for n, e in d['files'].items(): prov[e['bundled']] = dict(batch=d.get('batch', p.split('/')[2]), status=d.get('status', ''), name=n)
src = {p: blob(oid).decode('utf-8', 'replace') for oid, p in PT if p.startswith('PoopMachine/') and p.endswith('.swift')}
ALL_SWIFT = '\n'.join(src[k] for k in sorted(src))
# the existing checker, imported from the production blob (unchanged)
_tmpd = tempfile.mkdtemp(prefix='fra_')
open(os.path.join(_tmpd, 'check_flagship_candidates.py'), 'w').write(show('scripts/check_flagship_candidates.py'))
open(os.path.join(_tmpd, 'flagship_assets.csv'), 'w').write(show('art/handoff/flagship_assets.csv'))
open(os.path.join(_tmpd, 'approved_baseline.json'), 'w').write(show('art/approved_baseline.json'))
spec_ = importlib.util.spec_from_file_location('cfc_prod', os.path.join(_tmpd, 'check_flagship_candidates.py'))
C = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(C)
CSV = os.path.join(_tmpd, 'flagship_assets.csv'); BASE = os.path.join(_tmpd, 'approved_baseline.json')

# ---------------- gates ----------------
cat = src['PoopMachine/Wonderverse/GameCatalog.swift']; scope = src['PoopMachine/Wonderverse/ReleaseScope.swift']
man = src['PoopMachine/Wonderverse/AssetManifest.swift']
def gates(g):
    line = next((l for l in cat.splitlines() if f'.init(id: "{g}"' in l), '')
    kind = re.search(r'kind: \.(\w+)', line).group(1) if line else None
    m = re.search(rf'^\s*"{g}": \[(.*?)\],?$', man, re.M)
    req = re.findall(r'"([^"]+)"', m.group(1)) if m else None
    return dict(kind=kind, inDevelopment='inDevelopment: true' in line, release_scope=f'"{g}"' in scope.split('static let flagships')[0],
                flagship_list=f'"{g}"' in scope.split('static let flagships')[1].split('\n')[0],
                asset_manifest=req, asset_manifest_missing=[n for n in (req or []) if n not in bundled])

# ---------------- what production code asks for (each group pinned by a verbatim line) ----------------
UPM, CW, DN, AV = ('PoopMachine/Wonderverse/Games/UltimatePoopMachineScene.swift', 'PoopMachine/Wonderverse/Games/CarWashScene.swift',
                   'PoopMachine/Wonderverse/Games/FunGames.swift', 'PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift')
CA, PG, PMG, PLAY = ('PoopMachine/Wonderverse/Games/CountingAdventureScene.swift', 'PoopMachine/Wonderverse/Logic/PoopMachineGame.swift',
                     'PoopMachine/Wonderverse/Logic/PoopMachineGame.swift', 'PoopMachine/Wonderverse/Kit/Playground.swift')
fr = lambda stem, n: [f'{stem}_{k:02d}' for k in range(n)]
letters_src = src[AV][src[AV].index('static let letters'):src[AV].index('static let letters') + 4000]
village_words = re.findall(r'T\("([^"]+)"', letters_src)
slug = lambda w: 'obj_' + w.lower().replace(' ', '_').replace("'", '').replace('-', '')
REQ = {
 'ultimatePoopMachine': [
  ('scene background', ['upm_bg'], ['poopmachine_bg'], UPM, 'backdrop(ArtLoader.exists("upm_bg") ? "upm_bg" : "poopmachine_bg",'),
  ('machine body (3D) / 2D skins', ['upm_machine_body'], ['machine_classic', 'machine_turbo', 'machine_rainbow'], UPM, 'body = PlayArt.sprite(ArtLoader.exists("upm_machine_body") ? "upm_machine_body" : skin'),
  ('gears', ['upm_gear_big', 'upm_gear_small'], ['(drawn gear symbol)'], UPM, 'let gearSpecs: [(String, CGFloat)] = [("upm_gear_big", 0.30), ("upm_gear_small", 0.20)]'),
  ('crank', ['upm_crank'], ['machine_crank'], UPM, 'crank = PlayArt.sprite(ArtLoader.exists("upm_crank") ? "upm_crank" : "machine_crank"'),
  ('toilet', ['upm_toilet'], ['machine_flush'], UPM, 'toilet = PlayArt.sprite(ArtLoader.exists("upm_toilet") ? "upm_toilet" : "machine_flush"'),
  ('hopper lid', ['upm_hopper_lid'], ['(none: optional)'], UPM, 'if let tex = ArtLoader.texture("upm_hopper_lid") ?? lidFrames.first {'),
  ('flush handle', ['upm_flush_handle'], ['(none: optional)'], UPM, 'if let tex = ArtLoader.texture("upm_flush_handle") {'),
  ('poops', [f'upm_poop_{k}' for k in range(4)], ['machine_plop'], UPM, 'let art = ArtLoader.exists("upm_poop_\\(k)") ? "upm_poop_\\(k)" : "machine_plop"'),
  ('clip upm_hopper_chomp (whole clip only)', fr('upm_hopper_chomp', 8), ['(lid still)'], PMG, 'static let lidChompFrames = 8'),
  ('clips wobble/plop/swirl (whole clip only)', fr('upm_machine_wobble', 12) + fr('upm_poop_plop', 8) + fr('upm_toilet_swirl', 12), ['(procedural motion)'], PG,
   'static let clipFrames: [String: Int] = ["upm_machine_wobble": 12, "upm_hopper_chomp": 8, "upm_poop_plop": 8, "upm_toilet_swirl": 12]'),
  ('foods', [slug(w) for w in ['apple', 'banana', 'carrot', 'corn', 'cheese']], ['(cartoon stand-in)'], PG, 'static let foods = ["apple", "banana", "carrot", "corn", "cheese"]'),
  ('library cover', ['cover_ultimatePoopMachine'], ['(drawn tile)'], 'PoopMachine/Wonderverse/GameCatalog.swift', 'var coverAsset: String { "cover_\\(id)" }'),
 ],
 'carWash': [
  ('workshop backplate', ['carwash_bg'], ['(drawn workshop)'], CW, 'if let bg = ArtLoader.texture("carwash_bg") {'),
  ('tools', ['obj_soap_bottle', 'obj_sponge', 'obj_hose_nozzle', 'obj_blower', 'obj_polish_cloth', 'obj_paint_bucket'], ['(cartoon stand-in)'], CW,
   'var artName: String { ["obj_soap_bottle", "obj_sponge", "obj_hose_nozzle", "obj_blower", "obj_polish_cloth", "obj_paint_bucket"][rawValue] }'),
  ('layered vehicles (code scans 0..7)', [f'vehicle_{n}_{p}' for n in range(8) for p in ('body', 'paint', 'wheel')], ['vehicle_0..3 (2D)', '(drawn car)'], CW,
   '(0..<8).filter { ArtLoader.exists("vehicle_\\($0)_body") }.count'),
  ('2D vehicle fallback', [f'vehicle_{n}' for n in range(4)], ['(drawn car)'], CW, 'let tex = ArtLoader.texture("vehicle_\\(vehicleIndex % 4)") ?? Self.carTexture(kind: vehicleIndex % 3)'),
  ('water drop', ['carwash_drop'], ['(drawn drop)'], CW, 'if let tex = ArtLoader.texture("carwash_drop") {'),
  ('library cover', ['cover_carWash'], ['(drawn tile)'], 'PoopMachine/Wonderverse/GameCatalog.swift', 'var coverAsset: String { "cover_\\(id)" }'),
 ],
 'dinoNursery': [
  ('scene background', ['dinonursery_bg'], ['(gradient)'], DN, 'backdrop("dinonursery_bg",'),
  ('eggs', ['dino_egg_spotty', 'dino_egg_stripy', 'dino_egg_dotty'], ['obj_egg tinted'], DN, 'if let t = ArtLoader.texture(["dino_egg_spotty", "dino_egg_stripy", "dino_egg_dotty"][k]) { o.texture = t; o.baseTexture = t }'),
  ('shared egg + cracked stage', ['obj_egg', 'obj_egg_cracked'], ['(cartoon 🥚)'], PLAY, 'if o.taps == n - 1, let cracked = ArtLoader.texture("obj_\\(o.word)_cracked") { o.texture = cracked; o.baseTexture = cracked }'),
  ('babies', ['obj_baby_longneck', 'obj_baby_trex', 'obj_baby_triceratops'], ['(cartoon stand-in)'], PLAY, 'o.texture = ArtLoader.texture(PlayObject.slug(Self.hatchWords[art] ?? art)) ?? PlayObject.texture(for: art)'),
  ('baby happy clips (ArtLoader.frames: _00.. until a gap)', [n for b in ('longneck', 'trex', 'triceratops') for n in fr(f'baby_{b}_happy', 1)], ['(none)'], DN, 'ArtLoader.play("\\(o.art)_happy", on: o)'),
  ('baby eat clips', [n for b in ('longneck', 'trex', 'triceratops') for n in fr(f'baby_{b}_eat', 1)], ['(squash motion)'], DN,
   'if !ArtLoader.play("\\(eater.art)_eat", on: eater) { eater.run(.sequence([.scaleX(to: 1.08, y: 0.94, duration: 0.1), .scale(to: 1, duration: 0.15)])) }'),
  ('food and ball', ['obj_leaves', 'obj_melon', 'obj_ball'], ['(cartoon stand-in)'], DN, 'for f in [("leaves", "🌿"), ("melon", "🍉"), ("leaves", "🌿")].enumerated() {'),
  ('nest and tub', [], ['(drawn ellipse / rounded rect)'], DN, 'let nest = SKShapeNode(ellipseOf: CGSize(width: W * 0.6, height: H * 0.1));'),
  ('library cover', ['cover_dinoNursery'], ['(drawn tile)'], 'PoopMachine/Wonderverse/GameCatalog.swift', 'var coverAsset: String { "cover_\\(id)" }'),
 ],
 'alphabetVillage': [
  ('street backdrop', ['village_bg'], ['(drawn hills/road)'], AV, 'if let bg = ArtLoader.texture("village_bg") {'),
  ('houses', [f'village_house_{k}' for k in range(6)], ['(drawn house)'], AV, 'let tex = ArtLoader.texture("village_house_\\(i % 6)") ?? Self.houseTexture('),
  ('door', ['village_door'], ['(drawn door)'], AV, 'let door = SKSpriteNode(texture: ArtLoader.texture("village_door") ?? Self.doorTexture())'),
  ('room interiors', [f'village_interior_{k}' for k in range(6)] + ['village_interior'], ['village_interior'], AV,
   'if let art = ArtLoader.texture("village_interior_\\(h.index % 6)") ?? ArtLoader.texture("village_interior") {'),
  ('room objects (26 letters)', sorted({slug(w) for w in village_words}) + ['obj_chick'], ['(cartoon stand-in)'], AV, 'static let letters: [Letter] = ['),
  ('library cover', ['cover_alphabetVillage'], ['(drawn tile)'], 'PoopMachine/Wonderverse/GameCatalog.swift', 'var coverAsset: String { "cover_\\(id)" }'),
 ],
 'counting': [
  ('scene background (candidate art only when GameCatalog.showsCandidateArt)', ['count_bg'], ['(drawn)'], CA, 'if let bg = Self.candidate("count_bg") {'),
  ('basket (candidate only)', ['count_basket'], ['(drawn)'], CA, 'if let tex = Self.candidate("count_basket") {'),
  ('number tiles 1..10 (candidate only; n > 0)', [f'count_number_{n}' for n in range(1, 11)], ['(drawn numeral)'], CA, 'if n > 0, let tex = Self.candidate("count_number_\\(n)") {'),
  ('countable things', [], ['(FXTexture cartoon, by design)'], CA, 'let o = PlayObject(word: thing.word, texture: FXTexture.cartoon(thing.cartoon)'),
  ('library cover', ['cover_counting'], ['(drawn tile)'], 'PoopMachine/Wonderverse/GameCatalog.swift', 'var coverAsset: String { "cover_\\(id)" }'),
 ],
}

ARTMAN = json.loads(show('art/manifest.json'))['games']
def manifest_kinds(g):
    """art/manifest.json rows for the game, checked against its stated kinds on the bundled bytes."""
    m = ARTMAN.get(g)
    if not m: return None
    rows = []
    for name, kind in m['assets']:
        parts = [name + s for s in ('_body', '_paint', '_wheel')] if kind == 'vehicle' else [name]
        for n in parts:
            hits = bundled.get(n, []); probs = []
            if not hits: probs.append('not bundled')
            for pth, oid in hits:
                i = info(oid)
                if kind == 'cover' and (i.get('size') != [1024, 1024] or i.get('mode') != 'RGB'): probs.append(f"cover is {i.get('size')} {i.get('mode')}, expected 1024x1024 RGB")
                if kind == 'background' and i.get('mode') != 'RGB': probs.append(f"background mode {i.get('mode')}, expected opaque RGB")
                if kind in ('sprite', 'vehicle') and i.get('mode') != 'RGBA': probs.append(f"{kind} mode {i.get('mode')}, expected RGBA")
                if kind in ('sprite', 'vehicle') and i.get('mode') == 'RGBA' and not i.get('alpha_box'): probs.append('fully transparent')
            if kind == 'vehicle' and n.endswith('_paint'):
                b, pnt = bundled.get(name + '_body'), bundled.get(n)
                if b and pnt and info(b[0][1]).get('size') != info(pnt[0][1]).get('size'): probs.append('paint layer canvas differs from body')
            rows.append(dict(name=n, kind=kind, pending_approval=name in m.get('pendingApproval', []), problems=probs,
                             files=[dict(path=pth, sha256=info(oid)['sha256'], size=info(oid).get('size'), mode=info(oid).get('mode')) for pth, oid in hits]))
    return dict(rows=rows, pendingApproval=m.get('pendingApproval', []))


def bundle_status(name):
    hits = bundled.get(name, [])
    if not hits: return dict(status='NOT BUNDLED')
    rows = []
    for p, oid in hits:
        i = info(oid)
        st = 'APPROVED' if p in approved and approved[p] == i['sha256'] else 'APPROVED-CHANGED' if p in approved else \
             f"BUNDLED CANDIDATE ({prov[p]['batch']}: {prov[p]['status']})" if p in prov else 'BUNDLED (no approval/provenance record)'
        rows.append(dict(path=p, status=st, **{k: i.get(k) for k in ('sha256', 'size', 'mode', 'format')}))
    return dict(status=rows[0]['status'] if len(rows) == 1 else 'DUPLICATE NAME IN BUNDLE', files=rows)


# ---------------- candidates on every pinned ref ----------------
SPECS = {g: C.load_spec(g, CSV) for g in GAMES}
universe = {}
for g in GAMES:
    for e in SPECS[g]: universe.setdefault(e['name'], set()).add(g)
    for grp in REQ[g]:
        for n in grp[1]: universe.setdefault(n, set()).add(g)
clip_stems = sorted({e['clip'] for g in GAMES for e in SPECS[g] if e['kind'] == 'frame'} |
                    {'upm_machine_wobble', 'upm_hopper_chomp', 'upm_poop_plop', 'upm_toilet_swirl', 'dino_egg_wobble'} |
                    {f'baby_{b}_{a}' for b in ('longneck', 'trex', 'triceratops') for a in ('happy', 'eat')} | {'village_door_open'})
cands = {}                      # name -> oid -> {refs, paths}
folders = {}                    # (ref, dir) -> {stem: oid}
flag_trees = {}                 # (game, tree oid) -> refs
for ref in sorted(SNAP['refs']):
    commit = SNAP['refs'][ref]
    for oid, p in tree(commit):
        if p.startswith('PoopMachine/') or not p.lower().endswith(IMG): continue
        stem = os.path.splitext(os.path.basename(p))[0]
        is_frame = any(re.fullmatch(re.escape(c) + r'_\d+', stem) for c in clip_stems)
        if stem in universe or is_frame:
            d = cands.setdefault(stem, {}).setdefault(oid, dict(refs=set(), paths=set())); d['refs'].add(ref); d['paths'].add(p)
            folders.setdefault((ref, os.path.dirname(p)), {})[stem] = oid
    for g in GAMES:
        try: t = git('rev-parse', f'{commit}:art/review/flagships/{g}').strip()
        except subprocess.CalledProcessError: continue
        flag_trees.setdefault((g, t), set()).add(ref)

def spec_row(g, name): return next((e for e in SPECS[g] if e['name'] == name), None)
def verdict(oid, e):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, e['name'] + e['ext']); open(p, 'wb').write(blob(oid)); return C.check_image(p, e)
def pick(refs):
    """the ref reported for a file: production when it carries it, otherwise the first branch name."""
    return 'premium/wonderverse' if 'premium/wonderverse' in refs else sorted(refs)[0]
def cand_rows(g, name):
    e = spec_row(g, name); rows = []
    for oid, d in sorted(cands.get(name, {}).items(), key=lambda kv: (pick(kv[1]['refs']), kv[0])):
        i = info(oid)
        rows.append(dict(sha256=i['sha256'], size=i.get('size'), mode=i.get('mode'), format=i.get('format'), min_clear_margin=i.get('min_clear_margin'),
                         refs=len(d['refs']), first_ref=pick(d['refs']), paths=sorted(d['paths'])[:3],
                         checker=None if e is None else (verdict(oid, e) or 'pass')))
    return rows
def whole_clips(stem, n=None):
    """distinct clip contents (by frame SHA-256s) held contiguously from _00 in one folder; n frames when fixed."""
    by = {}
    for (ref, d), files in folders.items():
        fs = sorted((int(s[len(stem) + 1:]), oid) for s, oid in files.items() if re.fullmatch(re.escape(stem) + r'_\d+', s))
        if not fs: continue
        ks = [k for k, _ in fs]; contiguous = ks == list(range(len(ks)))
        key = ('whole' if contiguous and (n is None or len(ks) == n) else 'partial', tuple(o for _, o in fs))
        by.setdefault(key, dict(frames=len(ks), contiguous=contiguous, refs=set(), folders=set()))
        by[key]['refs'].add(ref); by[key]['folders'].add(d)
    out_ = {}
    for (kind, oids), v in sorted(by.items(), key=lambda kv: (kv[0][0], pick(kv[1]['refs']))):
        out_.setdefault(kind, []).append(dict(frames=v['frames'], contiguous=v['contiguous'], first_ref=pick(v['refs']), refs=len(v['refs']),
                                              folders=sorted(v['folders'])[:2], frame_sha256=[info(o)['sha256'] for o in oids]))
    return out_

# ---------------- assemble ----------------
R = dict(production=PROD, refs_pinned=SNAP['count'], games={})
lines = [f'production {PROD}; {SNAP["count"]} refs pinned; existing checker imported from production scripts/check_flagship_candidates.py']
for g in GAMES:
    G = dict(gates=gates(g), requested=[], contract=[], clips={}, existing_checker=[], not_wired=[], art_manifest=manifest_kinds(g))
    for label, names, fallback, f, needle in REQ[g]:
        pinned = needle in src.get(f, '')
        G['requested'].append(dict(group=label, source=f, pinned=pinned, fallback=fallback,
                                   names={n: dict(bundle_status(n), candidates=len(cands.get(n, {}))) for n in names}))
    wired = {n for grp in REQ[g] for n in grp[1]}
    for e in SPECS[g]:
        if e['kind'] == 'frame': continue
        literal = f'"{e["name"]}"' in ALL_SWIFT
        m = re.fullmatch(r'(.*_)(\d)', e['name']); padded = f'{m.group(1)}{int(m.group(2)):02d}' if m else None
        G['contract'].append(dict(name=e['name'] + e['ext'], size=e['size'], anchor=e['anchor'], wired=e['name'] in wired or literal,
                                  bundled=bundle_status(e['name'])['status'], candidates=cand_rows(g, e['name']),
                                  naming_mismatch=(f'no candidate named {e["name"]}, but {len(cands[padded])} variant(s) named {padded} exist'
                                                   if padded and not cands.get(e['name']) and cands.get(padded) else None)))
        if not (e['name'] in wired or literal): G['not_wired'].append(e['name'])
    stems = sorted({e['clip'] for e in SPECS[g] if e['kind'] == 'frame'} |
                   ({'upm_machine_wobble', 'upm_hopper_chomp', 'upm_poop_plop', 'upm_toilet_swirl'} if g == 'ultimatePoopMachine' else set()) |
                   ({f'baby_{b}_{a}' for b in ('longneck', 'trex', 'triceratops') for a in ('happy', 'eat')} | {'dino_egg_wobble'} if g == 'dinoNursery' else set()) |
                   ({'village_door_open'} if g == 'alphabetVillage' else set()))
    fixed = {'upm_machine_wobble': 12, 'upm_hopper_chomp': 8, 'upm_poop_plop': 8, 'upm_toilet_swirl': 12}
    for s in stems:
        spec_n = sum(1 for e in SPECS[g] if e.get('clip') == s)
        n = fixed.get(s) or spec_n or None
        G['clips'][s] = dict(frames_required=n, bundled_frame_00=bool(bundled.get(f'{s}_00')), code_requests=s in ALL_SWIFT or s.startswith('baby_'),
                             **whole_clips(s, n))
    for (gg, t), refs in sorted(flag_trees.items()):
        if gg != g: continue
        with tempfile.TemporaryDirectory() as d:
            for oid, p in [(o, p) for o, p in tree(SNAP['refs'][pick(refs)]) if p.startswith(f'art/review/flagships/{g}/')]:
                rel = p[len(f'art/review/flagships/{g}/'):]
                if '/' in rel: continue
                open(os.path.join(d, rel), 'wb').write(blob(oid))
            r = C.run(d, g, CSV, BASE)
        ordered = [pick(refs)] + sorted(r_ for r_ in refs if r_ != pick(refs))
        G['existing_checker'].append(dict(tree=t, refs=ordered[:4] + ([f'+{len(refs) - 4} more'] if len(refs) > 4 else []),
                                          supplied=r['supplied'], ok=len(r['ok']), fails=r['fails'], missing=len(r['missing']), expected=r['expected']))
    R['games'][g] = G
    # summary lines
    gt = G['gates']
    req_names = [(grp['group'], n, s) for grp in G['requested'] for n, s in grp['names'].items()]
    nb = [n for _, n, s in req_names if s['status'] == 'NOT BUNDLED']
    lines.append(f"\n== {g}: kind {gt['kind']}, inDevelopment {gt['inDevelopment']}, release scope {gt['release_scope']}, "
                 f"AssetManifest {('missing ' + str(len(gt['asset_manifest_missing'])) + '/' + str(len(gt['asset_manifest']))) if gt['asset_manifest'] is not None else 'no entry'}")
    am = G['art_manifest']
    if am: lines.append(f"   art/manifest.json: {len(am['rows'])} files, kind problems {sum(bool(r['problems']) for r in am['rows'])}, pendingApproval {len(am['pendingApproval'])}"
                        + ''.join(f"; {r['name']}: {'; '.join(r['problems'])}" for r in am['rows'] if r['problems']))
    else: lines.append('   art/manifest.json: no entry')
    lines.append(f"   source groups pinned {sum(x['pinned'] for x in G['requested'])}/{len(G['requested'])}; requested names {len(req_names)}, not bundled {len(nb)}")
    for grp in G['requested']:
        st = {}
        for n, s in grp['names'].items(): st.setdefault(s['status'].split(' (')[0], []).append(n)
        lines.append(f"   - {grp['group']}: " + '; '.join(f'{k} {len(v)}' for k, v in sorted(st.items())) + (f" -> fallback {', '.join(grp['fallback'])}" if any(k == 'NOT BUNDLED' for k in st) else ''))
    for c in G['contract']:
        v = c['candidates']; best = [x for x in v if x['checker'] == 'pass']
        lines.append(f"   contract {c['name']} {c['size'][0]}x{c['size'][1]}: wired {c['wired']}, bundled {c['bundled'].split(' (')[0]}, "
                     f"candidate variants {len(v)}, passing the existing checker {len(best)}" + (f" (e.g. {best[0]['sha256'][:12]} on {best[0]['first_ref']})" if best else '')
                     + (f"; NAMING: {c['naming_mismatch']}" if c['naming_mismatch'] else ''))
    for s, c in G['clips'].items():
        w = c.get('whole', [])
        lines.append(f"   clip {s}: frames {c['frames_required'] or 'any'}, bundled {c['bundled_frame_00']}, distinct whole versions {len(w)}"
                     + (f" (e.g. {w[0]['frames']} frames on {w[0]['first_ref']})" if w else '') + f", partial versions {len(c.get('partial', []))}")
    for x in G['existing_checker']:
        lines.append(f"   existing checker on art/review/flagships/{g} tree {x['tree'][:10]} ({x['refs'][0]}…): {x['supplied']} supplied, {x['ok']} pass, {len(x['fails'])} fail, {x['missing']} to deliver")
def default(o):
    if isinstance(o, set): return sorted(o)
    raise TypeError(o)
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'release_art_results.json'), 'w').write(json.dumps(R, indent=1, sort_keys=True, default=default) + '\n')
open(os.path.join(out, 'release_art_output.txt'), 'w').write('\n'.join(lines) + '\n')
rows = [['game', 'name', 'source', 'wired_in_production_code', 'bundled_status', 'bundled_path', 'bundled_sha256', 'candidate_variants',
         'passing_variants', 'candidate_sha256', 'candidate_ref', 'candidate_commit', 'candidate_path', 'existing_checker']]
for g, G in R['games'].items():
    for grp in G['requested']:
        for n, st in grp['names'].items():
            f0 = (st.get('files') or [{}])[0]; cv = cand_rows(g, n) if st['status'] == 'NOT BUNDLED' else []
            ok = [x for x in cv if x['checker'] in ('pass', None)]; c0 = (ok or cv or [{}])[0]
            rows.append([g, n, 'code: ' + grp['group'], 'yes', st['status'], f0.get('path', ''), f0.get('sha256', ''), len(cv), len(ok),
                         c0.get('sha256', ''), c0.get('first_ref', ''), SNAP['refs'].get(c0.get('first_ref', ''), ''), (c0.get('paths') or [''])[0],
                         '' if not c0 else ('n/a (no contract row)' if c0.get('checker') is None else c0['checker'] if isinstance(c0['checker'], str) else '; '.join(c0['checker']))])
    for c in G['contract']:
        if c['name'].rsplit('.', 1)[0] in {r[1] for r in rows if r[0] == g}: continue
        cv = c['candidates']; ok = [x for x in cv if x['checker'] == 'pass']; c0 = (ok or cv or [{}])[0]
        rows.append([g, c['name'].rsplit('.', 1)[0], 'contract only' + (f" ({c['naming_mismatch']})" if c['naming_mismatch'] else ''), 'yes' if c['wired'] else 'no',
                     c['bundled'], '', '', len(cv), len(ok), c0.get('sha256', ''), c0.get('first_ref', ''), SNAP['refs'].get(c0.get('first_ref', ''), ''),
                     (c0.get('paths') or [''])[0], '' if not c0 else c0['checker'] if isinstance(c0['checker'], str) else '; '.join(c0['checker'])])
with open(os.path.join(out, 'release_art_gaps.csv'), 'w', newline='') as fh: csv.writer(fh, lineterminator='\n').writerows(rows)
print('\n'.join(lines))

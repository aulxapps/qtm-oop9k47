#!/usr/bin/env python3
"""Offline audit of the 25 release games (ReleaseScope) for missing or placeholder art and audio, and the
prioritised hand-off for the next original 3D artwork batch. Read-only on the app: it changes no code, gate,
approval or bundle. Local files only; no network, no new dependencies (stdlib + Pillow, already used).

Sources (all in the repo):
  ReleaseScope.swift (the 25 ids) · AssetManifest.swift (pictures each premium game loads) · art/manifest.json
  (pendingApproval = bundled candidates) · art/approved_baseline.json (owner-approved files) · PoopMachine/Art/**
  (what is bundled) · art/handoff/flagship_assets.csv (specified flagship extras, exact names/canvases) ·
  art/review/flagships/<game>/ (delivered review-only candidates) · art/handoff/route_matrix.csv (each route's
  source files and art kind) · SampleFX in WonderKit.swift + PoopMachine/Audio/OopsyEffects (effects that fall back
  to synthesis) · art/handoff/voice_todo.csv + launch_recording_plan.csv (voice lines not yet recorded).

Writes: art/handoff/release25_asset_audit.csv · art/handoff/next_3d_batch.csv · art/handoff/release25_voice_todo.csv
Prints a one-line summary per game. Exit 0 always (it is an audit, not a gate).
Usage: python3 scripts/audit_release25_assets.py"""
import csv
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *p: os.path.join(ROOT, *p)
src = lambda p: open(R(p), encoding='utf-8').read()

# --- release scope ---------------------------------------------------------------------------------------------
rs = src('PoopMachine/Wonderverse/ReleaseScope.swift')
arr = lambda name: re.findall(r'"(\w+)"', rs.split(f'static let {name}: [String] = [')[1].split(']')[0])
LEARN, FUN, FLAG = arr('learn'), arr('fun'), arr('flagships')
IDS = LEARN + FUN
assert len(IDS) == 25 and len(set(IDS)) == 25, IDS

# --- pictures ----------------------------------------------------------------------------------------------------
bundled = {os.path.splitext(os.path.basename(p))[0]: os.path.relpath(p, ROOT)
           for p in glob.glob(R('PoopMachine/Art/**/*.*'), recursive=True) if not p.endswith('.json')}
approved = {os.path.splitext(os.path.basename(p))[0] for p in json.load(open(R('art/approved_baseline.json')))}
am = src('PoopMachine/Wonderverse/AssetManifest.swift')
required = {g: re.findall(r'"([^"]+)"', body) for g, body in re.findall(r'"(\w+)": \[([^\]]*)\]', am)}
pending = {g: set(v.get('pendingApproval', [])) for g, v in json.load(open(R('art/manifest.json')))['games'].items()}
routes = {r['route_id']: r for r in csv.DictReader(open(R('art/handoff/route_matrix.csv'), encoding='utf-8'))}
titles = {}
for line in src('PoopMachine/Wonderverse/GameCatalog.swift').splitlines():
    m = re.search(r'\.init\(id: "(\w+)", title: "([^"]+)"', line)
    if m: titles.setdefault(m.group(1), m.group(2))

spec_rows = list(csv.DictReader(open(R('art/handoff/flagship_assets.csv'), encoding='utf-8')))
flag_games = sorted({r['game'] for r in spec_rows if r['kind'] == 'art'})
ALL_SWIFT = '\n'.join(open(p, encoding='utf-8').read() for p in glob.glob(R('PoopMachine/**/*.swift'), recursive=True))


def expand(token):
    """'x_0..10' / 'x_a..z' / 'x_00..07' ranges and 'x_a/b/c' alternatives -> names (no extension)."""
    token = re.sub(r'\s*\(.*?\)', '', token).strip()
    m = re.match(r'(.*?)(\d+)\.\.(\d+)$', token)
    if m:
        w = len(m.group(2)) if m.group(2).startswith('0') and len(m.group(2)) > 1 else 0
        return [f'{m.group(1)}{k:0{w}d}' if w else f'{m.group(1)}{k}' for k in range(int(m.group(2)), int(m.group(3)) + 1)]
    m = re.match(r'(.*?)([a-z])\.\.([a-z])$', token)
    if m: return [m.group(1) + chr(c) for c in range(ord(m.group(2)), ord(m.group(3)) + 1)]
    if '/' in token:
        head, *alts = token.split('/')
        stem = head.rsplit('_', 1)[0] + '_' if '_' in head else ''
        return [head] + [stem + a for a in alts]
    return [token]


def flagship_spec(game):
    """Every file the hand-off sheet specifies for a flagship: name, canvas, type, anchor, the clip it belongs to,
    whether it already exists (marked '(exists)') and whether app code already asks for it (wired)."""
    out = []
    for r in spec_rows:
        if r['game'] != game or r['kind'] != 'art': continue
        sizes = [re.match(r'\s*(\d+)x(\d+)', x).groups() for x in r['pixels'].split(' / ')]
        fmt = r['format'].lower()
        anchor = ('bottom-centre' if 'bottom-centre' in fmt else 'hinge-bottom-left' if 'hinge at bottom-left' in fmt
                  else 'circular' if 'exactly circular' in fmt else 'centre' if 'centre pivot' in fmt or 'pivot at centre' in fmt else '')
        parts = [x.strip() for x in re.split(r' / | \+ ', r['path or key'])]
        folder = os.path.dirname(parts[0])
        bases = []
        n0 = len(out)
        for i, part in enumerate(parts):
            if part == 'clips': continue
            exists = '(exists)' in part
            clean = re.sub(r'\s*\(.*?\)', '', part)
            dm = re.match(r'((?:PoopMachine/)?(?:[A-Z][A-Za-z]*/)*)(.*)$', clean)   # folders are Capitalised; 'a/b/c' after them = alternatives
            where = dm.group(1).rstrip('/') or folder
            stem, ext = os.path.splitext(dm.group(2))
            ext = ext or '.png'
            w, h = sizes[min(i, len(sizes) - 1)]
            for n in expand(stem):
                e = dict(name=n, path=os.path.join(where, n + ext), size=(int(w), int(h)),
                         kind='scene' if ext == '.jpg' else 'sprite', anchor=anchor, clip='', exists=exists)
                out.append(e); bases.append(e)
        clip = (r['animation clip (frames)'] or '').strip()
        m = re.match(r'"?(\w+?)_(\d+)\.\.(\d+)', clip)
        if m:                                       # one clip for the row (first base's canvas)
            for n in expand(f'{m.group(1)}_{m.group(2)}..{m.group(3)}'):
                out.append(dict(name=n, path=os.path.join(folder, n + '.png'), size=bases[0]['size'], kind='sprite', anchor=bases[0]['anchor'], clip=m.group(1), exists=False))
        elif re.fullmatch(r'\d+ f', clip):          # '6 f': frames ARE the row's own numbered files
            for e in bases: e['clip'] = re.sub(r'_\d+$', '', e['name'])
        m2 = re.match(r'([\w|]+) \+ (.*)', clip)
        if m2:                                      # 'a|b|c + _happy_00..07 and _eat_00..07': per-base clips
            for b in m2.group(1).split('|'):
                for suf in re.findall(r'(_\w+?_\d+\.\.\d+)', m2.group(2)):
                    for n in expand(b + suf):
                        out.append(dict(name=n, path=os.path.join(folder, n + '.png'), size=bases[0]['size'], kind='sprite', anchor=bases[0]['anchor'], clip=n.rsplit('_', 1)[0], exists=False))
            for e in bases: e['clip'] = ''
        if 'dino_egg_wobble' in clip:               # '(6 f per egg)': one wobble clip per egg
            out = [e for e in out if not e['name'].startswith('dino_egg_wobble_')]
            for b in [e['name'] for e in bases if e['name'].startswith('dino_egg_')]:
                for n in expand(b + '_wobble_00..05'):
                    out.append(dict(name=n, path=os.path.join(folder, n + '.png'), size=bases[0]['size'], kind='sprite', anchor=bases[0]['anchor'], clip=b + '_wobble', exists=False))
        for e in out[n0:]:
            e.setdefault('fmt', r['format']); e.setdefault('why', r['purpose / prompt'])
    for e in out:
        e.setdefault('fmt', ''); e.setdefault('why', '')
        stem = e['clip'] or e['name']
        e['wired'] = bool(re.search(r'"' + re.escape(e['name']) + r'"|"' + re.escape(re.sub(r'_?\d+$', '_', e['name'])) + r'\\\(|"' + re.escape(stem) + r'"', ALL_SWIFT))
    return out


def review_dir(game):
    d = R('art/review/flagships', game)
    return {os.path.splitext(f)[0] for f in os.listdir(d)} if os.path.isdir(d) else set()


def files_of(game):
    """Swift files that implement the route (from the route matrix evidence), Kit/Engine helpers excluded."""
    ev = routes.get(game, {}).get('source_evidence', '')
    paths = set(re.findall(r'(PoopMachine/[\w/]+\.swift)', ev))
    return sorted(p for p in paths if '/Kit/' not in p and '/Engine/' not in p and os.path.exists(R(p)))


def code_art_refs(game):
    """Literal picture names the route's code asks for (ArtLoader/PlayArt/candidate lookups), incl. arrays."""
    names = set()
    for p in files_of(game):
        s = src(p)
        for call in re.finditer(r'(?:ArtLoader\.(?:texture|exists|image|mask)|PlayArt\.\w+|candidate)\(\s*(\[[^\]]*\]|"[^"]*")', s):
            names |= set(re.findall(r'"([a-z][a-z0-9_]*)"', call.group(1)))
    return names


# --- effects -----------------------------------------------------------------------------------------------------
wk = src('PoopMachine/Wonderverse/Kit/WonderKit.swift')
fx_block = wk.split('enum SampleFX: String, CaseIterable {')[1].split('var file: String')[0]
fx_text = ' '.join(l.split('//')[0] for l in fx_block.splitlines()).replace('case ', ' ')
fx_raw = {}
for item in fx_text.split(','):
    m = re.fullmatch(r'\s*(\w+)(?:\s*=\s*"(\w+)")?\s*', item)
    if m: fx_raw[m.group(1)] = m.group(2) or m.group(1)
    else:                                   # a line break between two cases without a comma (`case quack, bloop` etc.)
        for mm in re.finditer(r'(\w+)(?:\s*=\s*"(\w+)")?', item): fx_raw[mm.group(1)] = mm.group(2) or mm.group(1)
fx_files = {os.path.splitext(os.path.basename(p))[0] for p in glob.glob(R('PoopMachine/Audio/**/*.*'), recursive=True)}
fx_file = lambda c: {'quack': 'oopsy_preview_duck_quack_cartoon', 'bloop': 'oopsy_preview_bubble_pop'}.get(c, 'oopsy_fx_' + fx_raw.get(c, c))


def synth_fallback_fx(game):
    """SampleFX cases the route plays whose clip is not bundled (they play the synthesised fallback)."""
    used = set()
    for p in files_of(game):
        used |= set(re.findall(r'Sfx\.fx\(\.(\w+)', src(p)))
        rsnd = re.search(r'routeSound: RouteSound \{ \.(\w+) \}', src(p))
        if rsnd: used.add(rsnd.group(1))
    if game == 'dinoNursery' or 'egg(' in ''.join(src(p) for p in files_of(game)):
        used.add('eggTap')                                      # Playground .egg behaviour taps (Playground.swift)
    return sorted(c for c in used if c in fx_raw and fx_file(c) not in fx_files)


# --- voice -------------------------------------------------------------------------------------------------------
plan = {r['key']: r for r in csv.DictReader(open(R('art/handoff/launch_recording_plan.csv'), encoding='utf-8'))}
todo = list(csv.DictReader(open(R('art/handoff/voice_todo.csv'), encoding='utf-8')))
todo_keys = {t['key'] for t in todo}
obj_words = lambda g: {n[4:] for n in required.get(g, []) if n.startswith('obj_')}


def voice_gaps(game):
    own = sorted(k for k in todo_keys if k.startswith(f'route.{game}.'))
    words = sorted(k for k in todo_keys if k.startswith('teach.word.') and k[len('teach.word.'):] in obj_words(game))
    return own, words


shape_keys = sorted(k for k in todo_keys if k.startswith('teach.shape.'))


def shape_gaps(game):
    """Unrecorded shape names this route actually says (the shape word is a string literal in its own files)."""
    text = ''.join(src(p) for p in files_of(game)).lower()
    return [k for k in shape_keys if f'"{k.split(".")[-1]}' in text]

# --- audit -------------------------------------------------------------------------------------------------------
audit, batch = [], []
for g in IDS:
    world = 'learn' if g in LEARN else 'fun'
    kind = routes.get(g, {}).get('group', '?')
    req = required.get(g, [])
    have = [n for n in req if n in bundled]
    miss = [n for n in req if n not in bundled]
    appr = [n for n in have if n in approved]
    cand = [n for n in have if n not in approved]
    spec = flagship_spec(g)
    rev = review_dir(g)
    spec_names = [e['name'] for e in spec]
    spec_bundled = [n for n in spec_names if n in bundled]
    spec_review = [n for n in spec_names if n not in bundled and n in rev]
    spec_todo = [e for e in spec if e['name'] not in bundled and e['name'] not in rev and not e['exists']]
    refs = code_art_refs(g)
    fallback = sorted(n for n in refs if n not in bundled)
    own, words = voice_gaps(g)
    shapes = shape_gaps(g)
    fx = synth_fallback_fx(g)
    procedural = 'palette and character theme generated per card' in routes.get(g, {}).get('source_evidence', '')
    cover = f'cover_{g}' in bundled
    audit.append(dict(game=g, title=titles.get(g, g), world=world, kind=kind, flagship='yes' if g in FLAG or g in flag_games else '',
                      manifest_pictures=len(req), bundled=len(have), approved=len(appr), candidate_awaiting_approval=len(cand),
                      manifest_missing=' '.join(miss), cover_bundled='yes' if cover else 'no',
                      procedural_visuals='yes (generated palette/characters, no picture files)' if procedural else '',
                      flagship_specified=len(spec_names), flagship_bundled=len(spec_bundled), flagship_in_review=len(spec_review),
                      flagship_not_delivered=len(spec_todo), code_refs_not_bundled=' '.join(fallback),
                      voice_route_lines_unrecorded=' '.join(own), voice_words_unrecorded=len(words),
                      voice_shapes_unrecorded=len(shapes), fx_synth_fallback=' '.join(fx)))
    for e in spec_todo:
        batch.append(dict(game=g, file=os.path.basename(e['path']), canvas=f"{e['size'][0]}x{e['size'][1]}", wired='yes' if e['wired'] else 'no',
                          kind=e['kind'], anchor=e['anchor'] or '', clip_of=e.get('clip') or '', bundle_path=os.path.dirname(e['path']), fmt=e['fmt'], why=e['why']))

# --- prioritised 3D batch: flagships first (owner order in ReleaseScope.flagships), then the specified extras -------
order = {g: i for i, g in enumerate(FLAG + [g for g in ['dinoNursery', 'counting'] if g not in FLAG])}
# Tier 1: the app ALREADY asks for these names (they replace a drawn/emoji fallback the moment they are approved).
# Tier 2: specified stills that need a small wiring change; Tier 3: their animation frames. Flagship order inside.
tier = lambda b: 1 if b['wired'] == 'yes' else 3 if b['clip_of'] else 2
nat = lambda f: [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', f)]
batch.sort(key=lambda b: (tier(b), order.get(b['game'], 99), nat(b['file'])))
os.makedirs(R('art/handoff'), exist_ok=True)
with open(R('art/handoff/release25_asset_audit.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(audit[0])); w.writeheader(); w.writerows(audit)
with open(R('art/handoff/next_3d_batch.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['priority', 'tier', 'game', 'file', 'canvas_px', 'type', 'anchor', 'frame_of_clip', 'code_already_loads_it', 'bundle_folder', 'format_rules', 'purpose'])
    for i, b in enumerate(batch, 1):
        fmt, why = b['fmt'], b['why']
        w.writerow([i, tier(b), b['game'], b['file'], b['canvas'], b['kind'], b['anchor'], b['clip_of'], b['wired'], b['bundle_path'], fmt, why])
# voice hand-off: release games' own lines, then shape words, then object words by how many release games use them
uses = {}
for g in IDS:
    for k in voice_gaps(g)[1]: uses.setdefault(k, set()).add(g)
    for k in voice_gaps(g)[0]: uses.setdefault(k, set()).add(g)
    for k in shape_gaps(g): uses.setdefault(k, set()).add(g)
held = [t['key'] for t in todo if 'HELD' in (t.get('note') or '') and (not t['key'].startswith('route.') or t['key'].split('.')[1] in IDS)]
for k in held: uses.setdefault(k, set()).add('all (shared feedback)')
rank = lambda k: (0 if k in held else 1 if k.startswith('route.') else 2 if k.startswith('teach.shape.') else 3, -len(uses[k]), k)
T = {t['key']: t for t in todo}
with open(R('art/handoff/release25_voice_todo.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['priority', 'key', 'release_games', 'voice', 'type_exactly', 'filename', 'note'])
    for i, k in enumerate(sorted(uses, key=rank), 1):
        t = T[k]; w.writerow([i, k, ' '.join(sorted(uses[k])), t['voice'], t['speak_as'], t['filename'], t.get('note', '')])

for a in audit:
    print(f"{a['game']:20} {a['kind']:8} pics {a['bundled']}/{a['manifest_pictures']} (approved {a['approved']}, candidate {a['candidate_awaiting_approval']})"
          f"{' PROCEDURAL' if a['procedural_visuals'] else ''} | flagship spec {a['flagship_specified']}: bundled {a['flagship_bundled']}, review {a['flagship_in_review']}, "
          f"todo {a['flagship_not_delivered']} | fallback art [{a['code_refs_not_bundled']}] | voice route [{a['voice_route_lines_unrecorded']}] words {a['voice_words_unrecorded']}"
          f" shapes {a['voice_shapes_unrecorded']} | synth fx [{a['fx_synth_fallback']}]")
print(f'next_3d_batch.csv: {len(batch)} files; release25_voice_todo.csv: {len(uses)} lines (of {len(todo)} unrecorded overall)')

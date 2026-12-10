#!/usr/bin/env python3
"""Canonical 89-game OOPSY tracker and priority asset manifest (deterministic; reads the repository only).

Writes:
  docs/GAME_TRACKER.md                      one row per game: LEARN/FUN, gameplay, production art, placeholders,
                                            animation, voice/SFX, integration, native testing, readiness
  art/handoff/game_tracker.csv              the same rows for tooling
  art/handoff/priority_asset_manifest.csv   every code-drawn placeholder subject with its art contract: exact
                                            filename, subject, approved reference, size, background, orientation,
                                            pose, and whether an approved file can be reused instead of new art
Sources: GameCatalog.swift (title, world, kind, inDevelopment), ReleaseScope.swift, GamePlayerView.swift and
ProceduralGameEngine.swift (which code runs a game), art/manifest.json + art/approved_baseline.json (production art),
the PoopMachine bundle, scripts/check_<game>.py and check_logic.py (portable gameplay checks), Kit/RouteAudio.swift
(voice). A placeholder is an emoji drawn in code (FXTexture.cartoon / emoji labels) inside the game's own code.
Usage: python3 scripts/game_tracker.py [--check]   (--check: fail if the committed outputs are stale)"""
import csv
import io
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_W = json.load(open(os.path.join(ROOT, 'art/handoff/phase1_worlds.json'))) if os.path.exists(os.path.join(ROOT, 'art/handoff/phase1_worlds.json')) else {'games': {}, 'pending': []}
WORLD = {g: f"phase 1 world done @ {v['commit']} ({v['what']}; tests: {', '.join(v['tests'])})" for g, v in _W['games'].items()}
WORLD.update({g: 'phase 1 world: next' for g in _W.get('pending', []) if g not in WORLD})
_P2 = json.load(open(os.path.join(ROOT, 'art/handoff/phase2_flagships.json'))) if os.path.exists(os.path.join(ROOT, 'art/handoff/phase2_flagships.json')) else {'games': {}, 'pending': []}
WORLD.update({g: f"phase 2 flagship polish done @ {v['commit']} ({v['what']}; tests: {', '.join(v['tests'])})" for g, v in _P2['games'].items()})
WORLD.update({g: 'phase 2 flagship polish: next' for g in _P2.get('pending', []) if g not in WORLD})
_ld = lambda p: json.load(open(os.path.join(ROOT, p))) if os.path.exists(os.path.join(ROOT, p)) else {}
for _name, _p in (('phase 3 educational accuracy', 'art/handoff/phase3_accuracy.json'), ('phase 4 sensory polish', 'art/handoff/phase4_sensory.json'), ('phase 5 polish', 'art/handoff/phase5_polish.json')):
    for g, v in _ld(_p).get('games', {}).items():
        WORLD[g] = '; '.join(x for x in (WORLD.get(g), f"{_name} done @ {v['commit']} ({v['what']}; tests: {', '.join(v['tests'])})") if x)
# ClassicArt: approved plush pictures with a gameplay job in the original learning games (art/handoff/classic_art.json)
CLASSIC_ART = {g['game']: g for g in _ld('art/handoff/classic_art.json').get('games', [])}
CLASSIC_ART_COMMIT = _ld('art/handoff/classic_art.json').get('commit', '')
P5 = set(_ld('art/handoff/phase5_polish.json').get('games', {})); P4 = set(_ld('art/handoff/phase4_sensory.json').get('games', {}))
ROUTE_AUDIO = {r['route_id']: r for r in json.load(open(os.path.join(ROOT, 'art/handoff/route_audio_manifest.json')))['items']}
R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()

cat = read('PoopMachine/Wonderverse/GameCatalog.swift')
scope = read('PoopMachine/Wonderverse/ReleaseScope.swift')
gpv = read('PoopMachine/Wonderverse/Library/GamePlayerView.swift')
engine = read('PoopMachine/Engine/ProceduralGameEngine.swift')
logic = read('scripts/check_logic.py')
audio = read('PoopMachine/Wonderverse/Kit/RouteAudio.swift')
manifest = json.load(open(R('art/manifest.json')))['games']
approved = json.load(open(R('art/approved_baseline.json')))
swift = {}
for base, _, fs in os.walk(R('PoopMachine')):
    for f in fs:
        if f.endswith('.swift'): swift[os.path.relpath(os.path.join(base, f), ROOT)] = open(os.path.join(base, f), encoding='utf-8').read()
bundle = {}
for base, _, fs in os.walk(R('PoopMachine')):
    for f in sorted(fs):
        if f.lower().endswith(('.png', '.jpg', '.jpeg')): bundle.setdefault(os.path.splitext(f)[0], os.path.relpath(os.path.join(base, f), ROOT))
approved_names = {os.path.splitext(os.path.basename(p))[0] for p in approved}
_ea = open(R('PoopMachine/Engine/EmojiArt.swift'), encoding='utf-8').read() if os.path.exists(R('PoopMachine/Engine/EmojiArt.swift')) else ''
WIRED = {''.join(chr(int(h, 16)) for h in re.findall(r'\\u\{([0-9A-F]+)\}', k)): v
         for k, v in re.findall(r'^\s*"((?:\\u\{[0-9A-F]+\})+)": "(\w+)",', _ea, re.M)}      # emoji drawn with approved art

games = []
for ln in cat.splitlines():
    m = re.search(r'\.init\(id: "(\w+)", title: "([^"]+)".*world: \.(\w+), kind: \.(premium|classic)\(\.(\w+)\)', ln)
    if m: games.append(dict(id=m.group(1), title=m.group(2), world=m.group(3).upper(), kind=m.group(4), case=m.group(5), dev='inDevelopment: true' in ln))
assert len(games) == 89, len(games)
in_scope = set(re.findall(r'"(\w+)"', scope.split('static let flagships')[0]))


def class_body(cls):
    for f, t in sorted(swift.items()):
        m = re.search(rf'\n(?:final )?(?:class|struct) {cls}\b[^\n]*\{{', t)
        if m:
            nxt = re.search(r'\n(?:final |private |fileprivate )?(?:class|struct|enum|extension) \w+', t[m.end():])
            return f, t[m.start(): m.end() + (nxt.start() if nxt else len(t) - m.end())]
    return None, ''


EMOJI = re.compile('[\U0001F300-\U0001FAFF☀-➿⭐⭕]️?')
def emoji_subject(e):
    base = e.replace('️', '')
    try: n = unicodedata.name(base[0]).lower()
    except ValueError: return 'symbol'
    for drop in (' face', 'black ', 'white ', 'heavy ', 'medium '): n = n.replace(drop, ' ')
    return re.sub(r'[^a-z0-9]+', '_', n).strip('_')


rows, assets = [], {}
WORDS = {}                                       # emoji -> (file stem, subject) from the games' own word data
def learn_words(code):
    pats = [(r'\("[A-Z]", "([A-Za-z][\w -]*)", "([^"]+)"\)', 'obj'), (r'"([A-Z]{2,})": "([^"]+)"', 'obj'),
            (r'Mood\(name: "(\w+)", emoji: "([^"]+)"', 'face'), (r'\("([a-z][\w ]*)", "([^"]+)"', 'obj'), (r'T\("([a-z][\w ]*)", "([^"]+)"', 'obj')]
    for pat, kind in pats:
        for w, e in re.findall(pat, code):
            for x in EMOJI.findall(e):
                w2 = re.sub(r'[^a-z0-9]+', '_', w.lower()).strip('_')
                WORDS.setdefault(x, (('face_' if kind == 'face' else 'obj_') + w2, w.lower()))
    for e, w in re.findall(r'\("([^"\w]+)", "([a-z]+)"\)', code):              # ("🍎", "apples"): plural word
        for x in EMOJI.findall(e):
            sing = re.sub(r'(ies)$', 'y', w); sing = sing[:-1] if sing.endswith('s') and not sing.endswith('ss') else sing
            WORDS.setdefault(x, ('obj_' + sing, sing))
for g in games:
    gid = g['id']
    if g['kind'] == 'premium':
        cls = dict(re.findall(r'case \.(\w+): s = (\w+)\(size: sz\)', gpv)).get(gid)
    else:
        cls = dict(re.findall(r'case \.(\w+): return (\w+)\(config: c\)', engine)).get(g['case'])
    f, body = class_body(cls) if cls else (None, '')
    # production art (manifest) and approval
    m = manifest.get(gid)
    need = [a[0] + s for a in (m['assets'] if m else []) for s in (('_body', '_paint', '_wheel') if a[1] == 'vehicle' else ('',))]
    missing = [n for n in need if n not in bundle]
    unapproved = [n for n in need if n in bundle and bundle[n] not in approved]
    # placeholders: emoji the game really draws. Premium scenes: a direct draw (FXTexture.cartoon / label /
    # SKLabelNode with an emoji, not as a `?? fallback`), or emoji data that a non-fallback cartoon(variable) call
    # draws, or a (word, emoji) pair whose obj_<word> art is not bundled. `standIn:` / `?? FXTexture` fallbacks are
    # not placeholders while their art is bundled (every manifest file is). Original games draw emoji throughout.
    code = '\n'.join(l.split('//')[0] for l in body.splitlines())
    learn_words(code)
    em = set()
    if g['kind'] == 'classic':
        em = set(EMOJI.findall(code))
    else:
        lines_ = code.splitlines()
        for i_, l in enumerate(lines_):
            before = '\n'.join(lines_[max(0, i_ - 4):i_])
            ch = re.search(r'CharacterNode\.available\("(\w+)"\)', before)
            if ch and 'else' in before and ch.group(1) + '_front' in bundle: continue       # stand-in only without the bundled character
            direct = re.search(r'(?<!\?\? )FXTexture\.cartoon\(|\blabel\(|SKLabelNode\(text:', l)
            if direct and not re.search(r'\?\? FXTexture\.cartoon\(|standIn', l): em |= set(EMOJI.findall(l))
        if re.search(r'(?<!\?\? )FXTexture\.cartoon\([a-z]\w*[,)]', code):          # cartoon(variable): its data is drawn
            for w, e in re.findall(r'\("(\w[\w ]*)", "([^"]+)"', code):
                if EMOJI.search(e): em |= set(EMOJI.findall(e))
        for w, e in re.findall(r'T\("(\w[\w ]*)", "([^"]+)"', code):              # word data with its own obj_ art
            if EMOJI.search(e) and 'obj_' + w.lower().replace(' ', '_') not in bundle: em |= set(EMOJI.findall(e))
    em = sorted(e for e in em if e.replace('\uFE0F', '') not in WIRED)       # wired emoji now draw approved art
    for e in em:
        a = assets.setdefault(e, dict(emoji=e, games=set()))
        a['games'].add(gid)
    clips = len(re.findall(r'ArtLoader\.(?:play|frames)\(|clipFrames|completeClip', code))
    check_script = f'scripts/check_{gid}.py'
    gameplay = ('scene ' + os.path.basename(f) if g['kind'] == 'premium' else 'original ' + os.path.basename(f)) if f else 'NO CODE'
    checks = 'portable check in check_logic' if f"'{check_script}'" in logic else ('covered by shared checks' if f else 'none')
    ra = ROUTE_AUDIO.get(gid, {})
    voice_r = ' + reactions' if re.search(rf'"{gid}": Lines\(invite: "[^"]+", reactions: \[[^\]]+\]', audio) else ''
    voice = ('invitation' if f'"{gid}": Lines(' in audio else 'no invitation') + \
            voice_r + \
            (' + own spoken lines' if ra.get('game_own_speech') else ('' if ' + reactions' in voice_r else ' + NO own spoken lines')) + (' + own effects' if ra.get('effect_trigger') else ' + NO own effects')
    art = ('none required (original drawn game)' if not m else
           f'{len(need)} files: ' + ('all bundled' if not missing else f'{len(missing)} missing') + ('' if not need else (', all owner-approved' if not unapproved else f', {len(unapproved)} not approved')))
    blockers = []
    if not f: blockers.append('no code')
    if missing: blockers.append(f'{len(missing)} manifest files missing')
    if unapproved: blockers.append(f'{len(unapproved)} files not approved')
    if em: blockers.append(f'{len(em)} emoji placeholder(s): ' + ' '.join(em))
    # inDevelopment is the App Store approval gate only: internal builds (OOPSY_INTERNAL) show every asset-complete game
    if gid not in in_scope: blockers.append('outside the release list')
    blockers.append('native iPhone/iPad interaction test not run')
    ready = 'build-ready except native test' if blockers == ['native iPhone/iPad interaction test not run'] else 'blocked'
    ca = CLASSIC_ART.get(gid)
    anim = f'{clips} clip reference(s)' if clips else 'procedural motion only'
    if gid in P5: anim += '; Phase 5 success reaction (calm: soft highlight only)'
    if gid in P4: anim += '; Phase 4 squash and touch feedback (calm path)'
    direct = sorted(set(re.findall(r'"(\w+)"', '\n'.join(l for l in code.splitlines() if '.art(' in l or 'topping: "' in l))) & set(bundle))
    if g['kind'] == 'premium':
        art_in_play = f'{len(need)} approved manifest pictures drawn by the scene' + (f' + {len(direct)} direct' if direct else '')
    else:
        wired = sorted({e for e in EMOJI.findall(code) if e.replace('\uFE0F', '') in WIRED})
        art_in_play = f'{len(wired)} emoji drawn with approved art' + (f'; direct: {", ".join(direct)}' if direct else '')
    if ca:
        have = [n for n in ca['art'] if n in bundle and bundle[n] in approved]
        art += f"; {len(have)}/{len(ca['art'])} approved plush picture(s) in play ({', '.join(ca['art'])})"
        if len(have) != len(ca['art']): blockers.insert(0, f"{len(ca['art']) - len(have)} classic play picture(s) not bundled/approved")
        anim += f"; ChatGPT plush motion with a calm path ({ca['calm']})"
        art_in_play = art_in_play + '; ' + f"{ca['gameplay_role']} @ {CLASSIC_ART_COMMIT} (tests: {', '.join(os.path.basename(t) for t in ca['tests'])})"
        ready = 'build-ready except native test' if blockers == ['native iPhone/iPad interaction test not run'] else 'blocked'
    rows.append(dict(id=gid, title=g['title'], category=g['world'], kind=g['kind'], gameplay=gameplay, gameplay_checks=checks, production_art=art,
                     art_in_play=art_in_play, placeholders=' '.join(em) or 'none', animation=anim,
                     voice_sfx=voice, integration=('routed' if f else 'not routed') + (', in release list' if gid in in_scope else ', not in release list') + (', internal builds; App Store gate: owner approval (inDevelopment)' if g['dev'] else ', visible in every build'),
                     review=WORLD.get(gid, ''),
                     native_testing='not run (no Mac/Xcode in this workspace)', readiness=ready, blockers='; '.join(blockers)))

# ---- priority asset manifest: one row per subject; reuse an approved file when one exists ----
STYLE_REF = 'approved homepage + PoopMachine/Art/Objects/obj_apple.png and obj_alligator.png (painted soft-toy 3D look)'
arows = []
for e, a in sorted(assets.items(), key=lambda kv: (-len(kv[1]['games']), kv[0])):
    fname, word = WORDS.get(e) or WORDS.get(e.replace('\uFE0F', '')) or ('obj_' + emoji_subject(e), emoji_subject(e).replace('_', ' '))
    POSTED = {'🌷': 'obj_tulip', '🌼': 'obj_daisy', '🌾': 'obj_wheat', '💨': 'obj_puff', '🌎': 'obj_earth', '👽': 'obj_alien', '🏡': 'obj_cottage',
              '💤': 'obj_sleeping_symbol', '👆': 'obj_pointing_hand', '☝': 'obj_finger_one', '✌': 'obj_finger_two', '💛': 'obj_heart',
              '🎶': 'obj_musical_notes'}                     # names of the requests posted to the creative director, 10 Dec 2026
    fname = POSTED.get(e.replace('\uFE0F', ''), fname)
    subj = emoji_subject(e); a['subject'] = word
    SYN = {'cat': 'obj_cat', 'dog': 'obj_dog', 'red_apple': 'obj_apple', 'crescent_moon': 'obj_moon', 'spouting_whale': 'obj_whale',
           'steam_locomotive': 'obj_locomotive', 'wrapped_present': 'obj_present', 'deciduous_tree': 'obj_tree', 'soccer_ball': 'obj_ball',
           'tropical_fish': 'obj_fish', 'teddy_bear': 'obj_teddy', 'lady_beetle': 'obj_ladybird', 'front_facing_baby_chick': 'obj_chick',
           'baby_chick': 'obj_chick', 'evergreen_tree': 'obj_tree', 'slice_of_pizza': 'obj_pizza', 'ringed_planet': 'obj_planet',
           'glass_of_milk': 'obj_milk', 'honey_pot': 'obj_honey', 'sun_with_rays': 'obj_sun', 'automobile': 'obj_car', 'chicken': 'obj_hen',
           'soft_ice_cream': 'obj_ice_cream', 'nest_with_eggs': 'obj_nest', 'honeybee': 'obj_bee', 'airplane': 'obj_aeroplane', 'sailboat': 'obj_boat',
           'cheese_wedge': 'obj_cheese', 'shopping_trolley': 'obj_trolley', 'jigsaw_puzzle_piece': 'obj_puzzle', 't_rex': 'obj_trex',
           'sauropod': 'obj_dinosaur', 'pile_of_poo': 'plop (approved character art)', 'house_building': 'obj_house', 'tangerine': 'obj_orange'}
    syn = SYN.get(subj, '')
    if fname.startswith('face_') and 'feelings_' + fname[5:] in approved_names: syn = 'feelings_' + fname[5:]     # approved Feelings Village faces
    reuse = fname if fname in approved_names else (syn if syn.startswith('plop') or syn in approved_names else '')
    animal = any(k in subj for k in ('cat', 'dog', 'pig', 'frog', 'lion', 'cow', 'rabbit', 'chicken', 'butterfly', 'dragon', 'bird', 'fish', 'mouse', 'bear', 'monkey', 'tiger', 'duck', 'owl', 'bee', 'snail', 'turtle', 'octopus', 'dolphin', 'whale', 'crab', 'horse', 'sheep', 'elephant', 'panda', 'penguin', 'unicorn'))
    arows.append(dict(priority=0, filename=fname + '.png', subject=a['subject'], replaces_emoji=a['emoji'], games=' '.join(sorted(a['games'])),
                      approved_reference=STYLE_REF, size='1024x1024', background='flat mint #8ED5A8 edge to edge (keyed out on ingest)',
                      orientation='square, single subject centred, 8-12% margin', pose=('front three-quarter view, standing, friendly smile, whole body visible' if animal else 'front view, upright, whole object visible'),
                      action=('REUSE approved ' + reuse + ' (code change only)') if reuse else 'NEW ART (request in ChatGPT)',
                      new_art_filename='' if reuse else fname + '.png'))
arows.sort(key=lambda r: (r['action'].startswith('REUSE'), -len(r['games'].split()), r['filename']))
for k, r in enumerate(arows, 1): r['priority'] = k


ASSET_FIELDS = ['priority', 'filename', 'subject', 'replaces_emoji', 'games', 'approved_reference', 'size', 'background', 'orientation', 'pose', 'action', 'new_art_filename']


def to_csv(rows_, fields=None):
    s = io.StringIO(); w = csv.DictWriter(s, fieldnames=fields or list(rows_[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(rows_); return s.getvalue()
n_ready = sum(r['readiness'] != 'blocked' for r in rows)
md = ['# OOPSY 89-game tracker', '',
      'Generated by `python3 scripts/game_tracker.py` from the repository (catalogue, routes, manifests, approvals, code, checks). Do not edit by hand.', '',
      f"**Totals:** {len(rows)} games ({sum(r['category'] == 'LEARN' for r in rows)} LEARN, {sum(r['category'] == 'FUN' for r in rows)} FUN; "
      f"{sum(r['kind'] == 'premium' for r in rows)} premium, {sum(r['kind'] == 'classic' for r in rows)} original). "
      f"Build-ready except the native test: {n_ready}. Games with emoji placeholders: {sum(r['placeholders'] != 'none' for r in rows)}. "
      f"Placeholder subjects: {len(arows)} ({sum(r['action'].startswith('REUSE') for r in arows)} can reuse approved art, {sum(not r['action'].startswith('REUSE') for r in arows)} need new art).", '',
      '| Game | Cat. | Gameplay | Production art | Art in play | Placeholders | Animation | Voice/SFX | Integration | Native test | Readiness / blockers |', '|---|---|---|---|---|---|---|---|---|---|---|']
for r in rows:
    md.append(f"| {r['title']} (`{r['id']}`) | {r['category']} | {r['gameplay']}; {r['gameplay_checks']} | {r['production_art']} | {r['art_in_play'] or '—'} | {r['placeholders']} | {r['animation']} | {r['voice_sfx']}{(' · ' + r['review']) if r['review'] else ''} | {r['integration']} | not run | {r['readiness']}: {r['blockers']} |")
outs = {'docs/GAME_TRACKER.md': '\n'.join(md) + '\n', 'art/handoff/game_tracker.csv': to_csv(rows), 'art/handoff/priority_asset_manifest.csv': to_csv(arows, ASSET_FIELDS)}
if '--check' in sys.argv:
    stale = [p for p, t in outs.items() if not os.path.exists(R(p)) or open(R(p), encoding='utf-8').read() != t]
    print('game tracker: ' + ('up to date' if not stale else 'STALE: ' + ', '.join(stale))); sys.exit(1 if stale else 0)
for p, t in outs.items(): open(R(p), 'w', encoding='utf-8').write(t)
print(f"89-game tracker: {n_ready} build-ready except native test; {sum(r['placeholders'] != 'none' for r in rows)} games with emoji placeholders; "
      f"{len(arows)} placeholder subjects ({sum(r['action'].startswith('REUSE') for r in arows)} reuse, {sum(not r['action'].startswith('REUSE') for r in arows)} new)")

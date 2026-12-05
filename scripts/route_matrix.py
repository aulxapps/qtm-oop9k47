#!/usr/bin/env python3
"""The 89-route experience matrix (26 original + 63 premium games): for every exact route ID, what the SOURCE shows
for world art/palette, interaction animation, correct / retry / completion feedback, music, educational narration,
replay and audio clean-up on exit. Static evidence only: a pattern found in the game's own source (or its shared
kit / host) is "source-confirmed", never "native-confirmed" (no native run has happened: GitHub Actions cannot start).
Nothing found for a premium game is a "gap"; the original 26 are kept unchanged and anything not proven for them is
"pending". Learning-only columns are "not-applicable" for Fun-library games, with the reason.
Writes art/handoff/route_catalogue.json, art/handoff/route_matrix.csv and docs/ROUTE_MATRIX.md, then validates them
with scripts/check_route_coverage.py (Codex). Exports FAILS for scripts/check_logic.py.
Usage: python3 scripts/route_matrix.py"""
import os, re, csv, json, glob, runpy, io, contextlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
with contextlib.redirect_stdout(io.StringIO()): INV = runpy.run_path(R('scripts/inventory.py'))
rows, legacy = INV['rows'], INV['legacy']
SRC = {f: open(f, encoding='utf-8').read() for f in glob.glob(R('PoopMachine/**/*.swift'), recursive=True)}
music_src = open(R('PoopMachine/Wonderverse/Oopsy/OopsyMusic.swift'), encoding='utf-8').read()
silent = set(re.findall(r'"(\w+)"', music_src[music_src.index('static let silent'):music_src.index('static let byLoop')]))
loops = {}
for loop, body in re.findall(r'\.(\w+):\s*\[([^\]]*)\]', music_src[music_src.index('static let byLoop'):]):
    for gid in re.findall(r'"(\w+)"', body): loops[gid] = loop
host = SRC[R('PoopMachine/Wonderverse/Library/GamePlayerView.swift')]
cleanup_ok = 'OopsyMusic.shared.leave(); LearningNarrator.shared.stop()' in host
mini = SRC[R('PoopMachine/Engine/MiniGame.swift')] + SRC[R('PoopMachine/Engine/ProceduralGameEngine.swift')]

def class_body(cls):
    for f, s in SRC.items():
        m = re.search(r'\bclass ' + cls + r'\b', s)
        if m:
            nxt = re.search(r'\n(?:final )?class \w+', s[m.end():]); return os.path.relpath(f, ROOT), s[m.start(): m.end() + (nxt.start() if nxt else len(s))]
    return None, ''
def with_bases(cls):
    """The class's source plus every base class up the chain (the choice / steps kits carry shared feedback)."""
    f, body = class_body(cls); files, text = [f] if f else [], body; seen = {cls}
    while True:
        m = re.search(r'class \w+\s*:\s*(\w+)', text.split('\n', 1)[0] if text else '')
        base = m.group(1) if m else None
        if not base or base in seen or base in ('SKScene', 'NSObject'): break
        seen.add(base); bf, bb = class_body(base)
        if not bf: break
        files.append(bf); text = bb + '\n' + text
        if base in ('WonderScene',): break
    return files, text
PAT = {'interaction_animation': r'SKAction\.|Burst\.emit|\.run\(|wobble|bounce\(|squash',
       'correct_feedback': r'Sfx\.chime|praise\(|Burst\.emit\(\.sparkles|correct|rightAnswers|celebrate',
       'retry_feedback': r'LearningLines\.model|wrong|tryAgain|try again|Nearly|hiccup|shake',
       'completion_feedback': r'complete|Complete|celebrat|confetti|finished|done\b|Burst\.emit\(\.confetti|stars|Sfx\.tada|Sfx\.fanfare',
       'educational_narration': r'LearningNarrator|teachThenAsk|Phonics\.shared\.\w+\(|say\(|FunnyVoice\.shared\.(say|teach)',
       'replay': r'replay|Say the words|accessibilityActions|prompt.*tap|again'}
def status(text, key, files):
    m = re.search(PAT[key], text)
    return ('source-confirmed', f'{key}: /{m.group(0)}/ in {"+".join(files)}') if m else (None, '')

# Hand-traced audit of the original 26 (read from each class's code and its own doc comment, 5 Dec 2026). Nothing here
# changes an original game: it records what each one does. FREE = no right or wrong answer at all.
FREE = 'free play: no right or wrong answer, every touch gets the shared MiniGame response (note, ripple, particles, haptic)'
ORIGINAL_AUDIT = {
 'abc': {'correct_feedback': ('not-applicable', 'free exploration: tapping the letter says its name and the picture says its word; no question is asked (LearningGames.swift ABCGame doc)'),
         'replay': ('source-confirmed', 'tap the letter or the picture at any time to hear it again (LearningGames.swift ABCGame doc and FunnyVoice.teach on tap)')},
 'traceLetters': {'correct_feedback': ('source-confirmed', 'finishing the track pops out the picture, says "A! A is for Apple!", confetti + Haptics.success (AdvancedLearningGames.swift TraceGame)'),
                  'replay': ('gap', 'the start dot and running star show what to do, but there is no deliberate way to hear the letter again before finishing')},
 'colorsShapes': {'correct_feedback': ('source-confirmed', '"Yes! <shape>! Well done!" + Haptics.success when the asked shape is found (LearningGames.swift ColorsShapesGame)'),
                  'replay': ('gap', 'the question repeats on its own after a pause and any shape says its name when tapped, but there is no deliberate tap or VoiceOver replay of the question')},
 'counting': {'replay': ('gap', 'each tap counts aloud and finishing says the total, but "Let\'s count the …" cannot be asked again on purpose')},
 'colorSort': {'correct_feedback': ('source-confirmed', 'right bucket: the colour is said, plop, the bucket wiggles and fills; wrong bucket: "That\'s red!" and the ball bounces home (AdvancedLearningGames.swift ColorSortGame)'),
               'replay': ('not-applicable', 'no spoken question to repeat: every ball names its colour as it is sorted')},
 'shadowMatch': {'correct_feedback': ('source-confirmed', 'the friend snaps onto its shadow, makes its sound and the voice names it; wrong shadow: gentle boing, "Oops! Try another one!" (AdvancedLearningGames.swift ShadowMatchGame)'),
                 'replay': ('not-applicable', 'no spoken question to repeat: each friend is named when it is matched')},
 'bodyParts': {'correct_feedback': ('source-confirmed', '"Where is the nose?": the right part earns a star, a cheer and Haptics.success (AdvancedLearningGames.swift BodyPartsGame)'),
               'replay': ('gap', 'the question is asked again on its own after the child has been idle; every part names itself when touched, but there is no deliberate replay of the question')},
 'feelings': {'correct_feedback': ('source-confirmed', '"Can you make me happy?": cheers and Haptics.success when the child picks it (AdvancedLearningGames.swift FeelingsGame)'),
              'replay': ('gap', 'each feeling button says its feeling, but the occasional question cannot be heard again on purpose')},
 'animalSafari': {'correct_feedback': ('source-confirmed', 'quiz: a right answer earns cheers + Haptics.success; a wrong one is named kindly, shakes gently and the question is asked again (AnimalSafariGame.swift doc)'),
                  'replay': ('source-confirmed', 'learn mode: tap the picture to hear the animal again (AnimalSafariGame.swift doc)')},
}
for g in ('bubblePop', 'flush', 'bath', 'dinoStomp', 'piano', 'soundboard', 'fingerPaint', 'balloon', 'fireworks', 'monster', 'jelly', 'chainPop', 'spaceZoom', 'shapeCatcher', 'spinningWheel', 'kaleidoscope'):
    ORIGINAL_AUDIT.setdefault(g, {})['correct_feedback'] = ('not-applicable', FREE)

out = []
for r in rows:
    files, text = with_bases(r['scene']); learn = r['world'] == 'learn'; row = {'route_id': r['id'], 'group': 'premium', 'title': r['title'], 'world': r['world'], 'native_evidence': '', 'not_applicable_reason': ''}
    ev = []
    row['art_palette'] = 'source-confirmed' if r['have'] == r['need'] else 'gap'
    ev.append(f'art {r["have"]}/{r["need"]} files present (candidates pending owner approval; distinct-picture audit scripts/check_visual_identity.py)')
    for k in ('interaction_animation', 'correct_feedback', 'retry_feedback', 'completion_feedback', 'educational_narration', 'replay'):
        if not learn and k in ('educational_narration', 'replay', 'retry_feedback'):
            row[k] = 'not-applicable'; row['not_applicable_reason'] = 'Fun-library free play: no teaching question, so no narration, replay or retry prompt'; continue
        s, e = status(text, k, files); row[k] = s or 'gap'; ev.append(e or f'{k}: no matching source pattern')
    if r['id'] in silent: row['music'] = 'source-confirmed'; ev.append('music: silent by design (GameMusic.silent: teaching / care / its own music)')
    elif r['id'] in loops: row['music'] = 'source-confirmed'; ev.append(f'music: loop {loops[r["id"]]} (GameMusic.byLoop; developer preview only)')
    else: row['music'] = 'gap'; ev.append('music: no decision')
    row['audio_cleanup'] = 'source-confirmed' if cleanup_ok else 'gap'; ev.append('cleanup: GamePlayerView.onDisappear stops music and narrator')
    row['source_evidence'] = ' | '.join(ev); out.append(row)
for g in legacy:
    files, text = with_bases(g['cls']); learn = g['world'] == 'learn'
    row = {'route_id': g['id'], 'group': 'original', 'title': g['title'], 'world': g['world'], 'native_evidence': '', 'not_applicable_reason': ''}; ev = []
    engine = re.search(r'class ' + g['cls'] + r'\s*:\s*MiniGame\b', text) is not None and all(k in mini for k in ('Palette.generate', 'handleTouchBegan', 'Haptics.tap()', 'Generative background music', 'AppSettings.musicEnabled'))
    if engine:
        row['art_palette'] = 'source-confirmed'; ev.append('art: palette and character theme generated per card (Palette.generate, seeded per game); original catalogue kept unchanged')
    else: row['art_palette'] = 'pending'; ev.append('art: not on the shared MiniGame engine; no per-game palette audit yet')
    for k in ('interaction_animation', 'correct_feedback', 'retry_feedback', 'completion_feedback', 'educational_narration', 'replay'):
        if not learn and k in ('educational_narration', 'replay', 'retry_feedback'):
            row[k] = 'not-applicable'; row['not_applicable_reason'] = 'Fun-library free play: no teaching question, so no narration, replay or retry prompt'; continue
        s, e = status(text, k, files)
        if not s and engine and k == 'interaction_animation': s, e = 'source-confirmed', 'interaction_animation: shared MiniGame.handleTouchBegan (ripple, themed particle burst, tap note, haptic; party mode when mashing)'
        row[k] = s or 'pending'; ev.append(e or f'{k}: not found in source (original game, unchanged)')
    for k, (st, why) in ORIGINAL_AUDIT.get(g['id'], {}).items():
        if row[k] == 'source-confirmed' and st != 'source-confirmed': pass                              # keep a found pattern only if the audit agrees
        if k == 'replay' and st == 'gap': why += ' [a DEBUG-only preview exists behind -previewClassicInstructionReplay (owner review); production unchanged, so still a gap]'
        row[k] = st; ev = [x for x in ev if not x.startswith(k + ':')] + [f'{k} (hand-traced): {why}']
        if st == 'not-applicable': row['not_applicable_reason'] = '; '.join(x for x in (row['not_applicable_reason'], f'{k}: {why}') if x)
    if engine: row['music'] = 'source-confirmed'; ev.append("music: MiniGame generative background music in the card's key, on the game's own tick (music switch respected; no Oopsy loop, so never two musics at once)")
    else: row['music'] = 'pending'; ev.append('music: original game keeps its own sounds; no Oopsy loop decision')
    row['audio_cleanup'] = 'source-confirmed' if cleanup_ok else 'gap'; ev.append('cleanup: shared GamePlayerView.onDisappear')
    row['source_evidence'] = ' | '.join(ev); out.append(row)

COLS = ['route_id', 'group', 'title', 'world', 'art_palette', 'interaction_animation', 'correct_feedback', 'retry_feedback', 'completion_feedback', 'music', 'educational_narration', 'replay', 'audio_cleanup', 'source_evidence', 'native_evidence', 'not_applicable_reason']
json.dump({'routes': [{'id': o['route_id'], 'group': o['group']} for o in out]}, open(R('art/handoff/route_catalogue.json'), 'w'), indent=1)
with open(R('art/handoff/route_matrix.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(out)
import sys; sys.path.insert(0, R('scripts')); import check_route_coverage as C
res = C.check(R('art/handoff/route_catalogue.json'), R('art/handoff/route_matrix.csv'))
FAILS = [f'route matrix: {e}' for e in res['errors']]
F = ['art_palette', 'interaction_animation', 'correct_feedback', 'retry_feedback', 'completion_feedback', 'music', 'educational_narration', 'replay', 'audio_cleanup']
short = {'source-confirmed': 'src', 'native-confirmed': 'native', 'not-applicable': 'n/a', 'pending': 'pending', 'gap': '**gap**'}
md = ['# 89-route experience matrix', '', 'Generated by `scripts/route_matrix.py`; validated by `scripts/check_route_coverage.py` (Codex). **Static source evidence only: nothing here is native-verified** (no simulator or device run has happened; GitHub Actions cannot start). `src` = the pattern was found in the game\'s own source, its kit base class or the shared player; `pending` = original game, not audited; `gap` = premium game where no evidence was found; `n/a` = Fun-library game with no teaching question. Art `src` means every file is present as a candidate, not that the owner approved it. Full evidence strings are in `art/handoff/route_matrix.csv`.', '',
      '| Coverage | ' + ' | '.join(F) + ' |', '|---|' + '---|' * len(F)]
for s in ('source-confirmed', 'pending', 'gap', 'not-applicable', 'native-confirmed'): md.append(f'| {s} | ' + ' | '.join(str(res['coverage'][k][s]) for k in F) + ' |')
md += ['', '| # | Route ID | Group | World | ' + ' | '.join(F) + ' |', '|---|---|---|---|' + '---|' * len(F)]
for i, o in enumerate(out, 1): md.append(f'| {i} | `{o["route_id"]}` | {o["group"]} | {o["world"]} | ' + ' | '.join(short[o[k]] for k in F) + ' |')
open(R('docs/ROUTE_MATRIX.md'), 'w').write('\n'.join(md) + '\n')
print(f'Route matrix: {len(out)} routes ({sum(o["group"] == "original" for o in out)} original + {sum(o["group"] == "premium" for o in out)} premium), '
      + ', '.join(f'{k} gaps {res["coverage"][k]["gap"]}' for k in F if res['coverage'][k]['gap']) + f'; native-confirmed 0; ' + ('OK' if not FAILS else f'{len(FAILS)} problems'))

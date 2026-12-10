#!/usr/bin/env python3
"""Builds PoopMachine/Audio/VoiceLibrary/voice_manifest.json: every stable spoken line, with its speaker and its
recording slot. Existing decisions are kept (status/file/licence of entries already in the manifest are preserved),
new lines start as `device_speech`. To drop in an approved recording: put the file in PoopMachine/Audio/VoiceLibrary/,
set "file", "licence" (who made it, under what terms) and "status": "approved" for that key. Nothing else changes.
Usage: python3 scripts/build_voice_manifest.py"""
import os, re, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()
OUT = R('PoopMachine/Audio/VoiceLibrary/voice_manifest.json')
old = {e['key']: e for e in json.load(open(OUT))} if os.path.exists(OUT) else {}
RA, CV = read('PoopMachine/Wonderverse/Kit/RouteAudio.swift'), read('PoopMachine/Audio/CharacterVoice.swift')
mapping = {}
body = CV[CV.find('static func forRoute'): CV.find('// MARK: Safety')]
for m in re.finditer(r'case ((?:"\w+",?\s*)+):\s*return \.(\w+)', body):
    for rid in re.findall(r'"(\w+)"', m.group(1)): mapping[rid] = m.group(2)
entries = []
ROLE = lambda sp: 'teacher' if sp == 'teacher' else ('mascot' if sp == 'oopsy' else f'character:{sp}')
def add(key, text, speaker, category):
    e = dict(key=key, text=text, speaker=speaker, role=ROLE(speaker), category=category,
             planned_file='oopsy_vo_' + key.replace('.', '_') + '.m4a', file=None, status='device_speech', licence=None)
    if key in old and old[key].get('text') == text:            # keep a decision only while the words are unchanged
        for k in ('file', 'status', 'licence'): e[k] = old[key].get(k)
    entries.append(e)
for m in re.finditer(r'"(\w+)": Lines\(invite: "([^"]*)", reactions: \[([^\]]*)\]\)', RA):
    rid, inv, reacts = m.group(1), m.group(2), re.findall(r'"([^"]*)"', m.group(3))
    sp = mapping.get(rid, 'oopsy')
    add(f'route.{rid}.invite', inv, sp, 'route invitation')
    for i, r in enumerate(reacts): add(f'route.{rid}.reaction.{i}', r, sp, 'route reaction')
for m in re.finditer(r'case \.(\w+): +return Profile\(name: "([^"]+)", accent: "[^"]+", pitch: [\d.]+, rate: [\d.]+, sample: "([^"]+)"\)', CV):
    add(f'character.{m.group(1)}.sample', m.group(3), m.group(1), 'character sample')
add('oopsy.hello', "Hi! I'm Oopsy!", 'oopsy', 'onboarding')
# Mascot reaction variations (reusable across all games; matches the audition set: greeting, giggle, success, surprise,
# gentle retry, laugh, celebration) and the praise bank's fixed lines
for i, t in enumerate(["Hi! I'm Oopsy!", "Hello, friend! Ready to play?", "Yay, you're here!"]): add(f'mascot.greeting.{i}', t, 'oopsy', 'mascot reaction')
for i, t in enumerate(["Hee hee hee!", "Hehe, that tickles!", "Teehee!"]): add(f'mascot.giggle.{i}', t, 'oopsy', 'mascot reaction')
for i, t in enumerate(["Ooh!", "Whoa!", "Oops!"]): add(f'mascot.surprise.{i}', t, 'oopsy', 'mascot reaction')
for i, t in enumerate(["Ha ha ha!", "Ho ho, that's so funny!"]): add(f'mascot.laugh.{i}', t, 'oopsy', 'mascot reaction')
for i, t in enumerate(["Hooray!", "Woohoo! You did it!", "Yippee!"]): add(f'mascot.celebrate.{i}', t, 'oopsy', 'mascot reaction')
PB = read('PoopMachine/Wonderverse/Learning/PraiseBank.swift')
def arr(name): return re.findall(r'"([^"]+)"', re.search(r'static let ' + name + r' = \[([^\]]*)\]', PB).group(1))
for name in ['effort', 'round', 'trip', 'made']:
    for i, t in enumerate(arr(name)): add(f'praise.{name}.{i}', t, 'oopsy', 'praise')
for i, o in enumerate(arr('openers')): add(f'praise.opener.{i}', o + '!', 'oopsy', 'praise')
# Oopsy's shared win / try-again voice (FeedbackVoice.swift): full sentences, each spoken only from its own kit event.
FV = read('PoopMachine/Wonderverse/Learning/FeedbackVoice.swift')
for k, t in re.findall(r'\("(feedback\.\w+\.\d+)", "([^"]+)"\)', FV): add(k, t, 'oopsy', 'feedback')
for i, c in enumerate(arr('correct')): add(f'praise.correct.{i}', c[0].upper() + c[1:], 'oopsy', 'praise')
for i, t in enumerate(["Let's try another one!", "Almost! Have another go!", "Oops! Let's look again!"]): add(f'retry.generic.{i}', t, 'teacher', 'gentle retry')
add('oopsy.hooray', "Hooray! Let's play!", 'oopsy', 'celebration')
for c in 'abcdefghijklmnopqrstuvwxyz':
    add(f'teach.letter.{c}.name', c.upper(), 'teacher', 'letter name')
for n, w in enumerate(['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve',
                       'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty']):
    add(f'teach.number.{n}', w.capitalize(), 'teacher', 'number')
for s in ['circle', 'square', 'triangle', 'rectangle', 'oval', 'star', 'heart', 'diamond', 'hexagon', 'pentagon', 'crescent', 'cube', 'cone', 'sphere', 'cylinder', 'pyramid']:
    add(f'teach.shape.{s}', s.capitalize(), 'teacher', 'shape')
for c in ['red', 'orange', 'yellow', 'green', 'blue', 'purple', 'pink', 'brown', 'black', 'white', 'grey']:
    add(f'teach.colour.{c}', c.capitalize(), 'teacher', 'colour')
# Every fixed spoken line inside each game's own code (exact words, per route). Templated lines with \( … ) are
# listed in voice_templates.csv instead: they are composed at run time (device speech, or word clips later).
import runpy, io, contextlib, glob
with contextlib.redirect_stdout(io.StringIO()): INV = runpy.run_path(R('scripts/inventory.py'))
SRC = {f: open(f, encoding='utf-8').read() for f in glob.glob(R('PoopMachine/**/*.swift'), recursive=True)}
def class_body(cls):
    for f, t in SRC.items():
        m = re.search(r'\n(?:final )?class ' + cls + r'\b', t)
        if m:
            n = re.search(r'\n(?:final )?class \w+', t[m.end():]); return t[m.start(): m.end() + (n.start() if n else len(t))]
    return ''
slug = lambda t: re.sub(r'[^a-z0-9]+', '_', t.lower()).strip('_')[:40]
templates = []
for rid, cls, world in [(r['id'], r['scene'], r['world']) for r in INV['rows']] + [(g['id'], g['cls'], g['world']) for g in INV['legacy']]:
    lits = re.findall(r'"((?:[^"\\\n]|\\.)*)"', class_body(cls))
    for l in dict.fromkeys(x for x in lits if re.search(r'[A-Za-z]{3,}.*[.!?]$', x)):
        if '\\(' in l: templates.append((rid, l)); continue
        add(f'game.{rid}.{slug(l)}', l, 'teacher' if world == 'learn' else mapping.get(rid, 'oopsy'), 'game line')
with open(R('art/handoff/voice_templates.csv'), 'w', newline='', encoding='utf-8') as fh:
    import csv as _csv
    w = _csv.writer(fh); w.writerow(['route', 'template (composed at run time)']); w.writerows(templates)
facts = json.load(open(R('PoopMachine/Wonderverse/Learning/VocabularyFacts.json')))['entries']
for f in facts:
    w = f['word']; add(f'teach.word.{f["id"][4:] if f["id"].startswith("obj_") else f["id"]}', w.capitalize(), 'teacher', 'word')
    add(f'teach.fact.{f["id"][4:] if f["id"].startswith("obj_") else f["id"]}', f['fact'], 'teacher', 'word fact')
# LAUNCH SET (owner: selection delegated 15:21, sourcing split 15:26, ElevenLabs Starter credits 15:31, cap 500 at 15:35).
# One shared cap of 500 bundled audio files (release/audio_budget.json): files already bundled + reservations for the
# other half (ChatGPT's CC0 effects/music) come off the top; the voice set must fit what is left. Chosen for value:
# Oopsy's reactions, onboarding/celebration, reusable praise/retry, every game's invitation and its reactions, letter
# names, numbers 0-20, all shapes, colours, and the vocabulary the games actually say (frozen list in the budget).
# Everything else (in-game sentences, word facts, templates) stays device speech (en-AU), offline.
# Australian English letter names (the app still shows and matches the exact words; this is only what the voice is
# asked to say, so a single letter is not read as a US name or swallowed): "zed", "aitch".
AU_LETTERS = dict(a='Ay.', b='Bee.', c='See.', d='Dee.', e='Ee.', f='Eff.', g='Jee.', h='Aitch.', i='Eye.', j='Jay.', k='Kay.',
                  l='Ell.', m='Em.', n='En.', o='Oh.', p='Pee.', q='Kyoo.', r='Ar.', s='Ess.', t='Tee.', u='You.', v='Vee.',
                  w='Double-you.', x='Ex.', y='Why.', z='Zed.')
# Production batches (owner's ElevenLabs Starter credits, web UI, 15:31): B1 core teaching words, B2 vocabulary,
# B3 Oopsy's own lines, B4 every game's invitation and reactions.
def batch(e):
    c = e['category']
    if c in ('letter name', 'number', 'shape', 'colour'): return 'B1'
    if c == 'word': return 'B2'
    if c == 'feedback': return 'B5'
    if c == 'game line': return 'B6'
    if c in ('route invitation', 'route reaction'): return 'B4'
    return 'B3'
VOICE_SOURCE = {'teacher': 'ElevenLabs Starter, teacher voice Emily (calm, clear female Australian), voice ID zMK1eWY5DTw3Jjb8efU8, Eleven v4',
                'mascot': 'ElevenLabs Starter, Oopsy mascot voice SEY6HVuhAl7wbjIIBXi2 (candidate A)'}
def speak_as(e):
    if e['category'] == 'letter name': return AU_LETTERS[e['key'].split('.')[2]]
    t = e['text'].strip()
    return t if t[-1:] in '.!?' else t + '.'          # a full stop gives single words a natural, finished ending
RECORDED_REACTION_GAMES = {'bubblePop', 'piano', 'soundboard', 'fingerPaint', 'balloon', 'jelly', 'peekaboo', 'shapeCatcher', 'spinningWheel', 'kaleidoscope'}
FLAGSHIP_LINES = {'ultimatePoopMachine'}   # flagships rebuilt bespoke; their spoken lines are recorded (owner, 17:16)
LAUNCH_CATS = ['onboarding', 'celebration', 'mascot reaction', 'gentle retry', 'praise', 'feedback', 'route invitation', 'route reaction', 'letter name', 'number', 'shape', 'colour', 'word', 'game line']
AUDIO_EXT = ('.wav', '.m4a', '.mp3', '.caf', '.aiff', '.aac')
budget = json.load(open(R('release/audio_budget.json'))); LAUNCH_WORDS = set(budget['launch_words'])
bundled_other = [os.path.join(d, f) for d, _, fs in os.walk(R('PoopMachine')) for f in fs
                 if f.lower().endswith(AUDIO_EXT) and not d.endswith(budget['voice_folder'].split('/')[-1])]
VOICE_CAP = budget['total_cap'] - len(bundled_other) - sum(r['count'] for r in budget['reserved'])
def launch_ok(e):
    if e['category'] not in LAUNCH_CATS: return False
    if e['category'] == 'number' and int(e['key'].split('.')[-1]) > 20: return False
    if e['category'] == 'word' and e['key'].split('.')[-1] not in LAUNCH_WORDS: return False
    if e['category'] == 'game line': return e['key'].split('.')[1] in FLAGSHIP_LINES   # bespoke flagships' own lines
    # Route reactions: only the first ten reaction games keep recording slots (budget planned 6 Dec). The reaction lines
    # added for the other 79 games (ChatGPT per-game review, 10 Dec) stay device speech so the 500-file cap holds.
    if e['category'] == 'route reaction': return e['key'].split('.')[1] in RECORDED_REACTION_GAMES
    # Praise: only lines the app can say verbatim today ("Yes!", "Brilliant!"...). Composed praise ("Wow, you did it!")
    # stays device speech, and the effort/round/trip/made bank lines are not spoken by any game yet.
    if e['category'] == 'praise' and not e['key'].startswith('praise.opener.'): return False
    if e['category'] == 'mascot reaction' and e['key'].startswith('mascot.greeting.'): return False   # never spoken (oopsy.hello is)
    return True
seen = set(); uniq = []
for e in entries:
    if e['key'] not in seen: seen.add(e['key']); uniq.append(e)
launch_texts = set()
for e in sorted(uniq, key=lambda e: (LAUNCH_CATS.index(e['category']) if e['category'] in LAUNCH_CATS else 99, e['key'])):
    e['launch'] = False
    # TWO voices only: the teacher (clear en-AU narration) and Oopsy (mascot). Character lines are voiced by Oopsy, who
    # hosts every game; the character's device voice stays the fallback. One file per (voice, words): shared prompts reuse it.
    e['launch_voice'] = 'teacher' if e['role'] == 'teacher' else 'mascot'
    if launch_ok(e) and (e['launch_voice'], e['text']) not in launch_texts:
        e['launch'] = True; launch_texts.add((e['launch_voice'], e['text']))
n_launch = sum(e['launch'] for e in uniq)
assert n_launch <= VOICE_CAP, f'voice launch set {n_launch} over its share {VOICE_CAP}'
json.dump(uniq, open(OUT, 'w'), indent=1, ensure_ascii=False)
import csv
with open(R('art/handoff/launch_recording_plan.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['n', 'batch', 'key', 'game', 'phrase', 'speak_as', 'launch_voice', 'voice_source', 'device_fallback_role', 'event', 'filename'])
    lt = sorted((e for e in uniq if e['launch']), key=lambda e: (batch(e), LAUNCH_CATS.index(e['category']), e['key']))
    for i, e in enumerate(lt, 1):
        w.writerow([i, batch(e), e['key'], e['key'].split('.')[1] if e['key'].startswith('route.') else '', e['text'], speak_as(e), e['launch_voice'],
                    VOICE_SOURCE[e['launch_voice']], e['role'], e['category'], e['planned_file']])
# Paste-ready generation sheets, one per voice, in plan order (one line = one generation = one file).
for v in ('teacher', 'mascot'):
    with open(R(f'art/handoff/voice_sheet_{v}.txt'), 'w', encoding='utf-8') as fh:
        for e in (e for e in lt if e['launch_voice'] == v): fh.write(f"{e['planned_file'][:-4]}\t{speak_as(e)}\n")
print(f'AUDIO BUDGET: cap {budget["total_cap"]} = {len(bundled_other)} bundled + {sum(r["count"] for r in budget["reserved"])} reserved + voice share {VOICE_CAP}; '
      f'voice launch set {len(lt)} (teacher {sum(e["launch_voice"] == "teacher" for e in lt)}, mascot {sum(e["launch_voice"] == "mascot" for e in lt)}); '
      f'combined if all delivered: {len(bundled_other) + sum(r["count"] for r in budget["reserved"]) + len(lt)}')
# NEXT BATCH (50, highest reuse first): numbers 0-10 (Phonics.count), colours, basic shapes, Oopsy's verbatim praise
# openers ("Yes!" follows most right answers), quiet-moment celebrations, the three generic retries, and the most-used
# words after the fruit batch. Keys and filenames are the plan's own; letters/fruit/invitations already done are skipped.
NEXT = ([f'teach.number.{n}' for n in range(11)] + [e['key'] for e in lt if e['category'] == 'colour'] +
        [f'teach.shape.{x}' for x in ('circle', 'square', 'triangle', 'rectangle', 'oval', 'star', 'heart', 'diamond')] +
        [e['key'] for e in lt if e['key'].startswith('praise.opener.')] + ['mascot.celebrate.0', 'mascot.celebrate.1', 'mascot.celebrate.2'] +
        ['retry.generic.0', 'retry.generic.1', 'retry.generic.2'] + [f'teach.word.{w}' for w in ('aeroplane', 'ant', 'duck', 'ball', 'egg')])
LTK = {e['key']: e for e in lt}
assert len(NEXT) == 50 and all(k in LTK for k in NEXT), [k for k in NEXT if k not in LTK]
with open(R('art/handoff/next_batch_50.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['n', 'key', 'voice', 'type_in_elevenlabs', 'filename', 'why'])
    why = {'number': 'counting in every number game', 'colour': 'colour games and sorting', 'shape': 'shape games', 'praise': 'said verbatim after right answers',
           'mascot reaction': 'Oopsy cheers at round/trip end', 'gentle retry': 'generic gentle retry', 'word': 'most-used word after fruit'}
    for i, k in enumerate(NEXT, 1):
        e = LTK[k]; w.writerow([i, k, e['launch_voice'], speak_as(e), e['planned_file'][:-4] + '.mp3', why[e['category']]])
# Per-game coverage: what each of the 89 games can play as a recording and what stays device speech (offline).
LK = {e['key']: e for e in uniq}
with open(R('art/handoff/game_audio_coverage.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['game', 'title', 'world', 'invitation_key', 'invitation_voice', 'reaction_keys', 'recordable_words',
                                    'words_recorded_now', 'recorded_now', 'device_speech_lines', 'fallback'])
    games = [(r['id'], r['title'], r['world'], r.get('pending', []) + r.get('missing', [])) for r in INV['rows']] + \
            [(g['id'], g['title'], g['world'], []) for g in INV['legacy']]
    for gid, title, world, assets in games:
        inv = LK.get(f'route.{gid}.invite'); rx = [k for k in LK if k.startswith(f'route.{gid}.reaction.')]
        words = sorted({a[4:] for a in assets if a.startswith('obj_') and LK.get('teach.word.' + a[4:], {}).get('launch')})
        rec = lambda k: LK.get(k, {}).get('status') == 'approved'
        own = [k for k in [f'route.{gid}.invite'] + rx]
        w.writerow([gid, title, world, inv and inv['key'], inv and inv['launch_voice'], ' '.join(rx), len(words),
                    sum(rec('teach.word.' + x) for x in words), sum(rec(k) for k in own),
                    sum(1 for k in LK if k.startswith(f'game.{gid}.')), 'device speech (en-AU) for every line without an approved recording'])
from collections import Counter
print('voice manifest:', len(uniq), 'lines;', dict(Counter(e['category'] for e in uniq)), '; approved recordings:', sum(e['status'] == 'approved' for e in uniq))

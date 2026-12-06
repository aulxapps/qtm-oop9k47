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
seen = set(); uniq = []
for e in entries:
    if e['key'] not in seen: seen.add(e['key']); uniq.append(e)
json.dump(uniq, open(OUT, 'w'), indent=1, ensure_ascii=False)
# Recording plan (credits ≈ characters; an estimate — check the model's actual rate in ElevenLabs before generating)
PRI = {'game line': 1, 'onboarding': 1, 'celebration': 1, 'mascot reaction': 1, 'route invitation': 1, 'route reaction': 1, 'praise': 1, 'gentle retry': 1,
       'letter name': 2, 'number': 2, 'shape': 2, 'colour': 2, 'character sample': 3, 'word': 3, 'word fact': 4}
import csv
plan = sorted(uniq, key=lambda e: (PRI[e['category']], e['role'] != 'mascot', e['key']))
BUDGET = 20000; total = 0
rows = []
for e in plan:
    c = len(e['text']); total += c
    rows.append([PRI[e['category']], e['key'], e['text'], e['role'], e['category'], e['planned_file'], c, total, 'yes' if total <= BUDGET else 'no'])
with open(R('art/handoff/voice_recording_manifest.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['priority', 'key', 'phrase', 'voice_role', 'event', 'filename', 'est_credits', 'cumulative', 'within_20000'])
    w.writerows(rows)
by = {}
for r in rows: by.setdefault(r[0], [0, 0]); by[r[0]][0] += 1; by[r[0]][1] += r[6]
print('recording plan:', {f'P{k}': f'{v[0]} lines / ~{v[1]} credits' for k, v in sorted(by.items())}, '; total ~', total, 'credits; within 20,000:', sum(r[8] == 'yes' for r in rows), 'lines')
from collections import Counter
print('voice manifest:', len(uniq), 'lines;', dict(Counter(e['category'] for e in uniq)), '; approved recordings:', sum(e['status'] == 'approved' for e in uniq))

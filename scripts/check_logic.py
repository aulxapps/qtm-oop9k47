#!/usr/bin/env python3
"""Runs the game-logic rules against the real Swift data tables (no Mac needed). Mirrors AlphabetLoop.swift and
CarWashSurface.swift line for line; the XCTest versions run in the final native review."""
import re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def src(p): return open(os.path.join(ROOT, p)).read()
fails = []
def check(c, msg):
    if not c: fails.append(msg)

# ---------- Alphabet Village ----------
village = src('PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift')
rooms = [(l, re.findall(r'T\("([^"]+)"', t)) for l, t in re.findall(r'Letter\(letter: "(\w)", things: \[(.*?)\]\),?\n', village)]
loop = src('PoopMachine/Wonderverse/Logic/AlphabetLoop.swift')
phon = src('PoopMachine/Wonderverse/Kit/Phonics.swift')
ipa = {k: v.replace('ː', '') for k, v in re.findall(r'"(\w)": "([^"]+)"', re.search(r'static let ipa: \[Character: String\] = \[(.*?)\]', phon, re.S).group(1))}
exc = dict(re.findall(r'"([^"]+)": "([^"]+)"', re.search(r'onsetExceptions: \[String: String\] = \[(.*?)\]', loop, re.S).group(1)))
reacts = dict(re.findall(r'"([^"]+)": \.init\(voice: (nil|"\w+")', loop))
voices = set(re.search(r'enum AnimalVoice.*?case (.*?)\n', src('PoopMachine/Audio/Synth.swift'), re.S).group(1).replace(' ', '').split(',')) | {'squeak'}

def speech(word, l, mode):
    if mode == 'explore': return [('word', word)]
    if l == 'x': return [('word', word), ('sound', l)]
    onset = exc.get(word, ipa[l])
    return [('sound', l), ('sound', l), ('word', word)] if onset == ipa[l] else [('name', l), ('word', word)]

check(len(rooms) == 26 and ''.join(l for l, _ in rooms) == 'abcdefghijklmnopqrstuvwxyz', 'rooms a–z')
check(len(ipa) == 26 and not any('ə' in v for v in ipa.values()), 'letter sounds: 26, no schwa')
n = 0
for l, words in rooms:
    for w in words:
        n += 1
        check(speech(w, l, 'explore') == [('word', w)], f'explore {w}')
        sp = speech(w, l, 'sounds')
        if l != 'x' and ('sound', l) in sp: check(exc.get(w, ipa[l]) == ipa[l], f'wrong sound for {w}')
        check(w in reacts, f'no reaction for {w}')
        v = reacts.get(w, 'nil')
        check(v == 'nil' or v.strip('"') in voices, f'unknown voice {v} for {w}')
for w in ['aeroplane', 'eagle', 'giraffe', 'ice cream', 'owl', 'unicorn', 'UFO']:
    l = w[0].lower()
    check(speech(w, l, 'sounds')[0] == ('name', l), f'{w} must use the letter name')
check(speech('apple', 'a', 'sounds') == [('sound', 'a'), ('sound', 'a'), ('word', 'apple')], 'apple')
print(f'Alphabet Village: {n} objects in 26 rooms checked (speech in both modes, reactions, voices)')

if os.path.exists(os.path.join(ROOT, 'scripts/check_carwash.py')):
    import runpy; fails += runpy.run_path(os.path.join(ROOT, 'scripts/check_carwash.py')).get('FAILS', [])

if fails:
    print('FAIL'); [print(' -', f) for f in fails]; sys.exit(1)
print('OK: all logic checks passed')

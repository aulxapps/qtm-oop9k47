#!/usr/bin/env python3
"""Phase 3 of the ChatGPT per-game review (art/review/chatgpt_game_review/priorities.txt, "Educational accuracy"): the ten
games that teach something must teach it correctly. Each rule below is the requirement ChatGPT set, checked in the source:

  phonicsExpress   letter SOUNDS come from IPA (never letter names); every word is decodable one letter = one sound
  traceLetters     A starts at its peak, O goes round anticlockwise from the top; the catch radius is at least 36 pt
  writingGarden    every capital has a start dot and first-stroke arrow (WritingFormation) agreeing with Trace Letters
  counting         a counted object can never be counted again (one-to-one)
  first500Words    words the device voice gets wrong ("lead") are spoken from IPA until recorded
  roadSafetyTown   pedestrian lights are the red/green person; look both ways; a grown-up; a car seat, not a seatbelt
  pottyAdventure   no pushing or pressure in the words; wipe front to back
  healthyHabits    a tiny bit of toothpaste, spit and do not rinse; hands are rinsed before drying
  recyclingCentre  bins are named by what goes in them, never by a lid colour (councils differ)
  animalDoctor     pretend care, no plaster stuck on fur, and a real hurt pet means telling a grown-up
Tampers prove the rules fail when broken. Exports FAILS for scripts/check_logic.py."""
import json, math, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()
FILES = dict(
    phon='PoopMachine/Wonderverse/Kit/Phonics.swift', learn='PoopMachine/Wonderverse/Games/LearnGames.swift',
    trace='PoopMachine/Games/AdvancedLearningGames.swift', form='PoopMachine/Wonderverse/Logic/WritingFormation.swift',
    count='PoopMachine/Wonderverse/Logic/CountingAdventure.swift', words='PoopMachine/Wonderverse/Logic/WordBook.swift',
    wscene='PoopMachine/Wonderverse/Games/FirstWordsScene.swift', road='PoopMachine/Wonderverse/Logic/RoadSafetyGame.swift',
    potty='PoopMachine/Wonderverse/Logic/PottyGame.swift', healthy='PoopMachine/Wonderverse/Logic/HealthyHabitsGame.swift',
    recycle='PoopMachine/Wonderverse/Logic/RecyclingGame.swift', doctor='PoopMachine/Wonderverse/Logic/AnimalDoctorGame.swift')
SHARED = {'A': (0.5, 0.05, -1, 1), 'L': (0.25, 0.05, 0, 1), 'T': (0.1, 0.05, 1, 0), 'V': (0.1, 0.05, 1, 1), 'Z': (0.1, 0.05, 1, 0)}


def lines(src, name='lines'):
    m = re.search(r'static let ' + name + r': \[String: String\] = \[(.*?)\n    \]', src, re.S)
    return dict(re.findall(r'"(\w+)": "((?:[^"\\]|\\.)*)"', m.group(1))) if m else {}


def suite(S):
    bad = []
    need = lambda ok, why: ok or bad.append('phase 3: ' + why)
    # phonicsExpress
    ipa = dict(re.findall(r'"([a-z])": "([^"]+)"', re.search(r'static let ipa: \[Character: String\] = \[(.*?)\n    \]', S['phon'], re.S).group(1)))
    need(len(ipa) == 26, 'phonics: every letter needs an IPA sound')
    need('ipa: ipa' in S['phon'] and 'func blend' in S['phon'], 'phonics: letter sounds must be spoken from IPA')
    m = re.search(r'private let words: \[\(String, String\)\] = \[(.*?)\]\n', S['learn'], re.S)
    pw = re.findall(r'\("([a-z]+)", ', m.group(1)) if m else []
    need(len(pw) >= 8, 'phonics: word list not found')
    for w in pw: need(re.fullmatch(r'[^aeiou][aeiou][^aeiou]', w) is not None, f'phonics: "{w}" is not a decodable consonant-vowel-consonant word')
    # traceLetters
    a = re.search(r'Glyph\(label: "A".*?strokes: \[(.*?)\]\),\n', S['trace'], re.S)
    first = re.search(r'pts\(\[\(([\d.]+), ([\d.]+)\), \(([\d.]+), ([\d.]+)\)', a.group(1)) if a else None
    need(first is not None and float(first.group(2)) <= 0.1 and float(first.group(4)) > 0.5, 'trace: A must start at its peak and go down')
    o = re.search(r'Glyph\(label: "O".*?arc\(0\.5, 0\.5, 0\.4, 0\.45, (-?[\d.]*) ?\*? ?Double\.pi(?: / 2)?, (-?[\d.]+) \* Double\.pi\)', S['trace'], re.S)
    need(o is not None and '-Double.pi / 2' in S['trace'][S['trace'].index('label: "O"'):S['trace'].index('label: "L"')] and float(o.group(2)) < -0.5,
         'trace: O must start at the top and go round anticlockwise (decreasing angle)')
    need(re.search(r'let r = max\(box\.width \* 0\.1, (\d+)\)', S['trace']) is not None and int(re.search(r'let r = max\(box\.width \* 0\.1, (\d+)\)', S['trace']).group(1)) >= 36,
         'trace: the catch radius must be at least 36 pt')
    # writingGarden
    tab = dict((c, tuple(map(float, v[:2])) + (v[2],)) for c, *v in re.findall(r'"([A-Z])": s\(([\d.]+), ([\d.]+), (\w+)\)', S['form']))
    need(len(tab) == 26, f'writing: {len(tab)} of 26 capitals have a start')
    need(all(y <= 0.2 for _, y, _ in tab.values()), 'writing: every capital starts at the top')
    dirs = {'down': (0, 1), 'right': (1, 0), 'left': (-1, 0), 'downLeft': (-1, 1), 'downRight': (1, 1)}
    for c, (x, y, dx, dy) in SHARED.items():
        if c in tab:
            d = dirs.get(tab[c][2], (9, 9))
            need((d[0] > 0) == (dx > 0) and (d[0] < 0) == (dx < 0) and (d[1] > 0) == (dy > 0), f'writing: {c} starts differently from Trace Letters')
    for c in 'OCGQS': need(c in tab and tab[c][2] == 'left', f'writing: {c} must go round anticlockwise (start leftward)')
    need('showStart(for: ch, in: box)' in S['learn'] and 'WritingFormation.start(for: ch)' in S['learn'], 'writing: the garden does not show the start dot')
    # counting
    need('!counted.contains(id)' in S['count'], 'counting: an object could be counted twice')
    # first500Words
    pr = dict(re.findall(r'"(\w+)": "([^"]+)"', (re.search(r'static let pronunciation: \[String: String\] = \[(.*?)\]', S['words'], re.S) or re.search('(x)', 'x')).group(1)))
    need(pr.get('lead', '').startswith('l') and 'iː' in pr.get('lead', ''), 'words: "lead" must be the dog lead (liːd)')
    need('Phonics.shared.say(o.word, ipa: WordBook.pronunciation[o.word])' in S['wscene'], 'words: the scene ignores the pronunciation table')
    # roadSafetyTown
    q, n = lines(S['road'], 'questions'), lines(S['road'], 'names')
    need('person' in q.get('redlight', '') and 'person' in q.get('greenlight', ''), 'road: pedestrian lights are the red/green person')
    need('look' in n.get('walk', ''), 'road: crossing must include looking both ways')
    need('grown-up' in n.get('zebra', '') and 'grown-up' in n.get('ask', ''), 'road: a grown-up must be part of crossing and the ball rule')
    need('car seat' in n.get('seatbelt', ''), 'road: little children ride in a car seat')
    # pottyAdventure
    pl = ' '.join(lines(S['potty']).values()).lower()
    need(not re.search(r'\bpush|press, press|hurry|quick|naughty|bad\b', pl), 'potty: pressure or shame in the words')
    need('front to back' in lines(S['potty']).get('wipe', ''), 'potty: wipe front to back')
    # healthyHabits
    h = lines(S['healthy'])
    need('tiny' in h.get('ready', '') or 'pea' in h.get('ready', ''), 'healthy: a tiny bit of toothpaste')
    need('Spit' in h.get('rinse', '') and 'No need to rinse' in h.get('rinse', ''), 'healthy: spit, do not rinse')
    need('Rinse' in h.get('dryhands', ''), 'healthy: hands are rinsed before drying')
    # recyclingCentre
    rn = ' '.join(lines(S['recycle'], 'names').values()).lower()
    need(rn and not re.search(r'yellow|blue|green|red|purple', rn), 'recycling: a bin is named by a lid colour')
    # animalDoctor
    d = lines(S['doctor'])
    need('plaster' not in ' '.join(d.values()).lower(), 'doctor: no plaster stuck on fur')
    need(any('tell a grown-up' in v for v in d.values()) and 'Pretend' in d.get('clean', ''), 'doctor: pretend care and tell a grown-up about a real hurt pet')
    return bad


def run():
    S = {k: read(p) for k, p in FILES.items()}
    fails = suite(S)
    T = {
        'letter name for a sound': {'phon': S['phon'].replace('ipa: ipa', 'ipa: nil')},
        'digraph word': {'learn': S['learn'].replace('("cat", "🐱")', '("ship", "🐱")')},
        'A from the bottom': {'trace': S['trace'].replace('pts([(0.5, 0.05), (0.1, 0.95)])', 'pts([(0.1, 0.95), (0.5, 0.05)])')},
        'clockwise O': {'trace': S['trace'].replace('-2.5 * Double.pi', '1.5 * Double.pi')},
        'tiny catch': {'trace': S['trace'].replace('max(box.width * 0.1, 36)', 'max(box.width * 0.1, 20)')},
        'clockwise S': {'form': S['form'].replace('"S": s(0.85, 0.18, left)', '"S": s(0.85, 0.18, right)')},
        'double count': {'count': S['count'].replace('!counted.contains(id)', 'true')},
        'metal lead': {'words': S['words'].replace('"lead": "liːd"', '"lead": "lɛd"')},
        'red light': {'road': S['road'].replace('The red person is showing', 'The light is red')},
        'seatbelt': {'road': S['road'].replace('buckle up in the car seat', 'click the seatbelt')},
        'potty pressure': {'potty': S['potty'].replace('Take your time, and press when', 'Push, push, and press when')},
        'rinse teeth': {'healthy': S['healthy'].replace('No need to rinse! ', 'Rinse well! ')},
        'yellow bin': {'recycle': S['recycle'].replace('"the bottles, jars and cans bin"', '"the yellow bin"')},
        'plaster': {'doctor': S['doctor'].replace('a soft bandage', 'a plaster')},
    }
    for name, ch in T.items():
        if not suite({**S, **ch}): fails.append(f'phase 3: tamper "{name}" was not caught')
    rec = json.load(open(R('art/handoff/phase3_accuracy.json')))['games'] if os.path.exists(R('art/handoff/phase3_accuracy.json')) else {}
    print(f'Educational accuracy (phase 3): 10 games checked, {len(rec)} recorded; {len(T)} tampers caught')
    return fails


FAILS = run()
if __name__ == '__main__':
    [print(' -', f) for f in FAILS]
    raise SystemExit(1 if FAILS else 0)

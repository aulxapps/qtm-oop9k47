#!/usr/bin/env python3
"""Character voice defaults (device speech only): every profile inside the safe pitch/pace limits, every pair clearly
distinct, every one of the 89 routes resolved to a character, phonics untouched, novelty and Personal Voices
excluded, no recording or network, parents can switch it off and hear every voice behind the grown-ups lock.
Writes docs/VOICE_CHOICES.md and art/handoff/voice_choices.csv (the audition / choice sheet).
Usage: python3 scripts/check_character_voices.py"""
import os, re, json, csv, itertools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()
FAILS = []
def fail(m): FAILS.append('character voices: ' + m)
CV = read('PoopMachine/Audio/CharacterVoice.swift')
cases = re.search(r'case (oopsy[^\n]*)', CV).group(1).replace(' ', '').split(',')
prof = {m.group(1): dict(name=m.group(2), accent=m.group(3), pitch=float(m.group(4)), rate=float(m.group(5)), sample=m.group(6))
        for m in re.finditer(r'case \.(\w+): +return Profile\(name: "([^"]+)", accent: "([^"]+)", pitch: ([\d.]+), rate: ([\d.]+), sample: "([^"]+)"\)', CV)}
if set(prof) != set(cases): fail(f'profiles {sorted(prof)} vs cases {cases}')
for k, p in prof.items():
    if not 0.85 <= p['pitch'] <= 1.9: fail(f'{k} pitch {p["pitch"]} outside 0.85...1.9')
    if not 0.40 <= p['rate'] <= 0.52: fail(f'{k} rate {p["rate"]} outside 0.40...0.52')
    if p['accent'] not in ('en-AU', 'en-GB', 'en-US'): fail(f'{k} accent {p["accent"]}')
    if len(p['sample'].split()) > 8: fail(f'{k} sample too long')
for (a, pa), (b, pb) in itertools.combinations(prof.items(), 2):
    if pa['accent'] == pb['accent'] and abs(pa['pitch'] - pb['pitch']) < 0.099:
        fail(f'{a} and {b} sound alike (same accent, pitch {pa["pitch"]} vs {pb["pitch"]})')
if 'pitchRange: ClosedRange<Float> = 0.85...1.9' not in CV or 'rateRange: ClosedRange<Float> = 0.40...0.52' not in CV: fail('limits changed')
for need in ['!v.voiceTraits.contains(.isPersonalVoice)', '!v.voiceTraits.contains(.isNoveltyVoice)', '!isNovelty(identifier: v.identifier)']:
    if need not in CV: fail(f'voice filter missing: {need}')
if re.search(r'AVAudioRecorder|URLSession|https?://|AVAudioPlayer\(|\.wav|\.m4a|\.mp3', CV): fail('recording, network or clips in character voices')
# route mapping
body = CV[CV.find('static func forRoute'): CV.find('// MARK: Safety')]
mapped = {}
for m in re.finditer(r'case ((?:"\w+",?\s*)+):\s*return \.(\w+)', body):
    for rid in re.findall(r'"(\w+)"', m.group(1)):
        if rid in mapped: fail(f'{rid} mapped twice')
        mapped[rid] = m.group(2)
routes = [i['route_id'] for i in json.load(open(R('art/handoff/route_audio_manifest.json')))['items']]
if len(routes) != 89: fail('route manifest is not 89 routes')
extra = set(mapped) - set(routes)
if extra: fail(f'mapping names unknown routes {sorted(extra)}')
resolved = {r: mapped.get(r, 'oopsy') for r in routes}
unused = set(prof) - set(resolved.values()) - {'oopsy'}
if unused: fail(f'characters never used: {sorted(unused)}')
# wiring
fv = read('PoopMachine/Audio/FunnyVoice.swift'); ra = read('PoopMachine/Wonderverse/Kit/RouteAudio.swift')
if 'CharacterVoice.forRoute(Self.shared.route' not in ra: fail('route lines do not use the route character')
if 'let who = CharacterVoice.enabled ? character : .oopsy' not in fv: fail('parent off switch not honoured')
if not re.search(r'func teach\(_ text: String\) \{\s*guard AppSettings\.soundEnabled else \{ return \}\s*speak\(text, pitch: 1\.2, rate: 0\.42\)', fv):
    fail('the teaching voice changed')
if 'CharacterVoice' in read('PoopMachine/Wonderverse/Kit/Phonics.swift') or 'CharacterVoice' in read('PoopMachine/Wonderverse/Learning/LearningNarrator.swift'):
    fail('phonics / narrator must keep their clear voice')
if 'guard AppSettings.soundEnabled else { return }' not in fv[fv.find('func preview'):fv.find('func preview') + 300]: fail('preview ignores Sounds off')
gate = read('PoopMachine/BabyProof/ParentalGateView.swift')
if 'CharacterVoicesSection()' not in gate: fail('voices section not behind the grown-ups lock')
if 'FunnyVoice.shared.preview(c)' not in read('PoopMachine/BabyProof/CharacterVoicesSection.swift'): fail('no previews for parents')
tests = read('PoopMachineTests/CharacterVoiceTests.swift') if os.path.exists(R('PoopMachineTests/CharacterVoiceTests.swift')) else ''
for t in ['testProfilesStayInSafeLimits', 'testEveryRouteHasACharacter', 'testCharactersSoundDistinct']:
    if t not in tests: fail(f'unit test {t} missing')

users = {k: sorted(r for r, v in resolved.items() if v == k) for k in prof}
md = ['# Character voice choices (device speech only)', '',
      'Defaults now in the app (`PoopMachine/Audio/CharacterVoice.swift`). Every voice is the iPhone/iPad\'s own offline speech with a pitch and pace; nothing is recorded, downloaded or cloned, and Personal Voice and novelty voices are excluded. Letter sounds and teaching lines keep their clear voices. **Not yet heard on a device**: exact timbre depends on which voices the device has (enhanced voices are used when a parent has downloaded them).',
      '', 'Parents: Grown-ups lock → Voices → "Hear the characters" plays each sample; "Character voices" off makes Oopsy say every line.',
      '', '**Owner choice:** mark each row keep / change (and how). The Kokoro/Piper clip auditions stay review-only and are not used here.', '',
      '| Character | Accent | Pitch | Pace | Preview line | Speaks in | Decision |', '|---|---|---|---|---|---|---|']
for k, p in prof.items():
    md.append(f'| {p["name"]} | {p["accent"]} | {p["pitch"]:.2f} | {p["rate"]:.2f} | "{p["sample"]}" | {len(users[k])}: {", ".join(users[k]) or "(default for others)"} | |')
open(R('docs/VOICE_CHOICES.md'), 'w').write('\n'.join(md) + '\n')
with open(R('art/handoff/voice_choices.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['route_id', 'character', 'accent', 'pitch', 'rate', 'decision'])
    for r in routes: p = prof[resolved[r]]; w.writerow([r, p['name'], p['accent'], p['pitch'], p['rate'], ''])
if __name__ == '__main__':
    for x in FAILS: print('FAIL', x)
    print(f'Character voices: {len(prof)} characters, {len(routes)} routes resolved, {len(FAILS)} fails')

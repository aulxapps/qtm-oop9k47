"""Developer learning narration, the optional child name and per-game background music (owner direction, 5 Dec 2026).
Checks the code keeps its promises: developer-only, local-only name that is opt-in and erasable, one voice at a time,
teach-before-ask in the shared choice-game base, music by activity with silence for teaching and quiet care, no
overlapping loops, ducking under narration, stop on backgrounding. Exports FAILS for scripts/check_logic.py."""
import os, re, sys, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
ROOT = G.ROOT; R = lambda p: open(os.path.join(ROOT, p)).read(); FAILS = []
def check(c, m):
    if not c: FAILS.append('learning: ' + m)
nar = R('PoopMachine/Wonderverse/Learning/LearningNarrator.swift'); sec = R('PoopMachine/Wonderverse/Learning/ChildNameSection.swift')
mus = R('PoopMachine/Wonderverse/Oopsy/OopsyMusic.swift'); kit = R('PoopMachine/Wonderverse/Kit/PlayHelpers.swift'); gate = R('PoopMachine/BabyProof/ParentalGateView.swift')
check('static var enabled: Bool { GameCatalog.showsInDevelopment }' in nar, 'narration is not behind the developer switch')
for src, name in ((nar, 'narrator'), (sec, 'name settings'), (mus, 'music')):
    check(not re.search(r'URLSession|https?://|NSUbiquitousKeyValueStore|CloudKit|Analytics|os_log|print\(', src), f'{name} could send, sync or log data')
check('as? Bool ?? false' in nar and 'guard LearningNarration.enabled, remarksOn(d)' in nar, 'personal remarks are not opt-in and developer-only')
check('func clear(' in nar and 'removeObject(forKey: nameKey)' in nar, 'the name cannot be erased')
check('if GameCatalog.showsInDevelopment { ChildNameSection() }' in gate, 'the name setting is not limited to the developer preview inside the grown-ups area')
check('birthday' not in (nar + sec).lower() and 'last name' not in (nar + sec).lower() and 'surname' not in (nar + sec).lower(), 'asks for more than a first name')
check('Phonics.shared.stop(); OopsyAudio.shared.stopVoice(keepingNarrator: true)' in nar and 'LearningNarrator.shared.stop()' in R('PoopMachine/Wonderverse/Oopsy/OopsyAudio.swift'), 'voices can overlap')
check('teachThenAsk' in kit and 'LearningLines.model(' in kit and 'LearningNarrator.shared.replay()' in kit, 'the choice games do not teach first, model wrong answers or let the child replay')
check('ChildName.forRemarks()' in kit and 'rightAnswers % 3 == 2' in kit, 'the name is used too often or never')
check('CalmMotion.enabled' in kit.split('private func bounce')[1][:400], 'the teaching bounce ignores Reduce Motion')
for w in ('wrong', 'bad', 'silly'):
    check(w not in ' '.join(re.findall(r'"([^"]*)"', '\n'.join(l for l in nar.split('enum LearningLines')[1].split('final class')[0].splitlines() if not l.strip().startswith('///')))).lower(), f'a teaching line says "{w}"')
check('transitioning' in mus and 'numberOfLoops = -1' in mus and 'didEnterBackgroundNotification' in mus, 'music can overlap, does not loop or keeps playing in the background')
check('OopsyPreviewAudio.enabled && OopsyAudio.allowed(.music)' in mus and 'Self.narrating' in mus, 'music ignores the switches, the developer gate or narration')
check('OopsyMusic.shared.enter(entry.id)' in R('PoopMachine/Wonderverse/Library/GamePlayerView.swift'), 'games do not start their music')
# every premium game is either given a fitting loop or deliberately silent
cat = R('PoopMachine/Wonderverse/GameCatalog.swift'); ids = set(re.findall(r'id: "(\w+)".*kind: \.premium', cat))
mapped = set(re.findall(r'"(\w+)"', mus.split('static let silent')[1].split('/// The loop for a game')[0]))
check(not (ids - mapped), f'games with no music decision: {sorted(ids - mapped)}')
loops = {m: len(re.findall(r'"\w+"', b)) for m, b in re.findall(r'\.(\w+): \[([^\]]*)\]', mus)}
check(len(loops) == 10 and max(loops.values()) <= 12, 'too few themes, or one loop is used for too many games')
# the five loops are bundled byte-for-byte as supplied
prov = []
for pack in ('oopsy-music-preview', 'oopsy-music-preview-2'):
    prov += [(pack, t) for t in json.load(open(os.path.join(ROOT, f'audio/review/{pack}/music-provenance.json')))['tracks']]
for pack, t in prov:
    for p in (f'PoopMachine/Audio/OopsyMusic/oopsy_loop_{t["filename"]}', f'audio/review/{pack}/{t["filename"]}'):
        check(os.path.exists(os.path.join(ROOT, p)) and hashlib.sha256(open(os.path.join(ROOT, p), 'rb').read()).hexdigest() == t['sha256'], f'{p} missing or changed')
facts = json.load(open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Learning/VocabularyFacts.json')))['entries']
import csv
words500 = {r['file'][:-4] for r in csv.DictReader(open(os.path.join(ROOT, 'art/handoff/pending_art.csv'), encoding='utf-8')) if r['file'].startswith('obj_') and 'first500Words' in r['games'].split()}
check(words500 <= {e['id'] for e in facts}, f'First 500 Words without a teaching fact: {sorted(words500 - {e["id"] for e in facts})[:5]}')
check(len({e['id'] for e in facts}) == len(facts) and all(len(e['fact'].split()) <= 14 for e in facts), 'vocabulary facts repeat or are too long for a toddler')
check('VocabularyFacts.fact(w)' in kit, 'the teaching step does not read the fact after the word')
ip = json.load(open(os.path.join(ROOT, 'audio/review/oopsy-instrument-preview/instrument-provenance.json')))
ifiles = ip.get('files') or ip.get('sounds') or []
for e in ifiles:
    bp = os.path.join(ROOT, 'PoopMachine/Audio/OopsyInstruments/oopsy_' + e['filename'])
    check(os.path.exists(bp) and hashlib.sha256(open(bp, 'rb').read()).hexdigest() == e['sha256'], f"instrument sound {e['filename']} missing or changed")
check(len(ifiles) == 13 and not os.path.exists(os.path.join(ROOT, 'PoopMachine/Audio/OopsyInstruments/oopsy_instrument_microphone.wav')), 'instrument sounds: expected 13, and none for the microphone')
check('soundAfter = InstrumentSounds.allowed ?' in nar and '!self.synth.isSpeaking' in nar, 'instrument sounds could play unasked or over the voice')
print(f'Learning layer: {len(ifiles)} instrument sounds verified, {len(facts)} vocabulary facts, {len(ids)} premium games given a music decision ({len(mapped & ids)}), {len(prov)} loops verified, ' + ('OK' if not FAILS else f'{len(FAILS)} problems'))

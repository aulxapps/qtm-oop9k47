#!/usr/bin/env python3
"""Voice library + mascot states (static). Exports FAILS. The manifest must cover every route line with matching words;
an entry may use a recording only with status approved + a licence + the file bundled next to the manifest (wav/m4a/
caf/aiff); recordings share the single speech lane (stopped on exit/pause, counted as speaking, music ducks);
every mascot state has a bundled frame; games post events instead of choosing animations; no network.
Usage: python3 scripts/check_voice_library.py"""
import os, re, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()
FAILS = []
def check(c, m):
    if not c: FAILS.append('voice library: ' + m)
man = json.load(open(R('PoopMachine/Audio/VoiceLibrary/voice_manifest.json')))
keys = {e['key']: e for e in man}
check(len(keys) == len(man), 'duplicate keys')
RA = read('PoopMachine/Wonderverse/Kit/RouteAudio.swift')
for m in re.finditer(r'"(\w+)": Lines\(invite: "([^"]*)", reactions: \[([^\]]*)\]\)', RA):
    rid, inv = m.group(1), m.group(2)
    check(keys.get(f'route.{rid}.invite', {}).get('text') == inv, f'{rid}: invitation missing or stale in the manifest (run scripts/build_voice_manifest.py)')
    for i, r in enumerate(re.findall(r'"([^"]*)"', m.group(3))):
        check(keys.get(f'route.{rid}.reaction.{i}', {}).get('text') == r, f'{rid}: reaction {i} missing or stale')
for e in man:
    check(e['status'] in ('device_speech', 'approved'), f"{e['key']}: unknown status {e['status']}")
    if e['status'] == 'approved':
        f = e.get('file') or ''
        check(bool(e.get('licence')), f"{e['key']}: approved without a licence record")
        check(f.endswith(('.wav', '.m4a', '.caf', '.aiff')) and os.path.exists(R('PoopMachine/Audio/VoiceLibrary/' + f)), f"{e['key']}: approved file {f!r} not bundled")
    else:
        check(not e.get('file'), f"{e['key']}: a file is set but not approved (it would never play; approve or remove)")
check(len([e for e in man if e['category'] == 'route invitation']) == 89, 'not 89 route invitations')
launch = [e for e in man if e.get('launch')]
BUDGET = json.load(open(R('release/audio_budget.json')))
AUDIO = [os.path.join(d, f) for d, _, fs in os.walk(R('PoopMachine')) for f in fs if f.lower().endswith(('.wav', '.m4a', '.mp3', '.caf', '.aiff', '.aac'))]
VOICE_FILES = [a for a in AUDIO if os.sep + 'VoiceLibrary' + os.sep in a]
RESERVED = sum(r['count'] for r in BUDGET['reserved'])
check(BUDGET['total_cap'] == 500, 'shared audio cap is 500 (owner, 6 Dec 2026 15:35)')
CAP = BUDGET['total_cap']
check(len(AUDIO) + RESERVED <= CAP, f'bundled audio {len(AUDIO)} + reserved {RESERVED} exceeds {CAP}')
check(0 < len(launch) <= CAP - (len(AUDIO) - len(VOICE_FILES)) - RESERVED, f'voice launch set {len(launch)} exceeds its share of the {CAP} cap')
check(len(AUDIO) - len(VOICE_FILES) + RESERVED + len(launch) <= CAP, f'bundled + reserved + planned voice exceeds {CAP}')
check(all(any(e['key'] == 'teach.word.' + w for e in man) for w in BUDGET['launch_words']), 'a frozen launch word is missing from the manifest')
check(len([e for e in launch if e['category'] == 'route invitation']) == 89, 'every game must keep its invitation in the launch set')
check(all(f.endswith(('.m4a',)) for f in VOICE_FILES), 'voice recordings must go through the ingest (AAC .m4a)')
import hashlib
KM = json.load(open(R('audio/review/oopsy-cc0-kenney/manifest.json')))
KSHA = {a['file']: a['sha256'] for a in KM['assets']}
check(KM['license'] == 'CC0-1.0' and os.path.exists(R('audio/review/oopsy-cc0-kenney/LICENSE.txt')), 'CC0 provenance missing')
FXP = json.load(open(R('release/effects_provenance.json')))['files'] if os.path.exists(R('release/effects_provenance.json')) else {}
for f in os.listdir(R('PoopMachine/Audio/OopsyEffects')):
    h = hashlib.sha256(open(R('PoopMachine/Audio/OopsyEffects/' + f), 'rb').read()).hexdigest()
    check(KSHA.get(f) == h or FXP.get(f, {}).get('sha256') == h, f'effect {f} has no matching provenance (CC0 manifest or release/effects_provenance.json)')
    check(f in BUDGET['effects']['bundled'] or f in BUDGET['effects'].get('planned', {}), f'effect {f} bundled without a recorded role')
    check(FXP.get(f, {}).get('licence') or KSHA.get(f), f'effect {f} has no licence evidence')
# Game-specific effects: the Swift names, the production sheet and the budget plan agree; reused clips exist.
import csv as _csv
WKS = read('PoopMachine/Wonderverse/Kit/WonderKit.swift')
cases = re.search(r'enum SampleFX: String, CaseIterable \{(.*?)var file', WKS, re.S).group(1)
names = set()
for part in re.sub(r'//[^\n]*', '', cases).replace('case ', ',').replace('\n', ',').split(','):
    m = re.match(r'\s*(\w+)(?:\s*=\s*"(\w+)")?', part)
    if m and m.group(1): names.add(m.group(2) or m.group(1))
names -= {'quack', 'bloop'}
sheet = {r['filename'][len('oopsy_fx_'):].rsplit('.', 1)[0] for r in _csv.DictReader(open(R('art/handoff/effects_batch_30.csv'), encoding='utf-8'))}
check(names == sheet and len(sheet) <= 41 + 3, f'SampleFX names and the effects sheet differ: {sorted(names ^ sheet)}')
check({f'oopsy_fx_{n}.wav' for n in sheet} == set(BUDGET['effects'].get('planned', {})), 'effects plan in the budget is out of date')
check(not re.search(r'case \.roar: return \.', WKS), 'a roar clip must never replace lions or tigers')
check(sum(r['count'] for r in BUDGET['reserved']) >= len(sheet) - sum(1 for n in sheet if os.path.exists(R(f'PoopMachine/Audio/OopsyEffects/oopsy_fx_{n}.wav'))), 'not enough budget reserved for the remaining effects')
for f in BUDGET['effects']['reused_existing']: check(os.path.exists(R('PoopMachine/Audio/OopsyPreview/' + f)), f'reused clip {f} missing')
check('Sfx.fx(.eggHatch)' in read('PoopMachine/Wonderverse/Kit/Playground.swift') and 'Sfx.fx(.eggTap)' in read('PoopMachine/Wonderverse/Kit/Playground.swift'), 'egg effects not wired')
check('SampleFX.animal(a)' in read('PoopMachine/Audio/SoundEngine.swift'), 'animal recordings not routed')
check('AVAudioConverter' in read('PoopMachine/Audio/SoundEngine.swift'), 'sample loader cannot convert 24 kHz clips')
WK = read('PoopMachine/Wonderverse/Kit/WonderKit.swift')
for n in re.findall(r'static let \w+ = "(oopsy_cc0_\w+)"', WK):
    check(os.path.exists(R(f'PoopMachine/Audio/OopsyEffects/{n}.wav')), f'effect {n} referenced but not bundled')
check('Sfx.place()' in read('PoopMachine/Wonderverse/Kit/Playground.swift'), 'placement effect not wired')
check('testBundledEffectsDecodeInTheEngineFormat' in read('PoopMachineTests/MascotAndVoiceLibraryTests.swift'), 'native effect playback test missing')
check(len({(e['launch_voice'], e['text']) for e in launch}) == len(launch), 'duplicate launch recordings (reuse shared prompts)')
check(all(e.get('launch_voice') in ('teacher', 'mascot') for e in launch), 'launch voice must be teacher or mascot')
check(all(e['status'] != 'approved' or e.get('launch') for e in man), 'a recording outside the launch set is approved')
check(all(e.get('launch_voice') and e.get('planned_file') for e in man), 'every line needs a planned file and launch voice (device speech covers the rest)')
check(os.path.exists(R('art/handoff/launch_recording_plan.csv')), 'launch plan missing')
ING = read('scripts/ingest_voice_recordings.py')
check('urllib' not in ING and 'requests' not in ING and 'http' not in ING, 'ingest must stay offline')
VL = read('PoopMachine/Audio/VoiceLibrary.swift')
check(not re.search(r'URLSession|https?://|AVAudioRecorder', VL), 'network or recording in the voice library')
check('e.status == "approved", let f = e.file, !f.isEmpty, let l = e.licence, !l.isEmpty, exists(f)' in VL, 'recording rule weakened')
check('FunnyVoice.shared.stop(); Phonics.shared.stop(); stop()' in VL and 'RouteAudio.noteSpeech()' in VL, 'recordings can overlap other speech')
check('VoiceLibrary.shared.stop()' in RA and 'VoiceLibrary.shared.isPlaying' in RA, 'RouteAudio does not stop/count recordings')
check('VoiceLibrary.shared.isPlaying' in read('PoopMachine/Wonderverse/Oopsy/OopsyMusic.swift'), 'music does not duck under recordings')
PH = read('PoopMachine/Wonderverse/Kit/Phonics.swift')
check('playTeacherLineIfRecorded' in PH, 'teaching lines cannot use recordings')
seq = PH[PH.index('private func next('):PH.index('private func speakStep')]
check(seq.count('playLineIfRecorded') == 3 and 'case .sound' in seq and 'VoiceLibrary' not in seq[seq.index('case .sound'):], 'ABC sequence: names/words may be recorded, sounds must stay device IPA')
for f in ['func letterWord', 'func word(', 'func blend', 'func speak(_ parts']:
    body = PH[PH.index(f):PH.index('\n    }', PH.index(f))]
    check('play(' in body and 'synth.speak' not in body, f'{f} bypasses the ordered recording/IPA sequence')
check('u === self.pending' in PH and 'p === self.player' in read('PoopMachine/Audio/VoiceLibrary.swift'), 'sequence could be continued by a stale callback')
MS = read('PoopMachine/Wonderverse/Premium/MascotStates.swift')
states = re.search(r'enum MascotState: String, CaseIterable \{\s*case ([^\n]+)', MS).group(1).replace(' ', '').split(',')
check(len(states) == 14, f'mascot states {states}')
for fr in set(re.findall(r'"(onb_oopsy_\w+)"', MS)):
    check(os.path.exists(R(f'PoopMachine/Art/Onboarding/{fr}.png')), f'mascot frame {fr} not bundled')
kit = read('PoopMachine/Wonderverse/Kit/PlayHelpers.swift')
for ev in ['correct', 'retry', 'tripComplete', 'roundComplete', 'madeSomething']:
    check(f'MascotEvent.{ev}.post()' in kit, f'kits do not report {ev}')
check('MascotEvent.funMoment.post()' in RA and 'MascotEvent.enterGame.post()' in RA, 'route audio does not report moments')
check('.overlay { MascotCompanion() }' in read('PoopMachine/Wonderverse/Library/GamePlayerView.swift'), 'no companion in games')
FVs = read('PoopMachine/Wonderverse/Learning/FeedbackVoice.swift'); KIT = read('PoopMachine/Wonderverse/Kit/PlayHelpers.swift')
fkeys = re.findall(r'"(feedback\.\w+\.\d+)"', FVs)
check(len(fkeys) == len(set(fkeys)) and 20 <= len(fkeys) <= 30, f'feedback phrases: {len(fkeys)} (20-30, unique keys)')
check(all(any(e['key'] == k for e in man) for k in fkeys), 'a feedback phrase is missing from the manifest')
# each list only from its own event (no false success), and always in order with the game's own line
corr = KIT[KIT.index('case .correct'):KIT.index('case .tryAgain')]
retr = KIT[KIT.index('case .tryAgain'):KIT.index('case .ignored')]
check('FeedbackVoice.correctLine' in corr and 'FeedbackVoice' not in retr.replace('FeedbackVoice.pick(FeedbackVoice.retry)', ''), 'win lines must only follow right answers; retries only wrong ones')
check(KIT.count('FeedbackVoice.correctLine') == 1 and KIT.count('FeedbackVoice.retry') == 1 and KIT.count('FeedbackVoice.trip') == 1
      and KIT.count('FeedbackVoice.stepDone') == 1 and KIT.count('FeedbackVoice.made') == 1, 'each feedback list is used from exactly one event')
check(all(l in KIT for l in ['Phonics.shared.play([.line(praise(k)), .line(FeedbackVoice.correctLine', 'Phonics.shared.play([.line(cheer), .line(line)])',
                             'Phonics.shared.play([.line(cheer), .line(full)])', 'Phonics.shared.play([.line(doneLine), .line(RouteAudio.shared.takeReaction() ?? FeedbackVoice.pick(FeedbackVoice.made))])']),
      'feedback must play in one ordered sequence with the game line (no overlap)')
LEG = ''.join(read(f) for f in ['PoopMachine/Games/LearningGames.swift', 'PoopMachine/Games/AdvancedLearningGames.swift'])
check(LEG.count('FeedbackVoice.legacyWin(') == 5 and LEG.count('legacyWin("All sorted! Great job!", finished: true)') == 1, 'original learning games: wins only at their 5 success moments')
check('FunnyVoice.shared.stop()' in FVs and 'holdChatter' in FVs, 'legacy cheers could overlap the silly voice')
check(not re.search(r"wrong|bad|no!|incorrect|fail", ' '.join(t for _, t in re.findall(r'\("(feedback\.retry\.\d+)", "([^"]+)"\)', FVs)), re.I), 'retries must never shame')
check('.allowsHitTesting(false)' in MS and 'min(s.duration, Phase5Polish.oopsyMaxLength)' in MS and 'guard Self.allows(now: now, last: lastShown)' in MS, 'companion could block touches, stay longer than 800 ms or show more than once every 8 s')
for t in ['testRecordingOnlyWhenApprovedLicensedAndBundled', 'testManifestCoversEveryRouteLine', 'testEveryStateHasABundledFrameAndIsBrief', 'testReduceMotionMeansStill']:
    check(t in read('PoopMachineTests/MascotAndVoiceLibraryTests.swift'), f'test {t} missing')
if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    print(f'Voice library: {len(man)} lines, {len(launch)} launch recordings planned, {sum(e["status"] == "approved" for e in man)} recordings; mascot {len(states)} states; {len(FAILS)} fails')

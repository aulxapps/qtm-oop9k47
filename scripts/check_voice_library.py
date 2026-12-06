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
VL = read('PoopMachine/Audio/VoiceLibrary.swift')
check(not re.search(r'URLSession|https?://|AVAudioRecorder', VL), 'network or recording in the voice library')
check('e.status == "approved", let f = e.file, !f.isEmpty, let l = e.licence, !l.isEmpty, exists(f)' in VL, 'recording rule weakened')
check('FunnyVoice.shared.stop(); Phonics.shared.stop(); stop()' in VL and 'RouteAudio.noteSpeech()' in VL, 'recordings can overlap other speech')
check('VoiceLibrary.shared.stop()' in RA and 'VoiceLibrary.shared.isPlaying' in RA, 'RouteAudio does not stop/count recordings')
check('VoiceLibrary.shared.isPlaying' in read('PoopMachine/Wonderverse/Oopsy/OopsyMusic.swift'), 'music does not duck under recordings')
check('playTeacherLineIfRecorded' in read('PoopMachine/Wonderverse/Kit/Phonics.swift'), 'teaching lines cannot use recordings')
MS = read('PoopMachine/Wonderverse/Premium/MascotStates.swift')
states = re.search(r'enum MascotState: String, CaseIterable \{\s*case ([^\n]+)', MS).group(1).replace(' ', '').split(',')
check(len(states) == 12, f'mascot states {states}')
for fr in set(re.findall(r'"(onb_oopsy_\w+)"', MS)):
    check(os.path.exists(R(f'PoopMachine/Art/Onboarding/{fr}.png')), f'mascot frame {fr} not bundled')
kit = read('PoopMachine/Wonderverse/Kit/PlayHelpers.swift')
for ev in ['correct', 'retry', 'tripComplete', 'roundComplete', 'madeSomething']:
    check(f'MascotEvent.{ev}.post()' in kit, f'kits do not report {ev}')
check('MascotEvent.funMoment.post()' in RA and 'MascotEvent.enterGame.post()' in RA, 'route audio does not report moments')
check('.overlay { MascotCompanion() }' in read('PoopMachine/Wonderverse/Library/GamePlayerView.swift'), 'no companion in games')
check('.allowsHitTesting(false)' in MS and 'min(s.duration, 2.4)' in MS, 'companion could block touches or stay too long')
for t in ['testRecordingOnlyWhenApprovedLicensedAndBundled', 'testManifestCoversEveryRouteLine', 'testEveryStateHasABundledFrameAndIsBrief', 'testReduceMotionMeansStill']:
    check(t in read('PoopMachineTests/MascotAndVoiceLibraryTests.swift'), f'test {t} missing')
if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    print(f'Voice library: {len(man)} lines, {sum(e["status"] == "approved" for e in man)} recordings; mascot {len(states)} states; {len(FAILS)} fails')

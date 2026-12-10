#!/usr/bin/env python3
"""Route audio coverage for all 89 OOPSY routes (static, from source). For every catalogue route it records:
- a spoken trigger: the game's own speech call sites / kit lines (welcomeLine, promptLine, doneLine, line(for:)) and the
  route-specific RouteAudio invitation;
- a meaningful effect trigger: the game's OWN sound call sites (Sfx / play(.x) / SoundEngine) or a `routeSound` override
  that the shared Choice/Quiz/Steps kit plays at the game's main action;
- rare spoken reactions (where present) and that each is guarded by a real gameplay moment, not a bare tap;
- the shared mute / cleanup path (GamePlayerView enter/leave/pause, parent switches) and test coverage; native = pending.
Fails on: a missing or extra route ID, a route without its own effect or spoken trigger, a reaction hook without lines
(or lines without a hook), an unguarded react(), duplicate or long invitations, repeated reaction lines, a routeSound
override in a scene the kits never play it for, and missing lifecycle / no-overlap wiring.
Writes art/handoff/route_audio_manifest.json and docs/ROUTE_AUDIO.md. Usage: python3 scripts/check_route_audio.py"""
import os, re, json, glob, runpy, io, contextlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
with contextlib.redirect_stdout(io.StringIO()): INV = runpy.run_path(R('scripts/inventory.py'))
SRC = {f: open(f, encoding='utf-8').read() for f in glob.glob(R('PoopMachine/**/*.swift'), recursive=True)}
FAILS = []
def fail(m): FAILS.append('route audio: ' + m)
def read(p): return open(R(p), encoding='utf-8').read()

def class_body(cls):
    for f, s in SRC.items():
        m = re.search(r'\n(?:final )?class ' + cls + r'\b', s)
        if m:
            n = re.search(r'\n(?:final )?class \w+', s[m.end():]); return s[m.start(): m.end() + (n.start() if n else len(s))], f
    return '', None
def bases(cls):
    out, seen = [], {cls}
    while True:
        body, _ = class_body(cls)
        m = re.search(r'class \w+\s*:\s*(\w+)', body.split('\n', 2)[1] if body.count('\n') > 1 else body)
        b = m.group(1) if m else None
        if not b or b in seen: return out
        out.append(b); seen.add(b); cls = b

RA = read('PoopMachine/Wonderverse/Kit/RouteAudio.swift')
LINES = {}
for m in re.finditer(r'"(\w+)": Lines\(invite: "([^"]*)", reactions: \[([^\]]*)\]\)', RA):
    if m.group(1) in LINES: fail(f'{m.group(1)} has two entries')
    LINES[m.group(1)] = (m.group(2), re.findall(r'"([^"]*)"', m.group(3)))

routes = [('premium', r['id'], r['title'], r['world'], r['scene']) for r in INV['rows']] + \
         [('original', g['id'], g['title'], g['world'], g['cls']) for g in INV['legacy']]
ids = [r[1] for r in routes]
if len(ids) != 89 or len(set(ids)) != 89: fail(f'catalogue has {len(set(ids))} unique routes, expected 89')
if set(LINES) != set(ids):
    fail(f'RouteAudio.lines missing {sorted(set(ids) - set(LINES))}, extra {sorted(set(LINES) - set(ids))}')
invites = [v[0] for v in LINES.values()]
for i, (inv, reacts) in LINES.items():
    if not inv or len(inv.split()) > 10: fail(f'{i}: invitation empty or longer than 10 words')
    if len(set(reacts)) != len(reacts) or inv in reacts: fail(f'{i}: repeated line')
    if any(len(x.split()) > 8 for x in reacts): fail(f'{i}: reaction longer than 8 words')
dups = {x for x in invites if invites.count(x) > 1}
if dups: fail(f'shared invitations {sorted(dups)}')

SPEECH = r'Phonics\.shared\.\w+\(|FunnyVoice\.shared\.(?:say|teach)\(|Sfx\.say\(|\bshout\(|LearningNarrator\.shared\.\w+\(|\bteachThenAsk\(|\bsay\('
KITLINES = r'override var (?:welcomeLine|promptLine|doneLine|tripLine)\b|override func line\(for'
EFFECT = r'Sfx\.(?!say\b)\w+\(|(?<!WorldFX\.)\bplay\(\.\w+|SoundEngine\.shared\.play|\bSfx\.chime\('
KIT_PLAYS = {'ChoiceGameScene', 'QuizGameScene', 'StepsGameScene'}
helpers = read('PoopMachine/Wonderverse/Kit/PlayHelpers.swift')
if 'routeSound.play()                                       // the game\'s own sound with the shared chime' not in helpers or 'if item == nil { routeSound.play() }' not in helpers:
    fail('the Choice/Steps kits no longer play the game\'s routeSound')
if not re.search(r'var routeSound: RouteSound \{ \.none \}', read('PoopMachine/Wonderverse/Kit/Playground.swift')):
    fail('PlaygroundScene.routeSound default missing')
QUIZ_OK = 'class QuizGameScene: ChoiceGameScene' in ''.join(SRC.values())

# the Choice/Quiz kit speaks the game's reaction at a finished trip and the Steps kit at a finished make, in place of
# the generic cheer (one sequence, so it never overlaps the kit's own speech)
KIT_TAKES = ('celebration = RouteAudio.shared.takeReaction() ?? FeedbackVoice.pick(FeedbackVoice.trip)' in helpers and
             '.line(RouteAudio.shared.takeReaction() ?? FeedbackVoice.pick(FeedbackVoice.made))' in helpers)
# the shared bases: after a run of 12 touches, once the child pauses 2.5 s, RouteAudio may say a rare reaction
QUIET_MINI = 'if reactsOnQuietPlay, playsSinceLine >= 12, time - lastTouchTime > 2.5 { playsSinceLine = 0; RouteAudio.shared.react() }' in read('PoopMachine/Engine/MiniGame.swift')
QUIET_PLAY = 'if reactsOnQuietPlay, playsSinceLine >= 12, CACurrentMediaTime() - lastPlayAt > 2.5 { playsSinceLine = 0; RouteAudio.shared.react() }' in read('PoopMachine/Wonderverse/Kit/Playground.swift')
GUARD = re.compile(r'SinceLine >= \d+|play\(\.tada\)|winner = |play\(\.pop\(4\)\)')   # a counted run of play, a completion fanfare, a result, a burst
manifest, changed = [], []
for group, gid, title, world, cls in routes:
    body, f = class_body(cls)
    if not body: fail(f'{gid}: scene class {cls} not found'); continue
    chain = bases(cls)
    rel = os.path.relpath(f, ROOT)
    own_speech = len(re.findall(SPEECH, body))
    kit_lines = re.findall(r'override (?:var|func) (welcomeLine|promptLine|doneLine|tripLine|line)\b', body)
    own_fx = re.findall(EFFECT, body)
    rs = re.search(r'override var routeSound: RouteSound \{ \.(\w+) \}', body)
    if rs:
        if not (set(chain) & KIT_PLAYS) or (('QuizGameScene' in chain) and not QUIZ_OK): fail(f'{gid}: routeSound override in a scene the kits never play')
        if rs.group(1) == 'none': fail(f'{gid}: routeSound override is .none')
        changed.append(gid)
    effect = (f'routeSound .{rs.group(1)} (kit plays it at the main action)' if rs else '') + \
             ((' + ' if rs else '') + f'{len(own_fx)} own sound call sites' if own_fx else '')
    if not effect: fail(f'{gid}: no game-specific sound effect trigger ({cls})')
    react_sites = [m.start() for m in re.finditer(r'RouteAudio\.shared\.react\(\)', body)]
    inv, reacts = LINES.get(gid, ('', []))
    if react_sites and not reacts: fail(f'{gid}: calls react() but has no reaction lines')
    kit_hook = bool(set(chain) & {'ChoiceGameScene', 'StepsGameScene'}) and KIT_TAKES
    off = 'override var reactsOnQuietPlay: Bool { false }' in body
    base_hook = not kit_hook and not off and (('MiniGame' in chain and QUIET_MINI) or ('PlaygroundScene' in chain and QUIET_PLAY))
    if reacts and not react_sites and not kit_hook and not base_hook: fail(f'{gid}: has reaction lines but no react() hook in {cls}')
    if react_sites and base_hook: fail(f'{gid}: reacts at its own moments but leaves the quiet-play reaction on (lines could double up)')
    for p in react_sites:
        ctx = body[max(0, body.rfind('\n', 0, max(0, p - 400))): body.find('\n', p)]
        tail = '\n'.join(ctx.split('\n')[-4:])
        if not GUARD.search(tail): fail(f'{gid}: react() is not tied to a counted gameplay moment')
        fn = body[:p].rfind('func ')
        if re.match(r'func touch(?:es)?Began', body[fn:fn + 20]) and not re.search(r'play\(\.tada\)|play\(\.pop\(4\)\)', tail):
            fail(f'{gid}: react() on a bare touch-down')
    if react_sites: changed.append(gid)
    spoken = ([f'{own_speech} own speech call sites'] if own_speech else []) + ([f'kit lines: {", ".join(sorted(set(kit_lines)))}'] if kit_lines else []) + [f'invitation: "{inv}"']
    manifest.append(dict(route_id=gid, group=group, title=title, world=world, scene=cls, source=rel,
                         spoken_trigger='; '.join(spoken), game_own_speech=bool(own_speech or kit_lines),
                         effect_trigger=effect, reactions=reacts, reaction_hooks=len(react_sites),
                         mute_cleanup='GamePlayerView: RouteAudio.enter/leave/setPaused (exit, sheets, background, rest time); Sound+Voice switches; FunnyVoice/Phonics/LearningNarrator stop',
                         tests='RouteAudioTests (89 IDs, unique invites, rules, hand-over); scripts/check_route_audio.py',
                         native='pending (not run: no Mac/simulator; device TTS)'))

# shared lifecycle + no-overlap wiring
gpv = read('PoopMachine/Wonderverse/Library/GamePlayerView.swift')
for need, why in [(r'RouteAudio\.shared\.enter\(entry\.id, name: entry\.spokenName, paused: paused\)', 'enter speaks the name itself, with the real pause state'),
                  (r'onDisappear \{ if RouteAudio\.shared\.leave\(entry\.id\) \{ OopsyMusic\.shared\.leave\(\); LearningNarrator\.shared\.stop\(\) \} \}', 'leave scoped to this route (a late onDisappear must not end the next game)'),
                  (r'onChange\(of: paused\)[^\n]*RouteAudio\.shared\.setPaused\(p\)', 'pause/background'),
                  (r'accessibilityAction\(named: "Hear what to do"\) \{ RouteAudio\.shared\.replay\(\) \}', 'replay action')]:
    if not re.search(need, gpv): fail(f'GamePlayerView: {why} wiring missing')
if 'RouteAudio.noteSpeech()' not in read('PoopMachine/Audio/FunnyVoice.swift') or 'func stop()' not in read('PoopMachine/Audio/FunnyVoice.swift'): fail('FunnyVoice hooks missing')
if 'RouteAudio.noteSpeech()' not in read('PoopMachine/Wonderverse/Kit/Phonics.swift'): fail('Phonics hook missing')
ln = read('PoopMachine/Wonderverse/Learning/LearningNarrator.swift')
if ln.count('synth.speak(') != ln.count('RouteAudio.noteSpeech(); synth.speak('): fail('a LearningNarrator line bypasses noteSpeech')
for need in ['startsSinceEntry == 0', '!speaking', 'count < maxReactions', 'now - lastReaction >= reactionGap', 'now - lastSpeech >= quietAfterSpeech',
             'AppSettings.soundEnabled && AppSettings.voiceEnabled', 'if p { pending?.cancel()', 'handsOver(now: now', '!emitting && now < ownLineUntil']:
    if need not in RA: fail(f'RouteAudio rule missing: {need}')
# lifecycle order (audit 2026-12-06): leftovers are stopped BEFORE the name, never after it; a stale leave is ignored;
# a line that did not start never cuts a game's line; RouteAudio lines hold off the engine's tap chatter
enter = RA[RA.find('func enter('): RA.find('func leave(')]
if not re.search(r'stopVoices\(\)[\s\S]*FunnyVoice\.shared\.teach\(name\)[\s\S]*baseline = Self\.speechStarts', enter) or 'leave()' in enter:
    fail('enter must stop leftovers, then speak the name, then take the baseline (never stop after the name)')
if 'guard Self.shouldLeave(current: route, leaving: id)' not in RA: fail('leave is not scoped to its own route')
if 'if speechStarts > before { ownLineUntil' not in RA: fail('a RouteAudio line that never started can still cut a game line')
if 'FunnyVoice.shared.line(' not in RA or 'func line(' not in read('PoopMachine/Audio/FunnyVoice.swift'): fail('RouteAudio lines are not protected from tap chatter')
if 'teach(entry.spokenName)' in gpv: fail('GamePlayerView speaks the name outside RouteAudio.enter')
if RA.count('Self.speakOwn(') != 3 or RA.count('FunnyVoice.shared.line(') != 1: fail('a RouteAudio line bypasses speakOwn (hand-over)')
gap = re.search(r'reactionGap: TimeInterval = (\d+)', RA); cap = re.search(r'maxReactions = (\d+)', RA)
if not gap or int(gap.group(1)) < 15 or not cap or int(cap.group(1)) > 4: fail('reaction cooldown/cap relaxed')
if 'AVAudioRecorder' in ''.join(SRC.values()) or re.search(r'URLSession|https?://', RA): fail('recording or network in route audio')
tests = read('PoopMachineTests/RouteAudioTests.swift') if os.path.exists(R('PoopMachineTests/RouteAudioTests.swift')) else ''
for t in ['testEveryRouteHasItsOwnInvitation', 'testInvitationNeverOverlapsAGamesOwnLine', 'testReactionsAreRareAndNeverOverlap', 'testAGameLineThatStartsLateCutsTheRouteLine', 'testALateExitNeverEndsTheNextGame', 'testRouteLinesHoldOffChatterForTheirLength']:
    if t not in tests: fail(f'unit test {t} missing')

changed = sorted(set(changed))
os.makedirs(R('art/handoff'), exist_ok=True)
json.dump(dict(routes=len(manifest), with_spoken_trigger=sum(bool(m['spoken_trigger']) for m in manifest),
               with_effect_trigger=sum(bool(m['effect_trigger']) for m in manifest), with_reactions=sum(bool(m['reactions']) for m in manifest),
               native_status='pending', items=manifest), open(R('art/handoff/route_audio_manifest.json'), 'w'), indent=1)
md = ['# Route audio (all 89 routes)', '', 'Generated by `scripts/check_route_audio.py` from source. **Static only — nothing here was heard on a device** (native QA pending).',
      'All audio is offline: device speech (AVSpeechSynthesizer) and in-app synthesised effects. No clips, network, recording or paid APIs.', '',
      '## Shared lifecycle (`PoopMachine/Wonderverse/Kit/RouteAudio.swift`)', '',
      '- **Invitation:** one short game-specific line, 3.2 s after the game\'s name, only if the game has not started speaking itself and no voice is talking. Learning games keep their own teaching prompts, which always win.',
      '- **Hand-over:** if a game\'s own line starts while the invitation may still be playing, the invitation is cut, so the two never overlap.',
      '- **Reactions:** rare game-specific lines at real moments (a balloon bursting, every friend found, a tune finished). At most 4 a visit, 18 s apart, never within 3 s of another line, never while any voice speaks, never on a bare tap.',
      '- **Replay:** the VoiceOver action "Hear what to do" repeats the invitation (0.8 s guard).',
      '- **Clean-up:** leaving, pausing, sheets, rest time and backgrounding cancel what is scheduled and stop the device voices. Parent Sound and Voice switches are respected; music stays under OopsyMusic\'s own switch.', '',
      f'- Routes: **{len(manifest)}**; spoken trigger: **{sum(bool(m["spoken_trigger"]) for m in manifest)}/89**; own effect trigger: **{sum(bool(m["effect_trigger"]) for m in manifest)}/89**; with reactions: {sum(bool(m["reactions"]) for m in manifest)}',
      f'- Changed in this pass: {len(changed)} games ({", ".join(changed)})', '',
      '| Route | Group | Spoken trigger | Effect trigger | Reactions | Native |', '|---|---|---|---|---|---|']
md += [f'| `{m["route_id"]}` | {m["group"]} | {m["spoken_trigger"]} | {m["effect_trigger"]} | {len(m["reactions"])} | pending |' for m in manifest]
open(R('docs/ROUTE_AUDIO.md'), 'w').write('\n'.join(md) + '\n')
import csv
with open(R('docs/native-qa/route_audio_checklist.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['route_id', 'group', 'title', 'expect_spoken', 'expect_effect', 'expect_reaction', 'checks', 'native_status', 'commit_sha', 'device_os', 'evidence', 'issue'])
    for m in manifest:
        w.writerow([m['route_id'], m['group'], m['title'], m['spoken_trigger'], m['effect_trigger'],
                    ('after real play only, at most 4 per visit, 18 s apart: ' + ' / '.join(m['reactions'])) if m['reactions'] else 'none (game teaches or reacts in its own words)',
                    'Name then invitation (or the game\'s own prompt, never both at once); main action makes its own sound; '
                    'rapid taps give no extra speech; VoiceOver "Hear what to do" repeats the invitation; Voice off = no speech, Sound off = silent; '
                    'leave mid-sentence, open a sheet, background the app: all speech stops and nothing plays later; music/piano notes never talked over',
                    'NOT RUN', '', '', '', ''])

if __name__ == '__main__':
    for x in FAILS: print('FAIL', x)
    print(f'Route audio: {len(manifest)} routes, {sum(bool(m["effect_trigger"]) for m in manifest)} with own effect, {sum(bool(m["reactions"]) for m in manifest)} with reactions, {len(changed)} changed; {len(FAILS)} fails')

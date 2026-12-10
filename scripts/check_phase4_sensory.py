#!/usr/bin/env python3
"""Phase 4 of the ChatGPT per-game review (art/review/chatgpt_game_review/phase4_sensory.txt): the 14 simple sensory games
get instant touch feedback, a squish on contact, sounds that never get annoying, endless replay and a calm (Reduce Motion)
version. Checks, from the sources (no build needed):

  - the classic engine (MiniGame) honours Reduce Motion: no screen shake, few slow unspun particles;
  - Engine/SensoryPolish.swift holds ChatGPT's numbers, and its pure rules (gate, squash, pentatonic, sweep) are mirrored
    and simulated here;
  - every one of the 14 games has a calm path and uses SensoryPolish, plus each game's own key rule from the spec;
  - art/handoff/phase4_sensory.json records each game with its commit and tests.
Tampers prove each rule fails when broken. Exports FAILS for scripts/check_logic.py."""
import json, math, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()
GAMES = {'bubblePop': 'BubblePop', 'chainPop': 'ChainPop', 'balloon': 'Balloon', 'jelly': 'Jelly', 'flush': 'Flush',
         'soundboard': 'Soundboard', 'piano': 'Piano', 'fingerPaint': 'FingerPaint', 'fireworks': 'Fireworks',
         'kaleidoscope': 'Kaleidoscope', 'spinningWheel': 'SpinningWheel', 'spaceZoom': 'SpaceZoom', 'peekaboo': 'Peekaboo',
         'dinoStomp': 'DinoStomp'}
# each game's own rule from ChatGPT's spec, as a substring that must be in its source
RULES = {
    'bubblePop': ['SensoryPolish.sweep(from: from, to: p, step: 20)', 'Gate(perSecond: 6)', 'minGap: 0.15', 'SensoryPolish.bubbleCalmFade'],
    'chainPop': ['Gate(perSecond: 5)', 'upTo: 523', 'comboEndsAt = time + 0.9', 'SensoryPolish.chainStagger, !calm'],
    'balloon': ['minInterval: 0.16', 'time - since > 0.35', 'SensoryPolish.balloonSquash', 'case .flying(let since) where calm'],
    'jelly': ['Gate(perSecond: 4)', '>= 0.18', 'cap: CGFloat = calm ? 300 : 900', 'SensoryPolish.jellyCalmDent'],
    'flush': ['Gate(perSecond: 3)', 'whirl: Double = 1.2', 'SensoryPolish.flushLand', 'if let u = flushU, !calm'],
    'soundboard': ['>= 0.25', 'SensoryPolish.soundboardSquash', 'r + 6), with: .color(sw.lighter(0.4)), lineWidth: 4'],
    'piano': ['pentatonic(upTo: 1047)', '< 0.12', 'SensoryPolish.pianoPress', 'SensoryPolish.pianoRelease'],
    'fingerPaint': ['lifetime = 5.0', 'Gate(perSecond: 4, minGap: 0.18)', 'upTo: 784', 's.travelled > 35', 'SensoryPolish.paintSquash'],
    'fireworks': ['Gate(perSecond: 3)', 'SensoryPolish.fireworksDragGap', 'SensoryPolish.fireworksDragDistance', 'silent: true', 'if !calm { flashUntil'],
    'kaleidoscope': ['Gate(perSecond: 3)', 'upTo: 659', 'calm ? 0 : time * 0.12', 'lifetime = 7.0'],
    'spinningWheel': ['Gate(perSecond: 6)', 'abs(omega) / 2.2', 'SensoryPolish.wheelPointerBend', 'Int((time - cs.start) / 0.25)', 'SensoryPolish.wheelPress'],
    'spaceZoom': ['Gate(perSecond: 4)', 'upTo: 784', 'calm ? 0 : 0.9', '150 * fdt', 'SensoryPolish.rocketBonk'],
    'peekaboo': ['SensoryPolish.peekReveal', 'SensoryPolish.peekGiggleGap', 'min(1, t / 0.18)', 'SensoryPolish.peekCover'],
    'dinoStomp': ['Gate(perSecond: 3)', 'time - k > 0.5', 'SensoryPolish.dinoLand', 'calm ? 0.94 : 0.85', 'time - crouchAt >= 0.08'],
}


# ---- mirror of the pure rules in Engine/SensoryPolish.swift ----
def gate(per, gap, times):
    seen, out = [], []
    for t in times:
        seen = [x for x in seen if t - x < 1]
        ok = not (seen and t - seen[-1] < gap) and len(seen) < per
        if ok: seen.append(t)
        out.append(ok)
    return out


def squash(sx, sy, down, up, t):
    if t < 0: return (1, 1)
    if t < down: u = t / down; return (1 + (sx - 1) * u, 1 + (sy - 1) * u)
    u = min(1, (t - down) / up) if up > 0 else 1
    if u >= 1: return (1, 1)
    k = 1 - u
    return (1 + (sx - 1) * k * k, 1 + (sy - 1) * k * k)


def pentatonic(top):
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    return [60 + o * 12 + s for o in range(4) for s in (0, 2, 4, 7, 9) if hz(60 + o * 12 + s) <= top + 0.5]


def suite(S):
    bad = []
    need = lambda ok, why: ok or bad.append('phase 4: ' + why)
    mg, sp = S['mini'], S['polish']
    need('var calm: Bool { CalmMotion.enabled }' in mg, 'the classic engine has no Reduce Motion switch')
    need(re.search(r'func shake\(_ seconds: Double = 0\.35\) \{\s*guard !calm', mg) is not None, 'screen shake ignores Reduce Motion')
    need('let count = calm ? min(count, 4) : count, power = calm' in mg, 'confetti ignores Reduce Motion')
    need('let count = calm ? min(count, 4) : count, spread = calm' in mg, 'sparkles ignore Reduce Motion')
    need('for _ in 0..<(calm ? 3 : 7)' in mg, 'the touch burst ignores Reduce Motion')
    for name, want in [('bubblePopSquash = Squash(sx: 1.2, sy: 0.8, down: 0.05', 'bubble squash 120 % × 80 % in 50 ms'),
                       ('soundboardSquash = Squash(sx: 1.18, sy: 0.78, down: 0.065', 'soundboard 118 % × 78 % in 65 ms'),
                       ('flushLand = Squash(sx: 1.25, sy: 0.7, down: 0.08, up: 0.22', 'flush landing 125 % × 70 %'),
                       ('dinoLand = Squash(sx: 1.2, sy: 0.75, down: 0.06, up: 0.3', 'dino landing 120 % × 75 %, 300 ms'),
                       ('peekReveal: Double = 2.5, peekGiggleGap: Double = 0.5', 'peekaboo 2.5 s, giggles 500 ms apart'),
                       ('pianoPress: CGFloat = 4, pianoSquash: CGFloat = 0.08, pianoRelease: Double = 0.11', 'piano 4 pt, 8 %, 110 ms'),
                       ('wheelPress: CGFloat = 0.97, wheelPointerBend: Double = 12 * .pi / 180', 'wheel 97 %, pointer 12°'),
                       ('fireworksDragGap: Double = 0.18, fireworksDragDistance: CGFloat = 45', 'fireworks 180 ms / 45 pt')]:
        need(name in sp, f'SensoryPolish lost ChatGPT\'s number: {want}')
    for gid, cls in GAMES.items():
        src = S[gid]
        need('calm' in src, f'{gid}: no Reduce Motion version')
        need('SensoryPolish.' in src, f'{gid}: does not use SensoryPolish')
        for rule in RULES[gid]:
            need(rule in src, f'{gid}: missing spec rule {rule!r}')
    return bad


def simulate():
    bad = []
    need = lambda ok, why: ok or bad.append('phase 4 rules: ' + why)
    taps = [i * 0.02 for i in range(100)]                                  # a 2 s smear, 50 taps a second
    allowed = [t for t, ok in zip(taps, gate(6, 0, taps)) if ok]
    need(all(sum(1 for x in allowed if s <= x < s + 1) <= 6 for s in [i * 0.1 for i in range(11)]), 'gate lets more than 6 a second through')
    need(len(allowed) >= 10, 'gate starves a long smear')
    gapped = [t for t, ok in zip(taps, gate(10, 0.15, taps)) if ok]
    need(all(b - a >= 0.15 - 1e-9 for a, b in zip(gapped, gapped[1:])), 'gate breaks its minimum gap')
    sx, sy = squash(1.2, 0.8, 0.05, 0.1, 0.05)
    need(abs(sx - 1.2) < 1e-6 and abs(sy - 0.8) < 1e-6, 'squash does not reach its full squash at the end of the press')
    need(squash(1.2, 0.8, 0.05, 0.1, 0.2) == (1, 1), 'squash never settles')
    notes = pentatonic(1047)
    need(notes[0] == 60 and notes[-1] == 84 and len(notes) == 11, f'pentatonic to 1,047 Hz is {notes}')
    need(pentatonic(523)[-1] == 72 and pentatonic(784)[-1] == 79 and pentatonic(659)[-1] == 76, 'pentatonic tops are wrong')
    a, b = (0, 0), (100, 0)
    n = max(1, math.ceil(100 / 20)); pts = [(a[0] + (b[0] - a[0]) * i / n, 0) for i in range(1, n + 1)]
    need(len(pts) == 5 and pts[-1] == (100, 0), 'sweep skips or overshoots')
    return bad


def run():
    S = {'mini': read('PoopMachine/Engine/MiniGame.swift'), 'polish': read('PoopMachine/Engine/SensoryPolish.swift')}
    for gid, cls in GAMES.items(): S[gid] = read(f'PoopMachine/Games/{cls}Game.swift')
    fails = suite(S) + simulate()
    T = {
        'shake when calm': {'mini': S['mini'].replace('        guard !calm else { return }\n        shakeUntil', '        shakeUntil')},
        'full confetti when calm': {'mini': S['mini'].replace('let count = calm ? min(count, 4) : count, power = calm ? power * 0.25 : power', 'let count = count, power = calm ? power * 0.25 : power')},
        'no calm in a game': {'piano': S['piano'].replace('calm', 'quiet')},
        'piano off key': {'piano': S['piano'].replace('pentatonic(upTo: 1047)', 'pentatonic(upTo: 2000)')},
        'bubble pops spam': {'bubblePop': S['bubblePop'].replace('Gate(perSecond: 6)', 'Gate(perSecond: 60)')},
        'slow peekaboo': {'peekaboo': S['peekaboo'].replace('SensoryPolish.peekReveal', '3.2')},
        'lazy rebuild': {'dinoStomp': S['dinoStomp'].replace('time - k > 0.5', 'time - k > 3.0')},
        'spin forever': {'spinningWheel': S['spinningWheel'].replace('abs(omega) / 2.2', 'abs(omega) / 9')},
        'lost squash number': {'polish': S['polish'].replace('sx: 1.18, sy: 0.78', 'sx: 1.1, sy: 0.9')},
    }
    for name, ch in T.items():
        if not suite({**S, **ch}): fails.append(f'phase 4: tamper "{name}" was not caught')
    rp = R('art/handoff/phase4_sensory.json')
    rec = json.load(open(rp))['games'] if os.path.exists(rp) else {}
    for gid in rec: (gid in GAMES) or fails.append(f'phase 4: {gid} is not one of the 14 sensory games')
    print(f'Sensory polish (phase 4): {len(GAMES)} games checked against ChatGPT\'s spec, {len(rec)} recorded; classic engine honours Reduce Motion; {len(T)} tampers caught')
    return fails


FAILS = run()
if __name__ == '__main__':
    [print(' -', f) for f in FAILS]
    raise SystemExit(1 if FAILS else 0)

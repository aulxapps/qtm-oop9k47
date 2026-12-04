"""Shared "choose one" kit (Logic/PlayFrame.swift, Kit/PlayHelpers.swift): pacing mirror, layout for 2–6 choices in
every window shape, and the base scene's behaviour needles. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
FAILS = []
def check(c, m):
    if not c: FAILS.append('choice kit: ' + m)
kit = G.read('PoopMachine/Wonderverse/Kit/PlayHelpers.swift'); pf = G.read('PoopMachine/Wonderverse/Logic/PlayFrame.swift')
check(.4 <= G.WRONG_PAUSE <= 1.2 and 1.2 <= G.CORRECT_PAUSE <= 3 and G.HINT_AFTER == 2, 'pacing out of the calm range')
for needle in ('guard !solved, now >= readyAt else { return .ignored }', 'guard solved, now >= readyAt else { return false }', 'b.width / CGFloat(n) * 0.86 >= 84 ? n : (n + 1) / 2',
               'min(cellW * 0.86, cellH * 0.86, 170)', 'F.band = F.backButton.minY - 10'): check(needle in pf, f'PlayFrame changed without its mirror: {needle}')
for needle in ('pacing.choose(isRight: isRight(k), at: t)', 'guard !moving, pacing.next(at: t) else { return }', 'case .ignored:', 'CalmMotion.enabled', 'override var accessibilityActionNames',
               '"Hear it again"', 'i.object.holder == nil', 'playground?.cancelAllTouches()', 'count: choiceCount, promptShare: promptShare'): check(needle in kit, f'kit missing: {needle}')
choice_kit = kit[kit.index('class ChoiceGameScene'):kit.index('class StepsGameScene')]
check(choice_kit.count('.wait(forDuration') == 1 and '.wait(forDuration: choicesDelay)' in choice_kit, 'pacing must come from the scene clock (only the choices delay may wait)')
p = G.Pacing(); state = {'n': 0}
trips = G.play_choice_rounds(check, 30, lambda: 0, lambda: [1, 2], lambda: state.__setitem__('n', state['n'] + 1) or state['n'] % 5 == 0)
check(trips == 6, 'five rounds make a trip')
sizes = {}
for share in (.4, .5, .6):
    for n in (2, 3, 4, 5, 6): sizes[(n, share)] = G.check_choice_layout(check, [n], share, min_size=72 if n > 4 else 76, min_prompt=70)
print(f'Choice kit: wrong choice pauses {G.WRONG_PAUSE}s (mashing ignored), hint after {G.HINT_AFTER} wrong, right answer waits {G.CORRECT_PAUSE}s; 30 rounds = 6 trips played; '
      f'layout for 2–6 choices × prompt share 0.4/0.5/0.6 in {len(G.windows())} window shapes: smallest choice {min(v[0] for v in sizes.values()):.0f} pt, smallest prompt area {min(v[1] for v in sizes.values()):.0f} pt, '
      f'no overlaps, nothing under the back button or outside the safe area')

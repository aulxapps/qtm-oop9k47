"""Shared "make it / care for it" kit (Logic/StepsGame.swift, StepsGameScene in Kit/PlayHelpers.swift): rules mirror,
layout in every window shape, base scene needles. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
FAILS = []
def check(c, m):
    if not c: FAILS.append('steps kit: ' + m)
kit = G.read('PoopMachine/Wonderverse/Kit/PlayHelpers.swift'); sg = G.read('PoopMachine/Wonderverse/Logic/StepsGame.swift')
check(.3 <= G.REACTION_PAUSE <= 1 and 1.5 <= G.FINISH_PAUSE <= 4, 'pacing out of the calm range')
for needle in ('items.contains(item), !done.contains(item) else { return .ignored }', 'case .tap(let times) = c.kind, now >= readyAt else { return .ignored }', 'guard finished, now >= readyAt else { return false }',
               'min(b.height * 0.36, 150)', 'min(cell * 0.82, trayH * 0.86, 120)', 'min(46, trayH / 2 - 2)'): check(needle in sg, f'StepsGame changed without its mirror: {needle}')
for needle in ('game.carry(word, at: t)', 'game.tap(at: t)', 'guard game.next(at: t) else { return }', 'items.glideHome()', 'target.clear(); if target === heroTarget { give(o) }', '"Press the button"',
               'items.clear(in: playground)'): check(needle in kit, f'kit missing: {needle}')
plans = [[('carry', 'a', ['x', 'y', 'z']), ('tap', 'b', 3), ('carry', 'c', ['x'])], [('tap', 'd', 1), ('carry', 'e', ['p', 'q'])]]
n, steps = G.play_steps(check, plans, rounds=6); mi, mb, mh = G.check_steps_layout(check)
check(G.parse_plans('        [.carry("a", ["x", "y"]), .tap("b", 3)],\n') == [[('carry', 'a', ['x', 'y']), ('tap', 'b', 3)]], 'plan parser')
print(f'Steps kit: {n} rounds / {steps} steps played (carry any order once each, presses paced {G.REACTION_PAUSE}s, round ends after its last step + {G.FINISH_PAUSE}s); '
      f'layout in {len(G.windows())} window shapes: tray things ≥ {mi:.0f} pt, button ≥ {mb:.0f} pt, stage ≥ {mh:.0f} pt high, no overlaps, nothing under the back button or outside the safe area')

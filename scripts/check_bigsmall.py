"""Big and Small World (`bigSmallWorld`): rounds mirrored from Logic/BigSmallGame.swift on the shared choice kit.
Exports FAILS for scripts/check_logic.py."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
FAILS = []
def check(c, m):
    if not c: FAILS.append('bigSmallWorld: ' + m)
src = G.read('PoopMachine/Wonderverse/Logic/BigSmallGame.swift'); scene = G.read('PoopMachine/Wonderverse/Games/BigSmallWorldScene.swift')
THINGS = re.findall(r'"(\w+)"', re.search(r'static let things = \[(.*?)\]', src).group(1))
ROUNDS = [(int(c), a) for c, a in re.findall(r'\.init\(count: (\d), ask: \.(\w+)\)', src)]
SC = {c: [float(x) for x in re.search(rf'{c}: \[([\d., ]+)\]', src).group(1).split(',')] for c in (2, 3)}
def scn(trip, i):
    rng = G.SplitMix(trip * 977 + i + 31); c, ask = ROUNDS[i % len(ROUNDS)]; ranks = rng.shuffled(range(c)); want = 0 if ask in ('big', 'biggest') else c - 1
    return THINGS[(trip + i) % len(THINGS)], ask, ranks, ranks.index(want)
check(len(ROUNDS) == 6 and [c for c, _ in ROUNDS] == sorted(c for c, _ in ROUNDS) and ROUNDS[0] == (2, 'big'), 'six rounds, two sizes before three, starting with "big"')
check({a for c, a in ROUNDS if c == 2} == {'big', 'small'} and {a for c, a in ROUNDS if c == 3} == {'biggest', 'smallest'}, 'two sizes ask big/small, three ask biggest/smallest')
for c, sc in SC.items(): check(len(sc) == c and sc[0] == 1 and all(b / a <= .78 for a, b in zip(sc, sc[1:])), f'{c} sizes must differ plainly: {sc}')
m, have = G.standard(check, 'bigSmallWorld', 'BigSmallWorldScene', 'learn', scene, src, {'cover_bigSmallWorld', 'bigsmall_bg'} | {'obj_' + w for w in THINGS}, ('bigsmall_bg',),
                     G.CHOICE_NEEDLES + ('CharacterNode.available("panda")', 'BigSmallGame.scale(count:'))
check(all('obj_' + w in G.art() for w in THINGS), 'every picture must be approved bundled art')
pos = {2: [0, 0], 3: [0, 0, 0]}
for trip in range(60):
    for i in range(len(ROUNDS)):
        thing, ask, ranks, ans = scn(trip, i); c = ROUNDS[i][0]
        check(sorted(ranks) == list(range(c)) and ranks[ans] == (0 if ask in ('big', 'biggest') else c - 1), f'trip {trip} round {i}: the answer is not the size that is asked for')
        check(scn(trip, i) == (thing, ask, ranks, ans), 'rounds must be repeatable'); pos[c][ans] += 1
        if i: check(scn(trip, i - 1)[0] != thing, 'the same thing twice in a row')
check(all(min(p) >= sum(p) / len(p) * .6 for p in pos.values()), f'the answer sits in one place too often {pos}')
st = {'trip': 0, 'i': 0}
def adv():
    if st['i'] + 1 < len(ROUNDS): st['i'] += 1; return False
    st['i'] = 0; st['trip'] += 1; return True
trips = G.play_choice_rounds(check, 36, lambda: scn(st['trip'], st['i'])[3], lambda: [k for k in range(ROUNDS[st['i']][0]) if k != scn(st['trip'], st['i'])[3]], adv)
check(trips == 6 and st == {'trip': 6, 'i': 0}, 'six rounds make a trip, then a new one starts')
ms, mp = G.check_choice_layout(check, [2, 3], .42)
check(ms * .78 * SC[3][2] >= 28, f'the smallest picture would be too small to see ({ms * .78 * SC[3][2]:.0f} pt)')
print(f'Big and Small World: 60 trips × 6 rounds: the asked size is always the answer, same thing never twice running, answer places spread {pos}; 36 rounds played through the shared pacing '
      f'(pause after wrong, hint after 2, {G.CORRECT_PAUSE}s after right) = 6 trips; all pictures approved art; manifest in step ({len(m)} files, present: {", ".join(have)}); route + developer-only LEARN entry; offline. '
      f'Layout (2 and 3 choices) in {len(G.windows())} window shapes: cards ≥ {ms:.0f} pt, smallest picture ≥ {ms * .78 * SC[3][2]:.0f} pt, prompt area ≥ {mp:.0f} pt')

"""Number Construction (`numberConstruction`) on the shared quiz kit. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
def body(check):
    rounds, ev = G.quiz_game(check, 'numberConstruction', 'NumberConstructionScene', 'learn', 'NumberConstructionGame.swift',
                             {'cover_numberConstruction', 'numcon_bg', 'numcon_digger', 'numcon_block'}, ('numcon_bg', 'numcon_digger', 'numcon_block'))
    for p, ch, a in rounds:
        check(p == ch[a] and 1 <= int(p) <= 6, f'the answer must be the number of blocks shown ({p})'); check(all(c.isdigit() and 1 <= int(c) <= 6 for c in ch), 'choices are numbers 1 to 6')
    check([int(r[0]) for r in rounds[:5]] == [1, 2, 3, 4, 5], 'the first trip counts up from one'); check({r[0] for r in rounds} == set('123456'), 'every number from 1 to 6 is asked')
    # six blocks must fit beside the digger in the narrowest prompt area: side = min(h*0.46, w/8.2, 110); row = 2.2 + 6 sides
    for name, (Wd, Hd, ins) in G.windows().items():
        pr = G.choice_layout(Wd, Hd, ins, 3)['prompt']; w, h = pr[2] - pr[0], pr[3] - pr[1]; side = min(h * .46, w / 8.2, 110)
        check(side * 2.2 + 5.5 * side <= w + .5 and side >= 30, f'{name}: six blocks do not fit in the prompt ({side:.0f} pt each)')
    return ev + '; counts 1–6, six blocks fit beside the digger in every window'
FAILS = G.run('numberConstruction', 'Number Construction', body)

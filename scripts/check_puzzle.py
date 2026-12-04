"""Puzzle Kingdom (`puzzleKingdom`) on the shared quiz kit. Exports FAILS for scripts/check_logic.py."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
def body(check):
    src = G.read('PoopMachine/Wonderverse/Logic/PuzzleGame.swift'); pics = re.findall(r'"(\w+)"', re.search(r'static let pictures = \[(.*?)\]', src).group(1))
    rounds, ev = G.quiz_game(check, 'puzzleKingdom', 'PuzzleKingdomScene', 'learn', 'PuzzleGame.swift', {'cover_puzzleKingdom', 'puzzle_bg'} | {'obj_' + p for p in pics}, ('puzzle_bg',),
                             ('SKTexture(rect:', 'override func celebrate'))
    check(all('obj_' + p in G.art() for p in pics), 'every puzzle picture must be approved bundled art')
    for n, (p, ch, a) in enumerate(rounds):
        check(ch[a] == p, f'round {n}: the right piece must be the missing quarter')
        for c in ch + [p]: pic, q = c.split(' '); check(pic in pics and 0 <= int(q) <= 3, f'round {n}: unknown piece {c}')
        same = [c.split(' ')[0] == p.split(' ')[0] for c in ch]
        check(sum(same) == 1 if n < 5 else all(same), f'round {n}: first trip uses pieces of other pictures, second trip other quarters of the same picture')
    check({r[0].split(' ')[0] for r in rounds[:5]} == set(pics), 'the first trip shows every picture')
    return ev + '; first trip: wrong pieces from other pictures, second trip: other quarters of the same picture; all pictures approved art'
FAILS = G.run('puzzleKingdom', 'Puzzle Kingdom', body)

"""From Seed to Flower (`seedToFlower`) on the shared quiz kit. Exports FAILS for scripts/check_logic.py."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
def body(check):
    src = G.read('PoopMachine/Wonderverse/Logic/SeedGame.swift'); scene = G.read('PoopMachine/Wonderverse/Games/SeedToFlowerScene.swift')
    table = lambda name: dict(re.findall(r'"(\w+)": "([^"]*)"', re.search(rf'static let {name}: \[String: String\] = \[(.*?)\]\n', src, re.S).group(1)))
    objs, arts, questions, answers = table('standIns'), table('arts'), table('questions'), table('answers') if 'static let answers' in src else {}
    rounds, ev = G.quiz_game(check, 'seedToFlower', 'SeedToFlowerScene', 'learn', 'SeedGame.swift', {'cover_seedToFlower', 'seed_bg'} | {'seed_' + k for k in arts} | {'obj_' + k for k in objs} | set(),
                             ('seed_bg',), ('"seed_\\(key)"',))
    used = set()
    for n, (p, ch, a) in enumerate(rounds):
        check(p in questions and questions[p], f'round {n}: no spoken question for {p}'); used |= set(ch) | {p}
        if answers: check(answers.get(p) == ch[a], f'round {n}: the answer to {p} must be {answers.get(p)}, not {ch[a]}')
    check(used <= set(objs) | set(arts), f'pictures without art or stand-in: {sorted(used - set(objs) - set(arts))}'); check(set(objs) | set(arts) <= used | set([]), f'art listed but never shown: {sorted((set(objs) | set(arts)) - used)}')
    return ev + f'; {len(questions)} questions, {len(used)} pictures{", answers match the rule table" if answers else ""}'
FAILS = G.run('seedToFlower', 'From Seed to Flower', body)

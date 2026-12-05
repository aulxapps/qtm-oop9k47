"""Gentle free-play milestones: Colour Lab, Ocean Paradise, Animal Kingdom and Dino Nursery each celebrate a goal the
child reaches on their own exactly once per visit (Ocean, Colour Lab) or per round (Dino Nursery, Animal Kingdom),
through PlayMilestone, with a smaller burst under Reduce Motion, and never take the free play away (no game over).
Mirrors PlayMilestone.swift's rules in Python and checks the four scenes use them. Exports FAILS for check_logic.py."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()
FAILS = []; check = lambda ok, m: ok or FAILS.append('milestones: ' + m)
pm = R('PoopMachine/Wonderverse/Logic/PlayMilestone.swift'); learn = R('PoopMachine/Wonderverse/Games/LearnGames.swift'); fun = R('PoopMachine/Wonderverse/Games/FunGames.swift')
check('["orange", "green", "purple"]' in pm and '["fish", "dolphin", "turtle", "octopus", "crab"]' in pm, 'milestone sets changed')
check('calm ? 6 : 22' in pm, 'celebration is not smaller under Reduce Motion')
def body(src, cls):
    m = re.search(r'final class ' + cls + r'\b', src); n = re.search(r'\nfinal class ', src[m.end():]); return src[m.start(): m.end() + (n.start() if n else len(src))]
for cls, src, rule in (('ColourLabScene', learn, 'allColoursMixed'), ('OceanParadiseScene', fun, 'everyoneMet'), ('AnimalKingdomScene', fun, 'allFound'), ('DinoNurseryScene', fun, 'allHatched')):
    b = body(src, cls)
    check(f'PlayMilestone.{rule}' in b and 'Sfx.tada()' in b and 'PlayMilestone.burst(calm: CalmMotion.enabled)' in b, f'{cls} lost its gentle milestone')
    check(not re.search(r'gameOver|isUserInteractionEnabled = false|removeAllChildren\(\)', b), f'{cls}: a milestone must never end or freeze the free play')
for cls in ('ColourLabScene', 'OceanParadiseScene'): check('celebrated = true' in body(learn if cls == 'ColourLabScene' else fun, cls), f'{cls} could celebrate more than once a visit')
check('layEggs()' in (body(fun, 'DinoNurseryScene').split('allHatched', 1) + [''])[1], 'Dino Nursery stopped laying new eggs after the celebration')
print('Milestones: 4 free-play games celebrate once (Colour Lab mixes, Ocean hellos, Animal Kingdom finds, Dino hatching), smaller under Reduce Motion, play continues: ' + ('OK' if not FAILS else f'{len(FAILS)} problems'))

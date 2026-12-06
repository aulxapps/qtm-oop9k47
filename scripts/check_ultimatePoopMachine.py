"""Ultimate Poop Machine (`ultimatePoopMachine`): the bespoke flagship (feed → crank → plop → flush). Exports FAILS for
scripts/check_logic.py. Mirrors the pure rules in Logic/PoopMachineGame.swift (simulated here) and checks the scene's
wiring: real drag into the hopper, finger-turned crank (tap = quarter turn), poop to the toilet, ordered voice, effects
with fallbacks, Reduce Motion, VoiceOver actions, art that drops in by name with today's art as fallback."""
import os, re, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
read = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()
FAILS = []
def check(ok, msg):
    if not ok: FAILS.append(msg)
G, S = read('PoopMachine/Wonderverse/Logic/PoopMachineGame.swift'), read('PoopMachine/Wonderverse/Games/UltimatePoopMachineScene.swift')
cap = int(re.search(r'static let capacity = (\d+)', G).group(1)); per = int(re.search(r'static let poopsPerRound = (\d+)', G).group(1))
need = 3 * math.pi
check('static let churnNeeded: Double = 3 * .pi' in G, 'churn amount changed without updating this check')
# simulate the rules: feed 3, crank 1.5 turns -> one poop; 3 flushes -> one round; overfeeding refused; empty crank does nothing
st = dict(fed=0, churn=0.0, waiting=0, flushed=0, rounds=0)
def feed():
    if st['fed'] >= cap: return False
    st['fed'] += 1; return True
def crank(a):
    if st['fed'] < cap: return False
    st['churn'] += abs(a)
    if st['churn'] < need: return False
    st.update(fed=0, churn=0.0); st['waiting'] += 1; return True
def flush():
    if st['waiting'] == 0: return False
    st['waiting'] -= 1; st['flushed'] += 1
    if st['flushed'] < per: return False
    st.update(flushed=0); st['rounds'] += 1; return True
check(not crank(10) and st['waiting'] == 0, 'an empty machine must not make a poop')
for r in range(2):
    for p in range(per):
        check(all(feed() for _ in range(cap)) and not feed(), 'feeding beyond capacity must be refused')
        plops = [crank(math.pi / 2) for _ in range(6)]
        check(plops.count(True) == 1 and plops[-1], 'six quarter turns (1.5 turns) make exactly one poop')
        done = flush()
        check(done == (p == per - 1), 'three flushes finish a round')
check(st['rounds'] == 2 and not flush(), 'nothing to flush means no flush')
for fn in ['mutating func feed() -> Bool', 'mutating func crank(_ angle: Double) -> Bool', 'mutating func flush() -> Bool', 'static func layout(_ s: CGSize) -> Layout', 'static func angleDelta']:
    check(fn in G, f'rule missing: {fn}')
# scene wiring
check('final class UltimatePoopMachineScene: PlaygroundScene' in S, 'not a bespoke playground scene')
for needle, msg in [('accepts: { $0.tags.contains("food") }', 'hopper accepts dragged food'), ('accepts: { $0.tags.contains("poop") }', 'toilet accepts dragged poops'),
                    ('PoopMachineGame.angleDelta(crankAngle, a)', 'crank follows the finger around'), ('turnCrank(by: .pi / 2, at: L.crank)', 'a tap turns the crank a quarter (small hands, VoiceOver)'),
                    ('Sfx.fx(.machineChomp)', 'chomp effect'), ('Sfx.fx(.gearChurn', 'gear effect'), ('Sfx.fx(.plopSquish)', 'plop effect'), ('Sfx.fx(.flush)', 'flush effect'),
                    ('Phonics.shared.play([.line(Self.lines["round"]!), .line(FeedbackVoice.pick(FeedbackVoice.made))])', 'round line then celebration, in order'),
                    ('MascotEvent.funMoment.post()', 'Oopsy reacts to the plop'), ('MascotEvent.madeSomething.post()', 'Oopsy reacts to a finished round'),
                    ('override var accessibilityActionNames', 'VoiceOver actions'), ('CalmMotion.enabled', 'Reduce Motion respected'),
                    ('ArtLoader.exists("upm_machine_body")', '3D flagship art drops in by name'), ('ArtLoader.play("upm_toilet_swirl"', 'clips play when supplied'),
                    ('playground.release(o)', 'eaten/flushed objects leave play cleanly')]:
    check(needle in S, msg)
lines = dict(re.findall(r'"(\w+)": "([^"]+)"', re.search(r'static let lines: \[String: String\] = \[(.*?)\]', S, re.S).group(1)))
check(len(lines) == 8 and all(l[-1] in '.!?' for l in lines.values()), 'eight spoken lines, each a full sentence (recordable)')
check(not re.search(r'gross|yuck|eww|stinky|dirty', ' '.join(lines.values()), re.I), 'friendly lines only (never gross or shaming)')
check(not re.search(r'say\("[A-Z]', S), 'all speech goes through the keyed line table')
check('.init(id: "ultimatePoopMachine"' in read('PoopMachine/Wonderverse/GameCatalog.swift') and 'case .ultimatePoopMachine: s = UltimatePoopMachineScene(size: sz)' in read('PoopMachine/Wonderverse/Library/GamePlayerView.swift'), 'route wiring')
if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    print(f'Ultimate Poop Machine (bespoke: feed, crank, plop, flush): {len(FAILS)} fails')
    sys.exit(1 if FAILS else 0)

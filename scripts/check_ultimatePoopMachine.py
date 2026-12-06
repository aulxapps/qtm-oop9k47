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
                    ('Sfx.fx(.machineChomp', 'chomp effect'), ('Sfx.fx(.gearChurn', 'gear effect'), ('Sfx.fx(.plopSquish)', 'plop effect'), ('Sfx.fx(.flush)', 'flush effect'),
                    ('Phonics.shared.play([.line(Self.lines["round"]!), .line(FeedbackVoice.pick(FeedbackVoice.made))])', 'round line then celebration, in order'),
                    ('MascotEvent.funMoment.post()', 'Oopsy reacts to the plop'), ('MascotEvent.madeSomething.post()', 'Oopsy reacts to a finished round'),
                    ('override var accessibilityActionNames', 'VoiceOver actions'), ('CalmMotion.enabled', 'Reduce Motion respected'),
                    ('ArtLoader.exists("upm_machine_body")', '3D flagship art drops in by name'), ('playClip("upm_toilet_swirl", on: toilet)', 'clips play when supplied (complete only)'),
                    ('playground.release(o)', 'eaten/flushed objects leave play cleanly')]:
    check(needle in S, msg)
lines = dict(re.findall(r'"(\w+)": "([^"]+)"', re.search(r'static let lines: \[String: String\] = \[(.*?)\]', S, re.S).group(1)))
check(len(lines) == 8 and all(l[-1] in '.!?' for l in lines.values()), 'eight spoken lines, each a full sentence (recordable)')
check(not re.search(r'gross|yuck|eww|stinky|dirty', ' '.join(lines.values()), re.I), 'friendly lines only (never gross or shaming)')
check(not re.search(r'say\("[A-Z]', S), 'all speech goes through the keyed line table')
# Geometry regression (ChatGPT source QA of fcf440c): the hopper must be physically reachable in every window.
PG = read('PoopMachine/Wonderverse/Kit/Playground.swift')
check('let b = CGRect(x: -size.width / 2, y: -size.height / 2 + 20, width: size.width, height: size.height - 110)' in PG
      and 'SKPhysicsBody(circleOfRadius: min(size.width, size.height) * 0.42)' in PG, 'playground bounds or food radius changed: update PoopMachineGame.playTopInset/foodRadiusFactor')
check('static let playTopInset: CGFloat = 90, playFloorInset: CGFloat = 20, foodRadiusFactor: CGFloat = 0.42' in G, 'layout constants out of step with PlaygroundScene')
def layout(W, H):
    ceiling = H / 2 - 90 - 0.42 * min(W, H) * 0.12 - 4; floor = -H / 2 + 20
    side = min(W * 0.58, H * 0.42, (ceiling - floor) / 1.10); my = min(H * 0.08, ceiling - side * 0.60)
    return side, my
def reach(W, H, side, my):
    lo, hi = my + side * 0.18, my + side * 0.60
    return max(0, min(hi, H / 2 - 90 - 0.42 * min(W, H) * 0.12) - lo), hi - lo
check('let side = min(W * 0.58, H * 0.42, (ceiling - floor) / 1.10)' in G and 'y: min(H * 0.08, ceiling - side * 0.60)' in G, 'the Swift layout no longer clamps the machine below the reachable ceiling')
GEOM = []
for W, H in [(375, 667), (430, 932), (320, 568), (1024, 1366), (768, 1024), (667, 375), (932, 430), (568, 320), (480, 300), (1366, 1024), (1024, 768), (320, 1024)]:
    side, my = layout(W, H); r, h = reach(W, H, side, my); GEOM.append((W, H, r, h))
    check(abs(r - h) < 0.01 and r >= 44, f'{W}x{H}: hopper reach {r:.2f} of {h:.2f} pt')
    check(my - side / 2 >= -H / 2 + 20 - 0.5, f'{W}x{H}: machine below the floor')
# Optional flagship pieces (hopper lid + chomp clip, flush handle): drop in by exact name, never block play.
for needle, msg in [('ArtLoader.texture("upm_hopper_lid") ?? lidFrames.first', 'lid loads by exact name (or the complete clip\'s first frame)'),
                    ('String(format: "upm_hopper_chomp_%02d", $0)', 'chomp clip frames by exact name'),
                    ('PoopMachineGame.completeClip(clip.count', 'the chomp clip plays only when complete'),
                    ('if f.count == clip.count { lidFrames = f }', 'a partial clip is never played'),
                    ('ArtLoader.texture("upm_flush_handle")', 'handle loads by exact name'),
                    ('guard let lid, !CalmMotion.enabled else { return }', 'Reduce Motion: the lid stays still'),
                    ('guard let handle, !CalmMotion.enabled else { return }', 'Reduce Motion: the handle stays still'),
                    ('!objectUnder(p)', 'the handle never steals a touch that starts on food or a poop'),
                    ('hypot(p.x - X.handle.x, p.y - X.handle.y) < X.handleHitRadius', 'handle tap uses its hit radius'),
                    ('$0 !== crankTouch && $0 !== handleTouch', 'crank and handle touches stay out of the playground'),
                    ('if let p = playground.objects.first(where: { $0.tags.contains("poop") }) { flushAway(p); return }', 'handle = the existing flush (same as VoiceOver)'),
                    ('chompLid()', 'the lid chomps when food is eaten'), ('pullHandle()', 'the handle moves on a flush')]:
    check(needle in S, msg)
for needle, msg in [('PoopMachineGame.completeClip(n, has:', 'every 3D clip plays only when complete'), ('guard !CalmMotion.enabled else { return true }', 'Reduce Motion: no clip texture swap (poop keeps its colour)'),
                    ('playClip("upm_machine_wobble", on: body)', 'wobble clip complete-only'), ('playClip("upm_poop_plop", on: o)', 'plop clip complete-only'),
                    ('applyBodyTint()', 'the 3D body changes tint each round')]:
    check(needle in S, msg)
check('ArtLoader.play(' not in S, 'UPM clips must go through playClip (complete-only), not ArtLoader.play')
check('static let clipFrames: [String: Int] = ["upm_machine_wobble": 12, "upm_hopper_chomp": 8, "upm_poop_plop": 8, "upm_toilet_swirl": 12]' in G, 'clip frame counts out of step with flagship_assets.csv')
check(S.count('flushAway(') >= 4 and 'game.flush()' in S, 'flush rules unchanged')
check('upm_hopper_lid' not in read('art/manifest.json') and 'upm_flush_handle' not in read('art/manifest.json'), 'optional pieces must not change the completeness gate')
check('lidCanvas = CGSize(width: 512, height: 320), handleCanvas = CGSize(width: 256, height: 256), artMargin: CGFloat = 24' in G
      and 'static let lidChompFrames = 8' in G and 'static let lidMaxOpen: CGFloat = 0.6, minTouch: CGFloat = 44' in G, 'optional-art constants out of step with flagship_assets.csv')
import csv
rows = {r['path or key'].split('/')[-1]: r for r in csv.DictReader(open(os.path.join(ROOT, 'art/handoff/flagship_assets.csv'), encoding='utf-8')) if r['game'] == 'ultimatePoopMachine'}
check(rows.get('upm_hopper_lid.png', {}).get('pixels') == '512x320' and 'hinge at bottom-left' in rows['upm_hopper_lid.png']['format']
      and rows['upm_hopper_lid.png']['animation clip (frames)'].startswith('upm_hopper_chomp_00..07') and rows.get('upm_flush_handle.png', {}).get('pixels') == '256x256',
      'flagship_assets.csv changed for the lid/handle: update PoopMachineGame.extras')
def full_layout(W, H):
    ceiling = H / 2 - 90 - 0.42 * min(W, H) * 0.12 - 4; floor = -H / 2 + 20
    side = min(W * 0.58, H * 0.42, (ceiling - floor) / 1.10); mx, my = W * 0.06, min(H * 0.08, ceiling - side * 0.60)
    hop = (mx - side * 0.32, my + side * 0.18, side * 0.64, side * 0.42)         # x, y, w, h
    return dict(side=side, m=(mx, my), hop=hop, crank=(mx + side * 0.56, my - side * 0.02), crankSide=side * 0.34,
                chute=(mx - side * 0.42, my - side * 0.36), toilet=(-W * 0.30, -H * 0.33), toiletSide=min(W, H) * 0.27,
                spawn=[(W * (0.12 + 0.09 * k), -H * 0.28) for k in range(4)], foodSide=min(W, H) * 0.12)
def extras(L, W, H):
    k = L['hop'][2] / (512 - 48); w, h = L['hop'][2], (320 - 48) * k
    hinge = (L['hop'][0], L['hop'][1] + L['hop'][3] - h)
    room = H / 2 - 90 - hinge[1]; r = math.hypot(w, h); base = math.atan2(h, w)
    open_ = 0.6 if room >= r else max(0, min(0.6, math.asin(max(-1, min(1, room / r))) - base))
    hs = L['toiletSide'] / 3
    return dict(hinge=hinge, w=w, h=h, open=open_, handle=(L['toilet'][0] + L['toiletSide'] * 0.40, L['toilet'][1] + L['toiletSide'] * 0.28),
                hs=hs, hit=max(22, hs * 0.6))
check('let hinge = CGPoint(x: L.hopper.minX, y: L.hopper.maxY - h)' in G and 'handle: CGPoint(x: L.toilet.x + L.toiletSide * 0.40, y: L.toilet.y + L.toiletSide * 0.28)' in G
      and 'handleHitRadius: max(minTouch / 2, hs * 0.6)' in G, 'Swift extras geometry out of step with this check')
EXTRA = []
for W, H in [(375, 667), (430, 932), (320, 568), (1024, 1366), (768, 1024), (667, 375), (932, 430), (568, 320), (480, 300), (1366, 1024), (1024, 768), (320, 1024),
             (340, 748), (700, 760), (760, 700), (507, 400)]:      # + narrow outer display, near-square inner display (Duo), split views
    L = full_layout(W, H); X = extras(L, W, H); tag = f'{W}x{H}'
    hx, hy, hw, hh = L['hop']
    check(X['h'] <= hh + 0.01 and abs(X['hinge'][1] + X['h'] - (hy + hh)) < 0.01, f'{tag}: lid must fill the top band of the hopper, not grow above it')
    top_closed = X['hinge'][1] + X['h']; top_open = X['hinge'][1] + math.hypot(X['w'], X['h']) * math.sin(math.atan2(X['h'], X['w']) + X['open'])
    check(top_closed <= H / 2 - 90 + 0.01 and top_open <= H / 2 - 90 + 0.01, f'{tag}: lid enters the top bar ({top_open:.1f} > {H / 2 - 90:.1f})')
    reach_lo = hy; reach_hi = min(hy + hh, H / 2 - 90 - 0.42 * min(W, H) * 0.12)
    check(reach_hi - reach_lo >= 44, f'{tag}: hopper drop zone still reachable under the lid ({reach_hi - reach_lo:.1f} pt)')
    (ax, ay), R = X['handle'], X['hit']
    check(2 * R >= 44, f'{tag}: handle target {2 * R:.0f} pt < 44')
    check(-W / 2 + R <= ax <= W / 2 - R and -H / 2 + 20 + R * 0.5 <= ay <= H / 2 - 90 - R, f'{tag}: handle target off the play area')
    cx, cy = L['crank']
    check(math.hypot(ax - cx, ay - cy) > R + L['crankSide'] * 0.75, f'{tag}: handle target overlaps the crank')
    check(not (hx - R <= ax <= hx + hw + R and hy - R <= ay <= hy + hh + R), f'{tag}: handle target overlaps the hopper drop zone')
    check(math.hypot(ax - L['chute'][0], ay - L['chute'][1]) > R + L['foodSide'] * 0.6, f'{tag}: handle target covers the chute where poops appear')
    check(all(math.hypot(ax - sx, ay - sy) > R + L['foodSide'] * 0.6 for sx, sy in L['spawn']), f'{tag}: handle target covers a food spawn point')
    EXTRA.append((tag, X['open'], 2 * R))
check('.init(id: "ultimatePoopMachine"' in read('PoopMachine/Wonderverse/GameCatalog.swift') and 'case .ultimatePoopMachine: s = UltimatePoopMachineScene(size: sz)' in read('PoopMachine/Wonderverse/Library/GamePlayerView.swift'), 'route wiring')
if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    if '-v' in sys.argv:
        for W, H, r, h in GEOM: print(f'  {W}x{H}: hopper reachable {r:6.2f} of {h:6.2f} pt ({r / h:.0%})')
        for tag, o, d in EXTRA: print(f'  {tag}: lid may open {o:.2f} rad; handle target {d:.0f} pt')
    print(f'Ultimate Poop Machine (bespoke: feed, crank, plop, flush): {len(FAILS)} fails')
    sys.exit(1 if FAILS else 0)

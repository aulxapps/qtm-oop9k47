"""Counting Fun premium rebuild (`counting` route): pure rules mirrored and simulated, layout coverage across window
shapes, recorded-number wiring, candidate-art gate, and preservation of the classic game, route id and release slot.
Exports FAILS for scripts/check_logic.py. Portable (no Xcode)."""
import os, re, sys, math, itertools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
read = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()
FAILS = []
def check(ok, msg):
    if not ok: FAILS.append('counting: ' + msg)
G, S = read('PoopMachine/Wonderverse/Logic/CountingAdventure.swift'), read('PoopMachine/Wonderverse/Games/CountingAdventureScene.swift')
GP, GC = read('PoopMachine/Wonderverse/Library/GamePlayerView.swift'), read('PoopMachine/Wonderverse/GameCatalog.swift')
# --- rules: one-to-one, never double counts, completes exactly at the target
targets = [int(x) for x in re.search(r'static let targets = \[([^\]]*)\]', G).group(1).split(',')]
check(all(1 <= t <= 10 for t in targets) and targets[0] <= 3 and max(targets) == 10, 'amounts start small and grow to ten')
class Round:
    def __init__(s, t): s.target = max(1, min(10, t)); s.counted = []
    def count(s, i):
        if len(s.counted) >= s.target or not 0 <= i < s.target or i in s.counted: return None
        s.counted.append(i); return len(s.counted)
for t in range(1, 11):
    for order in itertools.islice(itertools.permutations(range(t)), 24):
        r = Round(t); got = [r.count(i) for i in order]
        check(got == list(range(1, t + 1)), f'target {t}: numbers must be 1..{t} in counting order')
        check(r.count(order[0]) is None and r.count(t) is None and r.count(-1) is None, f'target {t}: no double or foreign counts')
for needle in ['guard !isComplete, (0..<target).contains(id), !counted.contains(id) else { return nil }', 'mutating func reset() { counted = [] }',
               'var spokenCount: [String] { count == 0 ? [] : (1...count).map { CountingAdventure.words[$0] } }']:
    check(needle in G, f'rule changed: {needle[:50]}')
# --- recorded numbers: the words are exactly the manifest's teach.number texts
import json
man = {e['key']: e['text'] for e in json.load(open(os.path.join(ROOT, 'PoopMachine/Audio/VoiceLibrary/voice_manifest.json')))}
words = re.findall(r'"(\w+)"', re.search(r'static let words = \[(.*?)\]', G).group(1))
check(len(words) == 11 and all(man.get(f'teach.number.{i}') == w for i, w in enumerate(words)), 'number words must match the recorded teach.number texts')
check('else { Phonics.shared.say(CountingAdventure.words[n]) }' in S, 'each newly counted object says its recorded number once')
check('Phonics.shared.play([.line(CountingAdventure.words[n]), .line(FeedbackVoice.pick(FeedbackVoice.trip))])' in S, 'last number then cheer, in order (no overlap)')
check('playground.release(o)' in S and 'o.physicsBody = nil' in S, 'counted objects leave play (cannot be recounted)')
check(S.count('round.count(') == 1 and 'guard let n = round.count(id) else' in S, 'all counting goes through the one-to-one rule')
for a in ['"Count one more"', '"Count with me"', '"Start again"']: check(a in S, f'VoiceOver action {a}')
check(S.count('CalmMotion.enabled') >= 4, 'Reduce Motion: no floating, flying or bouncing')
check('physicsWorld.gravity = .zero' in S, 'nothing falls into the basket by itself')
# --- candidate art: count_* only through the gate; never original-game code; App Store builds draw shapes
# a second loader is allowed only for the owner-approved ClassicArt pictures (abacus, bead), never a count_* name
_approved = re.search(r'private static func approved\(_ name: String\) -> SKTexture\? \{\s*ClassicArt\.isApproved\(name\) \? ArtLoader\.texture\(name\) : nil', S)
check(len(re.findall(r'ArtLoader\.(?:texture|image|exists)\(', S)) == (2 if _approved else 1) and re.search(r'private static func candidate\(_ name: String\) -> SKTexture\? \{\s*GameCatalog\.showsCandidateArt \? ArtLoader\.texture\(name\) : nil', S) and re.search(r'static var showsCandidateArt: Bool \{\s*#if OOPSY_INTERNAL\s*return true\s*#else\s*return showsInDevelopment', GC),
      'count_* art must load only through candidate(_:) (internal / DEBUG)')
for n in ['count_bg', 'count_basket', 'count_number_']: check(f'Self.candidate("{n}' in S, f'{n} wired through the gate')
check('FXTexture.cartoon(thing.cartoon)' in S and 'obj_' not in S, 'objects are the original cartoons, never candidate obj_* art')
# --- preservation: classic game, route id, world, release slot, reversible switch
check('final class CountingGame: MiniGame' in read('PoopMachine/Games/LearningGames.swift'), 'classic CountingGame must stay as fallback')
check('if entry.id == "counting", CountingAdventure.replacesClassic {' in GP and 'ClassicGameHost(template: template, paused: paused)' in GP, 'route switch must be reversible to the classic game')
check(re.search(r'\.init\(id: "counting", [^\n]*world: \.learn, kind: \.classic\(\.counting\)', GC), 'route id / world / kind of `counting` must be unchanged')
check('"counting"' in read('PoopMachine/Wonderverse/ReleaseScope.swift'), 'counting stays in the 25-game release')
# --- layout coverage (mirror of CountingAdventure.layout)
def layout(W, H, n):
    top, floor, btn = H / 2 - 90, -H / 2 + 20, 64
    narrow = W < 500 and H >= 500
    bw = W - 48 if narrow else min(W - 2 * (btn + 28), 560); bh = min(max(H * 0.2, 70), 200)
    bx, by = -bw / 2, floor + 12
    bY = by + bh + 8 + btn / 2 if narrow else by + bh / 2
    reset = (-W / 2 + 24 + btn / 2 if narrow else bx - 20 - btn / 2, bY); again = (W / 2 - 24 - btn / 2 if narrow else bx + bw + 20 + btn / 2, bY)
    minY, maxY = by + bh + 16 + (btn + 8 if narrow else 0), top - 8; minX, maxX = -W / 2 + 24, W / 2 - 24
    rw, rh = max(1, maxX - minX), max(1, maxY - minY); c = max(1, min(10, n))
    cols = max(1, min(c, math.floor(math.sqrt(c * rw / rh) + 0.5))); rows = math.ceil(c / cols); cw, ch = rw / cols, rh / rows   # Swift .rounded(): halves away from zero
    side = min(130, max(44, min(cw, ch) * 0.78)); spots = []
    for k in range(c):
        r, cc = divmod(k, cols); inrow = min(cols, c - r * cols)
        spots.append((minX + cw * (cc + 0.5) + (cols - inrow) * cw / 2, maxY - ch * (r + 0.5)))
    sw, sh = bw / 5, bh / 2
    slots = [(bx + sw * (k % 5 + 0.5), by + bh - sh * (k // 5 + 0.5)) for k in range(10)]
    return dict(basket=(bx, by, bw, bh), spots=spots, side=side, slots=slots, slot=min(sw, sh) * 0.85, reset=reset, again=again, btn=btn, top=top, floor=floor, minY=minY)
check('let narrow = W < 500 && H >= 500' in G and 'let side = min(130, max(44, min(cw, ch) * 0.78))' in G and 'let bh = min(max(H * 0.2, 70), 200)' in G, 'Swift layout out of step with this check')
SIZES = [(320, 568), (375, 667), (430, 932), (667, 375), (568, 320), (932, 430), (480, 300), (768, 1024), (1024, 1366), (1024, 768), (1366, 1024), (320, 1024), (540, 720), (600, 900), (700, 500)]
worst = {}
for W, H in SIZES:
    for n in range(1, 11):
        L = layout(W, H, n); bx, by, bw, bh = L['basket']
        check(bw >= 120 and bh >= 70 and by >= L['floor'] and abs(bx) <= W / 2, f'{W}x{H}: basket too small or outside the play area')
        check(L['side'] >= 44, f'{W}x{H} n={n}: objects smaller than a fingertip')
        for (x, y) in (L['reset'], L['again']):
            check(abs(x) + L['btn'] / 2 <= W / 2 and y + L['btn'] / 2 <= L['top'] and y - L['btn'] / 2 >= L['floor'] - 12, f'{W}x{H}: button off screen')
            check(not (bx - L['btn'] / 2 < x < bx + bw + L['btn'] / 2 and by - L['btn'] / 2 < y < by + bh + L['btn'] / 2), f'{W}x{H}: button overlaps the basket')
        for (x, y) in L['spots']:
            check(abs(x) <= W / 2 - 20 and L['minY'] - 1 <= y <= L['top'], f'{W}x{H} n={n}: object outside its waiting area')
            check(y - by - bh >= L['side'] * 0.5 - 1, f'{W}x{H} n={n}: object starts on top of the basket')
            for (bxx, byy) in (L['reset'], L['again']): check(math.hypot(x - bxx, y - byy) >= (L['side'] + L['btn']) / 2 * 0.9, f'{W}x{H} n={n}: object on top of a button')
        d = min((math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in itertools.combinations(L['spots'], 2)), default=999)
        check(d >= L['side'] * 0.85, f'{W}x{H} n={n}: objects overlap ({d:.1f} pt apart, side {L["side"]:.1f})')
        worst[(W, H)] = min(worst.get((W, H), 999), d / L['side'] if n > 1 else 999)
        for (x, y) in L['slots']: check(bx <= x <= bx + bw and by <= y <= by + bh, f'{W}x{H}: basket slot outside the basket')
        check(L['slot'] >= 22, f'{W}x{H}: counted objects too small to see in the basket')
if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    if '-v' in sys.argv:
        for (W, H), r in worst.items(): print(f'  {W}x{H}: closest objects {r:.2f} x their size apart')
    print(f'Counting Fun premium (rules, numbers, gate, preservation, layout in {len(SIZES)} windows x 10 amounts): {len(FAILS)} fails')
    sys.exit(1 if FAILS else 0)

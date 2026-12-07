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
check(len(re.findall(r'ArtLoader\.(?:texture|image|exists)\(', S)) == 1 and re.search(r'private static func candidate\(_ name: String\) -> SKTexture\? \{\s*GameCatalog\.showsCandidateArt \? ArtLoader\.texture\(name\) : nil', S) and re.search(r'static var showsCandidateArt: Bool \{\s*#if OOPSY_INTERNAL\s*return true\s*#else\s*return showsInDevelopment', GC),
      'count_* art must load only through candidate(_:) (internal / DEBUG)')
for n in ['count_bg', 'count_basket', 'count_number_']: check(f'Self.candidate("{n}' in S, f'{n} wired through the gate')
check('FXTexture.cartoon(thing.cartoon)' in S and 'obj_' not in S, 'objects are the original cartoons, never candidate obj_* art')
# --- preservation: classic game, route id, world, release slot, reversible switch
check('final class CountingGame: MiniGame' in read('PoopMachine/Games/LearningGames.swift'), 'classic CountingGame must stay as fallback')
check('if entry.id == "counting", CountingAdventure.replacesClassic {' in GP and 'ClassicGameHost(template: template, paused: paused)' in GP, 'route switch must be reversible to the classic game')
check(re.search(r'\.init\(id: "counting", [^\n]*world: \.learn, kind: \.classic\(\.counting\)', GC), 'route id / world / kind of `counting` must be unchanged')
check('"counting"' in read('PoopMachine/Wonderverse/ReleaseScope.swift'), 'counting stays in the 25-game release')
# --- layout coverage (mirror of CountingAdventure.layout)
def layout(W, H, n, safe=0):
    top, floor, btn = H / 2 - 90, -H / 2 + 20, 64
    narrow = W < 500 and H >= 500
    bw = W - 48 if narrow else min(W - 2 * (btn + 28), 560); bh = min(max(H * 0.2, 70), 200)
    bx, by = -bw / 2, floor + 12
    bY = by + bh + 8 + btn / 2 if narrow else by + bh / 2
    reset = (-W / 2 + 24 + btn / 2 if narrow else bx - 20 - btn / 2, bY); again = (W / 2 - 24 - btn / 2 if narrow else bx + bw + 20 + btn / 2, bY)
    minY = by + bh + 16 + (btn + 8 if narrow else 0)
    band = H / 2 - max(0, safe) - 6; half = 1.0 * 1.25 / 2                       # number below the safe top (popped size)
    fs = max(32, min(96, H * 0.12, W * 0.22, (band - 8 - minY - 120) / (2 * half))); ny = band - fs * half
    maxY = min(top - 8, ny - fs * half - 8); minX, maxX = -W / 2 + 24, W / 2 - 24
    rw, rh = max(1, maxX - minX), max(1, maxY - minY); c = max(1, min(10, n))
    cols = max(1, min(c, math.floor(math.sqrt(c * rw / rh) + 0.5))); rows = math.ceil(c / cols); cw, ch = rw / cols, rh / rows   # Swift .rounded(): halves away from zero
    side = min(130, max(44, min(cw, ch) * 0.78)); spots = []
    for k in range(c):
        r, cc = divmod(k, cols); inrow = min(cols, c - r * cols)
        spots.append((minX + cw * (cc + 0.5) + (cols - inrow) * cw / 2, maxY - ch * (r + 0.5)))
    sw, sh = bw / 5, bh / 2
    slots = [(bx + sw * (k % 5 + 0.5), by + bh - sh * (k // 5 + 0.5)) for k in range(10)]
    return dict(basket=(bx, by, bw, bh), spots=spots, side=side, slots=slots, slot=min(sw, sh) * 0.85, reset=reset, again=again, btn=btn, top=top, floor=floor, minY=minY,
                number=(0, ny), fs=fs, maxY=maxY)
check('static let numberVisible: CGFloat = 1.0, numberPop: CGFloat = 1.25' in G and 'static let minNumberFont: CGFloat = 32, minItemsHeight: CGFloat = 120' in G
      and 'let numberFont = max(minNumberFont, min(96, H * 0.12, W * 0.22, room))' in G and 'let maxY = min(top - 8, number.y - numberFont * popHalf - numberItemsGap)' in G,
      'Swift number/safe-area layout out of step with this check')
S = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Games/CountingAdventureScene.swift')).read()
check(S.count('safeTop: SafeArea.top') == 2 and 'label("", size: L.numberFont, at: L.number' in S and 'numberLabel.fontSize * 1.4' in S,
      'scene must pass the safe top to both layouts and size the label (and the tile, 1.4 x) from the layout')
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
# Number vs status bar / Dynamic Island / back button / objects, on every window shape (points; top safe inset).
# Duo sizes are estimates for a dual-screen iPhone. The visible numeral is <= 1 x font tall and <= 1.25 x wide
# ("10"), popped 1.25 x when Reduce Motion is off; the tile is 1.4 x font with ~70 % visible content.
SAFE = [(320, 568, 20, 'iPhone SE 1st gen'), (375, 667, 20, 'iPhone SE'), (393, 852, 59, 'iPhone 16'), (440, 956, 62, 'iPhone 16 Pro Max'),
        (852, 393, 0, 'iPhone landscape'), (667, 375, 0, 'iPhone SE landscape'), (744, 1133, 24, 'iPad mini'), (1032, 1376, 24, 'iPad 13'),
        (1376, 1032, 24, 'iPad 13 landscape'), (320, 1032, 24, 'iPad Split View narrow'), (507, 1032, 24, 'iPad Split View half'),
        (340, 740, 44, 'Duo outer (est.)'), (820, 900, 32, 'Duo inner (est.)'), (900, 820, 24, 'Duo inner landscape (est.)'), (480, 300, 0, 'tiny window')]
NUMBER_FIT = []
for W, H, safe, name in SAFE:
    for n in range(1, 11):
        L = layout(W, H, n, safe); fs = L['fs']; x, y = L['number']
        hh, hw = fs * 1.0 * 1.25 / 2, fs * 1.25 * 1.25 / 2
        check(y + hh <= H / 2 - safe + 0.01, f'{name}: number under the status bar / island')
        check(fs >= 32, f'{name}: number font {fs:.1f} below 32')
        check(abs(x) + hw <= W / 2 - 8, f'{name}: number wider than the window')
        tops = max(sy + L['side'] / 2 for _, sy in L['spots'])
        check(tops <= y - hh - 4, f'{name} n={n}: objects reach the number ({tops:.1f} vs {y - hh:.1f})')
        before = (H / 2 - 98) - L['minY']                                               # the waiting area before this change
        check(L['maxY'] - L['minY'] >= min(100, before), f'{name}: waiting area too short ({L["maxY"] - L["minY"]:.0f} pt, was {before:.0f})')
        btn_l, btn_r, btn_b = -W / 2 + 14, -W / 2 + 14 + 72, H / 2 - safe - 10 - 72   # back button (72 pt, top-left)
        check(x - hw >= btn_r + 4 or y + hh <= btn_b, f'{name}: number under the back button')
        check(L['side'] >= 44, f'{name} n={n}: objects smaller than a fingertip')
        if n == 10: NUMBER_FIT.append((name, W, H, safe, fs, H / 2 - safe - (y + hh), (y - hh) - tops, L['side']))
if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    if '-v' in sys.argv:
        for (W, H), r in worst.items(): print(f'  {W}x{H}: closest objects {r:.2f} x their size apart')
        for name, W, H, safe, fs, gap_top, gap_items, side in NUMBER_FIT:
            print(f'  {name:26} {W}x{H} safe {safe:2}: number font {fs:5.1f}, popped numeral {gap_top:4.1f} pt below the safe top, {gap_items:5.1f} pt above the objects (10 objects of {side:.0f} pt)')
    print(f'Counting Fun premium (rules, numbers, gate, preservation, layout in {len(SIZES)} windows x 10 amounts): {len(FAILS)} fails')
    sys.exit(1 if FAILS else 0)

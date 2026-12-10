#!/usr/bin/env python3
"""ClassicArt: the 19 owner-approved ChatGPT plush pictures wired into ACTUAL PLAY in the 10 original learning games
(ChatGPT's plan: art/review/chatgpt_game_review/classic_art_plan.txt). Checks, from the sources (no build needed):

  - every picture is bundled, hash-pinned in art/approved_baseline.json, owner-approved and marked in provenance;
  - Engine/ClassicArt.swift lists exactly those 19 and its motion curves / rules are mirrored and simulated here
    (every curve returns to rest, flags never exceed the bunting, beads fit the rod, calm fall = 80 pt/s);
  - GraphicsContext.art() draws from a decode-once cache and returns false when a picture is missing, so every game
    keeps its drawn fallback; no game decodes a picture per frame (ArtLoader.image);
  - per game: the picture has a gameplay job (a target, answer, draggable, helper or replay button — not decoration),
    a calm (Reduce Motion) path with ChatGPT's calm numbers, its own funny/3D numbers, voice/sound rate limits, and a
    layout from the window size (no device checks);
  - art/handoff/classic_art.json records each game with its commit and tests.
Tampers prove each rule fails when broken. Exports FAILS for scripts/check_logic.py."""
import hashlib, json, math, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()

PICS = {
    'abc': ['obj_stitched_alphabet_balloon', 'abc_pastel_party_bunting'],
    'traceLetters': ['obj_plush_magic_pencil', 'obj_stitched_gold_star'],
    'counting': ['obj_plush_counting_bead', 'obj_pastel_abacus'],
    'colorsShapes': ['obj_plush_lavender_hexagon', 'obj_stitched_peach_oval'],
    'colorSort': ['obj_plush_sorting_bucket', 'obj_stitched_pastel_ball'],
    'shadowMatch': ['shadowMatch_plush_display_platform'],
    'bodyParts': ['obj_plush_hand', 'obj_plush_foot'],
    'feelings': ['obj_plush_comfort_cloud', 'obj_stitched_feelings_heart'],
    'animalSafari': ['animalSafari_plush_acacia_tree', 'obj_stitched_safari_hat'],
    'shapeCatcher': ['obj_plush_shape_catching_basket', 'shapeCatcher_pastel_cloud'],
}
LEARN = 'PoopMachine/Games/LearningGames.swift'
ADV = 'PoopMachine/Games/AdvancedLearningGames.swift'
# game -> (file, class marker, [rules that must be in that game's source])
# Each rule list covers: the picture's gameplay job, ChatGPT's funny/3D numbers, the calm path and any rate limit.
GAMES = {
    'abc': (LEARN, 'final class ABCGame', [
        'ctx.art(ClassicArt.abcBalloon',                                # the letter rides its balloon
        'ClassicArt.flagsLit(correct: learned, flags: Self.flags)',     # bunting = progress through the alphabet
        'ClassicArt.hop(tp, height: 24, duration: 0.45)', 'ClassicArt.squash(tp, sx: 1.15, sy: 0.82, duration: 0.45)',
        'calm && tp < 0.15 ? sw.lighter(0.4) : nil',                    # calm: colour highlight
        'let swing = calm ? 0',
    ]),
    'traceLetters': (ADV, 'final class TraceGame', [
        'ctx.art(ClassicArt.tracePencil', 'ctx.art(ClassicArt.traceStar, at: last.p',   # pencil at next point, star at goal
        'ClassicArt.wiggle(t, degrees: 18, count: 3, duration: 0.6)', 'opacity: calm ? min(1, t / 0.18) : 1',
    ]),
    'counting': ('PoopMachine/Wonderverse/Games/CountingAdventureScene.swift', 'CountingAdventureScene', [
        'Self.approved(ClassicArt.countAbacus)', 'Self.approved(ClassicArt.countBead)',  # one bead per number counted
        'ClassicArt.isApproved(name) ? ArtLoader.texture(name) : nil',
        'if CalmMotion.enabled { b.alpha = 0; b.run(.fadeIn(withDuration: 0.12)) }', 'let a = 8 * CGFloat.pi / 180',
    ]),
    'colorsShapes': (LEARN, 'final class ColorsShapesGame', [
        '(ClassicArt.shapeHexagon, "hexagon", 5), (ClassicArt.shapeOval, "oval", 1)',   # answers: purple hexagon, orange oval
        'if let k = it.plush { return',                                                 # asked for by name
        'ClassicArt.wiggle(time - foundAt, degrees: 8, count: 3, duration: 0.45)',
        'ClassicArt.Shadow(blur: 6, opacity: 0.18, offset: 3)',
        'let fdt = calm ? 0 : CGFloat(dt)', 'if calm, won, time - foundAt < 0.25', 'lineWidth: 3)',
        'items[j].color = free',                                                        # one answer per ask
    ]),
    'colorSort': (ADV, 'final class ColorSortGame', [
        'c.art(ClassicArt.sortBucket', 'ctx.art(ClassicArt.sortBall',      # bucket = drop target, ball = what you drag
        'ClassicArt.hop(tc, height: 8, duration: 0.5, count: 2)', 'ClassicArt.squash(tc, sx: 1.18',
        'if u > 0.8 { sy = 0.8 }', 'blur: 6 + 4 *',
        'let span = calm ? 0.15 : 0.5', 'if calm, tc >= 0, tc < 0.6',
        'for i in balls.indices where balls[i].sorted { drawBall(ctx, i) }',   # behind the front rim
    ]),
    'shadowMatch': (ADV, 'final class ShadowMatchGame', [
        'ctx.art(ClassicArt.shadowPlatform', 'ClassicArt.squash(tp, sx: 1.08, sy: 0.88, duration: 0.45)',
        'ClassicArt.hop(t, height: 18, duration: 0.45)', 'let shade = 0.10 + 0.12',
        'opacity: min(1, t / 0.18)',
    ]),
    'bodyParts': (ADV, 'final class BodyPartsGame', [
        'case eyes, ears, nose, mouth, hair, hands, feet', 'Part.playable.shuffled',   # real answers to find
        'for limbPart in [Part.hands, .feet] where order.contains(limbPart)',
        'ClassicArt.wiggle(t, degrees: 15, count: 3, duration: 0.5)', 'ClassicArt.hop(t, height: 10, duration: 0.4, count: 2)',
        'sx: 1.15, sy: 0.8', 'if calm, t < 0.3',
    ]),
    'feelings': (ADV, 'final class FeelingsGame', [
        'distance(p, cloudPoint) < helperSize * 0.6',              # the cloud is a tappable comfort helper
        'if time - cloudSaidAt > 4', 'heartAt = time',             # voice rate limit; heart lights on a right answer
        'ClassicArt.squash(tc, sx: 1.18', 'ClassicArt.wiggle(tc, degrees: 8', 'beat = th < 0.1 ? 0.92 : ClassicArt.pulse(th - 0.1, amount: 0.06, count: 2',
        'calm && lit ? min(1, th / 0.2)', 'let jump = calm ? 0',
    ]),
    'animalSafari': ('PoopMachine/Games/AnimalSafariGame.swift', 'final class AnimalSafariGame', [
        'distance(p, hatPoint) < 44', 'guard time - hatAt > 0.8', 'play(animal.sound)',   # hat replays the sound
        'distance(p, treePoint(cardRect))', 'guard time - peekAt > 0.9',                 # tree = hide and peek
        'ClassicArt.hop(th, height: 20, duration: 0.5)', 'ClassicArt.wiggle(th, degrees: 15',
        'degrees: 6, count: 2', 'min(1, max(0, time - shownAt) / 0.2)',
    ]),
    'shapeCatcher': ('PoopMachine/Games/ShapeCatcherGame.swift', 'final class ShapeCatcherGame', [
        'spawn(fromCloud: true)', 'basketDrag = (id, basket.midX - p.x)', 'basketX = p.x + d.dx',  # cloud drops, basket drags
        'if over, c.p.y >= b.minY + 4 { direct.append(i)', 'minGap: 3',
        'calm ? ClassicArt.calmFall', 'ClassicArt.squash(th, sx: 1.12, sy: 0.85, duration: 0.22)',
        'ClassicArt.squash(time - cloudPuffAt, sx: 1.15', 'basketTilt * 8', 'th >= 0, th < 0.15',
        'allowsNavigationSwipe(from p: CGPoint) -> Bool { !basket',
    ]),
}
DEVICE_CHECKS = ['UIDevice', 'userInterfaceIdiom', 'UIScreen.main']


# ---- mirror of the pure rules in Engine/ClassicArt.swift ----
def wiggle(t, deg, count, dur):
    if t < 0 or t >= dur: return 0.0
    u = t / dur
    return math.sin(u * count * 2 * math.pi) * deg * math.pi / 180 * (1 - u)


def hop(t, h, dur, count=1):
    if t < 0 or t >= dur: return 0.0
    return h * abs(math.sin(t / dur * count * math.pi))


def pulse(t, amount, count, dur):
    if t < 0 or t >= dur: return 1.0
    return 1 + amount * abs(math.sin(t / dur * count * math.pi))


def squash(t, sx, sy, dur):
    if t < 0 or t >= dur: return (1.0, 1.0)
    k = math.sin(t / dur * math.pi)
    return (1 + (sx - 1) * k, 1 + (sy - 1) * k)


flags_lit = lambda correct, flags: max(0, min(flags, correct))


def bead_slots(count, minx, width, per=10):
    if count <= 0 or width <= 0: return []
    step = width / per
    return [minx + step * (i + 0.5) for i in range(min(count, per))]


def game_source(src, marker):
    i = src.find(marker)
    if i < 0: return ''
    j = src.find('\nfinal class ', i + 1)
    k = src.find('\n// MARK: - ', i + 1)
    ends = [e for e in (j, k) if e > 0]
    return src[i:min(ends)] if ends else src[i:]


def check(sources, classic, drawing, baseline, approvals, prov, handoff):
    fails = []
    want = {n for v in PICS.values() for n in v}
    if len(want) != 19: fails.append(f'expected 19 pictures, plan lists {len(want)}')
    # ClassicArt lists exactly these, per game
    for game, names in PICS.items():
        for n in names:
            if f'"{n}"' not in classic: fails.append(f'ClassicArt.swift: {n} missing')
        if f'"{game}": [' not in classic: fails.append(f'ClassicArt.all: {game} missing')
    listed = set(re.findall(r'"((?:obj|abc|shadowMatch|animalSafari|shapeCatcher)_[a-z_]+)"', classic))
    if listed != want: fails.append(f'ClassicArt.swift lists {sorted(listed ^ want)} outside the approved 19')
    for k, v in (('contact', 'Shadow(blur: 6, opacity: 0.15, offset: 3)'), ('soft', 'Shadow(blur: 5, opacity: 0.15, offset: 3)'),
                 ('cloudShadow', 'Shadow(blur: 8, opacity: 0.12, offset: 4)'), ('calmFall', 'calmFall: CGFloat = 80')):
        if v not in classic: fails.append(f'ClassicArt.{k} is not ChatGPT\'s {v}')
    # bundling, pinning, approval, provenance
    files = approvals.get('files', {})
    approved_files = set(files) if isinstance(files, dict) else {f.get('path') for f in files if isinstance(f, dict)}
    for n in sorted(want):
        path = f'PoopMachine/Art/Objects/{n}.png'
        if not os.path.exists(R(path)): fails.append(f'{path} not bundled'); continue
        sha = hashlib.sha256(open(R(path), 'rb').read()).hexdigest()
        if baseline.get(path) != sha: fails.append(f'{path}: not pinned in approved_baseline.json')
        if not any(path == a or (a or '').endswith(f'/{n}.png') for a in approved_files): fails.append(f'{n}: no owner approval record')
        if n not in json.dumps(prov): fails.append(f'{n}: not in provenance')
    # drawing helper: fallback + decode-once
    if 'return false' not in drawing or 'ArtImageCache.image(name)' not in drawing:
        fails.append('GraphicsContext.art must use ArtImageCache and return false when a picture is missing')
    if 'missing.insert(name)' not in drawing: fails.append('ArtImageCache must remember missing pictures')
    # per game
    for game, (path, marker, rules) in GAMES.items():
        body = game_source(sources.get(path, ''), marker)
        if not body: fails.append(f'{game}: {marker} not found'); continue
        for r in rules:
            if r not in body: fails.append(f'{game}: missing rule {r!r}')
        if 'calm' not in body and 'CalmMotion.enabled' not in body: fails.append(f'{game}: no calm (Reduce Motion) path')
        if 'ArtLoader.image(' in body: fails.append(f'{game}: decodes a picture every frame (use ArtImageCache)')
        for d in DEVICE_CHECKS:
            if d in body: fails.append(f'{game}: device check {d} (layouts follow the window size)')
    # pure rules simulated
    for name, f in (('wiggle', lambda t: wiggle(t, 15, 3, 0.5)), ('hop', lambda t: hop(t, 20, 0.5)),
                    ('pulse', lambda t: pulse(t, 0.06, 2, 0.5) - 1), ('squash', lambda t: squash(t, 1.12, 0.85, 0.22)[0] - 1)):
        if abs(f(10)) > 1e-9 or abs(f(-1)) > 1e-9: fails.append(f'{name}: does not rest outside its moment')
    if max(hop(t / 100, 8, 0.5, 2) for t in range(50)) > 8 + 1e-9: fails.append('hiccup hop exceeds 8 pt')
    if max(abs(wiggle(t / 1000, 15, 3, 0.5)) for t in range(500)) > math.radians(15) + 1e-9: fails.append('wave exceeds ±15°')
    if min(squash(t / 1000, 1.12, 0.85, 0.22)[1] for t in range(220)) < 0.85 - 1e-9: fails.append('basket squash below 85 %')
    if any(flags_lit(c, 8) > 8 or flags_lit(c, 8) < 0 for c in range(-3, 20)): fails.append('flagsLit out of range')
    slots = bead_slots(12, 0, 100)
    if len(slots) != 10 or slots[0] <= 0 or slots[-1] >= 100: fails.append('beadSlots must fit the rod (≤10 beads)')
    # handoff record
    rec = {g['game']: g for g in handoff.get('games', [])} if isinstance(handoff, dict) else {}
    for game in PICS:
        g = rec.get(game)
        if not g: fails.append(f'classic_art.json: {game} not recorded'); continue
        if sorted(g.get('art', [])) != sorted(PICS[game]): fails.append(f'classic_art.json: {game} art list differs')
        for k in ('gameplay_role', 'calm', 'tests', 'native_gate'):
            if not g.get(k): fails.append(f'classic_art.json: {game} missing {k}')
    return fails


def load():
    paths = {p for p, _, _ in GAMES.values()}
    j = lambda p: json.load(open(R(p))) if os.path.exists(R(p)) else {}
    return ({p: read(p) for p in paths}, read('PoopMachine/Engine/ClassicArt.swift'), read('PoopMachine/Engine/DrawingKit.swift'),
            j('art/approved_baseline.json'), j('art/owner_approvals_2026-12-10_generated.json'),
            j('art/review/generated/provenance_generated.json'), j('art/handoff/classic_art.json'))


def tampers(args):
    src, classic, drawing, base, appr, prov, hand = args
    out = []
    def with_src(path, a, b):
        s = dict(src); s[path] = s[path].replace(a, b, 1); return (s, classic, drawing, base, appr, prov, hand)
    out.append(('bucket no longer a target', with_src(ADV, 'c.art(ClassicArt.sortBucket', 'c.art("decor"')))
    out.append(('hat no sound rate limit', with_src('PoopMachine/Games/AnimalSafariGame.swift', 'guard time - hatAt > 0.8', 'guard true')))
    out.append(('cloud voice unlimited', with_src(ADV, 'if time - cloudSaidAt > 4', 'if true')))
    out.append(('calm fall changed', (src, classic.replace('calmFall: CGFloat = 80', 'calmFall: CGFloat = 200'), drawing, base, appr, prov, hand)))
    out.append(('extra picture', (src, classic.replace('"obj_plush_foot"', '"obj_plush_foot", "obj_plush_penguin"', 1), drawing, base, appr, prov, hand)))
    out.append(('no fallback', (src, classic, drawing.replace('return false', 'return true'), base, appr, prov, hand)))
    out.append(('per-frame decode', with_src('PoopMachine/Games/ShapeCatcherGame.swift', 'ClassicArt.calmFall', 'ClassicArt.calmFall + (ArtLoader.image("x") == nil ? 0 : 0)')))
    out.append(('device check', with_src(LEARN, 'let fdt = calm ? 0 : CGFloat(dt)', 'let fdt = calm ? 0 : CGFloat(dt) * (UIDevice.current.userInterfaceIdiom == .pad ? 1 : 1)')))
    out.append(('calm path dropped', with_src(ADV, 'opacity: min(1, t / 0.18)', 'opacity: 1')))
    b2 = dict(base); b2.pop('PoopMachine/Art/Objects/obj_plush_hand.png', None)
    out.append(('unpinned art', (src, classic, drawing, b2, appr, prov, hand)))
    h2 = json.loads(json.dumps(hand)); h2['games'] = [g for g in h2.get('games', []) if g.get('game') != 'feelings']
    out.append(('unrecorded game', (src, classic, drawing, base, appr, prov, h2)))
    return out


args = load()
FAILS = check(*args)
missed = [name for name, t in tampers(args) if not check(*t)]
FAILS += [f'tamper not caught: {m}' for m in missed]

if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    print(f'classic art: {len(GAMES)} games, {sum(len(v) for v in PICS.values())} pictures, '
          f'{len(tampers(args)) - len(missed)}/{len(tampers(args))} tampers caught, {len(FAILS)} fails')
    raise SystemExit(1 if FAILS else 0)

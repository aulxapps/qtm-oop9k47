"""Shared helpers for the per-game local checks (scripts/check_<game>.py)."""
import os, re, json, io, contextlib, runpy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(rel): return open(os.path.join(ROOT, rel)).read()
def windows():
    """The 14 window shapes (name → (width, height, (top, bottom, left, right)))."""
    with contextlib.redirect_stdout(io.StringIO()): return runpy.run_path(os.path.join(ROOT, 'scripts/check_carwash_layout.py'))['WINDOWS']
def safe(Wd, Hd, ins):
    t, b, l, r = ins; return (-Wd / 2 + l, -Hd / 2 + b, Wd / 2 - r, Hd / 2 - t)
def back_button(s): return (s[0] + 14, s[3] - 82, s[0] + 86, s[3] - 10)
inter = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
sq = lambda p, h: (p[0] - h, p[1] - h, p[0] + h, p[1] + h)
inside = lambda rc, s: rc[0] >= s[0] - .5 and rc[1] >= s[1] - .5 and rc[2] <= s[2] + .5 and rc[3] <= s[3] + .5
def manifest(game): return [a[0] for a in json.load(open(os.path.join(ROOT, 'art/manifest.json')))['games'].get(game, {}).get('assets', [])]
def art(): return {os.path.splitext(f)[0] for _, _, fs in os.walk(os.path.join(ROOT, 'PoopMachine/Art')) for f in fs}
def standard(check, game, scene_class, world, scene, src, expected_assets, loaded, needles):
    """Manifest in step with the game, art really loaded, scene needles, offline, route and developer-only entry."""
    m = manifest(game)
    check(set(m) == set(expected_assets), f'art manifest does not match the game ({sorted(set(m) ^ set(expected_assets))})')
    for n in loaded: check(f'"{n}"' in scene, f'{n} is in the manifest but never loaded')
    for n in needles: check(n in scene, f'scene missing: {n}')
    check(not re.search(r'\b(URLSession|URLRequest|WKWebView)\b', scene + src), 'must stay offline')
    check(f'case .{game}: s = {scene_class}(size: sz)' in read('PoopMachine/Wonderverse/Library/GamePlayerView.swift'), 'no route')
    check(re.search(rf'id: "{game}".*world: \.{world}, kind: \.premium\(\.{game}\).*inDevelopment: true', read('PoopMachine/Wonderverse/GameCatalog.swift')) is not None,
          f'must be a developer-only {world.upper()} entry')
    have = sorted(n for n in m if n in art())
    return m, have

# ---- mirrors of Logic/PlayFrame.swift ----
_pf = read('PoopMachine/Wonderverse/Logic/PlayFrame.swift') if os.path.exists(os.path.join(ROOT, 'PoopMachine/Wonderverse/Logic/PlayFrame.swift')) else ''
_num = lambda name, d: float(re.search(rf'{name}(?:: Double)? = ([\d.]+)', _pf).group(1)) if _pf else d
WRONG_PAUSE, CORRECT_PAUSE, HINT_AFTER = _num('wrongPause', .7), _num('correctPause', 1.6), int(_num('hintAfterWrong', 2))
def frame(Wd, Hd, ins):
    s = safe(Wd, Hd, ins); back = back_button(s); fl, fr = back[2] + 10, s[2] - 10; band = back[1] - 10
    return dict(safe=s, back=back, progress=((fl + fr) / 2, (back[1] + back[3]) / 2), pscale=min(1, (fr - fl) / 150), band=band,
                body=(s[0] + 10, s[1] + 12, s[2] - 10, band), wide=(s[2] - s[0]) > (s[3] - s[1]) * 1.25)
class Pacing:                                            # mirror of ChoicePacing
    def __init__(s): s.wrong = 0; s.solved = False; s.ready = 0.0
    hint = property(lambda s: not s.solved and s.wrong >= HINT_AFTER)
    def choose(s, right, now):
        if s.solved or now < s.ready: return 'ignored'
        if right: s.solved = True; s.ready = now + CORRECT_PAUSE; return 'correct'
        s.wrong += 1; s.ready = now + WRONG_PAUSE; return 'hint' if s.hint else 'tryAgain'
    def next(s, now):
        if not s.solved or now < s.ready: return False
        s.__init__(); s.ready = now; return True
def choice_layout(Wd, Hd, ins, n, share=.5):             # mirror of ChoiceLayout.compute
    F = frame(Wd, Hd, ins); b = F['body']; bw, bh = b[2] - b[0], b[3] - b[1]; ch = bh * (1 - share); mx = (b[0] + b[2]) / 2
    cols = n if bw / n * .86 >= 84 else (n + 1) // 2; rows = (n + cols - 1) // cols; cw, chh = bw / cols, ch / rows
    size = min(cw * .86, chh * .86, 170); pitch = min(cw, size * 1.3); pts = []
    for k in range(n):
        r = k // cols; inrow = min(cols, n - r * cols); i = k % cols
        pts.append((mx + (i - (inrow - 1) / 2) * pitch, b[1] + ch - (r + .5) * chh))
    return dict(frame=F, prompt=(b[0], b[1] + ch + 8, b[2], b[3]), choices=pts, size=size)
def check_choice_layout(check, counts, share=.5, min_size=76, min_prompt=90):
    """A ChoiceGameScene's layout in every window shape; returns (smallest choice, smallest prompt height)."""
    ms = mp = 999
    for name, (Wd, Hd, ins) in windows().items():
        for n in counts:
            L = choice_layout(Wd, Hd, ins, n, share); F = L['frame']; cards = [sq(p, L['size'] / 2) for p in L['choices']]
            ms = min(ms, L['size']); mp = min(mp, L['prompt'][3] - L['prompt'][1])
            for k, rc in enumerate(cards + [L['prompt']]):
                check(inside(rc, F['safe']) and not inter(rc, F['back']) and rc[3] <= F['band'] + .5, f'{name} ({n} choices): part {k} outside the safe area or under the header')
                for q in (cards + [L['prompt']])[:k]: check(not inter(rc, q), f'{name} ({n} choices): parts overlap')
            check(L['size'] >= min_size, f'{name} ({n} choices): choices too small ({L["size"]:.0f} pt)')
            check(L['prompt'][3] - L['prompt'][1] >= min_prompt, f'{name} ({n} choices): prompt area too small ({L["prompt"][3] - L["prompt"][1]:.0f} pt)')
            check(F['pscale'] >= .6, f'{name}: progress dots do not fit')
    return ms, mp
def play_choice_rounds(check, rounds, right_of, wrong_of, advance):
    """Plays `rounds` rounds through Pacing: wrong choices pause and hint, mashing is ignored, the right one finishes.
    right_of()/wrong_of() give a right index and the wrong indices of the current round; advance() moves the rules on."""
    now = 0.0; p = Pacing(); trips = 0
    for n in range(rounds):
        wrongs = wrong_of(); check(not p.next(now + 99), 'a round ended before it was solved')
        if n % 3 == 0 and wrongs:
            check(p.choose(False, now) == ('hint' if HINT_AFTER == 1 else 'tryAgain'), 'first wrong choice'); check(p.choose(True, now + WRONG_PAUSE / 2) == 'ignored', 'mashing got through the pause')
            now += WRONG_PAUSE; check(p.choose(False, now) == 'hint' and p.hint, 'no hint after two wrong choices'); now += WRONG_PAUSE
        check(right_of() is not None, 'a round has no right answer'); check(p.choose(True, now) == 'correct' and p.choose(True, now + 9) == 'ignored', 'the right choice must finish the round once')
        check(not p.next(now + CORRECT_PAUSE - .05), 'the next round came too soon'); now += CORRECT_PAUSE; check(p.next(now) and p.wrong == 0 and not p.solved, 'the next round did not start fresh')
        trips += bool(advance())
    return trips
CHOICE_NEEDLES = ('ChoiceGameScene', 'override func isRight', 'override func advanceRound', 'override func choiceNode', 'override func choiceName', 'override var promptLine', 'override func buildPrompt')

_M = (1 << 64) - 1
class SplitMix:                                          # mirror of SplitMix (Logic/CarWashSurface.swift) + PlayFrame extension
    def __init__(s, seed): s.s = (seed + 0x9E3779B97F4A7C15) & _M
    def next(s):
        s.s = (s.s + 0x9E3779B97F4A7C15) & _M; z = s.s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _M; z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _M
        return z ^ (z >> 31)
    def unit(s): return (s.next() >> 11) / float(1 << 53)
    def below(s, n): return min(n - 1, int(s.unit() * n))
    def shuffled(s, a):
        a = list(a)
        for i in range(len(a) - 1, 0, -1):
            j = s.below(i + 1); a[i], a[j] = a[j], a[i]
        return a
def finish(game, FAILS, line):
    """Prints the evidence line (or nothing useful if failing); every check script ends with this."""
    print(line)

# ---- mirrors of Logic/StepsGame.swift ----
_sg = read('PoopMachine/Wonderverse/Logic/StepsGame.swift') if os.path.exists(os.path.join(ROOT, 'PoopMachine/Wonderverse/Logic/StepsGame.swift')) else ''
_n2 = lambda name, d: float(re.search(rf'{name}: Double = ([\d.]+)', _sg).group(1)) if _sg else d
REACTION_PAUSE, FINISH_PAUSE = _n2('reactionPause', .5), _n2('finishPause', 2.4)
def parse_plans(src):
    """Plans written one per line as `[.carry("id", ["a", "b"]), .tap("id", 3)],` → [[('carry', id, [..]) | ('tap', id, n)]]."""
    plans = []
    for line in src.split('\n'):
        if not re.match(r'\s+\[\.(carry|tap)\(', line): continue
        plans.append([(k, i, re.findall(r'"(\w+)"', a) if k == 'carry' else int(a)) for k, i, a in re.findall(r'\.(carry|tap)\("(\w+)", (\[[^\]]*\]|\d+)\)', line)])
    return plans
class Steps:                                             # mirror of StepsGame
    def __init__(s, plans): s.plans = plans; s.round = s.step = s.taps = s.rounds = 0; s.done = []; s.ready = 0.0; s.finished = False
    plan = property(lambda s: s.plans[s.round % len(s.plans)])
    cur = property(lambda s: None if s.finished else s.plan[s.step])
    def _fin(s, now):
        s.done, s.taps = [], 0
        if s.step + 1 < len(s.plan): s.step += 1; s.ready = now; return 'stepDone'
        s.finished = True; s.ready = now + FINISH_PAUSE; return 'allDone'
    def carry(s, item, now):
        c = s.cur
        if not c or c[0] != 'carry' or item not in c[2] or item in s.done: return 'ignored'
        s.done.append(item); return s._fin(now) if len(s.done) == len(c[2]) else 'more'
    def tap(s, now):
        c = s.cur
        if not c or c[0] != 'tap' or now < s.ready: return 'ignored'
        s.taps += 1; s.ready = now + REACTION_PAUSE; return s._fin(now) if s.taps == c[2] else 'more'
    def next(s, now):
        if not s.finished or now < s.ready: return False
        s.finished = False; s.step = s.taps = 0; s.done = []; s.round += 1; s.rounds += 1; s.ready = now; return True
def play_steps(check, plans, rounds=None):
    """Plays every plan (twice round the list by default) through the mirror: each thing counts once, things of other
    steps and extra presses are ignored, mashing waits, the round ends only after its last step and its pause."""
    check(plans and all(2 <= len(p) <= 6 for p in plans), 'every plan needs 2 to 6 steps')
    g = Steps(plans); now = 0.0; n = rounds or 2 * len(plans); steps = 0
    for r in range(n):
        plan = g.plan; check(len({s[1] for s in plan}) == len(plan), 'step ids repeat within a plan')
        for k, (kind, sid, arg) in enumerate(plan):
            check(g.cur and g.cur[1] == sid and g.step == k and not g.next(now + 99), f'{sid}: wrong step'); last = k == len(plan) - 1; want = 'allDone' if last else 'stepDone'
            if kind == 'carry':
                check(1 <= len(arg) <= 3 and len(set(arg)) == len(arg), f'{sid}: a carry step needs 1 to 3 different things'); check(g.tap(now) == 'ignored' and g.carry('nothing', now) == 'ignored', f'{sid}: something else counted')
                for j, item in enumerate(reversed(arg)):
                    res = g.carry(item, now); check(res == (want if j == len(arg) - 1 else 'more'), f'{sid}: {item} → {res}')
                    if j < len(arg) - 1: check(g.carry(item, now) == 'ignored', f'{sid}: {item} counted twice')
            else:
                check(1 <= arg <= 6, f'{sid}: 1 to 6 presses'); check(g.carry('nothing', now) == 'ignored', f'{sid}: carrying counted in a press step')
                for j in range(arg):
                    res = g.tap(now); check(res == (want if j == arg - 1 else 'more'), f'{sid}: press {j} → {res}')
                    if j < arg - 1: check(g.tap(now + REACTION_PAUSE / 2) == 'ignored', f'{sid}: mashing skipped the reaction')
                    now += REACTION_PAUSE
            steps += 1
        check(g.finished and g.cur is None and g.tap(now) == 'ignored' and not g.next(g.ready - .05), 'a finished round must wait before the next'); now = max(now, g.ready)
        check(g.next(now) and not g.next(now) and g.round == r + 1 and g.step == 0 and not g.finished, 'the next round did not begin')
    return n, steps
def steps_layout(Wd, Hd, ins):                           # mirror of StepsLayout.compute
    F = frame(Wd, Hd, ins); b = F['body']; bw, bh = b[2] - b[0], b[3] - b[1]; th = min(bh * .36, 150); mx = (b[0] + b[2]) / 2
    cell = bw / 3; item = min(cell * .82, th * .86, 120); pitch = min(cell, item * 1.5); ty = b[1] + th / 2
    return dict(frame=F, tray=(b[0], b[1], b[2], b[1] + th), hero=(b[0], b[1] + th + 8, b[2], b[3]), spots=[(mx + (k - 1) * pitch, ty) for k in range(3)], item=item, action=(mx, ty), r=min(46, th / 2 - 2))
def check_steps_layout(check):
    mi = mr = mh = 999
    for name, (Wd, Hd, ins) in windows().items():
        L = steps_layout(Wd, Hd, ins); F = L['frame']; mi, mr, mh = min(mi, L['item']), min(mr, L['r']), min(mh, L['hero'][3] - L['hero'][1])
        parts = [sq(p, L['item'] / 2) for p in L['spots']] + [L['hero']]
        for k, rc in enumerate(parts + [sq(L['action'], L['r'])]):
            check(inside(rc, F['safe']) and not inter(rc, F['back']) and rc[3] <= F['band'] + .5, f'{name}: part {k} outside the safe area or under the header')
        for k, rc in enumerate(parts):
            for q in parts[:k]: check(not inter(rc, q), f'{name}: parts overlap')
        check(not inter(sq(L['action'], L['r']), L['hero']), f'{name}: the button overlaps the stage')
        check(L['item'] >= 72 and 2 * L['r'] >= 72, f'{name}: tray things or button too small ({L["item"]:.0f}/{2 * L["r"]:.0f} pt)'); check(L['hero'][3] - L['hero'][1] >= 120, f'{name}: stage too small')
        check(L['hero'][3] <= Hd / 2 - 90 + 2, f'{name}: things cannot be carried onto the whole stage')
    return mi, 2 * mr, mh
STEPS_NEEDLES = ('StepsGameScene', 'override var plans', 'override func line(for', 'override var standIns', 'override var tripsKey')
def steps_game(check, game, scene_class, world, logic_file, extra_assets, loaded, needles=()):
    """The whole standard check of a StepsGameScene game; returns the evidence text."""
    src = read(f'PoopMachine/Wonderverse/Logic/{logic_file}'); scene = read(f'PoopMachine/Wonderverse/Games/{scene_class}.swift')
    plans = parse_plans(src); items = sorted({i for p in plans for k, _, a in p if k == 'carry' for i in a})
    stand = set(re.findall(r'"(\w+)": "', src)); check(set(items) <= stand, f'things without a development stand-in: {sorted(set(items) - stand)}')
    m, have = standard(check, game, scene_class, world, scene, src, set(extra_assets) | {'obj_' + i for i in items}, loaded, STEPS_NEEDLES + tuple(needles))
    check('override func buildHero' in scene or 'override var heroArt' in scene, 'the stage is never drawn')
    for p in plans:
        for _, sid, _ in p: check(f'"{sid}": "' in src or f'"{sid}"' in scene, f'step {sid} has no spoken line')
    n, steps = play_steps(check, plans); mi, mb, mh = check_steps_layout(check)
    return (f'{len(plans)} plans ({", ".join(" → ".join(s[1] for s in p) for p in plans)}); {n} rounds / {steps} steps played: each thing counts once, other things and extra presses ignored, '
            f'{REACTION_PAUSE}s between presses, {FINISH_PAUSE}s to enjoy a finished round, then the next plan; manifest in step ({len(m)} files, present: {", ".join(have) or "none"}); '
            f'route + developer-only {world.upper()} entry; offline. Layout in {len(windows())} window shapes: tray things ≥ {mi:.0f} pt, button ≥ {mb:.0f} pt, stage ≥ {mh:.0f} pt high')

# ---- mirror of Logic/QuizGame.swift ----
def parse_quiz(src):
    """Rounds written one per line as `.init("prompt", ["a", "b", "c"], 1),` → [(prompt, [choices], answer)]."""
    return [(p, re.findall(r'"([\w ]+)"', c), int(a)) for p, c, a in re.findall(r'^\s+\.init\("([\w ]+)", \[([^\]]*)\], (\d)\),', src, re.M)]
def quiz_shown(rounds, per, trip, i):
    p, ch, a = rounds[(trip * per + i) % len(rounds)]; order = SplitMix(trip * 613 + i + 17).shuffled(range(len(ch)))
    return p, [ch[k] for k in order], order.index(a)
QUIZ_NEEDLES = ('QuizGameScene', 'override var table', 'override func drawPrompt', 'override func drawChoice', 'override func question', 'override var tripsKey')
def quiz_game(check, game, scene_class, world, logic_file, assets, loaded, needles=()):
    """The whole standard check of a QuizGameScene game; returns (rounds, evidence text)."""
    src = read(f'PoopMachine/Wonderverse/Logic/{logic_file}'); scene = read(f'PoopMachine/Wonderverse/Games/{scene_class}.swift'); rounds = parse_quiz(src)
    per = int((re.search(r'override var perTrip: Int \{ (\d+) \}', scene) or re.search(r'()5', '5')).group(1) or 5)
    share = float((re.search(r'override var promptShare: CGFloat \{ ([\d.]+) \}', scene) or re.search(r'(0\.5)', '0.5')).group(1))
    check(len(rounds) >= 2 * per and len(rounds) % per == 0, f'the table needs a whole number of trips of {per} rounds, at least two ({len(rounds)} rounds)')
    for n, (p, ch, a) in enumerate(rounds):
        check(2 <= len(ch) <= 4 and len(set(ch)) == len(ch) and 0 <= a < len(ch), f'round {n} ({p}): 2 to 4 different choices and an answer among them')
        if n % per: check(rounds[n - 1][0] != p or rounds[n - 1][1][rounds[n - 1][2]] != ch[a], f'round {n}: the same question and answer twice running')
    m, have = standard(check, game, scene_class, world, scene, src, assets, loaded, QUIZ_NEEDLES + tuple(needles))
    trips_n = len(rounds) // per; pos = {}
    for trip in range(trips_n * 6):
        for i in range(per):
            p, ch, a = quiz_shown(rounds, per, trip, i); base = rounds[(trip * per + i) % len(rounds)]
            check(sorted(ch) == sorted(base[1]) and ch[a] == base[1][base[2]], 'shuffling changed the round'); pos.setdefault(len(ch), [0] * len(ch))[a] += 1
    check(all(min(v) >= sum(v) / len(v) * .5 for v in pos.values()), f'the answer sits in one place too often {pos}')
    st = {'trip': 0, 'i': 0}
    def adv():
        if st['i'] + 1 < per: st['i'] += 1; return False
        st['i'] = 0; st['trip'] += 1; return True
    cur = lambda: quiz_shown(rounds, per, st['trip'], st['i'])
    trips = play_choice_rounds(check, len(rounds) * 2, lambda: cur()[2], lambda: [k for k in range(len(cur()[1])) if k != cur()[2]], adv)
    check(trips == trips_n * 2, 'every trip of the table must be playable, twice round')
    ms, mp = check_choice_layout(check, sorted(pos), share)
    return rounds, (f'{len(rounds)} rounds = {trips_n} trips of {per}; every round has one right answer among {"/".join(map(str, sorted(pos)))} different choices, places shuffled (spread {pos}); '
                    f'{len(rounds) * 2} rounds played through the shared pacing (pause after wrong, hint after 2, {CORRECT_PAUSE}s after right); manifest in step ({len(m)} files, present: {", ".join(have) or "none"}); '
                    f'route + developer-only {world.upper()} entry; offline. Layout in {len(windows())} window shapes: cards ≥ {ms:.0f} pt, prompt area ≥ {mp:.0f} pt')
def run(game, title, body):
    """Standard wrapper: FAILS list + check(), runs body(check) → evidence, prints it. Returns FAILS."""
    fails = []
    def check(c, m):
        if not c: fails.append(f'{game}: {m}')
    print(f'{title}: {body(check)}'); return fails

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

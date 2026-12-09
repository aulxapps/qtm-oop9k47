"""Alphabet Village street: door tops never reach the back button or the star counter (exports FAILS for check_logic.py).

Mirror of VillageControlsLayout.streetGroundY + the door rectangle in AlphabetVillageScene.makeHouse
(house width min(0.56 W, 340) unchanged; door = 0.02…0.52 × house width above the house line), on the 14 window shapes of
scripts/check_carwash_layout.py, plus safe-area/size sweeps and live resizes (camera refit: scale
max(built W / new W, built H / new H), controls re-laid out in screen points). The baseline house line -0.18 H is kept
here only to prove the test sees the old iPhone SE landscape overlap. The street backdrop must still cover the window and
stay on the (possibly lowered) house line, first layout and after resizes."""
import itertools
import os
import runpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
def check(c, m):
    if not c: FAILS.append('village street: ' + m)

VL = runpy.run_path(os.path.join(ROOT, 'scripts/check_village_layout.py'))
WINDOWS, compute, rect, backdrop_fit = VL['W'], VL['compute'], VL['rect'], VL['backdrop_fit']
GROUND, DOOR_TOP, DOOR_BOT, BACK_CLR, STARS_CLR, MODE_CLR = 0.18, 0.52, 0.02, 8, 4, 4

# the mirror must describe the Swift source exactly
layout = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Logic/VillageControlsLayout.swift')).read()
scene = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift')).read()
for needle in ('static let groundFraction: CGFloat = 0.18, doorTopFraction: CGFloat = 0.52',
               'static let doorBottomFraction: CGFloat = 0.02',
               'static let doorBackClearance: CGFloat = 8, doorStarsClearance: CGFloat = 4, doorModeClearance: CGFloat = 4',
               'let topBar = min(L.backButton.minY - doorBackClearance, L.hud.y - hudSize.height / 2 - doorStarsClearance)',
               'let modeTop = L.mode.y + modeSize.height / 2 + doorModeClearance',
               'return max(min(usual, topBar - doorTopFraction * houseW), min(usual, modeTop - doorBottomFraction * houseW))'):
    check(needle in layout, f'VillageControlsLayout.swift no longer matches this mirror: {needle!r}')
for needle in ('houseW = min(W * 0.56, 340)',
               'groundY = VillageControlsLayout.streetGroundY(width: W, height: H,',
               'houseWidth: houseW)',
               'door.size = CGSize(width: houseW * 0.42, height: houseW * 0.5); door.anchorPoint = .zero',
               'door.position = CGPoint(x: -houseW * 0.21, y: houseW * 0.02)',
               'groundScreenY: groundY / k'):
    check(needle in scene, f'AlphabetVillageScene.swift no longer matches this mirror: {needle!r}')

def top_bar(Wd, Hd, ins):
    L = compute(Wd, Hd, ins); return L, min(L['back'][1] - BACK_CLR, L['hud'][1] - 22 - STARS_CLR)
def house_w(Wd, Hd, ins, baseline=False):
    return min(Wd * 0.56, 340)                                  # unchanged by the candidate
def ground(Wd, Hd, ins, baseline=False):
    usual = -Hd * GROUND
    if baseline: return usual
    L, tb = top_bar(Wd, Hd, ins); hw = house_w(Wd, Hd, ins); mode_top = rect(L['mode'], 150, 70)[3] + MODE_CLR
    return max(min(usual, tb - DOOR_TOP * hw), min(usual, mode_top - DOOR_BOT * hw))
def door_band(Wd, Hd, hw, k=1.0, g=None):
    """screen y of a door's bottom and top (any house: the street scrolls sideways)."""
    g = -Hd * GROUND if g is None else g; return (g + 0.02 * hw) / k, (g + DOOR_TOP * hw) / k
EPS = 1e-6
SHORT = []   # windows where a full-size door does not fit between the top bar and the mode button: improved, never worse, not claimed fixed
def problems(shown, built=None, baseline=False):
    """{'topbar': [...], 'other': [...]} when the street was built in `built` and is shown in `shown` (same window: no resize)."""
    built = built or shown; Wb, Hb, ib = built; Ws, Hs, is_ = shown
    hw = house_w(Wb, Hb, ib); g = ground(Wb, Hb, ib, baseline); k = max(Wb / Ws, Hb / Hs) if built != shown else 1.0
    L, tb = top_bar(Ws, Hs, is_); lo, hi = door_band(Wb, Hb, hw, k, g)
    t, b, l, r = is_; safe_top, safe_bot = Hs / 2 - t, -Hs / 2 + b
    top, other = [], []
    if hi > L['back'][1] - BACK_CLR + EPS: top.append(f'door top {hi:.1f} within {BACK_CLR} pt of the back button (bottom {L["back"][1]:.1f})')
    if hi > L['hud'][1] - 22 - STARS_CLR + EPS: top.append(f'door top {hi:.1f} within {STARS_CLR} pt of the stars (bottom {L["hud"][1] - 22:.1f})')
    mode_top = rect(L['mode'], 150, 70)[3]
    if lo < mode_top + MODE_CLR - EPS: other.append('door bottom reaches the mode button')
    if hi > safe_top + EPS or lo < safe_bot - EPS: other.append('door outside the safe area vertically')
    if 0.42 * hw / k < 44 - EPS: other.append('door narrower than a 44 pt tap target')
    sc, cy = backdrop_fit(Ws, Hs, g / k); tw, th = 1024 * sc, 1536 * sc         # backdrop: covers and stays on the house line
    if not (tw >= Ws and cy + th / 2 >= Hs / 2 - .5 and cy - th / 2 <= -Hs / 2 + .5) or abs(cy + th / 2 - 1044 * sc - g / k) > .01:
        other.append('street backdrop does not cover or leaves the house line')
    return {'topbar': top, 'other': other}, hw, (lo, hi), L
def verdict(name, shown, built=None):
    """candidate: never reaches the top bar; adds no problem the old layout did not already have. -> pre-existing list"""
    c, _, (_, hi_c), _ = problems(shown, built); o, _, (_, hi_o), _ = problems(shown, built, baseline=True)
    Ls, tbs = top_bar(*shown); room = tbs - (rect(Ls['mode'], 150, 70)[3] + MODE_CLR)   # space between top bar and mode button
    hw_shown = house_w(*(built or shown)) / (max(built[0] / shown[0], built[1] / shown[1]) if built and built != shown else 1.0)
    if room >= (DOOR_TOP - DOOR_BOT) * hw_shown - EPS: check(not c['topbar'], f'{name}: ' + '; '.join(c['topbar']))
    else:
        check(hi_c <= hi_o + EPS, f'{name}: door top {hi_c:.1f} higher than before ({hi_o:.1f})')
        if c['topbar']: SHORT.append(name)
    new = [x for x in c['other'] if x not in o['other']]
    check(not new, f'{name}: new problem(s) ' + '; '.join(new))
    return [x for x in c['other'] if x in o['other']]

# 1. baseline really fails iPhone SE landscape (top bar), and only there
base_bad = {n: problems(v, baseline=True)[0]['topbar'] for n, v in WINDOWS.items()}
check(bool(base_bad['iPhone SE landscape']), 'test sanity: the old formula should fail iPhone SE landscape')
check(all(not v for n, v in base_bad.items() if n != 'iPhone SE landscape'), f'test sanity: old formula failing elsewhere {[n for n, v in base_bad.items() if v]}')
# 2. candidate: the 14 reviewed windows, first layout
rows, pre = [], {}
for n, v in WINDOWS.items():
    p_ = verdict(n, v); pre.update({f'{n}': p_} if p_ else {})
    _, hw, (lo, hi), L = problems(v); gb, gc = ground(*v, baseline=True), ground(*v)
    if n != 'iPhone SE landscape': check(abs(gb - gc) < 1e-9, f'{n}: house line moved {gb:.1f} -> {gc:.1f} (normal look must stay)')
    rows.append((n, gb, gc, door_band(v[0], v[1], hw, 1, gb)[1], hi, L['back'][1], L['hud'][1] - 22, lo, hw))
# 3. live resizes between every pair of the 14 windows (built in A, shown in B): top bar always clear, nothing new
pairs = 0
for a, b in itertools.permutations(WINDOWS, 2):
    p_ = verdict(f'built {a}, shown {b}', WINDOWS[b], WINDOWS[a]); pairs += 1
    if p_: pre[f'built {a}, shown {b}'] = p_
# 4. realistic size / safe-area sweeps by window class, first layout + resizes inside the class
CLASSES = {
    'phone portrait': [(Wd, Hd, ins) for Wd in range(320, 441, 20) for Hd in range(568, 957, 34) for ins in ((20, 0, 0, 0), (47, 34, 0, 0), (59, 34, 0, 0), (62, 34, 0, 0))],
    'phone landscape': [(Wd, Hd, ins) for Wd in range(568, 957, 34) for Hd in range(320, 441, 20) for ins in ((0, 0, 0, 0), (0, 21, 47, 47), (0, 21, 59, 59), (0, 21, 62, 62))],
    'iPad / Stage Manager windows': [(Wd, Hd, ins) for Wd in range(320, 1377, 48) for Hd in range(375, 1377, 48) for ins in ((0, 0, 0, 0), (24, 20, 0, 0))],
    'iPhone Duo': [(Wd, Hd, ins) for Wd in (390, 448, 678, 900) for Hd in (840, 844, 852, 860) for ins in ((59, 34, 0, 0), (24, 20, 24, 0), (24, 20, 0, 24))]}
sweeps = resizes = 0
for cname, vs in CLASSES.items():
    for v in vs:
        sweeps += 1; p_ = verdict(f'{cname} {v}', v)
        if p_: pre[f'{cname} {v}'] = p_
    if cname.startswith('phone'): continue                       # a phone never resizes to another phone's size: only rotation (below)
    for i in range(0, len(vs), 2):                                # deterministic spread of live resizes inside the class
        a, b = vs[i], vs[(i * 7919 + 13) % len(vs)]
        if a == b: continue
        resizes += 1; p_ = verdict(f'{cname} resize {a} -> {b}', b, a)
        if p_: pre[f'{cname} resize {a} -> {b}'] = p_
# phone rotation: the same device turned (portrait top inset moves to the sides, home indicator 34 -> 21)
for Wd, Hd, (t, b_, l, r) in CLASSES['phone portrait']:
    land = (Hd, Wd, (0, 21 if b_ else 0, t if t > 20 else 0, t if t > 20 else 0))
    for a, b in (((Wd, Hd, (t, b_, l, r)), land), (land, (Wd, Hd, (t, b_, l, r)))):
        resizes += 1; p_ = verdict(f'rotation {a} -> {b}', b, a)
        if p_: pre[f'rotation {a} -> {b}'] = p_
changed = [r for r in rows if abs(r[1] - r[2]) > 1e-9]; se = next(r for r in rows if r[0] == 'iPhone SE landscape')
print(f'Village street doors: 14 window shapes + {pairs} live-resize pairs + {sweeps} realistic size/inset sweeps + {resizes} realistic resizes (iPad/Stage Manager, Duo fold, phone rotation); '
      f'old formula fails only iPhone SE landscape (door top {se[3]:.1f} pt vs back button bottom {se[5]:.1f}, stars bottom {se[6]:.1f}); '
      f'candidate changes only {", ".join(f"{r[0]} house line {r[1]:.1f}->{r[2]:.1f} pt (door top {r[3]:.1f}->{r[4]:.1f}), house size unchanged" for r in changed)}; '
      f'pre-existing, unchanged (old layout identical): {len(pre)} cases; '
      f'windows too short for a full-size door between top bar and mode button (improved, never worse, not claimed fixed): {len(SHORT)}; {len(FAILS)} fails')
if __name__ == '__main__':
    for f in FAILS[:40]: print('FAIL', f)
    if os.environ.get('VILLAGE_STREET_TABLE'):
        for r in rows: print(f'{r[0]:38} house {r[8]:6.1f}  line {r[1]:7.1f} -> {r[2]:7.1f}  door top {r[3]:6.1f} -> {r[4]:6.1f}  door bottom {r[7]:7.1f}  back bottom {r[5]:6.1f}  stars bottom {r[6]:6.1f}')
        kinds = {}
        for k_, v_ in pre.items():
            for x in v_: kinds.setdefault(x, []).append(k_)
        for x, ks in sorted(kinds.items()): print(f'pre-existing ({len(ks)}): {x}; e.g. {ks[0]}')
        print(f'too short to clear both ({len(SHORT)}): tallest {max((int(n.split(", ")[1]) for n in SHORT if n.count("(") >= 2 and "resize" not in n and "rotation" not in n and "built" not in n), default=0)} pt; e.g. {SHORT[:3]}')
    raise SystemExit(1 if FAILS else 0)

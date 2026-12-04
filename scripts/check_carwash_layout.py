"""Mirror of PoopMachine/Wonderverse/Logic/CarWashLayout.swift + the touch dispatch order in CarWashScene, run across
window sizes with realistic safe-area insets (portrait/landscape iPhone, iPad, narrow Split View, iPhone Duo-style
outer/inner windows with asymmetric insets). Exports FAILS for scripts/check_logic.py."""
import math
FAILS = []
def check(c, m):
    if not c: FAILS.append('layout: ' + m)

def compute(W, H, ins, nt=6, np_=6, car_aspect=702/1263, guide_aspect=0.63, backplate=True):
    t, b, l, r = ins
    L = {}; wide = W / H > 1.15; L['wide'] = wide
    sx0, sy0, sw, sh = -W/2 + l, -H/2 + b, W - l - r, H - t - b
    safe = (sx0, sy0, sx0 + sw, sy0 + sh)
    back = (-W/2 + l + 14, H/2 - t - 10 - 72, -W/2 + l + 14 + 72, H/2 - t - 10)
    L['back'] = back; n = max(1, nt); dw, dh = 210, 80; pr = 34
    if wide:
        colX = safe[2] - 50; top = min(safe[3] - 26, back[1] + 72); bottom = safe[1] + 26
        gap = min((top - bottom) / n, 120); mid = (top + bottom) / 2
        L['tools'] = [(colX, mid + ((n - 1) / 2 - i) * gap) for i in range(nt)]
        L['hit'] = gap / 2; L['scale'] = min(1, gap * .42 / 44)
        potY = safe[1] + pr + 6; pg = min(W / 6.5, 80)
        L['pots'] = [((i - (np_ - 1) / 2) * pg, potY) for i in range(np_)]
        L['drive'] = (0, safe[3] - dh / 2 - 8)
        floorTop = potY + pr + 8; ceiling = L['drive'][1] - dh / 2 - 8
        L['carW'] = max(120, min(W * .58, 560, 2 * (colX - L['hit'] - 16), (ceiling - floorTop) / car_aspect)); L['ground'] = floorTop
    else:
        gap = min(sw / n, 120); rowY = safe[1] + max(gap / 2, 44) + 14
        L['tools'] = [((sx0 + sw / 2) + (i - (n - 1) / 2) * gap, rowY) for i in range(nt)]
        L['hit'] = gap / 2; L['scale'] = min(1, gap * .42 / 44)
        potY = rowY + L['hit'] + pr + 6; pg = min((sw - 2 * pr - 8) / max(1, np_ - 1), 80); L['potScale'] = min(1, pg / (2 * pr + 4))
        L['pots'] = [((sx0 + sw / 2) + (i - (np_ - 1) / 2) * pg, potY) for i in range(np_)]
        dx = sx0 + sw / 2
        dy = min(safe[3] - dh / 2 - 8, back[1] - dh / 2 - 12)
        if dx - dw / 2 > back[2] + 8: dy = safe[3] - dh / 2 - 8
        L['drive'] = (dx, dy)
        floorTop = potY + pr + 8
        L['carW'] = min(W * .82, 560, H * .8, sw - 16); L['ground'] = max(floorTop, -H * .22 if backplate else -H * .06)
    L['carH'] = L['carW'] * car_aspect
    car = (-L['carW'] / 2, L['ground'], L['carW'] / 2, L['ground'] + L['carH'])
    gh = min(H * .16, 200)
    grect = lambda p, h: (p[0] - h * guide_aspect / 2, p[1], p[0] + h * guide_aspect / 2, p[1] + h)
    toolLeft = (L['tools'][0][0] - L['hit']) if wide else safe[2]
    if toolLeft - car[2] - 16 >= gh * guide_aspect:
        g = ((car[2] + toolLeft) / 2, L['ground'])
    else:
        driveBottom = L['drive'][1] - dh / 2 - 8
        gh = min(gh, max(60, driveBottom - car[3] - 12))
        g = (min(safe[2] - gh * guide_aspect / 2 - 8, car[2] - gh * guide_aspect / 2), car[3] + 8)
        drect = (L['drive'][0] - dw / 2, L['drive'][1] - dh / 2, L['drive'][0] + dw / 2, L['drive'][1] + dh / 2)
        if inter(grect(g, gh), drect):
            g = (safe[2] - gh * guide_aspect / 2 - 8, g[1])
            if grect(g, gh)[0] < L['drive'][0] + dw / 2: gh = 0
    L['guide'] = grect(g, gh) if gh > 0 else None
    L['car'] = car; L['safe'] = safe
    return L

def inter(a, b, pad=0): return a[0] < b[2] + pad and b[0] < a[2] + pad and a[1] < b[3] + pad and b[1] < a[3] + pad
def circ_rect(c, r, rc): return inter((c[0] - r, c[1] - r, c[0] + r, c[1] + r), rc)
def inside(rc, safe): return rc[0] >= safe[0] - .5 and rc[1] >= safe[1] - .5 and rc[2] <= safe[2] + .5 and rc[3] <= safe[3] + .5

WINDOWS = {   # name: (W, H, (top, bottom, left, right))
    'iPhone 17 Pro portrait': (402, 874, (62, 34, 0, 0)), 'iPhone 17 Pro landscape': (874, 402, (0, 21, 62, 62)),
    'iPhone SE portrait': (375, 667, (20, 0, 0, 0)), 'iPhone SE landscape': (667, 375, (0, 0, 0, 0)),
    'iPhone Pro Max portrait': (440, 956, (62, 34, 0, 0)),
    'iPad 13" portrait': (1032, 1376, (24, 20, 0, 0)), 'iPad 13" landscape': (1376, 1032, (24, 20, 0, 0)),
    'iPad Split View 1/3': (320, 1032, (24, 20, 0, 0)), 'iPad Split View 1/2 landscape': (678, 1032, (24, 20, 0, 0)),
    'iPad Slide Over': (320, 960, (24, 20, 0, 0)), 'Stage Manager short window': (700, 420, (0, 0, 0, 0)),
    'iPhone Duo outer (compact)': (390, 844, (59, 34, 0, 0)),
    'iPhone Duo inner (asymmetric insets)': (900, 860, (24, 20, 24, 0)),
    'iPhone Duo Split View half': (448, 860, (24, 20, 24, 0)),
}
worst = 99
for name, (W, H, ins) in WINDOWS.items():
    L = compute(W, H, ins); hr = L['hit']; worst = min(worst, hr)
    check(hr >= 22, f'{name}: tool hit radius {hr:.1f} < 22')
    vis = 44 * L['scale']
    for i, c in enumerate(L['tools']):
        check(inside((c[0] - vis, c[1] - vis, c[0] + vis, c[1] + vis), L['safe']), f'{name}: tool {i} outside safe area')
        check(not circ_rect(c, hr, L['back']), f'{name}: tool {i} under back button')
        check(not circ_rect(c, hr, L['car']), f'{name}: tool {i} hit area covers the car')
        d = L['drive']; check(not circ_rect(c, hr, (d[0] - 105, d[1] - 40, d[0] + 105, d[1] + 40)), f'{name}: tool {i} vs drive button')
        if L['guide']: check(not circ_rect(c, hr, L['guide']), f'{name}: tool {i} vs Panda')
        for p in L['pots']: check(math.dist(c, p) >= hr + 34 * L.get('potScale', 1) - .5, f'{name}: tool {i} vs pot')
    ps = 34 * L.get('potScale', 1)
    for j, p in enumerate(L['pots']):
        check(inside((p[0] - ps, p[1] - ps, p[0] + ps, p[1] + ps), L['safe']), f'{name}: pot {j} outside safe area')
        if j: check(math.dist(p, L['pots'][j - 1]) >= 2 * ps, f'{name}: pots {j-1}/{j} overlap')
        check(ps >= 22, f'{name}: pot {j} too small to tap ({ps:.0f})')
        check(not circ_rect(p, 34, L['back']), f'{name}: pot {j} under back button')
        check(not circ_rect(p, 34, L['car']), f'{name}: pot {j} covers the car')
    d = L['drive']; dr = (d[0] - 105, d[1] - 40, d[0] + 105, d[1] + 40)
    check(inside(dr, L['safe']), f'{name}: drive button outside safe area')
    check(not inter(dr, L['back']), f'{name}: drive button under back button')
    check(not inter(dr, L['car']), f'{name}: drive button covers the car')
    if L['guide']:
        check(not inter(L['guide'], L['car']), f'{name}: Panda covers the car')
        check(not inter(L['guide'], dr), f'{name}: Panda vs drive button')
        check(not inter(L['guide'], L['back']), f'{name}: Panda under back button')
    check(L['carW'] >= 0.5 * min(W, 560) * (0.58 if L['wide'] else 0.82) * 0.6, f'{name}: car too small ({L["carW"]:.0f})')
    check(inside(L['car'], (-W/2, -H/2, W/2, H/2)), f'{name}: car off screen')
print(f'Car Wash layout: {len(WINDOWS)} window shapes; tools/pots/drive/Panda/back button/car overlap + safe-area '
      f'checks; smallest tool hit radius {worst:.1f} pt')

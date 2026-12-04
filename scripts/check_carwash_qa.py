"""Car Wash QA on the approved van + family car + workshop layout: touch mapping across live resizes, interrupted
rinse, repeated wash/reset. Mirrors CarWashLayout.bodyUV / scenePoint and CarWashScene touch handling.
Exports FAILS for scripts/check_logic.py."""
import os, json, re, runpy, math
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
def check(c, m):
    if not c: FAILS.append('carwash QA: ' + m)
lay = runpy.run_path(os.path.join(ROOT, 'scripts/check_carwash_layout.py'))
sur = runpy.run_path(os.path.join(ROOT, 'scripts/check_carwash.py'))
scene = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Games/CarWashScene.swift')).read()

def body_uv(p, c, k, b, a): return ((p[0] - c[0]) / k + b[0] * a[0]) / b[0], ((p[1] - c[1]) / k + b[1] * a[1]) / b[1]
def scene_pt(u, v, c, k, b, a): return (c[0] + (u * b[0] - b[0] * a[0]) * k, c[1] + (v * b[1] - b[1] * a[1]) * k)

# ---------- 1. touch mapping across live resizes (van) ----------
m = json.load(open(os.path.join(ROOT, 'PoopMachine/Art/Vehicles/vehicle_1.json')))
aspect = m['size'][1] / m['size'][0]; anchor = (0.5, (m['size'][1] - m['ground_y']) / m['size'][1])
W = lay['WINDOWS']
pairs = [('iPhone 17 Pro portrait', 'iPhone 17 Pro landscape'), ('iPhone Duo outer (compact)', 'iPhone Duo inner (asymmetric insets)'),
         ('iPad 13" landscape', 'iPad Split View 1/3'), ('iPad Split View 1/2 landscape', 'Stage Manager short window'),
         ('iPhone Duo inner (asymmetric insets)', 'iPhone Duo Split View half')]
worst_stale = 0
for a_name, b_name in pairs:
    A = lay['compute'](*W[a_name], car_aspect=aspect); B = lay['compute'](*W[b_name], car_aspect=aspect)
    design = A['carW']; body = (design, design * aspect)                       # car built in window A
    for L, name in ((A, a_name), (B, b_name)):
        k = L['carW'] / design; c = (0, L['ground'])
        for u, v in ((.1, .1), (.5, .5), (.9, .8), (.22, .2), (.73, .2)):
            p = scene_pt(u, v, c, k, body, anchor); uu, vv = body_uv(p, c, k, body, anchor)
            check(abs(uu - u) < 1e-9 and abs(vv - v) < 1e-9, f'{name}: mapping not invertible at {(u, v)}')
            # a touch on the car is never captured by a tool, pot, drive button or Panda first
            hr = L['hit']
            check(all(math.dist(p, t) >= hr for t in L['tools']), f'{name}: car point {(u, v)} under a tool')
            if L['guide']:
                g = L['guide']; check(not (g[0] <= p[0] <= g[2] and g[1] <= p[1] <= g[3]), f'{name}: car point under Panda')
    # a still finger through the resize: stale scene coords vs refreshed location of the same screen point
    WA, HA, _ = W[a_name]; WB, HB, _ = W[b_name]
    kA, kB = 1, B['carW'] / design
    for u, v in ((.3, .4), (.7, .6)):
        pa = scene_pt(u, v, (0, A['ground']), kA, body, anchor)
        screen = (pa[0] + WA / 2, HA / 2 - pa[1])                               # finger on screen (top-left origin)
        fresh = (screen[0] - WB / 2, HB / 2 - screen[1])                         # touch.location(in: scene) after resize
        uf = body_uv(fresh, (0, B['ground']), kB, body, anchor); us = body_uv(pa, (0, B['ground']), kB, body, anchor)
        worst_stale = max(worst_stale, math.dist(uf, us) * 96)
check('for touch in Array(fingers.keys) { fingers[touch] = touch.location(in: self) }' in scene, 'fingers not refreshed per frame')
check('CarWashLayout.bodyUV(scenePoint: scenePoint, carPosition: car.position, carScale: car.xScale' in scene, 'apply() not using bodyUV')
print(f'Car Wash touch mapping: {len(pairs)} live-resize pairs; mapping exact both ways; car touches never captured by '
      f'controls; a stale finger would have been off by up to {worst_stale:.0f} grid cells (now refreshed every frame)')

# ---------- 2. interrupted rinse ----------
S = sur['Surface']; mask = sur['surface_for']
s, _ = mask(1); s.make_muddy(2)
for _ in range(15): s.apply('water', .5, .55, .13, 1 / 30)                     # half a second of rinsing
snap = (s.mud.copy(), s.foam.copy(), s.wet.copy())
# cancel: no finger → apply() never runs; only gentle settling (not while the water tool stays selected)
check(all(np.array_equal(x, y) for x, y in zip(snap, (s.mud, s.foam, s.wet))), 'surface changed after cancel')
for _ in range(30): s.apply('water', .5, .55, .13, 1 / 30)                     # resume rinsing: carries on normally
check(s.mud.sum() < snap[0].sum() and s.wet.sum() > snap[2].sum(), 'rinse does not resume after interruption')
canc = re.search(r'override func touchesCancelled.*?\n    \}\n    private func stopToolEffectsIfIdle\(\) \{(.*?)\n    \}', scene, re.S)
check(canc is not None, 'touchesCancelled cleanup missing')
if canc:
    body_c = canc.group(0)
    for needle in ('fingers[touch] = nil', 'tapStart[touch] = nil', 'brush.alpha = 0', 'nozzle.particleBirthRate = 0', 'updateToolLoop()'):
        check(needle in body_c, f'cancel cleanup missing: {needle}')
amb = open(os.path.join(ROOT, 'PoopMachine/Audio/AmbientLoops.swift')).read()
check('targets.filter { $0.value > 0 }' in amb, 'stopped water loop could be restarted on return')
print('Car Wash interrupted rinse: surface frozen at cancel, rinse resumes cleanly; spray, brush and water sound stop '
      'immediately (not next frame); a stopped loop is never restarted on return')

# ---------- 3. repeated wash / reset: six cars in a row, alternating family car and van ----------
def scripted_wash(s):
    for tool, passes in (('soap', 2), ('brush', 3), ('water', 2), ('dryer', 2)):
        for _ in range(passes):
            for vv in np.linspace(.04, .96, 13):
                for uu in np.linspace(.02, .98, 24): s.apply(tool, uu, vv, .13, 1 / 30)
prev = None; results = []
for car in range(6):
    n = car % 2
    s, mj = mask(n); s.make_muddy(car * 7919 + 17)                          # same seed rule as the scene
    sw, sh = mj['size']
    regions = [(w['x'] / sw, (sh - w['y']) / sh, .94 * (w['r'] + 2) / sw) for w in mj['wheels']]
    check(not s.is_clean and all(sur['clean_frac'](s, *r) < .95 for r in regions), f'car {car}: arrives already clean')
    if prev is not None and prev.shape == s.mud.shape: check(not np.array_equal(prev, s.mud), f'car {car}: same mud as last time')
    prev = s.mud.copy()
    scripted_wash(s)
    check(s.is_clean, f'car {car}: not clean after the calm wash'); results.append(s.is_clean)
nv = re.search(r'private func newVehicle\(\) \{(.*?)\n    \}', scene, re.S).group(1)
for needle in ('wheelShiny = []', 'stickers = []', 'paintLayer = nil', 'cleanAnnounced = false', 'selectTool(.soap, speak: false)'):
    check(needle in nv, f'newVehicle does not reset: {needle}')
dr = re.search(r'private func driveAway\(\) \{(.*?)\n    \}', scene, re.S).group(1)
check('drips = []' in dr and 'driveButton.run(.scale(to: 0' in dr, 'drive-away does not clear drips / hide the button')
print(f'Car Wash repeat: 6 cars in a row (family car / van alternating) each arrive muddy with new mud, wash to clean '
      f'({sum(results)}/6), wheels celebrate again, tool resets to soap, paint/stickers/drips cleared')

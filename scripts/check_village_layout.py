"""Mirror of VillageControlsLayout.swift across the same window shapes as the Car Wash layout check (exports FAILS)."""
import os, runpy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
def check(c, m):
    if not c: FAILS.append('village layout: ' + m)
W = runpy.run_path(os.path.join(ROOT, 'scripts/check_carwash_layout.py'))['WINDOWS']
def inter(a, b): return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
def rect(c, w, h): return (c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2)
def compute(Wd, Hd, ins):
    t, b, l, r = ins
    back = (-Wd / 2 + l + 14, Hd / 2 - t - 82, -Wd / 2 + l + 86, Hd / 2 - t - 10)
    mode = (Wd / 2 - r - 12 - 75, -Hd / 2 + b + 12 + 35)
    bb = (back[0] - 8, back[1] - 8, back[2] + 8, back[3] + 8)
    def clear(w, h, top):
        rc = (-w / 2, Hd / 2 - top - h / 2, w / 2, Hd / 2 - top + h / 2)
        return back[1] - 12 - h / 2 if inter(rc, bb) else Hd / 2 - top
    short = Hd < 560; sl, sr = max(14, l + 6), max(14, r + 6); ts, es = 1, 1
    if short:
        top_i, bot_i = t + 90, max(12, b + 8); ts = .72; es = 36 / 42
        title = (back[2] + 10 + 170 * .72 / 2, (back[1] + back[3]) / 2)
        exit_ = (Wd / 2 - r - 14 - 36, Hd / 2 - t - 10 - 36)
    else:
        top_i, bot_i = max(140, t + 94), max(120, b + 106)
        exit_ = (0, -Hd / 2 + bot_i - 6 - 42)
        ty = Hd / 2 - (top_i - 4 - 45); tx = 0
        if inter((-85, ty - 45, 85, ty + 45), bb):
            left, right = back[2] + 8, Wd / 2 - r - 4; ts = min(1, (right - left) / 170); tx = (left + right) / 2
        title = (tx, ty)
    panel = (-Wd / 2 + sl, -Hd / 2 + bot_i, Wd / 2 - sr, Hd / 2 - top_i)
    obj = min(min(Wd, Hd) * .3, (panel[3] - panel[1]) * .42)
    return dict(back=back, mode=mode, exit=exit_, exit_scale=es, hud=(0, clear(250, 44, max(70, t + 40))), title=title, title_scale=ts,
                panel=panel, short=short, obj=obj)
ROOMS = []
for name, (Wd, Hd, ins) in W.items():
    L = compute(Wd, Hd, ins); t, b, l, r = ins
    safe = (-Wd / 2 + l, -Hd / 2 + b, Wd / 2 - r, Hd / 2 - t)
    inside = lambda rc: rc[0] >= safe[0] - .5 and rc[1] >= safe[1] - .5 and rc[2] <= safe[2] + .5 and rc[3] <= safe[3] + .5
    ts, es = L['title_scale'], L['exit_scale']
    street = dict(mode=rect(L['mode'], 150, 70), hud=rect(L['hud'], 250, 44))
    roomc = dict(exit=rect(L['exit'], 84 * es, 84 * es), title=rect(L['title'], 170 * ts, 90 * ts))
    for k, rc in {**street, **roomc}.items():
        check(inside(rc), f'{name}: {k} outside safe area')
        check(not inter(rc, L['back']), f'{name}: {k} under the back button')
    p = L['panel']; pw, ph = p[2] - p[0], p[3] - p[1]
    check(inside(p), f'{name}: room panel outside safe area')
    for k, rc in roomc.items(): check(not inter(rc, p), f'{name}: {k} sits on the room art')
    check(not inter(L['back'], p), f'{name}: back button sits on the room art')
    check(not inter(roomc['exit'], roomc['title']), f'{name}: exit vs title')
    check(ts >= 0.7, f'{name}: room title shrunk too far ({ts:.2f})')
    check(50 * es >= 22 and 42 * es >= 30, f'{name}: exit too small')
    check(ph >= 250 and pw >= 280, f'{name}: room too small ({pw:.0f}×{ph:.0f})')
    check(L['obj'] >= 88, f'{name}: room objects too small ({L["obj"]:.0f} pt)')
    check(L['obj'] <= ph * .45, f'{name}: room objects too tall for the room')
    old_h = Hd - 260
    if L['short']: check(ph > 1.8 * old_h, f'{name}: short mode should give a much taller room ({ph:.0f} vs {old_h:.0f})')
    ROOMS.append((name, round(pw), round(ph), round(L['obj'])))
    # before the fix: mode at (W/2-95, -H/2+70) and HUD at H/2-70 regardless of insets
    old_mode = rect((Wd / 2 - 95, -Hd / 2 + 70), 150, 70)
    if r > 20: check(not inside(old_mode), f'{name}: expected the old mode button to break here (test sanity)')
# street backdrop: covers every window and stays ground-locked, at first layout and after a live resize
def backdrop_fit(Wd, Hd, g, tw=1024, th=1536):
    gy = th * 1044 / 1536; sc = max(Wd / tw, (Hd / 2 - g) / gy, (g + Hd / 2) / (th - gy)) * 1.004
    return sc, g + (gy - th / 2) * sc
names = list(W)
for name in names:
    Wd, Hd, _ = W[name]
    for other in [name] + [n for n in names if n != name][:4]:            # built in `other`, shown in `name`
        Wo, Ho, _ = W[other]; k = max(Wo / Wd, Ho / Hd) if other != name else 1
        g = (-Ho * .18) / k                                                 # street ground on screen
        sc, cy = backdrop_fit(Wd, Hd, g); tw, th = 1024 * sc, 1536 * sc
        check(tw >= Wd and cy + th / 2 >= Hd / 2 - .5 and cy - th / 2 <= -Hd / 2 + .5, f'{name} (built {other}): street backdrop does not cover the window')
        ground_on_art = cy + th / 2 - 1044 * sc
        check(abs(ground_on_art - g) < .01, f'{name} (built {other}): backdrop ground row off the house line')
    old_w = Hd * 1024 / 1536
    if Wd > Hd: check(old_w < Wd, f'{name}: expected the old height-only fit to leave gaps here (test sanity)')
village = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift')).read()
tb = village[village.index('override func touchesBegan'):]
check(tb.index('if let r = room, let pg = roomPlay') < tb.index('VillageControlsLayout.modeHitRadius'), 'room must take touches before the street mode button')
check('r.zPosition = 500' in village or 'let r = SKNode(); r.zPosition = 500' in village, 'room must cover the street controls')
smallest = min(ROOMS, key=lambda r: r[2])
print(f'Village controls + room + street backdrop: {len(W)} window shapes (+56 live-resize pairs for the backdrop) — mode, exit, stars, title, room panel inside the safe area; backdrop always covers and stays on the house line; nothing '
      f'on the room art or under the back button; smallest room {smallest[1]}×{smallest[2]} pt ({smallest[0]}), objects ≥ {min(r[3] for r in ROOMS)} pt')

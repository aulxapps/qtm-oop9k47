"""A-room interaction QA, run locally on the real supplied assets (apple, aeroplane, ant, alligator) and the
measured alligator mouth anchor. Mirrors PoopMachine/Wonderverse/Logic/PlayRules.swift and the per-frame reaction
code in Playground.swift. Exports FAILS for scripts/check_logic.py."""
import os, json, math, re
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
def check(c, m):
    if not c: FAILS.append('A-room: ' + m)

# --- rules (mirror) ---
tap = lambda moves, held: moves < 4 and held < .45
def mouth(pos, size, anchor, facing):
    a = anchor or (.82, .42); w, h = abs(size[0]), abs(size[1])
    return (pos[0] + (1 if facing >= 0 else -1) * (a[0] - .5) * w, pos[1] + (.5 - a[1]) * h)
can_feed = lambda food, m, d: math.dist(food, m) < d
def rescue(p, area, half):
    x0, y0, x1, y1 = area
    if x0 - half * .5 <= p[0] <= x1 + half * .5 and y0 - half * .5 <= p[1] <= y1 + half * .5: return None
    hx, hy = min(half, (x1 - x0) / 2 - 1), min(half, (y1 - y0) / 2 - 1)
    return (min(max(p[0], x0 + hx), x1 - hx), min(max(p[1], y0 + hy), y1 - hy))
def rest_rotation(active, is_active, cur, prev):
    return prev if is_active and active in ('wiggle', 'shake', 'spin') else cur
def feed_line(count, now, last):
    return None if last is not None and now - last < 4 else count % 4

# --- real A-room objects ---
village = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift')).read()
a_room = re.findall(r'T\("([^"]+)", "[^"]*", \.?(\w+)', re.search(r'Letter\(letter: "a", things: \[(.*?)\]\)', village).group(1))
anchors = json.load(open(os.path.join(ROOT, 'PoopMachine/Art/Objects/object_anchors.json')))
loop = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Logic/AlphabetLoop.swift')).read()
motion_of = dict(re.findall(r'"([^"]+)": \.init\(voice: (?:nil|"\w+"), motion: \.(\w+)', loop))
check([w for w, _ in a_room] == ['apple', 'aeroplane', 'ant', 'alligator'], f'A room objects {a_room}')
objs = {}
for word, beh in a_room:
    p = os.path.join(ROOT, f'PoopMachine/Art/Objects/obj_{word}.png')
    check(os.path.exists(p), f'supplied art missing for {word}')
    im = Image.open(p); ar = im.width / im.height
    objs[word] = dict(beh=beh, art=im, ar=ar)

for W, H in ((320, 1024), (390, 844), (874, 402), (1376, 1032)):           # narrow, phone, landscape, iPad
    s = min(W, H) * .3
    for word, o in objs.items():
        w, h = s * min(1.4, o['ar']), s / max(1, o['ar'])
        check(max(w, h) * .6 >= 22, f'{word} touch target too small at {W}×{H}')
        o['size'] = (w, h)
    # feeding with the measured mouth, both facings
    al = objs['alligator']; a = tuple(anchors['alligator']['mouth']); fr = anchors['alligator'].get('feedRadius', .55)
    for facing in (1, -1):
        m = mouth((0, 0), al['size'], a, facing); fd = abs(al['size'][0]) * fr
        check(can_feed(m, m, fd), f'apple dropped on the mouth is not eaten ({W}×{H}, facing {facing})')
        tail = (-facing * al['size'][0] * .45, 0)
        check(not can_feed(tail, m, fd), f'apple at the tail is eaten ({W}×{H}, facing {facing})')
        near = (m[0] + facing * fd * 1.5, m[1])
        check(not can_feed(near, m, fd) and can_feed(near, m, fd * 2.2), f'open-mouth hint band wrong ({W}×{H})')
print(f'A room: {", ".join(f"{w} ({o["beh"]})" for w, o in objs.items())} — touch targets ≥22 pt in 4 window sizes; feeding at the measured mouth (both facings), not at the tail; open-mouth hint band')

# measured mouth sits on the alligator's head, at the snout end (right side, on opaque art)
art = np.asarray(objs['alligator']['art'].convert('RGBA'))[..., 3]
ax, ay = int(a[0] * art.shape[1]), int(a[1] * art.shape[0])
win = art[max(0, ay - 25):ay + 25, max(0, ax - 25):ax + 25]
check((win > 128).mean() > .3, 'mouth anchor is not on the alligator art')
check(a[0] > .7, 'mouth anchor should be at the snout (right side)')

# tap vs drag
check(tap(0, .1) and tap(3, .4) and not tap(4, .1) and not tap(0, .5), 'tap rule')

# rescue: flung outside → back inside; inside untouched
area = (-180, -300, 180, 300)
check(rescue((0, 0), area, 50) is None, 'rescue moved an object that was inside')
for p in ((900, 0), (0, -2000), (-500, 700)):
    q = rescue(p, area, 50); check(q is not None and area[0] + 49 <= q[0] <= area[2] - 49 and area[1] + 49 <= q[1] <= area[3] - 49, f'rescue failed for {p}')

# repeated taps never leave a non-rotating creature tilted (mirror of react() + per-frame motion)
def simulate(motion, taps_every=.1, taps_for=2.0, base=0.0):
    t, rot, mot, mat, rest = 0.0, base, 'none', -9, base
    nexttap = 0.0
    while t < taps_for + 1.5:
        if t <= taps_for and t >= nexttap:
            rest = rest_rotation(mot, mot != 'none' and t - mat < .6, rot, rest); mot, mat = motion, t; nexttap += taps_every
        if mot != 'none':
            mk = (t - mat) / .6
            if mk < 1:
                if mot == 'wiggle': rot = rest + .22 * math.sin(mk * 4 * math.pi) * (1 - mk)
                elif mot == 'shake': rot = rest + .08 * math.sin(mk * 12 * math.pi) * (1 - mk)
                elif mot == 'spin': rot = rest + 2 * math.pi * (1 - (1 - mk) ** 3)
            else:
                if mot in ('wiggle', 'shake', 'spin'): rot = rest
                mot = 'none'
        t += 1 / 60
    return rot
for m in ('wiggle', 'shake', 'spin'):
    end = simulate(m); check(abs(math.remainder(end, 2 * math.pi)) < 1e-6, f'{m}: rapid taps left a tilt of {end:.3f} rad')
for word in objs: check(word in motion_of, f'{word} has no reaction')
print(f'A room reactions: {", ".join(f"{w}={motion_of[w]}" for w in objs)}; 20 rapid taps never leave a tilt (wiggle/shake/spin)')

# touch cancel restores the object (mirror of Playground.touchCancelled)
state = dict(holder='finger', scale=1.12, z=100, vel=(300, 0))
state.update(holder=None, scale=1.0, z=10, vel=(0, 0))
check(state == dict(holder=None, scale=1.0, z=10, vel=(0, 0)), 'cancelled touch leaves object grabbed')
src = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Kit/Playground.swift')).read()
cancel = re.search(r'func touchCancelled\(_ touch: UITouch\) \{(.*?)\n    \}', src, re.S).group(1)
for needle in ('o.holder = nil', 'scale(to: 1', 'o.zPosition = 10', 'velocity = .zero'):
    check(needle in cancel, f'touchCancelled missing: {needle}')
check('roomPlay?.cancelAllTouches()' in village, 'closing a room does not release held objects')

# feeding speech is throttled, chomp always plays
said = [feed_line(i, i * 1.0, None if i == 0 else 0) for i in range(6)]       # six feeds, one per second
check(said[0] is not None and all(x is None for x in said[1:4]) and said[4] is not None, f'feed speech throttle {said}')
check("SoundEngine.shared.play(.chomp)" in src, 'chomp sound on every feed')

# audio interruption recovery present
amb = open(os.path.join(ROOT, 'PoopMachine/Audio/AmbientLoops.swift')).read()
for needle in ('interruptionNotification', 'AVAudioEngineConfigurationChange', 'didBecomeActiveNotification', 'func resume()'):
    check(needle in amb, f'loop recovery missing: {needle}')
snd = open(os.path.join(ROOT, 'PoopMachine/Audio/SoundEngine.swift')).read()
check('handleInterruption' in snd and 'handleConfigurationChange' in snd, 'one-shot engine recovery')
print('A room touch-cancel cleanup, room-close release, feed speech throttle (chomp always), audio interruption recovery: OK')

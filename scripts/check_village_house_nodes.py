"""Alphabet Village: every House.node is the placed street container that holds that house (exports FAILS for check_logic.py).

Production 49326ac returned `House(index:body:door:)` whose `node` was a fresh, never-attached `SKNode()`: every
house.node.position.x was 0, so the camera clamp pinned the street at x 0 (no scroll), a street tap only ever found
house A, VoiceOver centred/next/previous stayed on A, guided quests only asked A-D, and the wiggle rotated nothing.

This check reads AlphabetVillageScene.swift, derives which node each House tracks (the container `n`, a detached
node, or one shared node) and its index, then replays the scene's own street rules on a model of the RENDERED street
(container i at x = i * spacing holds body, door + letter, peek) through the camera (screen = (world - cam) / k):
  * 26 distinct tracked containers at the expected x, each holding that house's door, letter and peek;
  * camera clamp spans first..last house; drag and inertia scroll; Reduce Motion stops inertia (unchanged);
  * taps (seeded, many camera offsets and scales, house boundaries, gaps) open the house whose art is under the finger;
  * drag-vs-tap (14 pt), cancel, VoiceOver centred / next / previous, guided quest range and found, wiggle target;
  * resize / rotation never rebuilds, detaches or duplicates houses.
Tampers that must fail: the detached node (= production), one shared node, shifted indices, reversed camera math,
houses rebuilt on resize. `python3 scripts/check_village_house_nodes.py --report DIR` also replays exact production
49326ac from git and writes deterministic results."""
import json
import math
import os
import random
import re
import runpy
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P_SCENE = 'PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift'
BASE = '49326ac4a5487c8433b36b064008bad874e7e2ce'
FAILS = []
WINDOWS = runpy.run_path(os.path.join(ROOT, 'scripts/check_village_layout.py'))['W']
N = 26
EPS = 1e-9

# lines the model replays; each must be present verbatim (else the model no longer describes the scene)
RULES = [
    'n.position = CGPoint(x: CGFloat(i) * spacing, y: groundY)', 'street.addChild(n)', 'n.addChild(body)', 'n.addChild(door)',
    'door.addChild(l)', 'n.addChild(peek)', 'for i in 0..<Self.letters.count { houses.append(makeHouse(i)) }',
    'houseW = min(W * 0.56, 340)', 'spacing = houseW * 1.18',
    'cam.position = CGPoint(x: houses[0].node.position.x + spacing * 0.6, y: 0)',
    'if CalmMotion.enabled { velocity = 0 }', 'if room == nil, panTouch == nil, abs(velocity) > 1 { cam.position.x -= velocity * CGFloat(dt); velocity *= 0.92 }',
    'cam.position.x = max(houses.first!.node.position.x, min(houses.last!.node.position.x, cam.position.x))',
    "h.node.zRotation = k < 0.6 ? CGFloat(sin(k * 40) * exp(-k * 5)) * (CalmMotion.enabled ? 0.015 : 0.05) : 0",
    'if abs(now.x - panStart.x) > 14 { moved = true }',
    'guard !moved else { return }', 'let local = p.location(in: street)',
    'if let h = houses.first(where: { abs($0.node.position.x - local.x) < houseW * 0.55 && local.y > groundY - 20 && local.y < groundY + houseW * 1.3 }) {',
    'return houses.indices.min { abs(houses[$0].node.position.x - cam.position.x) < abs(houses[$1].node.position.x - cam.position.x) }!',
    'let i = max(0, min(houses.count - 1, centredHouse + (name == "Next house" ? 1 : -1)))',
    'velocity = 0; cam.run(.moveTo(x: houses[i].node.position.x, duration: CalmMotion.enabled ? 0 : 0.35))',
    'case "Open this house": openRoom(houses[centredHouse])',
    'let centre = Int((cam.position.x / spacing).rounded())',
    'let options = (max(0, centre - 3)...min(Self.letters.count - 1, centre + 3)).filter { $0 != target }',
    'if guided, target == h.index { found(h) }', 'h.body.colorBlendFactor = isTarget ? CGFloat(0.25 + 0.25 * sin(t * 5)) : 0',
    'if !built, size.width > 10 { build(); built = true; markLaidOut() }', 'panTouch = nil\n',
]


def parse(src):
    """-> dict describing what the scene builds and which node each House tracks."""
    missing = [r for r in RULES if r not in src]
    # house line: production -0.18 H, or the street-layout candidate's streetGroundY (only the tap band's height uses it)
    line = 'street' if 'groundY = VillageControlsLayout.streetGroundY(width: W, height: H,' in src else 'production' if 'groundY = -H * 0.18' in src else None
    if line is None: missing.append('groundY = -H * 0.18 | VillageControlsLayout.streetGroundY')
    # street pan: production form, or the drag-scale fix (camera displacement in world units = screen displacement * k;
    # this check drags at k 1, where both forms move the camera by the finger distance)
    if not any(f in src for f in ('if moved { cam.position.x = camStart - (now.x - panStart.x); velocity = (now.x - prev.x) / max(CGFloat(dt), 1.0 / 120) }',
                                  'if moved { cam.position.x = camStart - (now.x - panStart.x) * k; velocity = (now.x - panLast.x) * k / max(CGFloat(dt), 1.0 / 120) }')):
        missing.append('street pan line (production or drag-scale form)')
    cls = src[src.index('private final class House {'):]; cls = cls[:cls.index('\n    }\n')]
    ret = re.search(r'return House\(index: ([^,]+), (?:node: ([^,]+), )?body: body, door: door\)', src)
    if 'let node = SKNode()' in cls: binding = 'detached'
    elif 'let node: SKNode' in cls and ret and ret.group(2): binding = 'container' if ret.group(2).strip() == 'n' else 'shared:' + ret.group(2).strip()
    else: binding = 'unknown'
    builds = src.count('houses.append(makeHouse(i))')
    dcs = re.search(r'override func didChangeSize\(_ oldSize: CGSize\) \{(.*?)\n    \}', src, re.S).group(1)
    return dict(missing=missing, line=line, binding=binding, index_expr=ret.group(1).strip() if ret else 'i',
                rebuild_on_resize='build()' in dcs or 'makeHouse' in dcs, builds=builds,
                wiggle_triggers=len(re.findall(r'wiggleAt\s*=(?!=)', src)))        # assignments after the declaration


_STREET = {}
def street_line(W, H):
    """first-layout line of the street-layout candidate, from its own portable mirror (scripts/check_village_street_layout.py)."""
    if not _STREET:
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()): _STREET.update(runpy.run_path(os.path.join(ROOT, 'scripts/check_village_street_layout.py')))
    ins = next(v[2] for v in WINDOWS.values() if v[0] == W and v[1] == H)
    return _STREET['ground'](W, H, ins)


class Street:
    """The rendered street (truth) and the scene's tracked houses (what the code reads), for one window."""
    def __init__(self, model, W, H, cam_sign=1):
        self.W, self.H = W, H
        self.hw = min(W * 0.56, 340); self.sp = self.hw * 1.18; self.g = street_line(W, H) if model['line'] == 'street' else -H * 0.18
        self.containers = [dict(id=f'n{i}', x=i * self.sp, letter=i, children=('body', 'door', 'peek'), door_children=('letter',)) for i in range(N)]
        self.cam_sign = cam_sign
        self.houses = []
        for i in range(N):
            idx = eval(model['index_expr'], {}, {'i': i})
            b = model['binding']
            if b == 'container': node = self.containers[i]
            elif b == 'detached': node = dict(id=f'detached{i}', x=0.0, letter=None, children=(), door_children=())
            else: node = dict(id='shared', x=0.0, letter=None, children=(), door_children=())
            self.houses.append(dict(index=idx, node=node, body_in=f'n{i}'))
        self.cam = self.houses[0]['node']['x'] + self.sp * 0.6; self.k = 1.0; self.vel = 0.0
        self.clamp()

    def clamp(self):
        self.cam = max(self.houses[0]['node']['x'], min(self.houses[-1]['node']['x'], self.cam))

    # SpriteKit: touch.location(in: street) = camera position + screen point * camera scale (street not moved/scaled)
    def to_world(self, sx, sy): return self.cam + self.cam_sign * sx * self.k, sy * self.k

    def truth_tap(self, sx, sy):
        """letter whose house zone is under the finger, from the RENDERED containers seen through the camera."""
        for c in self.containers:
            cx = (c['x'] - self.cam) / self.k
            if abs(cx - sx) < self.hw * 0.55 / self.k and self.g / self.k - 20 / self.k < sy < (self.g + self.hw * 1.3) / self.k: return c['letter']
        return None

    def code_tap(self, sx, sy):
        lx, ly = self.to_world(sx, sy)
        for h in self.houses:
            if abs(h['node']['x'] - lx) < self.hw * 0.55 and self.g - 20 < ly < self.g + self.hw * 1.3: return h['index']
        return None

    def tick(self, dt, calm, panning=False):
        if calm: self.vel = 0
        if not panning and abs(self.vel) > 1: self.cam -= self.vel * dt; self.vel *= 0.92
        self.clamp()

    def centred(self):
        return min(range(N), key=lambda j: (abs(self.houses[j]['node']['x'] - self.cam), j))

    def truth_centred(self):
        return min(range(N), key=lambda j: (abs(self.containers[j]['x'] - self.cam), j))

    def voiceover(self, name):
        i = max(0, min(N - 1, self.centred() + (1 if name == 'next' else -1)))
        self.vel = 0; self.cam = self.houses[i]['node']['x']; self.clamp()       # moveTo (duration 0 under Reduce Motion)
        return self.houses[i]['index']

    def quest_options(self, target=None):
        centre = int(math.floor(self.cam / self.sp + 0.5))
        return [o for o in range(max(0, centre - 3), min(N - 1, centre + 3) + 1) if o != target]

    def resize(self, W, H, model):
        """didChangeSize: camera refit only (k), houses kept; a rebuild would append another 26."""
        self.k = max(self.W / W, self.H / H)
        if model['rebuild_on_resize']:
            self.houses = self.houses + [dict(h) for h in self.houses]


def suite(src, cam_sign=1, record=None):
    model = parse(src); fails = []
    def need(c, m):
        if not c: fails.append(m)
    need(not model['missing'], f'scene no longer matches the model: {model["missing"][:3]}')
    need(model['builds'] == 1 and not model['rebuild_on_resize'], 'houses built more than once / rebuilt on resize')
    rng = random.Random(20261210)
    stats = dict(taps=0, boundary_taps=0, drags=0, vo_steps=0, quests=0, resizes=0)
    for wname, (W, H, ins) in sorted(WINDOWS.items()):
        st = Street(model, W, H, cam_sign)
        # 1. tracked containers
        xs = [h['node']['x'] for h in st.houses]
        need(len(set(round(x, 6) for x in xs)) == N, f'{wname}: tracked house x not distinct ({len(set(xs))} distinct)')
        for i, h in enumerate(st.houses):
            need(h['node']['id'] == f'n{i}' and abs(h['node']['x'] - i * st.sp) < EPS, f'{wname}: house {i} tracks {h["node"]["id"]} at {h["node"]["x"]:.1f}, not container n{i} at {i * st.sp:.1f}')
            need(h['index'] == i, f'{wname}: house {i} has index {h["index"]}')
            need(h['body_in'] == h['node']['id'] and {'door', 'peek', 'body'} <= set(h['node']['children']) and 'letter' in h['node']['door_children'],
                 f'{wname}: house {i} door/letter/peek not children of its tracked node')
        # 2. initial camera, clamp span, drag + inertia, Reduce Motion
        need(abs(st.cam - 0.6 * st.sp) < EPS, f'{wname}: first frame camera {st.cam:.1f}, expected {0.6 * st.sp:.1f} (pinned?)')
        for target in (-1e6, 1e6):
            st.cam = target; st.clamp()
        st.cam = -1e6; st.clamp(); lo = st.cam; st.cam = 1e6; st.clamp(); hi = st.cam
        need(abs(lo) < EPS and abs(hi - (N - 1) * st.sp) < EPS, f'{wname}: camera bounds {lo:.1f}..{hi:.1f}, expected 0..{(N - 1) * st.sp:.1f}')
        for calm in (False, True):
            st.cam = 5 * st.sp; c0 = st.cam; dx = -0.8 * st.W                    # finger moves left: street scrolls right
            st.cam = c0 - dx; st.vel = -2400.0; st.clamp(); stats['drags'] += 1
            need(st.cam > c0 + EPS, f'{wname}: drag did not scroll (calm {calm})')
            after_drag = st.cam
            for _ in range(60): st.tick(1 / 60, calm)
            if calm: need(abs(st.cam - after_drag) < EPS, f'{wname}: Reduce Motion inertia moved the street')
            else: need(st.cam > after_drag + 1, f'{wname}: inertia did not carry the street')
        # 3. seeded taps at many camera offsets and scales, plus boundaries and gaps
        for k in (1.0, 0.8, 1.25):
            st.k = k
            for _ in range(40):
                st.cam = rng.uniform(0, (N - 1) * st.sp); st.clamp()
                for _ in range(8):
                    sx = rng.uniform(-st.W / 2, st.W / 2); sy = rng.uniform(st.g / k - 30 / k, (st.g + 1.35 * st.hw) / k)
                    stats['taps'] += 1; t, c = st.truth_tap(sx, sy), st.code_tap(sx, sy)
                    need(t == c, f'{wname} k{k}: tap at screen ({sx:.1f},{sy:.1f}) cam {st.cam:.1f} opened {c}, art under finger {t}')
                j = st.truth_centred()
                for off in (0.0, 0.549, -0.549, 0.551, -0.551, 0.59, -0.59):            # inside, just inside, just outside, gap midpoint
                    sx = (st.containers[j]['x'] + off * st.hw - st.cam) / k; sy = (st.g + 0.3 * st.hw) / k
                    stats['boundary_taps'] += 1; t, c = st.truth_tap(sx, sy), st.code_tap(sx, sy)
                    want = j if abs(off) < 0.55 else None
                    need(t == want and c == want, f'{wname} k{k}: boundary tap {off:+.3f} houseW of house {j}: code {c}, art {t}, want {want}')
        st.k = 1.0
        # 4. drag-vs-tap and cancel: only a still finger (<= 14 pt) that is not cancelled opens a house
        for _ in range(30):
            st.cam = rng.uniform(0, (N - 1) * st.sp); j = st.truth_centred()
            sx, sy = st.containers[j]['x'] - st.cam, st.g + 0.3 * st.hw
            for move, cancel in ((0, False), (14, False), (14.5, False), (60, False), (0, True), (60, True)):
                moved = abs(move) > 14
                opened = None if cancel or moved else st.code_tap(sx, sy)
                want = None if cancel or moved else j
                need(opened == want, f'{wname}: move {move} cancel {cancel}: opened {opened}, want {want}')
        # 5. VoiceOver: centred, then next to Z and previous to A, one house at a time on the visible positions
        st.cam = rng.uniform(0, (N - 1) * st.sp); st.clamp()
        need(st.centred() == st.truth_centred(), f'{wname}: VoiceOver centred house {st.centred()} != visible {st.truth_centred()}')
        seq = []; c0 = st.truth_centred()
        for _ in range(N + 2): seq.append(st.voiceover('next')); stats['vo_steps'] += 1
        for _ in range(N + 2): seq.append(st.voiceover('previous')); stats['vo_steps'] += 1
        want = [min(N - 1, c0 + 1 + s) for s in range(N + 2)]; want += [max(0, want[-1] - 1 - s) for s in range(N + 2)]
        need(seq == want, f'{wname}: VoiceOver next/previous visited {seq[:6]}..., want {want[:6]}...')
        need(abs(st.cam) < EPS, f'{wname}: VoiceOver previous did not end on house A')
        # 6. guided quests near the visible house; found on the tapped visible house; target highlight on its body
        for _ in range(20):
            st.cam = rng.uniform(0, (N - 1) * st.sp); st.clamp(); c = st.truth_centred(); stats['quests'] += 1
            opts = st.quest_options()
            need(all(abs(o - c) <= 3 for o in opts) and c in opts, f'{wname}: quest options {opts} not around visible house {c}')
            tgt = rng.choice(opts); tapped = st.code_tap(st.containers[tgt]['x'] - st.cam, st.g + 0.3 * st.hw)
            need(tapped == tgt, f'{wname}: tapping the visible target {tgt} opened {tapped}')
        # 7. wiggle rotates the tracked node: it must be the container holding the visible house
        need(all(h['node']['id'] == f'n{i}' for i, h in enumerate(st.houses)), f'{wname}: wiggle rotates a node that is not the visible house')
        # 8. resize / rotation: camera refit only; houses neither rebuilt nor detached; taps still match
        for oname, (W2, H2, _) in sorted(WINDOWS.items())[:6]:
            st2 = Street(model, W, H, cam_sign); st2.resize(W2, H2, model); stats['resizes'] += 1
            need(len(st2.houses) == N and len({h['node']['id'] for h in st2.houses}) == N, f'{wname} -> {oname}: {len(st2.houses)} houses after resize')
            for _ in range(10):
                st2.cam = rng.uniform(0, (N - 1) * st2.sp); st2.clamp()
                sx = rng.uniform(-W2 / 2, W2 / 2); sy = (st2.g + 0.3 * st2.hw) / st2.k
                need(st2.truth_tap(sx, sy) == st2.code_tap(sx, sy), f'{wname} -> {oname}: tap mismatch after resize')
    if record is not None: record.update(model=model, stats=stats, fails=len(fails), first_fails=fails[:5])
    return fails


def tampers(src):
    T = {
        'T1 detached node restored (production 49326ac)': (src.replace('        let node: SKNode\n', '        let node = SKNode()\n')
                                                           .replace('init(index: Int, node: SKNode, body: SKSpriteNode, door: SKSpriteNode) { self.index = index; self.node = node; self.body = body; self.door = door }',
                                                                    'init(index: Int, body: SKSpriteNode, door: SKSpriteNode) { self.index = index; self.body = body; self.door = door }')
                                                           .replace('return House(index: i, node: n, body: body, door: door)', 'return House(index: i, body: body, door: door)'), 1),
        'T2 one node reused for every house': (src.replace('return House(index: i, node: n, body: body, door: door)', 'return House(index: i, node: street, body: body, door: door)'), 1),
        'T3 indices shifted by one': (src.replace('return House(index: i, node: n, body: body, door: door)', 'return House(index: (i + 1) % 26, node: n, body: body, door: door)'), 1),
        'T4 camera math reversed': (src, -1),
        'T5 houses rebuilt on resize': (src.replace('if built { refitForWindowChange();', 'if built { refitForWindowChange(); build();'), 1),
    }
    out = {}
    for name, (s, sign) in T.items():
        changed = s != src or sign != 1
        out[name] = dict(applied=changed, fails=len(suite(s, sign)) if changed else 0)
    return out


def behaviour(src, wname='iPad 13" landscape'):
    """plain before/after facts on one window: first camera, camera bounds, what 26 taps on the visible houses open, VoiceOver."""
    model = parse(src); W, H, _ = WINDOWS[wname]; st = Street(model, W, H)
    first = st.cam; st.cam = -1e6; st.clamp(); lo = st.cam; st.cam = 1e6; st.clamp(); hi = st.cam
    opened = []
    for j in range(N):
        st.cam = j * st.sp; st.clamp()                       # try to bring house j to the centre, as a drag would
        opened.append(st.code_tap(st.containers[j]['x'] - st.cam, st.g + 0.3 * st.hw))
    st.cam = 0; vo = [st.voiceover('next') for _ in range(5)]
    st.cam = 10 * st.sp; st.clamp(); quest = st.quest_options()
    L = 'abcdefghijklmnopqrstuvwxyz'
    return dict(window=wname, binding=model['binding'], first_camera_x=round(first, 2), camera_bounds=[round(lo, 2), round(hi, 2)],
                taps_on_each_visible_house_open=''.join('.' if o is None else L[o] for o in opened),
                voiceover_next_x5_from_A=''.join(L[i] for i in vo), voiceover_camera_x_after=round(st.cam, 2),
                quest_letters_after_scrolling_to_K=''.join(L[o] for o in quest))


SRC = open(os.path.join(ROOT, P_SCENE)).read()
rec = {}
for f in suite(SRC, record=rec): FAILS.append('village house nodes: ' + f)
TAMP = tampers(SRC)
for name, r in TAMP.items():
    if not (r['applied'] and r['fails']): FAILS.append(f'village house nodes: tamper not caught: {name}')
s = rec['stats']
if FAILS: print(f"Village house nodes: FAIL - House.node binding {rec['model']['binding']}; {rec['fails']} behaviour fails (first: {rec['first_fails'][:1]})")
else: print(f"Village house nodes: binding {rec['model']['binding']}; 14 windows: 26 distinct tracked containers holding door/letter/peek; "
      f"{s['taps']} seeded taps + {s['boundary_taps']} boundary taps at 3 camera scales match the art under the finger; {s['drags']} drag/inertia runs "
      f"(Reduce Motion stops inertia); {s['vo_steps']} VoiceOver steps; {s['quests']} guided quests; {s['resizes']} resizes keep 26 houses; "
      f"tampers caught {sum(bool(r['applied'] and r['fails']) for r in TAMP.values())}/{len(TAMP)}; "
      f"wiggle triggers in source: {rec['model']['wiggle_triggers']} (wiggle is dormant); {len(FAILS)} fails")

if __name__ == '__main__':
    for f in FAILS[:30]: print('FAIL', f)
    if '--report' in sys.argv:
        out = sys.argv[sys.argv.index('--report') + 1]; os.makedirs(out, exist_ok=True)
        base_src = subprocess.check_output(['git', '-C', ROOT, 'show', f'{BASE}:{P_SCENE}']).decode()
        brec = {}; bf = suite(base_src, record=brec)
        R = dict(candidate=rec, candidate_tampers=TAMP, production_49326ac=dict(model=brec['model'], fails=len(bf), examples=bf[:12]),
                 behaviour=dict(production_49326ac=behaviour(base_src), candidate=behaviour(SRC)))
        open(os.path.join(out, 'house_node_results.json'), 'w').write(json.dumps(R, indent=1, sort_keys=True) + '\n')
        lines = [f'candidate: binding {rec["model"]["binding"]}, fails {rec["fails"]}, stats {json.dumps(s, sort_keys=True)}',
                 *[f'tamper {k}: applied {v["applied"]}, fails {v["fails"]}' for k, v in TAMP.items()],
                 f'production 49326ac: binding {brec["model"]["binding"]}, fails {len(bf)}', *[f'  e.g. {x}' for x in bf[:12]],
                 f'behaviour production: {json.dumps(R["behaviour"]["production_49326ac"], sort_keys=True)}',
                 f'behaviour candidate:  {json.dumps(R["behaviour"]["candidate"], sort_keys=True)}']
        open(os.path.join(out, 'house_node_output.txt'), 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
    raise SystemExit(1 if FAILS else 0)

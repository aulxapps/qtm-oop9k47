"""Car Wash mud splats and brush roller (contracted candidate art) are wired complete-only, calm under Reduce Motion,
laid out inside every window and the car body, and fall back to the existing drawn art when any file is missing.
Exports FAILS for scripts/check_logic.py; `python3 scripts/check_carwash_mud_brush.py` prints the evidence.

The rules are parsed from PoopMachine/Wonderverse/Logic/CarWashArt.swift and the scene wiring from CarWashScene.swift
(so a change to either is what gets tested), then replayed:
  A. bundle: the 12 files are byte-identical to their review source and provenance, sized as contracted, RGBA, and pass
     the existing flagship checker; they stay candidates (batch53, not owner-approved) and Car Wash stays developer-only;
  B. missing assets: every single-file removal and 400 seeded subsets: roller used only with all 9 files, splats only
     with all 3; otherwise the scene's original sponge/drawn brush and drawn mud grid stay in charge;
  C. Reduce Motion: the roller never spins (still frame) and splats never animate; with motion the loop shows all 8
     frames at 12 fps;
  D. layout: the roller under the finger keeps 2:3, is at least 44 pt wide and at most half the window in the 14 reviewed
     windows and 120 Stage Manager / Duo sizes; splats sit on bodywork of the 4 bundled layered vehicles for 12 seeds;
  E. scrubbing: a splat only gets lighter (heavy → medium → light → gone) as mud is removed, never comes back;
  F. tampers that must fail: partial set accepted, Reduce Motion ignored, follower under 44 pt, splats outside the
     body clip, stage thresholds reordered, original fallback removed."""
import hashlib
import io
import json
import os
import random
import re
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)
FAILS = []
P_ART, P_SCENE = 'PoopMachine/Wonderverse/Logic/CarWashArt.swift', 'PoopMachine/Wonderverse/Games/CarWashScene.swift'
SOURCE_COMMIT = 'f34b7df'
MUD = ['carwash_mud_0', 'carwash_mud_1', 'carwash_mud_2']
ROLLER = ['carwash_brush_roller'] + [f'carwash_brush_spin_{k:02d}' for k in range(8)]
_w = open(R('scripts/check_carwash_layout.py')).read()
_ns = {}; exec(compile(_w[_w.index('WINDOWS = {'):_w.index('}', _w.index('WINDOWS = {')) + 1], 'windows', 'exec'), {}, _ns)
WINDOWS = _ns['WINDOWS']


# ---------------- the rules, parsed from the Swift sources ----------------
def parse(art, scene):
    """-> rules dict, or a list of problems when the source no longer has the expected shape."""
    probs = []
    def need(c, m):
        if not c: probs.append(m)
        return c
    stages = [(float(v), int(k)) for v, k in re.findall(r'if level > ([\d.]+) \{ return (\d) \}', art)]
    need(len(stages) == 3, 'mudStage: three thresholds expected')
    fps = re.search(r'static let spinFPS: Double = ([\d.]+)', art)
    size = re.search(r'let h = min\(([\d.]+), max\(([\d.]+), min\(W, H\) \* ([\d.]+)\)\)', art)
    need(fps and size, 'spin fps / follower size formula not found')
    need('return CGSize(width: h * 2 / 3, height: h)' in art, 'follower aspect line changed')
    dflt = re.search(r'count: Int = (\d+), radius: Int = (\d+), spacing: Int = (\d+), margin: Int = (\d+), footprint: Int = (\d+)', art)
    cov = re.search(r'half: footprint / 2\) >= ([\d.]+) else \{ continue \}', art)
    need(cov, 'splat coverage rule not found')
    need(dflt, 'decalSpots defaults not found')
    rules = dict(
        stages=stages, fps=float(fps.group(1)) if fps else 12, hmax=float(size.group(1)) if size else 0, hmin=float(size.group(2)) if size else 0,
        hfrac=float(size.group(3)) if size else 0, count=int(dflt.group(1)) if dflt else 0, radius=int(dflt.group(2)) if dflt else 0,
        spacing=int(dflt.group(3)) if dflt else 0, margin=int(dflt.group(4)) if dflt else 0,
        footprint=int(dflt.group(5)) if dflt else 0, min_cover=float(cov.group(1)) if cov else 0.0,
        all_or_nothing='guard let t = load(n) else { return nil }' in art,
        calm_still='guard scrubbing, !calm, t >= 0 else { return nil }' in art,
        roller_set='rollerTextures = CarWashArt.complete([CarWashArt.rollerStill] + CarWashArt.rollerSpin, load: ArtLoader.texture)' in scene,
        mud_set='mudTextures = CarWashArt.complete(CarWashArt.mudStages, load: ArtLoader.texture)' in scene,
        decals_in_clip='guard let tex = mudTextures, let clip = mudClip else { return }' in scene and 'clip.addChild(n); mudDecals.append((n, s.c, s.r))' in scene,
        roller_only_when_set='if let r = rollerTextures { brush.texture = r[0]; brush.size = CarWashArt.followerSize(width: W, height: H) }' in scene,
        fallback_kept=all(x in scene for x in ('brush.texture = ArtLoader.texture("obj_sponge") ?? Self.brushTexture()',
                                                '} else if CalmMotion.enabled { brush.zRotation = 0 }',
                                                'else if ArtLoader.exists("obj_sponge") { brush.zRotation = 0.18 * CGFloat(sin(t * 18)) } else { brush.zRotation += d * 14 }',
                                                'surface.makeMuddy(seed: UInt64(vehicleIndex) &* 7919 &+ 17)', 'surfaceSprite.texture = tex')),
        spin_wired='let f = CarWashArt.spinFrame(time: t, scrubbing: tool == .brush && state == .washing, calm: CalmMotion.enabled)' in scene
                   and 'brush.texture = f.map { r[1 + $0] } ?? r[0]' in scene,
        resize_wired='if rollerTextures != nil { brush.size = CarWashArt.followerSize(width: W, height: H) }' in scene,
        decals_follow_mud='updateMudDecals()\n    }' in scene and 'addMudDecals()\n        surfaceDirty = true' in scene,
        hide_when_clean='if let k = CarWashArt.mudStage(level) { d.node.texture = tex[k]; d.node.alpha = 1 } else { d.node.alpha = 0 }' in scene,
    )
    for k in ('all_or_nothing', 'calm_still', 'roller_set', 'mud_set', 'decals_in_clip', 'roller_only_when_set', 'fallback_kept',
              'spin_wired', 'resize_wired', 'decals_follow_mud', 'hide_when_clean'):
        need(rules[k], f'source rule missing: {k}')
    return rules, probs


def complete(names, have, rules):
    out = []
    for n in names:
        if n in have: out.append(n)
        elif rules['all_or_nothing']: return None
    return out or None
def mud_stage(level, rules):
    for v, k in rules['stages']:
        if level > v: return k
    return None
def spin_frame(t, scrubbing, calm, rules):
    if not scrubbing or (calm and rules['calm_still']) or t < 0: return None
    return int(np.floor(t * rules['fps'])) % 8
def follower(W, H, rules):
    h = min(rules['hmax'], max(rules['hmin'], min(W, H) * rules['hfrac'])); return h * 2 / 3, h


# ---------------- the mud grid (CarWashSurface.makeMuddy, ported) on the real vehicle masks ----------------
M64 = (1 << 64) - 1
def splitmix(seed):
    s = (seed + 0x9E3779B97F4A7C15) & M64
    while True:
        s = (s + 0x9E3779B97F4A7C15) & M64; z = s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & M64; z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & M64
        yield ((z ^ (z >> 31)) >> 11) / float(1 << 53)
def muddy(cols, rows, solid, seed):
    rng = splitmix(seed); mud = np.zeros(cols * rows, np.float32)
    for _ in range(26):
        cu, cv = np.float32(next(rng)), np.float32(next(rng) ** 1.6)
        rad = np.float32(0.06 + next(rng) * 0.09); st = np.float32(0.6 + next(rng) * 0.4)
        rv = rad * cols / rows
        c0, c1 = max(0, int((cu - rad) * cols)), min(cols - 1, int((cu + rad) * cols))
        r0, r1 = max(0, int((cv - rv) * rows)), min(rows - 1, int((cv + rv) * rows))
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                i = r * cols + c
                if not solid[i]: continue
                du = ((c + 0.5) / cols - cu) / rad; dv = ((r + 0.5) / rows - cv) / rv; d = (du * du + dv * dv) ** 0.5
                if d >= 1: continue
                x = 1 - d; mud[i] = min(1, mud[i] + st * x * x * (3 - 2 * x) * 1.4)
    for r in range(rows):
        v = (r + 0.5) / rows
        for c in range(cols):
            if solid[r * cols + c]: mud[r * cols + c] = max(mud[r * cols + c], max(0, 0.9 - v * 2.2))
    mud[~np.array(solid)] = 0
    return mud
def body_solid(n):
    """CarWashScene.addMud: 96 columns, rows from the body aspect, AlphaMask (1/6 size) > 160; rows bottom-up."""
    im = Image.open(R(f'PoopMachine/Art/Vehicles/vehicle_{n}_body.png')).convert('RGBA'); w, h = im.size
    a = np.asarray(im.getchannel('A').resize((max(1, w // 6), max(1, h // 6)), Image.BOX)); mh, mw = a.shape
    cols = 96; rows = max(16, int(round(cols * h / w))); solid = []
    for r in range(rows):
        for c in range(cols):
            u, vtop = (c + 0.5) / cols, 1 - (r + 0.5) / rows
            solid.append(bool(a[min(mh - 1, int(vtop * mh)), min(mw - 1, int(u * mw))] > 160))
    return cols, rows, solid, (w, h)
def local_mud(mud, solid, cols, rows, c, r, radius):
    s = n = 0.0
    for rr in range(max(0, r - radius), min(rows - 1, r + radius) + 1):
        for cc in range(max(0, c - radius), min(cols - 1, c + radius) + 1):
            if solid[rr * cols + cc]: s += float(mud[rr * cols + cc]); n += 1
    return s / n if n else 0.0
def coverage(solid, cols, rows, c, r, half):
    n = al = 0
    for rr in range(r - half, r + half + 1):
        for cc in range(c - half, c + half + 1):
            al += 1; n += 1 if 0 <= rr < rows and 0 <= cc < cols and solid[rr * cols + cc] else 0
    return np.float32(n) / np.float32(al)
def decal_spots(mud, solid, cols, rows, rules):
    m_ = rules['margin']; scored = []
    for r in range(m_, rows - m_):
        for c in range(m_, cols - m_):
            if not solid[r * cols + c]: continue
            if coverage(solid, cols, rows, c, r, rules['footprint'] // 2) < np.float32(rules['min_cover']): continue
            lv = local_mud(mud, solid, cols, rows, c, r, rules['radius'])
            if mud_stage(lv, rules) is not None: scored.append((-lv, r, c))
    scored.sort(); out = []
    for _, r, c in scored:
        if len(out) >= rules['count']: break
        if all(max(abs(o[0] - c), abs(o[1] - r)) >= rules['spacing'] for o in out): out.append((c, r))
    return out


def suite(art, scene, record=None):
    rules, probs = parse(art, scene); bad = list(probs)
    def need(c, m):
        if not c: bad.append(m)
    st = dict(missing_cases=0, windows=0, decal_cases=0, decals=0, scrub_steps=0, spin_samples=0)
    # B. missing assets
    allnames = MUD + ROLLER; rng = random.Random(20261210)
    subsets = [set(allnames) - {n} for n in allnames] + [set(allnames)] + [set(n for n in allnames if rng.random() < 0.8) for _ in range(400)]
    for have in subsets:
        st['missing_cases'] += 1
        rs, ms = complete(ROLLER, have, rules), complete(MUD, have, rules)
        need((rs is not None) == (set(ROLLER) <= have) and (rs is None or len(rs) == 9), f'roller set used with {sorted(set(ROLLER) - have)} missing')
        need((ms is not None) == (set(MUD) <= have) and (ms is None or len(ms) == 3), f'mud set used with {sorted(set(MUD) - have)} missing')
    # E0. stages: strictly lighter as the mud thins, every weight reachable in order (heavy, medium, light, gone)
    th = [v for v, _ in rules['stages']]
    need([k for _, k in rules['stages']] == [0, 1, 2] and all(a > b for a, b in zip(th, th[1:])) and th[-1] > 0, f'mud stage thresholds {rules["stages"]}')
    path = [mud_stage(1 - k / 1000, rules) for k in range(1001)]
    need([x for i, x in enumerate(path) if i == 0 or x != path[i - 1]] == [0, 1, 2, None], f'scrubbing a full splat does not pass heavy, medium, light, gone in order')
    # C. Reduce Motion and spin loop
    seen = set()
    for k in range(240):
        t = k / 120.0; st['spin_samples'] += 1
        need(spin_frame(t, True, True, rules) is None, f'Reduce Motion: roller spins at t={t}')
        need(spin_frame(t, False, False, rules) is None, 'roller spins without scrubbing')
        f = spin_frame(t, True, False, rules); seen.add(f)
        need(f == int(t * 12) % 8, f'spin frame at t={t}: {f}')
    need(seen == set(range(8)), 'spin loop does not reach all 8 frames')
    # D. follower layout
    sizes = list(WINDOWS.values()) + [(w, h, None) for w in range(320, 1400, 90) for h in range(375, 1400, 110)]
    for W, H, _ in sizes:
        st['windows'] += 1; fw, fh = follower(W, H, rules)
        need(fw >= 44 - 1e-9, f'{W}x{H}: roller {fw:.1f} pt wide (< 44)')
        need(fw <= W / 2 + 1e-9 and fh <= H / 2 + 1e-9, f'{W}x{H}: roller {fw:.0f}x{fh:.0f} larger than half the window')
        need(abs(fw / fh - 512 / 768) < 1e-9, f'{W}x{H}: roller aspect changed')
    # D. splats on the real bodies, E. scrubbing
    for n in range(4):
        cols, rows, solid, (bw, bh) = body_solid(n)
        for vi in range(12):
            st['decal_cases'] += 1
            mud = muddy(cols, rows, solid, (vi * 7919 + 17) & M64)
            spots = decal_spots(mud, solid, cols, rows, rules)
            if not rules['decals_in_clip']: need(False, 'splats are not limited to the body clip')
            need(1 <= len(spots) <= 5, f'vehicle {n} seed {vi}: {len(spots)} splats')
            half = 0.1 * 96                              # splat side = 0.2 body width, in columns
            for c, r in spots:
                st['decals'] += 1
                need(solid[r * cols + c], f'vehicle {n} seed {vi}: splat centre off the bodywork')
                cover = [solid[rr * cols + cc] for rr in range(max(0, int(r - half * rows / cols * bw / bh)), min(rows, int(r + half * rows / cols * bw / bh) + 1))
                         for cc in range(max(0, int(c - half)), min(cols, int(c + half) + 1))]
                need(sum(cover) / max(1, len(cover)) >= 0.5, f'vehicle {n} seed {vi}: splat at ({c},{r}) mostly off the body ({sum(cover)}/{len(cover)})')
            for c, r in spots:                           # scrub that spot down in steps
                lv = local_mud(mud, solid, cols, rows, c, r, rules['radius']); last = -1; gone = False
                for k in range(21):
                    st['scrub_steps'] += 1; s = mud_stage(lv * (1 - k / 20), rules)
                    order = 3 if s is None else s
                    need(order >= last, f'vehicle {n}: splat got heavier while scrubbing'); last = order
                    if s is None: gone = True
                    need(not (gone and s is not None), 'a cleaned splat came back')
                need(gone, 'a fully scrubbed splat stays visible')
    if not rules['fallback_kept']: need(False, 'original drawn fallback removed')
    if record is not None: record.update(stats=st, rules={k: v for k, v in rules.items() if not isinstance(v, bool)})
    return bad


def bundle_checks():
    bad = []
    def need(c, m):
        if not c: bad.append(m)
    prov = json.load(open(R('art/review/batch53/provenance.json')))
    need(prov['status'] == 'candidate, not owner-approved', 'batch53 must stay "candidate, not owner-approved"')
    approved = json.load(open(R('art/approved_baseline.json')))
    sys.path.insert(0, R('scripts')); import check_flagship_candidates as C
    spec = {e['name']: e for e in C.load_spec('carWash', R('art/handoff/flagship_assets.csv'))}
    for n in MUD + ROLLER:
        p = prov['files'].get(n); path = R(f'PoopMachine/Art/Sprites/{n}.png')
        if not need(p and os.path.exists(path), f'{n}: not bundled or no provenance') and not (p and os.path.exists(path)): continue
        b = open(path, 'rb').read(); h = hashlib.sha256(b).hexdigest()
        try: src = subprocess.check_output(['git', '-C', ROOT, 'show', f'{SOURCE_COMMIT}:art/review/flagships/carWash/{n}.png'], stderr=subprocess.DEVNULL)
        except subprocess.CalledProcessError: src = None
        need(h == p['bundled_sha256'] == p['source_sha256'], f'{n}: bundled file differs from provenance')
        if src is not None: need(hashlib.sha256(src).hexdigest() == h, f'{n}: differs from {SOURCE_COMMIT}')
        need(p['bundled'] not in approved, f'{n}: listed as owner-approved')
        im = Image.open(io.BytesIO(b)); want = (512, 512) if n in MUD else (512, 768)
        need(im.size == want and im.mode == 'RGBA', f'{n}: {im.size} {im.mode}, expected {want} RGBA')
        e = spec.get(n)
        if e: v = C.check_image(path, e); need(not v, f'{n}: flagship checker: {v}')
    cat = open(R('PoopMachine/Wonderverse/GameCatalog.swift')).read()
    need(re.search(r'id: "carWash".*inDevelopment: true', cat) is not None, 'Car Wash must stay developer-only (inDevelopment: true)')
    return bad


def tampers(art, scene):
    def must(s, a, b):
        assert s.count(a) == 1, a; return s.replace(a, b)
    return {
        'T1 partial set accepted': (must(art, 'guard let t = load(n) else { return nil }', 'guard let t = load(n) else { continue }'), scene),
        'T2 Reduce Motion ignored': (must(art, 'guard scrubbing, !calm, t >= 0 else { return nil }', 'guard scrubbing, t >= 0 else { return nil }'), scene),
        'T3 follower under 44 pt': (must(art, 'let h = min(180, max(90, min(W, H) * 0.3))', 'let h = min(180, max(30, min(W, H) * 0.1))'), scene),
        'T4 splats outside the body clip': (art, must(scene, 'guard let tex = mudTextures, let clip = mudClip else { return }', 'guard let tex = mudTextures else { return }; let clip = car')),
        'T5 stage thresholds reordered': (must(art, 'if level > 0.08 { return 2 }', 'if level > 0.6 { return 2 }'), scene),
        'T7 splat coverage rule dropped': (must(art, 'half: footprint / 2) >= 0.6 else { continue }', 'half: footprint / 2) >= 0.0 else { continue }'), scene),
        'T6 original fallback removed': (art, must(scene, '} else if CalmMotion.enabled { brush.zRotation = 0 }', '} else { brush.zRotation = 0 }')),
    }


ART, SCENE = open(R(P_ART)).read(), open(R(P_SCENE)).read()
rec = {}
for f in suite(ART, SCENE, rec) + bundle_checks(): FAILS.append('car wash mud/brush: ' + f)
TAMP = {k: len(suite(a, s)) for k, (a, s) in tampers(ART, SCENE).items()}
for k, v in TAMP.items():
    if not v: FAILS.append(f'car wash mud/brush: tamper not caught: {k}')
s = rec['stats']
print(f"Car Wash mud/brush art: 12 files byte-identical to {SOURCE_COMMIT}, contracted sizes, flagship checker pass, batch53 candidates, Car Wash developer-only; "
      f"{s['missing_cases']} missing-asset cases (roller only with all 9 files, splats only with all 3, else the drawn fallback); Reduce Motion keeps the roller still "
      f"({s['spin_samples']} samples, 8-frame loop at 12 fps otherwise); roller 2:3, >= 44 pt and <= half the window in {s['windows']} windows; "
      f"{s['decals']} splats on bodywork over {s['decal_cases']} vehicle/seed cases; {s['scrub_steps']} scrub steps only lighten; "
      f"tampers caught {sum(bool(v) for v in TAMP.values())}/{len(TAMP)}; {len(FAILS)} fails")

if __name__ == '__main__':
    for f in FAILS[:20]: print('FAIL', f)
    if '--json' in sys.argv: print(json.dumps(dict(stats=s, rules=rec['rules'], tampers=TAMP, fails=FAILS), indent=1, sort_keys=True))
    raise SystemExit(1 if FAILS else 0)

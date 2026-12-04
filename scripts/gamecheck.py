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

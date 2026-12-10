#!/usr/bin/env python3
"""Release = all 89 games (owner, 11 Dec 2026: "ship all 89 games in the final internal build"; replaces the 25-game
first release of 6 Dec 2026). Portable static check (no Xcode): the allowlist is exactly the catalogue (42 LEARN + 47 FUN,
catalogue order, no duplicate ids), every entry has a routed scene or original engine, originals are not hidden behind
their successors; nothing else can be discovered, suggested, navigated
to or opened by a direct route in a Release build; developer switches compile only into DEBUG; all 89 games stay in source."""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()
FAILS = []
def check(ok, msg):
    if not ok: FAILS.append(msg)
RS, GC, NAV = read('PoopMachine/Wonderverse/ReleaseScope.swift'), read('PoopMachine/Wonderverse/GameCatalog.swift'), read('PoopMachine/Wonderverse/AppNav.swift')
_cat = re.findall(r'\.init\(id: "(\w+)", [^\n]*?world: \.(\w+), kind: \.(\w+)(?:\(\.(\w+)\))?', GC)
OWNER_LEARN = [i for i, w, k, c in _cat if w == 'learn']
OWNER_FUN = [i for i, w, k, c in _cat if w == 'fun']
check(len(OWNER_LEARN) == 42 and len(OWNER_FUN) == 47, f'catalogue is {len(OWNER_LEARN)} LEARN + {len(OWNER_FUN)} FUN, not 42 + 47')
arr = lambda name: re.findall(r'"(\w+)"', re.search(r'static let ' + name + r': \[String\] = \[(.*?)\]', RS, re.S).group(1))
check(arr('learn') == OWNER_LEARN and arr('fun') == OWNER_FUN, 'ReleaseScope is not exactly the catalogue (all 89, catalogue order)')
_ids = arr('learn') + arr('fun')
check(len(_ids) == 89 and len(set(_ids)) == 89, f'release has {len(_ids)} entries, {len(set(_ids))} unique (must be 89 and 89)')
check('static let replacementsHideOriginals = false' in RS and 'if ReleaseScope.replacementsHideOriginals, let rep = replacedBy[e.id]' in GC, 'originals could be hidden behind their successors')
_GPV = read('PoopMachine/Wonderverse/Library/GamePlayerView.swift'); _ENG = read('PoopMachine/Engine/ProceduralGameEngine.swift')
_scenes = dict(re.findall(r'case \.(\w+): s = (\w+)\(size: sz\)', _GPV)); _engine = dict(re.findall(r'case \.(\w+): return (\w+)\(config: c\)', _ENG))
for i, w, k, c in _cat:
    if k == 'premium': check(_scenes.get(i), f'{i}: no scene routed in GamePlayerView')
    elif k == 'classic': check(_engine.get(c), f'{i}: no original engine game for .{c}')
    else: check(False, f'{i}: kind {k} cannot ship')
RELEASE_COUNT = len(_ids)
entries = {m.group(1): m.group(2) for m in re.finditer(r'\.init\(id: "(\w+)", [^\n]*?world: \.(\w+)', GC)}
check(len(entries) == 89, f'all 89 games must stay in source ({len(entries)})')
for g in OWNER_LEARN: check(entries.get(g) == 'learn', f'{g}: not a LEARN route ({entries.get(g)})')
for g in OWNER_FUN: check(entries.get(g) == 'fun', f'{g}: not a FUN route ({entries.get(g)})')
UI = read('PoopMachineUITests/CatalogueByIDUITests.swift')
rel = re.findall(r'\("(\w+)", "(\w+)"\)', re.search(r'static let release:.*?\]\n', UI, re.S).group(0))
check(rel == [(g, 'learn') for g in OWNER_LEARN] + [(g, 'fun') for g in OWNER_FUN], 'UI test release list out of step')
# discovery, suggestions, navigation, direct routes
check('guard ReleaseScope.contains(e.id) else { return false }' in GC, 'isChildVisible does not apply the release list')
check(re.search(r'static var showsInDevelopment: Bool \{\s*#if DEBUG', GC), 'developer switch must be DEBUG-only (no hidden activation)')
check('static func routable(id: String)' in GC and NAV.count('GameCatalog.routable(id:') >= 3, 'deep links, play and the root must use routable(id:)')
check('GameCatalog.entry(id:' not in NAV.replace('GameCatalog.entry(id: id) { lastWorld = e.world }', ''), 'AppNav opens games without the release check')
check('GameCatalog.entries(for: .learn) + GameCatalog.entries(for: .fun)' in read('PoopMachine/Wonderverse/Premium/LearningProfile.swift'), 'suggestions must come from visible entries only')
check('guard showsPrototypes else { return nil }' in read('PoopMachine/Wonderverse/Prototypes/PrototypeCatalog.swift'), 'prototypes must stay developer-only')
LO = read('PoopMachine/Support/LaunchOptions.swift')
for k in ['forcedTemplate', 'unlockAll', 'cartoonGallery']:
    body = LO[LO.index('static var ' + k):LO.index('\n    }', LO.index('static var ' + k))]
    check('#if DEBUG' in body, f'{k} must be DEBUG-only')
check('LaunchOptions.cartoonGallery' in read('PoopMachine/App/PoopMachineApp.swift'), 'gallery switch bypasses LaunchOptions')
# every release game: VoiceOver can play it (named actions) and it honours Reduce Motion, itself or through its kit.
# Classic originals use the original engine's own accessibility; counting uses its premium scene (CountingAdventureScene).
import glob as _g
_SRC = {f: read(f) for f in _g.glob(os.path.join(ROOT, 'PoopMachine/**/*.swift'), recursive=True)} if 'ROOT' in globals() else \
       {f: open(f).read() for f in _g.glob('PoopMachine/**/*.swift', recursive=True)}
def _class(name):
    for f, s in _SRC.items():
        m = re.search(r'class ' + name + r'\s*:\s*(\w+)[^{]*\{', s)
        if m:
            i = m.end(); d = 1; j = i
            while d and j < len(s): d += s[j] == '{'; d -= s[j] == '}'; j += 1
            return s[i:j], m.group(1)
    return None, None
def _covers(name, needle):
    while name and name not in ('WonderScene', 'SKScene'):
        body, sup = _class(name)
        if body is None: return False
        if needle in body: return True
        name = sup
    return False
GPV = read('PoopMachine/Wonderverse/Library/GamePlayerView.swift')
for g in OWNER_LEARN + OWNER_FUN:
    m = re.search(r'id: "' + g + r'"[^\n]*?kind: \.(\w+)\(\.(\w+)\)', GC)
    if not m or (m.group(1) != 'premium' and g != 'counting'): continue
    scene = 'CountingAdventureScene' if g == 'counting' else (re.search(r'case \.' + m.group(2) + r': s = (\w+)\(', GPV) or [None, None])[1]
    check(scene, f'{g}: no scene routed in GamePlayerView')
    if not scene: continue
    check(_covers(scene, 'accessibilityActionNames'), f'{g} ({scene}): no VoiceOver actions')
    check(_covers(scene, 'CalmMotion'), f'{g} ({scene}): ignores Reduce Motion')
_dt = GPV[GPV.index('final class DirectTouchUIView'):GPV.index('override func touchesBegan', GPV.index('final class DirectTouchUIView'))]
check('accessibilityTraits = .allowsDirectInteraction' in _dt and 'isAccessibilityElement = true' in _dt,
      'classic release games: the touch canvas must allow VoiceOver direct interaction')
if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    print(f'Release scope ({RELEASE_COUNT} games: {len(OWNER_LEARN)} LEARN + {len(OWNER_FUN)} FUN, unique ids, every scene routed): {len(FAILS)} fails')
    sys.exit(1 if FAILS else 0)

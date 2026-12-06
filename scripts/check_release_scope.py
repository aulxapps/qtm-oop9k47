#!/usr/bin/env python3
"""First release = exactly 25 games (owner, 6 Dec 2026 17:10). Portable static check (no Xcode):
the allowlist matches the owner's list and real route ids/worlds; nothing else can be discovered, suggested, navigated
to or opened by a direct route in a Release build; developer switches compile only into DEBUG; all 89 games stay in source."""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()
FAILS = []
def check(ok, msg):
    if not ok: FAILS.append(msg)
OWNER_LEARN = ['alphabetVillage', 'phonicsExpress', 'counting', 'colorsShapes', 'colorSort', 'shapeCatcher', 'animalSafari', 'bodyParts',
               'feelings', 'patternRailway', 'littleSupermarket', 'weatherScientist', 'oceanLab', 'aroundTheWorld', 'roadSafetyTown']
OWNER_FUN = ['ultimatePoopMachine', 'carWash', 'dinoNursery', 'iceCreamFactory', 'surpriseEggKingdom', 'animalSpa', 'kineticSand',
             'paintStudio', 'musicalWaterPark', 'littleBakery']
RS, GC, NAV = read('PoopMachine/Wonderverse/ReleaseScope.swift'), read('PoopMachine/Wonderverse/GameCatalog.swift'), read('PoopMachine/Wonderverse/AppNav.swift')
arr = lambda name: re.findall(r'"(\w+)"', re.search(r'static let ' + name + r': \[String\] = \[(.*?)\]', RS, re.S).group(1))
check(arr('learn') == OWNER_LEARN and arr('fun') == OWNER_FUN, 'ReleaseScope differs from the owner list')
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
if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    print(f'Release scope (25 games: 15 LEARN + 10 FUN; 89 in source): {len(FAILS)} fails')
    sys.exit(1 if FAILS else 0)

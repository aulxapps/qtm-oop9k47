#!/usr/bin/env python3
"""Offline wiring check for the Release smoke (ReleaseSmokeUITests). Exports FAILS for scripts/check_logic.py.

The all-89 interaction tests run the DEBUG product with -devGames/-unlockAll. This proves the separate smoke of the
ACTUAL internal product is wired correctly, without a Mac:
1. scheme PoopMachineReleaseSmoke builds only the app + the UI-test runner (never the @testable unit tests) and tests in
   the Release configuration; project.yml stores no internal flag (it is passed on the command line only);
2. codemagic_verify.sh: release_internal_build IS that build (build-for-testing, Release, OOPSY_INTERNAL, own
   DerivedData); the smoke runs on iPhone AND iPad from that DerivedData with TEST_RUNNER_OOPSY_RELEASE_SMOKE=1, counts
   only if the three tests PASSED in its xcresult, and the Debug UI runs skip it;
3. the record writer and the release gate require release_smoke_iphone and release_smoke_ipad;
4. the test itself: skips itself outside that run, launches with no DEBUG switch, checks the Oopsy home, the locked
   default (DEBUG unlock ineffective) and the catalogue by identifier against CatalogueByIDUITests.release;
5. that expectation is right for the Release + OOPSY_INTERNAL product: the list equals ReleaseScope (42 LEARN + 47 FUN,
   same worlds), originals are not hidden by successors, and every premium game is asset-complete (AssetManifest), so
   GameCatalog.isChildVisible shows all 89 in an internal build;
6. no production unlock override: the app never reads OOPSY_RELEASE_SMOKE, and -unlockAll / -devGames stay DEBUG-only.
Usage: python3 scripts/check_release_smoke.py"""
import os, re, sys
import yaml
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: open(os.path.join(ROOT, p)).read()
FAILS = []
def check(c, m):
    if not c: FAILS.append('release smoke: ' + m)

# 1 scheme
proj = yaml.safe_load(R('project.yml')); sch = (proj.get('schemes') or {}).get('PoopMachineReleaseSmoke', {})
check(sch.get('build', {}).get('targets') == {'PoopMachine': 'all', 'PoopMachineUITests': ['test']}, 'scheme must build only the app and the UI-test runner')
check(sch.get('test', {}).get('config') == 'Release' and sch.get('test', {}).get('targets') == ['PoopMachineUITests'], 'scheme must test PoopMachineUITests in Release')
check('PoopMachineTests' not in str(sch), 'the @testable unit tests must not be in the Release smoke scheme')
check('OOPSY_INTERNAL' not in R('project.yml'), 'project.yml must not store the internal flag (release_gate.py refuses it)')

# 2 workflow script
v = R('scripts/codemagic_verify.sh')
rel = re.search(r'run release_internal_build (.+)', v)
check(rel and '$XR build-for-testing -configuration Release' in rel.group(1) and 'OOPSY_INTERNAL' in rel.group(1) and '-derivedDataPath "$RDD"' in rel.group(1)
      and 'CODE_SIGNING_ALLOWED=NO' in rel.group(1), 'release_internal_build is not the Release + OOPSY_INTERNAL build-for-testing in its own DerivedData')
check('XR="xcodebuild -project $XCODE_PROJECT -scheme PoopMachineReleaseSmoke"' in v, 'Release build does not use the PoopMachineReleaseSmoke scheme')
smoke = re.search(r'run release_smoke_\$\{dev\}_run (.+)', v)
check(smoke and all(x in smoke.group(1) for x in ('$XR test-without-building -configuration Release', '-derivedDataPath "$RDD"', '-destination "id=$DID"',
      '-only-testing:PoopMachineUITests/ReleaseSmokeUITests', 'CODE_SIGNING_ALLOWED=NO')), 'smoke run does not launch the Release product from its DerivedData')
check('for dev in iphone ipad; do' in v.split('SMOKE_TESTS=')[1][:300] if 'SMOKE_TESTS=' in v else False, 'smoke must run on iPhone and iPad')
check('export TEST_RUNNER_OOPSY_RELEASE_SMOKE=1' in v and 'unset TEST_RUNNER_OOPSY_RELEASE_SMOKE' in v, 'smoke runner flag not set/cleared around the run')
check('python3 scripts/audit_result.py --need "$SMOKE_TESTS" "$OUT/release-smoke-$dev-tests.json"' in v and 'record release_smoke_$dev $S' in v,
      'smoke result is not taken from the xcresult data')
check('record release_smoke_$dev skipped_build_failed' in v, 'blocked builds must record the smoke as skipped_build_failed')
check(v.index('run release_internal_build') < v.index('run release_smoke_${dev}_run'), 'smoke runs before its build')
check('SMOKE_SKIP="-skip-testing:PoopMachineUITests/ReleaseSmokeUITests"' in v and 'UI_ONLY="$UI_ONLY $SMOKE_SKIP"' in v and 'UI_SKIP="$UI_SKIP $SMOKE_SKIP"' in v,
      'Debug UI runs do not skip the Release smoke test')
names = set(re.search(r'SMOKE_TESTS=([\w,]+)', v).group(1).split(',')) if 'SMOKE_TESTS=' in v else set()

# 3 record + gate
w, g = R('scripts/write_verification_record.py'), R('scripts/release_gate.py')
check("'release_smoke_iphone', 'release_smoke_ipad']" in w, 'record writer does not require the Release smoke')
check("'release_smoke_iphone', 'release_smoke_ipad']:" in g, 'release gate does not require the Release smoke')

# 4 the test
t = R('PoopMachineUITests/ReleaseSmokeUITests.swift')
funcs = set(re.findall(r'func (test\w+)\(\)', t))
check(funcs == names and len(names) == 3, f'SMOKE_TESTS {sorted(names)} != test functions {sorted(funcs)}')
check('try XCTSkipUnless(Self.enabled' in t and 'environment["OOPSY_RELEASE_SMOKE"] == "1"' in t, 'the smoke test does not skip itself outside the Release run')
check('CatalogueByIDUITests.release' in t and 'XCTAssertEqual(seen, expected[world]' in t, 'catalogue not compared by identifier with the release list')
check('"This game is locked"' in t and '"-unlockAll", "YES"' in t and 'oopsy.door.learning' in t, 'home / locked default / DEBUG-switch checks missing')
for a in re.findall(r'launch\(\[(.*?)\]\)', t):
    check('"-unlockAll"' not in a or '"This game is locked"' in t, 'unlock switch used other than to prove it has no effect')

# 5 expectation = what the Release + OOPSY_INTERNAL product shows
cat = R('PoopMachineUITests/CatalogueByIDUITests.swift')
def pairs(name):
    blk = cat.split(f'static let {name}: [(id: String, world: String)] = [')[1].split('\n    ]')[0]
    return re.findall(r'\("(\w+)", "(\w+)"\)', blk)
rel_list = pairs('release'); premium = {i for i, _ in pairs('builtPremium')}
rs = R('PoopMachine/Wonderverse/ReleaseScope.swift')
scope = {w: re.findall(r'"(\w+)"', rs.split(f'static let {w}: [String] = [')[1].split(']')[0]) for w in ('learn', 'fun')}
check(sorted(rel_list) == sorted([(i, 'learn') for i in scope['learn']] + [(i, 'fun') for i in scope['fun']]), 'test release list differs from ReleaseScope')
check((len(scope['learn']), len(scope['fun'])) == (42, 47), f"ReleaseScope is {len(scope['learn'])} + {len(scope['fun'])}, not 42 + 47")
check('static let replacementsHideOriginals = false' in rs, 'originals may be hidden by successors: 42 + 47 would not hold')
gc = R('PoopMachine/Wonderverse/GameCatalog.swift')
check(re.search(r'#if OOPSY_INTERNAL\s*//[^\n]*\n\s*//[^\n]*\n\s*return AssetManifest\.isComplete\(e\.id\)', gc) is not None, 'internal builds no longer show every asset-complete premium game')
am = R('PoopMachine/Wonderverse/AssetManifest.swift')
req = {k: re.findall(r'"([^"]+)"', v) for k, v in re.findall(r'"(\w+)": \[([^\]]*)\]', am.split('static let required')[1].split('\n    ]')[0])}
bundled = {os.path.splitext(f)[0] for d, _, fs in os.walk(os.path.join(ROOT, 'PoopMachine')) for f in fs if f.lower().endswith(('.png', '.jpg'))}
incomplete = {i: [n for n in req.get(i, ['<no manifest entry>']) if n not in bundled] for i in premium}
incomplete = {i: m for i, m in incomplete.items() if m or i not in req}
check(not incomplete, f'premium games not asset-complete (hidden in the internal build): {dict(list(incomplete.items())[:5])}')
check(len(premium) == 63 and premium <= {i for i, _ in rel_list}, f'{len(premium)} premium games, expected 63 inside the release')

# 6 no production override
app = {p: open(os.path.join(dp, p)).read() for dp, _, fs in os.walk(os.path.join(ROOT, 'PoopMachine')) for p in fs if p.endswith('.swift')}
check(not any('OOPSY_RELEASE_SMOKE' in s for s in app.values()), 'the app reads OOPSY_RELEASE_SMOKE (production override)')
lo = R('PoopMachine/Support/LaunchOptions.swift')
check(re.search(r'static var unlockAll: Bool \{\s*#if DEBUG\s*return d\.bool\(forKey: "unlockAll"\)\s*#else\s*return false\s*#endif', lo) is not None, '-unlockAll is not DEBUG-only')
check(re.search(r'static var showsInDevelopment: Bool \{\s*#if DEBUG\s*return UserDefaults\.standard\.bool\(forKey: "devGames"\)\s*#else\s*return false', gc) is not None, '-devGames is not DEBUG-only')

if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    print(f'Release smoke wiring: {len(FAILS)} fails; scheme PoopMachineReleaseSmoke, tests {sorted(names)}, expected {len(scope["learn"])} LEARN + {len(scope["fun"])} FUN, {len(premium)} premium asset-complete')
    sys.exit(1 if FAILS else 0)

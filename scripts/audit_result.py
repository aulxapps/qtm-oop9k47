#!/usr/bin/env python3
"""Exit 0 only if the required UI tests PASSED in every given `xcresulttool get test-results tests` JSON (one per device).
Default: the accessibility-audit tests (PremiumReleaseUITests.testFirstLaunchScreensAndAudit and testLibrariesRenderAndAudit).
--need a,b  : require these test cases instead (used for the whole-catalogue tests in full-scope verification).
A case that is missing, Skipped, Failed or Expected Failure counts as NOT passed.
Usage: python3 scripts/audit_result.py [--need a,b] tests-iphone.json [tests-ipad.json ...]"""
import json, sys
AUDITS = {'testFirstLaunchScreensAndAudit', 'testLibrariesRenderAndAudit'}
CATALOGUE = {'testEveryBuiltPremiumGameOpensPlaysAndReturnsToItsOwnLibrary', 'testEveryLegacyGameStillOpensPlaysAndReturns'}
def walk(n, out):
    if isinstance(n, dict):
        name = n.get('name', '') or ''
        if n.get('nodeType') == 'Test Case':
            out[name.split('(')[0].split('/')[-1]] = n.get('result')
        for v in n.values(): walk(v, out)
    elif isinstance(n, list):
        for v in n: walk(v, out)
def case_results(path):
    found = {}; walk(json.load(open(path)), found); return found
def main(argv):
    need = AUDITS
    if argv[:1] == ['--need']: need = {x for x in argv[1].split(',') if x}; argv = argv[2:]
    if not argv or not need: print('nothing to check'); return 1
    ok = True
    for p in argv:
        try: found = case_results(p)
        except Exception as e: print(p, 'unreadable', e); ok = False; continue
        for t in sorted(need):
            r = found.get(t)
            print(p, t, r if r is not None else 'MISSING')
            if r != 'Passed': ok = False
    return 0 if ok else 1
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

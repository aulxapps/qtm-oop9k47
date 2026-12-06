#!/usr/bin/env python3
"""Exit 0 only if the accessibility-audit tests (PremiumReleaseUITests.testFirstLaunchScreensAndAudit and
testLibrariesRenderAndAudit) PASSED in every given `xcresulttool get test-results tests` JSON (one per device)."""
import json, sys
NEED = {'testFirstLaunchScreensAndAudit', 'testLibrariesRenderAndAudit'}
def walk(n, out):
    if isinstance(n, dict):
        name = n.get('name', '') or ''
        if n.get('nodeType') == 'Test Case':
            out[name.split('(')[0].split('/')[-1]] = n.get('result')
        for v in n.values(): walk(v, out)
    elif isinstance(n, list):
        for v in n: walk(v, out)
ok = True
for p in sys.argv[1:]:
    found = {}
    try: walk(json.load(open(p)), found)
    except Exception as e: print(p, 'unreadable', e); ok = False; continue
    for t in NEED:
        r = found.get(t)
        print(p, t, r)
        if r != 'Passed': ok = False
sys.exit(0 if ok else 1)

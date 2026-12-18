#!/usr/bin/env python3
"""Splits the native UI checks into bounded parts for GitHub-hosted runners (one job each, run in parallel), and checks
afterwards that the parts together covered EVERYTHING the single-job verification runs. Nothing is skipped: every
UI test class runs on iPhone; PremiumRelease, CatalogueByID, Wonderverse and OopsyHome also run on iPad (the same set as
scripts/codemagic_verify.sh in one job). The two whole-catalogue tests each get their own part per device.

  python3 scripts/ui_shards.py parts                     JSON list of part names (the workflow's job matrix)
  python3 scripts/ui_shards.py flags <part>              xcodebuild -only-testing/-skip-testing flags for a UI part
  python3 scripts/ui_shards.py device <part>             iphone | ipad (empty for core)
  python3 scripts/ui_shards.py cover <device> <tests.json ...>
                                                         exit 0 only if every expected class ran (≥1 test case each) and
                                                         both whole-catalogue tests are present, across the parts' results
"""
import glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI = os.path.join(ROOT, 'PoopMachineUITests')
NOT_RUN_HERE = {'GameUITestCase', 'ReleaseSmokeUITests'}       # base class; Release smoke runs in the core part
IPAD = ['PremiumReleaseUITests', 'CatalogueByIDUITests', 'WonderverseUITests', 'OopsyHomeUITests']
CAT = 'CatalogueByIDUITests'
WHOLE = ['testEveryBuiltPremiumGameOpensPlaysAndReturnsToItsOwnLibrary', 'testEveryLegacyGameStillOpensPlaysAndReturns']
IPHONE_GAME_PARTS = 5


def classes():
    """UI test classes and their number of test methods (own methods; GameUITestCase subclasses inherit none)."""
    out = {}
    for f in sorted(glob.glob(os.path.join(UI, '*.swift'))):
        s = open(f, encoding='utf-8').read()
        for m in re.finditer(r'^(?:final )?class (\w+): (\w+)', s, re.M):
            name = m.group(1)
            if name in NOT_RUN_HERE: continue
            nxt = re.search(r'^(?:final )?class \w+:', s[m.end():], re.M)
            body = s[m.end(): m.end() + (nxt.start() if nxt else len(s))]
            out[name] = max(1, len(re.findall(r'func test\w*\(', body)))
    return out


def plan():
    """part name → list of (selector, kind) where kind is 'only' or 'skip'."""
    cl = classes()
    parts = {'core': []}
    # iPhone: every class except CatalogueByID, balanced by test count over IPHONE_GAME_PARTS parts
    bins = [[] for _ in range(IPHONE_GAME_PARTS)]; load = [0] * IPHONE_GAME_PARTS
    for c in sorted((c for c in cl if c != CAT), key=lambda c: (-cl[c], c)):
        i = load.index(min(load)); bins[i].append(c); load[i] += cl[c]
    for i, b in enumerate(bins, 1):
        parts[f'iphone-{i}'] = [(c, 'only') for c in sorted(b)]
    for dev in ('iphone', 'ipad'):
        parts[f'{dev}-catalogue-rest'] = [(CAT, 'only')] + [(f'{CAT}/{t}', 'skip') for t in WHOLE]
        parts[f'{dev}-catalogue-premium'] = [(f'{CAT}/{WHOLE[0]}', 'only')]
        parts[f'{dev}-catalogue-legacy'] = [(f'{CAT}/{WHOLE[1]}', 'only')]
    parts['ipad-main'] = [(c, 'only') for c in IPAD if c != CAT]
    return parts


def expected(device):
    cl = classes()
    return sorted(cl) if device == 'iphone' else list(IPAD)


def ran(paths):
    """(classes with ≥1 test case, test-case names) found in xcresulttool 'get test-results tests' JSON files."""
    suites, cases = set(), set()
    def walk(n, suite):
        if isinstance(n, dict):
            t = n.get('nodeType'); name = (n.get('name') or '')
            ident = n.get('nodeIdentifier') or ''
            if t == 'Test Suite': suite = name
            if t == 'Test Case':
                parts = ident.split('/')
                cls = parts[-2] if len(parts) >= 2 else suite
                if cls: suites.add(cls)
                cases.add(name.split('(')[0])
            for v in n.values(): walk(v, suite)
        elif isinstance(n, list):
            for v in n: walk(v, suite)
    for p in paths:
        walk(json.load(open(p)), None)
    return suites, cases


def main(a):
    if a[:1] == ['parts']:
        print(json.dumps(list(plan()))); return 0
    if a[:1] == ['device']:
        p = a[1]; print('' if p == 'core' else p.split('-')[0]); return 0
    if a[:1] == ['flags']:
        sel = plan()[a[1]]
        print(' '.join(('-only-testing:' if k == 'only' else '-skip-testing:') + 'PoopMachineUITests/' + s for s, k in sel)); return 0
    if a[:1] == ['cover']:
        dev, paths = a[1], a[2:]
        suites, cases = ran(paths)
        miss = [c for c in expected(dev) if c not in suites]
        miss_whole = [t for t in WHOLE if t not in cases]
        print(f'{dev}: {len(suites)} classes ran of {len(expected(dev))} expected; missing classes {miss or "none"}; '
              f'whole-catalogue tests missing {miss_whole or "none"}')
        return 0 if not miss and not miss_whole else 1
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Prints OOPSY_IPHONE_ID/NAME, OOPSY_IPAD_ID/NAME and (only if the installed SDK has one) OOPSY_DUO_ID/NAME for the
newest available iOS runtime, for the build-only verification workflow. macOS + Xcode only; no network."""
import json, subprocess, sys, re
d = json.loads(subprocess.run(['xcrun', 'simctl', 'list', 'devices', 'available', '-j'], capture_output=True, text=True, check=True).stdout)['devices']
rts = sorted((k for k in d if 'iOS' in k), key=lambda k: [int(x) for x in re.findall(r'\d+', k)], reverse=True)
if not rts: sys.exit('no iOS simulator runtime available')
devs = d[rts[0]]
def pick(pred, prefer=()):
    c = [x for x in devs if pred(x['name'])]
    for p in prefer:
        for x in c:
            if p in x['name']: return x
    return c[0] if c else None
iphone = pick(lambda n: n.startswith('iPhone') and not re.search(r'Duo|Fold', n), prefer=('Pro Max', 'Pro', 'iPhone'))
ipad = pick(lambda n: n.startswith('iPad'), prefer=('iPad Pro 13', 'iPad Pro', 'iPad Air'))
duo = pick(lambda n: re.search(r'Duo|Fold', n) is not None)
if not iphone or not ipad: sys.exit(f'missing simulator: iPhone {bool(iphone)} iPad {bool(ipad)} on {rts[0]}')
for tag, x in (('IPHONE', iphone), ('IPAD', ipad), ('DUO', duo)):
    if x: print(f"OOPSY_{tag}_ID={x['udid']}\nOOPSY_{tag}_NAME={x['name'].replace(' ', '_')}")

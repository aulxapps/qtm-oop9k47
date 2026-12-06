#!/usr/bin/env python3
"""Chooses the simulators for the build-only verification workflow (macOS + Xcode; no network).
Prints to stdout ONLY env lines: OOPSY_IPHONE_ID/NAME/RUNTIME, OOPSY_IPAD_ID/NAME/RUNTIME and, when the SDK has one,
OOPSY_DUO_ID/NAME/RUNTIME. Diagnostics go to stderr. iPhone and iPad are mandatory: exit 1 if either cannot be found
or created.

Robust to Xcode 26/27 runtime identifiers, including device-specific ones such as
com.apple.CoreSimulator.SimRuntime.iOS-27-2-iPhone19-4: every available iOS runtime is considered (not just the
"newest" key), versions are read from the iOS-<major>-<minor> part only, runtimes without a matching device are
skipped, and if no usable device exists the script creates one with `simctl create` from a runtime that supports
that device type. Usage: python3 scripts/pick_simulators.py [--devices devices.json --runtimes runtimes.json] (files for tests)"""
import json, re, subprocess, sys

def log(*a): print(*a, file=sys.stderr)

def version(runtime_id):
    m = re.search(r'iOS[-.](\d+)[-.](\d+)(?:[-.](\d+))?', runtime_id or '')
    return tuple(int(x) if x else 0 for x in m.groups()) if m else None

DUO = re.compile(r'Duo|Fold', re.I)
def is_iphone(n): return n.startswith('iPhone') and not DUO.search(n)
def is_ipad(n): return n.startswith('iPad')
def is_duo(n): return DUO.search(n) is not None
PREFER = {'iphone': ('Pro Max', ' Pro', 'Plus', 'iPhone'), 'ipad': ('iPad Pro 13', 'iPad Pro', 'iPad Air', 'iPad'), 'duo': ('',)}

def candidates(devices, pred):
    """All available devices matching pred, each with its runtime and parsed iOS version, newest version first."""
    out = []
    for rt, devs in devices.items():
        v = version(rt)
        if v is None: continue                                  # not an iOS runtime (watchOS, tvOS, visionOS…)
        for d in devs:
            if d.get('isAvailable', True) and pred(d.get('name', '')):
                out.append((v, rt, d))
    return sorted(out, key=lambda x: x[0], reverse=True)

def best(cands, kind, want_version=None):
    if not cands: return None
    if want_version is not None and any(c[0][:2] == want_version[:2] for c in cands):
        cands = [c for c in cands if c[0][:2] == want_version[:2]]
    top = cands[0][0][:2]
    same = [c for c in cands if c[0][:2] == top]
    for p in PREFER[kind]:
        for c in same:
            if p in c[2]['name']: return c
    return same[0]

def create(kind, runtimes, run):
    """Creates one device of this kind on the newest available iOS runtime that supports such a device type."""
    pred = {'iphone': is_iphone, 'ipad': is_ipad}[kind]
    rts = sorted((r for r in runtimes if r.get('isAvailable') and version(r.get('identifier')) and r.get('platform', 'iOS') == 'iOS'),
                 key=lambda r: version(r['identifier']), reverse=True)
    for r in rts:
        types = [t for t in r.get('supportedDeviceTypes', []) if pred(t.get('name', ''))]
        if not types: continue
        for p in PREFER[kind]:
            pick = next((t for t in types if p in t['name']), None)
            if pick: break
        name = f"OOPSY {pick['name']}"
        log(f'creating {name} ({pick["identifier"]}) on {r["identifier"]}')
        udid = run(['xcrun', 'simctl', 'create', name, pick['identifier'], r['identifier']]).strip()
        if udid: return (version(r['identifier']), r['identifier'], {'udid': udid, 'name': name})
    return None

def choose(devices, runtimes, run):
    for rt, devs in devices.items():
        log(f'runtime {rt}: {len(devs)} device(s): ' + ', '.join(d.get("name", "?") for d in devs[:8]))
    iphone = best(candidates(devices, is_iphone), 'iphone') or create('iphone', runtimes, run)
    ipad = best(candidates(devices, is_ipad), 'ipad', iphone[0] if iphone else None) or create('ipad', runtimes, run)
    duo = best(candidates(devices, is_duo), 'duo')
    return iphone, ipad, duo

def main():
    a = sys.argv[1:]
    def sh(cmd): return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    if '--devices' in a:
        devices = json.load(open(a[a.index('--devices') + 1]))['devices']
        runtimes = json.load(open(a[a.index('--runtimes') + 1]))['runtimes'] if '--runtimes' in a else []
        run = lambda cmd: 'TEST-UDID-' + cmd[3].replace(' ', '-')
    else:
        devices = json.loads(sh(['xcrun', 'simctl', 'list', 'devices', 'available', '-j']))['devices']
        runtimes = json.loads(sh(['xcrun', 'simctl', 'list', 'runtimes', 'available', '-j']))['runtimes']
        run = sh
    iphone, ipad, duo = choose(devices, runtimes, run)
    if not iphone or not ipad:
        log(f'FATAL: required simulator missing: iPhone {bool(iphone)} iPad {bool(ipad)} (iPhone and iPad checks are mandatory)')
        sys.exit(1)
    for tag, c in (('IPHONE', iphone), ('IPAD', ipad), ('DUO', duo)):
        if c:
            print(f"OOPSY_{tag}_ID={c[2]['udid']}\nOOPSY_{tag}_NAME={c[2]['name'].replace(' ', '_')}\nOOPSY_{tag}_RUNTIME={c[1]}")
            log(f'{tag}: {c[2]["name"]} on {c[1]}')
        else:
            log(f'{tag}: none in this SDK (recorded as not_available)')

if __name__ == '__main__':
    main()

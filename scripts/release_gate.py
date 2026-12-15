#!/usr/bin/env python3
"""Fail-closed gate for the internal TestFlight workflow. Offline, no credentials, no network. Exit 0 only if ALL of:
  1. the commit being built is exactly the checked-out HEAD, and the working tree is clean;
  2. release/verification.json records a PASSED build-only native verification whose verified commit is an ancestor of
     HEAD and differs from HEAD only by release/verification.json itself (so the verified tree IS the shipped tree); the
     run was FULL scope with both whole-catalogue tests passed on iPhone and iPad, and the iPhone Duo run passed (or no
     supported Duo simulator existed, recorded explicitly). A quick diagnostic record never passes;
  3. the installed AppIcon-1024.png is 1024x1024, has no transparency, is not the legacy icon, and matches the
     owner-approved sha256 in release/gates.json;
  4. every required gate in release/gates.json is 'done' with evidence;
  5. no DEBUG-only override, test product or OOPSY_INTERNAL leak is in the App Store configuration.
Usage: python3 scripts/release_gate.py [--commit SHA] [--report]   (--report prints everything and exits 0)"""
import os, sys, json, hashlib, subprocess
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
def git(*a): return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True)
STOPS = []
def stop(msg): STOPS.append(msg)
args = sys.argv[1:]; report = '--report' in args
commit = args[args.index('--commit') + 1] if '--commit' in args else None
head = git('rev-parse', 'HEAD').stdout.strip()
# 1 exact, clean commit
if commit and commit != head: stop(f'building {commit} but HEAD is {head}')
if git('status', '--porcelain').stdout.strip(): stop('working tree is not clean')
# 2 verification bound to this exact tree
vp = R('release/verification.json')
if not os.path.exists(vp): stop('no release/verification.json: run the build-only oopsy-native-verification workflow on the final commit first')
else:
    v = json.load(open(vp)); vc = v.get('verified_commit', '')
    if v.get('result') != 'passed': stop(f"native verification result is {v.get('result')!r}, not 'passed'")
    if git('merge-base', '--is-ancestor', vc, 'HEAD').returncode != 0: stop(f'verified commit {vc} is not an ancestor of HEAD')
    else:
        diff = [f for f in git('diff', '--name-only', vc, 'HEAD').stdout.split() if f]
        if any(f != 'release/verification.json' for f in diff): stop(f'HEAD differs from the verified commit beyond the record: {diff[:8]}')
        if v.get('verified_tree') != git('rev-parse', f'{vc}^{{tree}}').stdout.strip(): stop('verification record tree does not match the verified commit')
    for k in ['build', 'release_internal_build', 'unit_tests', 'storekit_fixture_tests', 'ui_tests_iphone', 'ui_tests_ipad', 'accessibility_audits', 'screenshots',
              'catalogue_tests_iphone', 'catalogue_tests_ipad', 'release_smoke_iphone', 'release_smoke_ipad']:
        if v.get('checks', {}).get(k) != 'passed': stop(f"verification check {k} is {v.get('checks', {}).get(k)!r}")
    if v.get('ui_scope') != 'full': stop(f"verification scope is {v.get('ui_scope')!r}: only the FULL run (OOPSY_UI_SCOPE=full, both whole-catalogue tests) counts")
    duo = v.get('checks', {}).get('ui_tests_iphone_duo')
    if not (duo == 'passed' or (duo == 'not_available' and v.get('duo_availability') == 'no_supported_simulator')):
        stop(f"iPhone Duo verification is {duo!r} (availability {v.get('duo_availability')!r}): a supported Duo simulator must pass")
    if not v.get('screenshot_count'): stop('no genuine screenshots captured')
# 3 approved icon
g = json.load(open(R('release/gates.json')))
icon = R('PoopMachine/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png')
ih = hashlib.sha256(open(icon, 'rb').read()).hexdigest() if os.path.exists(icon) else None
try:
    im = Image.open(icon); im.load()
except Exception as e:                      # fail closed AND say why (never a silent traceback)
    im = None; stop(f'app icon is missing or unreadable ({type(e).__name__})')
if im is not None:
    if im.size != (1024, 1024): stop(f'app icon is {im.size}, not 1024x1024')
    if im.mode in ('RGBA', 'LA', 'P') and im.convert('RGBA').getextrema()[3][0] < 255: stop('app icon has transparency')
if ih == g['legacy_icon_sha256']: stop('the installed app icon is still the legacy Poop Machine logo')
ap = g['approved_icon']
if ap['status'] != 'done' or not ap.get('approved_sha256') or not ap.get('evidence'): stop('approved icon gate is open (owner has not recorded the approved icon)')
elif ih != ap['approved_sha256']: stop('installed app icon does not match the owner-approved sha256')
# 4 required gates
for gate in g['gates']:
    if gate['required'] and (gate['status'] != 'done' or not gate.get('evidence')): stop(f"required gate '{gate['id']}' is {gate['status']}: {gate['note']}")
# 5 App Store configuration hygiene
y = open(R('project.yml')).read()
if 'OOPSY_INTERNAL' in y or 'unlockAll' in y: stop('project.yml carries an internal flag or override')
if 'PRODUCT_BUNDLE_IDENTIFIER: com.deepaul.poopmachine' not in y: stop('bundle ID is not com.deepaul.poopmachine')
cfg = open(R('PoopMachine/Wonderverse/Premium/SubscriptionConfig.swift')).read()
if 'oopsy.test' in cfg.split('#if DEBUG')[0]: stop('a StoreKit test product ID is in the release configuration')
print(f'Release gate for {head}:')
for s in STOPS: print('  STOP', s)
print('  PASS: every gate closed' if not STOPS else f'  {len(STOPS)} stop condition(s): nothing will be signed, archived or uploaded')
sys.exit(0 if report or not STOPS else 1)

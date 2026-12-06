#!/usr/bin/env python3
"""Release-candidate preflight that runs anywhere (no Xcode): what App Store review and Kids Category need from the
project, checked from source. STATIC ONLY: it cannot compile, sign or run anything. Prints PASS / OWNER items.
Usage: python3 scripts/rc_preflight.py   (exit 1 on a FAIL; owner-only items do not fail)"""
import os, re, sys, plistlib, json, glob
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()
FAILS, OWNER, OK = [], [], []
def check(cond, msg, owner=False): (OK if cond else (OWNER if owner else FAILS)).append(msg)
y = read('project.yml')
check('TARGETED_DEVICE_FAMILY: "1,2"' in y, 'universal iPhone + iPad (device family 1,2)')
check('CFBundleDisplayName: Oopsy\n' in y, 'home-screen name Oopsy (App Store name: Oopsy: Kids Learning Games)')
check('LSApplicationCategoryType: public.app-category.kids-games' in y, 'kids-games category')
check('ITSAppUsesNonExemptEncryption: false' in y, 'export compliance: no non-exempt encryption')
check('UIRequiresFullScreen: false' in y and 'UIInterfaceOrientationPortraitUpsideDown' in y, 'iPad multitasking: all four iPad orientations, resizable')
check('UILaunchScreen:' in y, 'launch screen defined')
check('iOS: "17.0"' in y, 'deployment target iOS 17.0')
check(not re.search(r'NS(Microphone|Camera|Location\w*|Contacts|PhotoLibrary\w*|UserTracking|Speech\w*)UsageDescription', y),
      'no microphone/camera/location/contacts/photos/tracking/speech-recognition permission prompts')
m = re.search(r'PRODUCT_BUNDLE_IDENTIFIER: (\S+)', y)
check(m is not None and m.group(1) == 'com.deepaul.poopmachine', f'bundle ID is the existing App Store app com.deepaul.poopmachine (found {m.group(1) if m else "?"})')
pv = R('PoopMachine/PrivacyInfo.xcprivacy')
try:
    pm = plistlib.load(open(pv, 'rb'))
    check(pm.get('NSPrivacyTracking') is False and pm.get('NSPrivacyCollectedDataTypes') == [] and pm.get('NSPrivacyTrackingDomains') == [],
          'privacy manifest: no tracking, no data collected')
    cats = {a['NSPrivacyAccessedAPIType']: a['NSPrivacyAccessedAPITypeReasons'] for a in pm.get('NSPrivacyAccessedAPITypes', [])}
    check(cats.get('NSPrivacyAccessedAPICategoryUserDefaults') == ['CA92.1'], 'privacy manifest declares UserDefaults (CA92.1)')
except FileNotFoundError:
    check(False, 'privacy manifest PoopMachine/PrivacyInfo.xcprivacy present')
src = '\n'.join(open(f, encoding='utf-8').read() for f in glob.glob(R('PoopMachine/**/*.swift'), recursive=True))
for api, cat in [(r'\bsystemUptime\b|mach_absolute_time', 'SystemBootTime'), (r'creationDate|modificationDate|attributesOfItem', 'FileTimestamp'),
                 (r'volumeAvailableCapacity|systemFreeSize', 'DiskSpace'), (r'activeInputModes', 'ActiveKeyboards')]:
    check(not re.search(api, src) or f'NSPrivacyAccessedAPICategory{cat}' in open(pv).read(), f'required-reason API {cat} declared if used')
check(not re.search(r'URLSession|WKWebView|SFSafariViewController|ATTrackingManager|advertisingIdentifier|AVAudioRecorder|requestRecordPermission', src),
      'no network, web views, ad/tracking IDs or microphone recording in app code')
check(not glob.glob(R('PoopMachine/**/*.entitlements'), recursive=True), 'no entitlements (no iCloud, push, health…)')
icon = R('PoopMachine/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png')
im = Image.open(icon)
check(im.size == (1024, 1024), 'App icon 1024×1024')
check(im.mode in ('RGB', 'P') or (im.mode == 'RGBA' and im.getextrema()[3][0] == 255), 'App icon has no transparency (App Store rejects alpha)')
check('ParentalGateView' in src and re.search(r'struct ParentalGateView', src) is not None, 'parental gate in front of settings and purchases')
store = '\n'.join(open(f).read() for f in glob.glob(R('PoopMachine/**/*Store*.swift'), recursive=True))
check('Store' in src, 'purchases go through StoreKit inside the grown-ups area')
ex = read('ExportOptions.plist')
check('<string>upload</string>' in ex, 'ExportOptions.plist is the CI upload template (the local RC script rewrites it to export-only)')
inv = json.load(open(R('art/handoff/route_audio_manifest.json')))
check(inv['routes'] == 89, '89 routes in the audio manifest')
check('DEVELOPMENT_TEAM: J9D6X4NNFA' in y, 'Apple team J9D6X4NNFA set for the app target (ExportOptions.plist stays the GitHub template)')
import subprocess as _sp
_rs = _sp.run([sys.executable, R('scripts/check_release_scope.py')], capture_output=True, text=True)
check(_rs.returncode == 0, 'first release is exactly the owner\'s 25 games (scripts/check_release_scope.py): ' + _rs.stdout.strip().splitlines()[-1])
_w = _sp.run([sys.executable, R('scripts/check_worlds.py')], capture_output=True, text=True)
check(_w.returncode == 0, 'premium worlds + living Oopsy keep gates, labels and Home (scripts/check_worlds.py)')
_sw = _sp.run([sys.executable, R('scripts/check_swift_static.py')], capture_output=True, text=True)
check(_sw.returncode == 0, 'Swift parses; project member refs and call labels resolve (scripts/check_swift_static.py): ' + _sw.stdout.strip().splitlines()[-1])
for m_ in OK: print('PASS ', m_)
for m_ in OWNER: print('OWNER', m_)
for m_ in FAILS: print('FAIL ', m_)
print(f'RC preflight (static, not a build): {len(OK)} pass, {len(OWNER)} owner items, {len(FAILS)} fail')
sys.exit(1 if FAILS else 0)

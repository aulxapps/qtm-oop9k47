#!/usr/bin/env python3
"""Writes release/verification.json at the end of the build-only Codemagic workflow from real results: the commit
and tree, Xcode version, devices, and each check's outcome (read from the exit codes the workflow recorded in
$OOPSY_RESULTS, one 'name=passed|failed|not_available' per line) plus the screenshots actually exported.
The file is a build artifact; it is committed afterwards as the ONLY change on top of the verified commit.
result: 'passed' only for a FULL run (ui_scope=full) with every required check, both whole-catalogue tests passed on
iPhone AND iPad in the xcresult data, and the Duo run passed (or no supported Duo simulator, recorded explicitly);
'diagnostic_passed' for a quick run whose own checks passed (exit 0, never accepted by release_gate.py); else 'failed' (exit 1).
Usage: python3 scripts/write_verification_record.py <results-file> <screenshots-dir>"""
import os, sys, json, hashlib, subprocess, glob, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def sh(*a):
    try: return subprocess.run(a, cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except FileNotFoundError: return 'unavailable'
results = dict(l.strip().split('=', 1) for l in open(sys.argv[1]) if '=' in l)
shots = sorted(glob.glob(os.path.join(sys.argv[2], '**', '*.png'), recursive=True))
required = ['build', 'release_internal_build', 'unit_tests', 'storekit_fixture_tests', 'ui_tests_iphone', 'ui_tests_ipad', 'accessibility_audits',
            'release_smoke_iphone', 'release_smoke_ipad']   # the Release + OOPSY_INTERNAL product, launched (ReleaseSmokeUITests)
catalogue = ['catalogue_tests_iphone', 'catalogue_tests_ipad']      # both whole-catalogue tests PASSED in each xcresult
checks = {k: results.get(k, 'missing') for k in required + catalogue + ['ui_tests_iphone_duo']}
checks['screenshots'] = 'passed' if shots else 'failed'
scope = results.get('ui_scope', 'missing'); duo_availability = results.get('duo_availability', 'missing')
# Duo: a supported simulator present must PASS; not_available is accepted ONLY with the explicit "no supported simulator".
duo_ok = checks['ui_tests_iphone_duo'] == 'passed' or (checks['ui_tests_iphone_duo'] == 'not_available' and duo_availability == 'no_supported_simulator')
base = [k for k in required + ['screenshots'] if checks[k] != 'passed'] + ([] if duo_ok else ['ui_tests_iphone_duo'])
final = base + [k for k in catalogue if checks[k] != 'passed'] + ([] if scope == 'full' else ['ui_scope'])
# passed: the final, exact-commit FULL verification (the only result the TestFlight gate accepts);
# diagnostic_passed: a quick run whose own checks passed (keeps the build green, never sufficient for upload).
result = 'passed' if not final else ('diagnostic_passed' if scope == 'quick' and not base else 'failed')
ok = result != 'failed'
failed = final
diag_dir = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'diagnostics')
diagnostics = sorted(os.listdir(diag_dir)) if os.path.isdir(diag_dir) else []
rec = dict(verified_commit=sh('git', 'rev-parse', 'HEAD'), verified_tree=sh('git', 'rev-parse', 'HEAD^{tree}'),
           result=result, ui_scope=scope, duo_availability=duo_availability, checks=checks, xcode=(results.get('xcode') or sh('xcodebuild', '-version').replace('\n', ' ')).strip(),
           devices=results.get('devices', ''), codemagic_build_id=os.environ.get('CM_BUILD_ID'),
           finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
           screenshot_count=len(shots), not_passed=failed, diagnostics=diagnostics, screenshots={os.path.relpath(p, sys.argv[2]): hashlib.sha256(open(p, 'rb').read()).hexdigest() for p in shots})
os.makedirs(os.path.join(ROOT, 'release'), exist_ok=True)
json.dump(rec, open(os.path.join(ROOT, 'release/verification.json'), 'w'), indent=1)
print(json.dumps({k: rec[k] for k in ['verified_commit', 'result', 'ui_scope', 'duo_availability', 'checks', 'not_passed', 'diagnostics', 'screenshot_count']}, indent=1))
if result == 'diagnostic_passed': print('QUICK DIAGNOSTIC: not sufficient for internal TestFlight; run OOPSY_UI_SCOPE=full on the final commit.')
sys.exit(0 if ok else 1)

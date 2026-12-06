#!/usr/bin/env python3
"""Writes release/verification.json at the end of the build-only Codemagic workflow from real results: the commit
and tree, Xcode version, devices, and each check's outcome (read from the exit codes the workflow recorded in
$OOPSY_RESULTS, one 'name=passed|failed|not_available' per line) plus the screenshots actually exported.
The file is a build artifact; it is committed afterwards as the ONLY change on top of the verified commit.
Usage: python3 scripts/write_verification_record.py <results-file> <screenshots-dir>"""
import os, sys, json, hashlib, subprocess, glob, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def sh(*a):
    try: return subprocess.run(a, cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except FileNotFoundError: return 'unavailable'
results = dict(l.strip().split('=', 1) for l in open(sys.argv[1]) if '=' in l)
shots = sorted(glob.glob(os.path.join(sys.argv[2], '**', '*.png'), recursive=True))
required = ['build', 'release_internal_build', 'unit_tests', 'storekit_fixture_tests', 'ui_tests_iphone', 'ui_tests_ipad', 'accessibility_audits']
checks = {k: results.get(k, 'missing') for k in required + ['ui_tests_iphone_duo']}
checks['screenshots'] = 'passed' if shots else 'failed'
ok = all(checks[k] == 'passed' for k in required + ['screenshots'])
failed = [k for k in required + ['screenshots'] if checks[k] != 'passed']
diag_dir = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'diagnostics')
diagnostics = sorted(os.listdir(diag_dir)) if os.path.isdir(diag_dir) else []
rec = dict(verified_commit=sh('git', 'rev-parse', 'HEAD'), verified_tree=sh('git', 'rev-parse', 'HEAD^{tree}'),
           result='passed' if ok else 'failed', checks=checks, xcode=sh('xcodebuild', '-version').replace('\n', ' '),
           devices=results.get('devices', ''), codemagic_build_id=os.environ.get('CM_BUILD_ID'),
           finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
           screenshot_count=len(shots), not_passed=failed, diagnostics=diagnostics, screenshots={os.path.relpath(p, sys.argv[2]): hashlib.sha256(open(p, 'rb').read()).hexdigest() for p in shots})
os.makedirs(os.path.join(ROOT, 'release'), exist_ok=True)
json.dump(rec, open(os.path.join(ROOT, 'release/verification.json'), 'w'), indent=1)
print(json.dumps({k: rec[k] for k in ['verified_commit', 'result', 'checks', 'not_passed', 'diagnostics', 'screenshot_count']}, indent=1))
sys.exit(0 if ok else 1)

#!/usr/bin/env python3
"""Static check of codemagic.yaml and the release gate (offline). Exports FAILS for scripts/check_logic.py.
- both workflows manual-only; the verification workflow cannot sign, use the Apple integration or publish;
- the TestFlight workflow's FIRST step is the fail-closed release gate on $CM_COMMIT, before signing/archive/upload;
- publishing is upload-only (no TestFlight review submission, no App Store); integration "Oopsy"; bundle ID;
- no secrets in the file; the gate currently stops (owner gates open) — proving it fails closed.
Usage: python3 scripts/check_release_workflow.py"""
import os, re, json, subprocess, sys
import yaml
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
FAILS = []
def check(c, m):
    if not c: FAILS.append('release workflow: ' + m)
raw = open(R('codemagic.yaml')).read()
d = yaml.safe_load(raw); wf = d.get('workflows', {})
check(set(wf) == {'oopsy-native-verification', 'oopsy-internal-testflight'}, f'workflows are {sorted(wf)}')
v, t = wf.get('oopsy-native-verification', {}), wf.get('oopsy-internal-testflight', {})
for name, w in (('verification', v), ('testflight', t)):
    check(w.get('triggering', {}).get('events') == [], f'{name} is not manual-only')
    check(w.get('instance_type') == 'mac_mini_m2', f'{name} machine changed')
# verification: build-only
check('publishing' not in v and 'integrations' not in v and 'ios_signing' not in v.get('environment', {}), 'verification can sign or publish')
vs = '\n'.join(s.get('script', '') for s in v.get('scripts', [])) + '\n' + open(R('scripts/codemagic_verify.sh')).read()
for need in ['CODE_SIGNING_ALLOWED=NO', '-only-testing:PoopMachineTests', 'StoreKitFixtureTests', 'OOPSY_IPHONE_ID', 'OOPSY_IPAD_ID',
             'PremiumReleaseUITests', 'ui_tests_iphone_duo', 'audit_result.py', 'xcresulttool export attachments', 'write_verification_record.py', 'pick_simulators.py > /tmp/oopsy_sims.env', 'test_pick_simulators.py', 'release_internal_build', 'BLOCKED=build', 'skipped_build_failed', 'test_release_pipeline.py', 'ui_scope=', 'catalogue_tests_$dev', 'skipped_quick_scope', 'duo_availability=no_supported_simulator', 'duo_availability=present', 'PoopMachineReleaseSmoke', 'release_smoke_$dev', 'ReleaseSmokeUITests']:
    check(need in vs, f'verification step missing {need}')
check('archive' not in vs.replace('build-for-testing', '') and 'publishing' not in v, 'verification archives or publishes')
check('release/verification.json' in v.get('artifacts', []) and 'logs/*.log' in v.get('artifacts', []) and 'diagnostics/*' in v.get('artifacts', []), 'verification record/logs/diagnostics are not artifacts')
vs = vs + '\n' + '\n'.join(v.get('artifacts', []))
# testflight: gate first, then the rest
ts = t.get('scripts', [])
check(bool(ts) and 'scripts/release_gate.py --commit "$CM_COMMIT"' in ts[0].get('script', '') and 'set -e' in ts[0].get('script', ''), 'the release gate is not the first, fatal TestFlight step')
later = '\n'.join(s.get('script', '') for s in ts[1:])
check('use-profiles' in later and 'build-ipa' in later and 'release_gate' not in later, 'TestFlight step order changed')
pub = t.get('publishing', {}).get('app_store_connect', {})
check(pub.get('auth') == 'integration' and pub.get('submit_to_testflight') is False and pub.get('submit_to_app_store') is False, 'publishing is not upload-only')
check(t.get('integrations', {}).get('app_store_connect') == 'Oopsy', 'integration name is not "Oopsy" (the connected Codemagic integration)')
sig = t.get('environment', {}).get('ios_signing', {})
check(sig == {'distribution_type': 'app_store', 'bundle_identifier': 'com.deepaul.poopmachine'}, f'signing changed: {sig}')
check(t.get('environment', {}).get('vars', {}).get('APP_STORE_APPLE_ID') == 6841932192, 'App Store app ID changed')
# no secrets, no per-build certificates
check(not re.search(r'BEGIN [A-Z ]*PRIVATE KEY|CERTIFICATE_PRIVATE_KEY|--create|password\s*:|issuer_id\s*:|key_id\s*:', raw, re.I), 'secrets or per-build certificate creation in codemagic.yaml')
# the gate fails closed right now (owner gates open, legacy icon): it must refuse
g = subprocess.run([sys.executable, R('scripts/release_gate.py')], cwd=ROOT, capture_output=True, text=True)
check(g.returncode != 0 and 'STOP' in g.stdout, 'release gate did not stop with open owner gates')
tp = open(R('scripts/test_release_pipeline.py')).read()
check("'git', 'show'" not in tp and 'git show' not in tp.replace('# ', ''), 'release tests read git history (CI clones are shallow: Codemagic #3)')
gates = json.load(open(R('release/gates.json')))
check(gates['approved_icon']['required'] and all(x['required'] for x in gates['gates'] if x['id'] != 'privacy_policy_url') and not any(x['id'] == 'native_verification' for x in gates['gates']), 'a required gate was made optional')
if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    print(f'Release workflow: {len(FAILS)} fails; gate currently stops with {g.stdout.count("STOP")} condition(s)')

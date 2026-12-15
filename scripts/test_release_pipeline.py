#!/usr/bin/env python3
"""Offline regressions for the release pipeline (no Xcode, no network):
- codemagic_verify.sh with stub xcodebuild/xcrun: a compile failure fails fast (later checks skipped_build_failed, errors
  extracted to diagnostics), a Release OOPSY_INTERNAL failure also blocks, and a clean run records every check passed;
- codemagic_verify.sh scope/evidence: quick scope records ui_scope=quick and catalogue_tests_* skipped_quick_scope; full
  scope reads both whole-catalogue tests from each device's xcresult JSON (Skipped or missing → failed); a present Duo
  simulator that fails is recorded failed, an absent one as not_available + duo_availability=no_supported_simulator;
- write_verification_record.py: any skipped/failed/missing check → result failed, exit 1; a quick run is only
  'diagnostic_passed'; 'passed' needs full scope, both catalogue checks and a passing (or explicitly absent) Duo;
- release_gate.py also refuses quick, catalogue-less, failed-Duo and forged records;
- release_gate.py in throwaway git repos: passes ONLY for the verified tree + its record with the owner gates done and
  an approved icon; stops for a source change, a failed/missing check (incl. release_internal_build), the legacy icon,
  an open gate, and does not require (or allow) a separate native_verification gate entry.
Run: python3 scripts/test_release_pipeline.py"""
import os, sys, json, shutil, subprocess, tempfile, unittest, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image

STUB_XB = """#!/bin/bash
args="$*"
case "$args" in
  *ui-duo*) [ "$STUB_FAIL" = duo ] && { echo "Testing failed: PremiumReleaseUITests.testFirstLaunchScreensAndAudit"; echo "** TEST FAILED **"; exit 65; } ;;
  *only-testing:PoopMachineUITests/ReleaseSmokeUITests*)
    echo "smoke-runner-env=${TEST_RUNNER_OOPSY_RELEASE_SMOKE:-unset}"
    [ "$STUB_FAIL" = smoke ] && { echo "Testing failed: ReleaseSmokeUITests.testCatalogueIs42LearnAnd47Fun"; echo "** TEST FAILED **"; exit 65; } ;;
  *OOPSY_INTERNAL*) [ "$STUB_FAIL" = internal ] && { echo "/src/Store.swift:70:13: error: value of type 'X' has no member 'y'"; exit 65; }
                    [ "$STUB_FAIL" = build ] && { echo "** TEST BUILD FAILED **"; exit 65; } ;;
  *build-for-testing*) [ "$STUB_FAIL" = build ] && { echo "/src/Foo.swift:12:5: error: cannot find 'Bar' in scope"; echo "** TEST BUILD FAILED **"; exit 65; } ;;
esac
echo "ok $args"; exit 0
"""
STUB_XCRUN = """#!/bin/bash
# STUB_CATALOGUE: Passed (default) | Skipped | Failed | missing  — result of the two whole-catalogue tests in the xcresult
if [ "$1 $2 $3" = "xcresulttool get test-results" ]; then
  C=${STUB_CATALOGUE:-Passed}
  CAT=""
  [ "$C" != missing ] && CAT=',{"nodeType":"Test Suite","name":"CatalogueByIDUITests","children":[{"nodeType":"Test Case","name":"testEveryBuiltPremiumGameOpensPlaysAndReturnsToItsOwnLibrary()","result":"'$C'"},{"nodeType":"Test Case","name":"testEveryLegacyGameStillOpensPlaysAndReturns()","result":"Passed"}]}'
  # STUB_SMOKE: Passed (default) | Skipped | missing — the three Release smoke tests in the release-smoke xcresult
  M=${STUB_SMOKE:-Passed}
  SMOKE=""
  [ "$M" != missing ] && SMOKE=',{"nodeType":"Test Suite","name":"ReleaseSmokeUITests","children":[{"nodeType":"Test Case","name":"testApprovedHomeIsTheDefault()","result":"'$M'"},{"nodeType":"Test Case","name":"testLockedByDefaultAndDebugSwitchesHaveNoEffect()","result":"Passed"},{"nodeType":"Test Case","name":"testCatalogueIs42LearnAnd47Fun()","result":"Passed"}]}'
  echo '{"testNodes":[{"nodeType":"Test Case","name":"testFirstLaunchScreensAndAudit()","result":"Passed"},{"nodeType":"Test Case","name":"testLibrariesRenderAndAudit()","result":"Passed"}'"$CAT$SMOKE"']}'
fi
exit 0
"""

class VerifyScript(unittest.TestCase):
    def run_verify(self, fail=None, scope=None, duo=False, catalogue='Passed', smoke='Passed'):
        d = tempfile.mkdtemp(); bin_ = os.path.join(d, 'bin'); os.makedirs(bin_)
        for n, body in (('xcodebuild', STUB_XB), ('xcrun', STUB_XCRUN)):
            p = os.path.join(bin_, n)
            with open(p, 'w') as fh: fh.write(body)
            os.chmod(p, 0o755)
        work = os.path.join(d, 'work'); os.makedirs(os.path.join(work, 'scripts'))
        shutil.copy(os.path.join(ROOT, 'scripts/audit_result.py'), os.path.join(work, 'scripts'))
        env = dict(os.environ, PATH=bin_ + ':' + os.environ['PATH'], CM_BUILD_DIR=work, XCODE_PROJECT='P.xcodeproj', XCODE_SCHEME='P',
                   OOPSY_IPHONE_ID='I', OOPSY_IPAD_ID='A', STUB_FAIL=fail or '', STUB_CATALOGUE=catalogue, STUB_SMOKE=smoke)
        env.pop('OOPSY_DUO_ID', None); env.pop('OOPSY_UI_SCOPE', None)
        if scope: env['OOPSY_UI_SCOPE'] = scope
        if duo: env.update(OOPSY_DUO_ID='D', OOPSY_DUO_NAME='iPhone Duo')
        r = subprocess.run(['bash', os.path.join(ROOT, 'scripts/codemagic_verify.sh')], cwd=work, env=env, capture_output=True, text=True)
        res = dict(l.split('=', 1) for l in open(os.path.join(work, 'oopsy_results.txt')).read().split('\n') if '=' in l)
        return r, res, work

    def test_compile_failure_fails_fast_with_diagnostics(self):
        r, res, work = self.run_verify('build')
        self.assertEqual(r.returncode, 0)
        self.assertEqual(res['build'], 'failed')
        for k in ['release_internal_build', 'unit_tests', 'storekit_fixture_tests', 'ui_tests_iphone', 'ui_tests_ipad', 'accessibility_audits',
                  'catalogue_tests_iphone', 'catalogue_tests_ipad', 'release_smoke_iphone', 'release_smoke_ipad']:
            self.assertEqual(res[k], 'skipped_build_failed', k)
        self.assertIn("error: cannot find 'Bar' in scope", open(os.path.join(work, 'diagnostics/build.txt')).read())
        self.assertIn("error: cannot find 'Bar' in scope", r.stdout, 'the error is visible in the console log')
        self.assertIn('FAIL-FAST', r.stdout)

    def test_internal_release_compile_failure_blocks_tests(self):
        r, res, work = self.run_verify('internal')
        self.assertEqual(res['build'], 'passed'); self.assertEqual(res['release_internal_build'], 'failed')
        self.assertEqual(res['unit_tests'], 'skipped_build_failed')
        self.assertEqual((res['release_smoke_iphone'], res['release_smoke_ipad']), ('skipped_build_failed', 'skipped_build_failed'))
        self.assertIn("has no member 'y'", open(os.path.join(work, 'diagnostics/release_internal_build.txt')).read())

    def test_release_smoke_builds_and_launches_the_release_internal_product(self):
        r, res, work = self.run_verify(None)
        rel = open(os.path.join(work, 'logs/release_internal_build.log')).read()
        for need in ('-scheme PoopMachineReleaseSmoke', 'build-for-testing', '-configuration Release', 'OOPSY_INTERNAL', 'DerivedData-release'):
            self.assertIn(need, rel, need)
        for dev, sim in (('iphone', 'id=I'), ('ipad', 'id=A')):
            log = open(os.path.join(work, f'logs/release_smoke_{dev}_run.log')).read()
            for need in ('-scheme PoopMachineReleaseSmoke', 'test-without-building', '-configuration Release', 'DerivedData-release', sim,
                         '-only-testing:PoopMachineUITests/ReleaseSmokeUITests', 'smoke-runner-env=1'):
                self.assertIn(need, log, f'{dev}: {need}')
            self.assertEqual(res[f'release_smoke_{dev}'], 'passed')
        for dbg in ('ui_tests_iphone', 'ui_tests_ipad'):           # Debug runs never run (or stand in for) the smoke test
            self.assertIn('-skip-testing:PoopMachineUITests/ReleaseSmokeUITests', open(os.path.join(work, f'logs/{dbg}.log')).read())
        self.assertNotIn('smoke-runner-env', open(os.path.join(work, 'logs/ui_tests_iphone.log')).read())

    def test_release_smoke_failure_or_skip_is_recorded_failed(self):
        r, res, work = self.run_verify('smoke')
        self.assertEqual((res['release_smoke_iphone'], res['release_smoke_ipad']), ('failed', 'failed'))
        for m in ('Skipped', 'missing'):            # exit 0 but the xcresult shows the tests did not PASS
            r, res, work = self.run_verify(None, smoke=m)
            self.assertEqual((res['release_smoke_iphone'], res['release_smoke_ipad']), ('failed', 'failed'), m)

    def test_clean_run_records_every_check(self):
        r, res, work = self.run_verify(None)
        for k in ['build', 'release_internal_build', 'unit_tests', 'storekit_fixture_tests', 'ui_tests_iphone', 'ui_tests_ipad', 'accessibility_audits']:
            self.assertEqual(res[k], 'passed', k)
        self.assertEqual(res['ui_tests_iphone_duo'], 'not_available')
        self.assertEqual(res['duo_availability'], 'no_supported_simulator')

    def test_quick_scope_is_recorded_and_skips_catalogue_evidence(self):
        r, res, work = self.run_verify(None)
        self.assertEqual(res['ui_scope'], 'quick')
        self.assertEqual((res['catalogue_tests_iphone'], res['catalogue_tests_ipad']), ('skipped_quick_scope', 'skipped_quick_scope'))
        self.assertIn('-skip-testing:PoopMachineUITests/CatalogueByIDUITests/testEveryLegacyGameStillOpensPlaysAndReturns', open(os.path.join(work, 'logs/ui_tests_iphone.log')).read())

    def test_full_scope_reads_catalogue_tests_from_xcresult(self):
        r, res, work = self.run_verify(None, scope='full')
        self.assertEqual(res['ui_scope'], 'full')
        self.assertEqual((res['catalogue_tests_iphone'], res['catalogue_tests_ipad']), ('passed', 'passed'))
        self.assertNotIn('-skip-testing:PoopMachineUITests/CatalogueByIDUITests', open(os.path.join(work, 'logs/ui_tests_ipad.log')).read())

    def test_full_scope_with_skipped_or_missing_catalogue_test_fails(self):
        for c in ('Skipped', 'Failed', 'missing'):
            r, res, work = self.run_verify(None, scope='full', catalogue=c)
            self.assertEqual((res['catalogue_tests_iphone'], res['catalogue_tests_ipad']), ('failed', 'failed'), c)

    def test_present_duo_that_fails_is_recorded_failed(self):
        r, res, work = self.run_verify('duo', scope='full', duo=True)
        self.assertEqual((res['duo_availability'], res['ui_tests_iphone_duo']), ('present', 'failed'))

class Record(unittest.TestCase):
    def write(self, lines, shots=True):
        d = tempfile.mkdtemp(); sh = os.path.join(d, 'shots'); os.makedirs(sh)
        if shots: Image.new('RGB', (4, 4)).save(os.path.join(sh, 'a.png'))
        res = os.path.join(d, 'res.txt'); open(res, 'w').write('\n'.join(lines) + '\n')
        repo = os.path.join(d, 'repo'); shutil.copytree(ROOT, repo, ignore=shutil.ignore_patterns('.git', 'PoopMachine', 'art', 'appstore', 'audio', 'PoopMachineUITests', 'PoopMachineTests', 'docs', 'brand'))
        subprocess.run(['git', 'init', '-q'], cwd=repo); subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'x', '--allow-empty'], cwd=repo)
        r = subprocess.run([sys.executable, os.path.join(repo, 'scripts/write_verification_record.py'), res, sh], cwd=repo, capture_output=True, text=True)
        return r.returncode, json.load(open(os.path.join(repo, 'release/verification.json')))

    ALL = ['build=passed', 'release_internal_build=passed', 'unit_tests=passed', 'storekit_fixture_tests=passed', 'ui_tests_iphone=passed',
           'ui_tests_ipad=passed', 'accessibility_audits=passed', 'release_smoke_iphone=passed', 'release_smoke_ipad=passed']
    NO_DUO = ['ui_tests_iphone_duo=not_available', 'duo_availability=no_supported_simulator']
    FULL = ALL + ['ui_scope=full', 'catalogue_tests_iphone=passed', 'catalogue_tests_ipad=passed'] + NO_DUO       # passing full fixture
    QUICK = ALL + ['ui_scope=quick', 'catalogue_tests_iphone=skipped_quick_scope', 'catalogue_tests_ipad=skipped_quick_scope'] + NO_DUO
    def swap(self, lines, k, v): return [l for l in lines if not l.startswith(k + '=')] + ([f'{k}={v}'] if v is not None else [])
    def test_all_passed(self):
        rc, rec = self.write(self.FULL); self.assertEqual((rc, rec['result'], rec['ui_scope']), (0, 'passed', 'full'))
    def test_full_with_passing_duo_passes(self):
        rc, rec = self.write(self.swap(self.swap(self.FULL, 'ui_tests_iphone_duo', 'passed'), 'duo_availability', 'present'))
        self.assertEqual((rc, rec['result']), (0, 'passed'))
    def test_quick_run_is_only_diagnostic(self):
        rc, rec = self.write(self.QUICK)
        self.assertEqual((rc, rec['result']), (0, 'diagnostic_passed'))
        for k in ('catalogue_tests_iphone', 'catalogue_tests_ipad', 'ui_scope'): self.assertIn(k, rec['not_passed'])
    def test_quick_run_with_a_failure_is_failed(self):
        rc, rec = self.write(self.swap(self.QUICK, 'unit_tests', 'failed')); self.assertEqual((rc, rec['result']), (1, 'failed'))
    def test_missing_scope_or_catalogue_evidence_fails(self):
        for k in ('ui_scope', 'catalogue_tests_iphone', 'catalogue_tests_ipad'):
            rc, rec = self.write(self.swap(self.FULL, k, None)); self.assertEqual((rc, rec['result']), (1, 'failed'), k); self.assertIn(k, rec['not_passed'])
    def test_skipped_catalogue_in_full_scope_fails(self):
        for v in ('skipped_quick_scope', 'failed', 'skipped_build_failed'):
            rc, rec = self.write(self.swap(self.FULL, 'catalogue_tests_ipad', v)); self.assertEqual((rc, rec['result']), (1, 'failed'), v)
    def test_failed_duo_fails_full_and_quick(self):
        for base in (self.FULL, self.QUICK):
            lines = self.swap(self.swap(base, 'ui_tests_iphone_duo', 'failed'), 'duo_availability', 'present')
            rc, rec = self.write(lines); self.assertEqual((rc, rec['result']), (1, 'failed')); self.assertIn('ui_tests_iphone_duo', rec['not_passed'])
    def test_release_smoke_is_required_in_quick_and_full(self):
        for base in (self.FULL, self.QUICK):
            for k in ('release_smoke_iphone', 'release_smoke_ipad'):
                for v in (None, 'failed', 'skipped_build_failed'):
                    rc, rec = self.write(self.swap(base, k, v)); self.assertEqual((rc, rec['result']), (1, 'failed'), (k, v)); self.assertIn(k, rec['not_passed'])
    def test_duo_not_available_needs_the_explicit_reason(self):
        for avail in (None, 'present'):
            rc, rec = self.write(self.swap(self.FULL, 'duo_availability', avail)); self.assertEqual(rec['result'], 'failed', avail)
        rc, rec = self.write(self.swap(self.FULL, 'ui_tests_iphone_duo', 'skipped_build_failed')); self.assertEqual(rec['result'], 'failed')
    def test_skipped_is_not_passed(self):
        rc, rec = self.write(['build=failed'] + [l.split('=')[0] + '=skipped_build_failed' for l in self.ALL[1:]])
        self.assertEqual((rc, rec['result']), (1, 'failed')); self.assertIn('unit_tests', rec['not_passed'])
    def test_missing_internal_build_is_not_passed(self):
        rc, rec = self.write([l for l in self.FULL if not l.startswith('release_internal_build')])
        self.assertEqual(rec['result'], 'failed'); self.assertIn('release_internal_build', rec['not_passed'])
    def test_no_screenshots_is_not_passed(self):
        rc, rec = self.write(self.FULL, shots=False); self.assertEqual(rec['result'], 'failed')

class Gate(unittest.TestCase):
    """Throwaway repos with only the files the gate reads. TEST approvals/icon exist only inside these temp repos."""
    def repo(self, approve=True):
        d = tempfile.mkdtemp()
        g = lambda *a: subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd=d, capture_output=True, text=True)
        g('init', '-q')
        for rel in ['scripts/release_gate.py', 'scripts/write_verification_record.py', 'release/gates.json', 'project.yml',
                    'PoopMachine/Wonderverse/Premium/SubscriptionConfig.swift', 'PoopMachine/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png']:
            os.makedirs(os.path.dirname(os.path.join(d, rel)), exist_ok=True); shutil.copy(os.path.join(ROOT, rel), os.path.join(d, rel))
        if not approve:   # simulate the pre-approval state: a legacy icon and an open icon gate
            # Self-contained fixture: CI clones are shallow, so the real legacy icon (from git history) is not available.
            # A stand-in image plays the legacy icon, and the temp repo's gates.json records ITS hash as the legacy one,
            # which exercises exactly the same comparison the gate makes against the real legacy hash.
            icon = os.path.join(d, 'PoopMachine/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png')
            Image.new('RGB', (1024, 1024), (139, 90, 43)).save(icon)
            gates = json.load(open(os.path.join(d, 'release/gates.json')))
            gates['legacy_icon_sha256'] = hashlib.sha256(open(icon, 'rb').read()).hexdigest()
            gates['approved_icon'].update(status='open', approved_sha256=None, evidence=None)
            for x in gates['gates']: x.update(status='open', evidence=None)   # every owner gate must be able to stop a release
            json.dump(gates, open(os.path.join(d, 'release/gates.json'), 'w'))
        if approve:   # the real approved icon is already installed and recorded; only the owner gates are faked here
            gates = json.load(open(os.path.join(d, 'release/gates.json')))
            for x in gates['gates']: x.update(status='done', evidence='TEST ONLY')
            json.dump(gates, open(os.path.join(d, 'release/gates.json'), 'w'))
        g('add', '-A'); g('commit', '-qm', 'final')
        return d, g

    def record(self, d, g, lines=Record.FULL):
        sh = tempfile.mkdtemp(); Image.new('RGB', (4, 4)).save(os.path.join(sh, 's.png'))
        res = os.path.join(tempfile.mkdtemp(), 'r.txt'); open(res, 'w').write('\n'.join(lines) + '\n')
        subprocess.run([sys.executable, 'scripts/write_verification_record.py', res, sh], cwd=d, capture_output=True)
        g('add', 'release/verification.json'); g('commit', '-qm', 'record')

    def gate(self, d, commit=None):
        a = [sys.executable, 'scripts/release_gate.py'] + (['--commit', commit] if commit else [])
        r = subprocess.run(a, cwd=d, capture_output=True, text=True); return r.returncode, r.stdout

    def test_passes_only_for_verified_tree_plus_record(self):
        d, g = self.repo(); self.record(d, g)
        head = g('rev-parse', 'HEAD').stdout.strip()
        rc, out = self.gate(d, head); self.assertEqual(rc, 0, out)
        self.assertNotIn('native_verification', open(os.path.join(d, 'release/gates.json')).read(), 'no circular gate entry')
        rc, out = self.gate(d, 'deadbeef'); self.assertEqual(rc, 1)

    def test_source_change_after_verification_stops(self):
        d, g = self.repo(); self.record(d, g)
        open(os.path.join(d, 'project.yml'), 'a').write('# changed\n'); g('commit', '-qam', 'tamper')
        rc, out = self.gate(d); self.assertEqual(rc, 1); self.assertIn('differs from the verified commit', out)

    def test_failed_internal_compile_stops(self):
        d, g = self.repo(); self.record(d, g, [l for l in Record.FULL if not l.startswith('release_internal_build')] + ['release_internal_build=failed'])
        rc, out = self.gate(d); self.assertEqual(rc, 1); self.assertIn('release_internal_build', out)

    def test_quick_diagnostic_record_stops(self):
        d, g = self.repo(); self.record(d, g, Record.QUICK)
        rc, out = self.gate(d); self.assertEqual(rc, 1)
        for s_ in ("result is 'diagnostic_passed'", "scope is 'quick'", "catalogue_tests_iphone is 'skipped_quick_scope'", "catalogue_tests_ipad is 'skipped_quick_scope'"):
            self.assertIn(s_, out)

    def test_failed_duo_stops(self):
        d, g = self.repo(); self.record(d, g, Record().swap(Record().swap(Record.FULL, 'ui_tests_iphone_duo', 'failed'), 'duo_availability', 'present'))
        rc, out = self.gate(d); self.assertEqual(rc, 1); self.assertIn('iPhone Duo verification is', out)

    def test_forged_passed_record_without_release_smoke_stops(self):
        d, g = self.repo(); self.record(d, g)
        p = os.path.join(d, 'release/verification.json'); v = json.load(open(p))
        v['checks'].pop('release_smoke_ipad'); json.dump(v, open(p, 'w')); g('commit', '-qam', 'forged')
        rc, out = self.gate(d); self.assertEqual(rc, 1); self.assertIn('release_smoke_ipad is None', out)

    def test_forged_passed_record_without_catalogue_evidence_stops(self):
        # the gate checks the evidence itself, not only the writer's verdict
        d, g = self.repo(); self.record(d, g)
        p = os.path.join(d, 'release/verification.json'); v = json.load(open(p))
        for k in ('catalogue_tests_iphone', 'catalogue_tests_ipad'): v['checks'].pop(k)
        v.pop('ui_scope'); v['checks']['ui_tests_iphone_duo'] = 'not_available'; v.pop('duo_availability')
        json.dump(v, open(p, 'w')); g('commit', '-qam', 'forged')
        rc, out = self.gate(d); self.assertEqual(rc, 1)
        for s_ in ('catalogue_tests_iphone is None', 'catalogue_tests_ipad is None', 'verification scope is None', 'iPhone Duo verification'):
            self.assertIn(s_, out)

    def test_open_owner_gates_and_legacy_icon_stop(self):
        d, g = self.repo(approve=False); self.record(d, g)
        rc, out = self.gate(d); self.assertEqual(rc, 1)
        for s in ['legacy Poop Machine logo', 'approved icon gate is open', 'premium_and_oopsy_art_approved', 'subscription_products', 'voices_chosen']:
            self.assertIn(s, out)

    # Regression (Codemagic #3): an empty or unreadable icon must produce a visible STOP, never a silent crash.
    def test_unreadable_icon_is_a_visible_stop(self):
        d, g = self.repo(); self.record(d, g)
        open(os.path.join(d, 'PoopMachine/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png'), 'wb').write(b'')
        g('commit', '-qam', 'empty icon')
        rc, out = self.gate(d); self.assertEqual(rc, 1); self.assertIn('app icon is missing or unreadable', out)
    def test_repo_without_history_still_runs(self):
        # the gate and these fixtures never need git history beyond the temp repo (shallow CI clones)
        d, g = self.repo(approve=False); self.record(d, g)
        self.assertEqual(g('rev-list', '--count', 'HEAD').stdout.strip(), '2')
        rc, out = self.gate(d); self.assertEqual(rc, 1); self.assertIn('legacy Poop Machine logo', out)

if __name__ == '__main__':
    unittest.main(verbosity=1)

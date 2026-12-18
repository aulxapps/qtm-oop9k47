#!/usr/bin/env python3
"""Offline tests for merge_verification_parts.py: only a complete set of parts, all on this commit, all passed, covering
every UI class and both whole-catalogue tests per device, merges to all-passed; anything less is not passed.
Usage: python3 scripts/test_merge_verification_parts.py"""
import json, os, subprocess, sys, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import ui_shards as u
import merge_verification_parts as m
HEAD = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def make(d, mode='ok'):
    for p, sel in u.plan().items():
        if mode == 'missing' and p == 'iphone-3': continue
        pd = os.path.join(d, 'part-' + p); os.makedirs(pd + '/xcresults'); os.makedirs(pd + '/screenshots')
        r = {'devices': 'iPhone | iPad | none', 'ui_scope': 'quick' if (mode == 'quick' and p == 'iphone-1') else 'full', 'part': p,
             'commit': 'deadbeef' if (mode == 'commit' and p == 'ipad-main') else HEAD, 'xcode': 'Xcode 26.6', 'build': 'passed'}
        if p == 'core':
            r.update(release_internal_build='passed', unit_tests='passed', storekit_fixture_tests='passed', release_smoke_iphone='passed',
                     release_smoke_ipad='passed', ui_tests_iphone_duo='not_available', duo_availability='no_supported_simulator')
        else:
            r['ui_part_' + p] = 'failed' if (mode == 'fail' and p == 'iphone-2') else 'passed'
            cases = []
            for s, k in sel:
                if k != 'only': continue
                cls, _, meth = s.partition('/')
                if mode == 'class' and cls == 'OceanLabUITests': continue
                names = [meth] if meth else (['testFirstLaunchScreensAndAudit', 'testLibrariesRenderAndAudit'] if cls == 'PremiumReleaseUITests' else ['testA'])
                res = 'Failed' if (mode == 'audit' and names[0] == 'testFirstLaunchScreensAndAudit') else 'Passed'
                cases += [{'nodeType': 'Test Case', 'name': n + '()', 'nodeIdentifier': f'PoopMachineUITests/{cls}/{n}()', 'result': res} for n in names]
            json.dump({'testNodes': [{'nodeType': 'Test Plan', 'children': cases}]}, open(f'{pd}/xcresults/ui-{p}-tests.json', 'w'))
        open(pd + '/oopsy_results.txt', 'w').write(''.join(f'{k}={v}\n' for k, v in r.items()))


def merged(mode):
    with tempfile.TemporaryDirectory() as d:
        make(os.path.join(d, 'parts'), mode); out = os.path.join(d, 'out', 'r.txt'); os.makedirs(os.path.dirname(out))
        m.main(os.path.join(d, 'parts'), out, os.path.join(d, 'out', 'shots'))
        return m.read(out)


class Merge(unittest.TestCase):
    KEYS = ['build', 'release_internal_build', 'unit_tests', 'storekit_fixture_tests', 'ui_tests_iphone', 'ui_tests_ipad',
            'accessibility_audits', 'release_smoke_iphone', 'release_smoke_ipad', 'catalogue_tests_iphone', 'catalogue_tests_ipad']

    def test_complete_set_passes(self):
        r = merged('ok')
        self.assertEqual({k: r[k] for k in self.KEYS}, {k: 'passed' for k in self.KEYS}); self.assertEqual(r['ui_scope'], 'full')

    def test_missing_part_is_not_passed(self):
        r = merged('missing'); self.assertEqual(r['build'], 'failed'); self.assertEqual(r['ui_tests_iphone'], 'failed')

    def test_other_commit_fails_everything(self):
        r = merged('commit'); self.assertTrue(all(r[k] != 'passed' for k in self.KEYS)); self.assertNotEqual(r['ui_scope'], 'full')

    def test_failed_part_fails_its_device(self):
        r = merged('fail'); self.assertEqual(r['ui_tests_iphone'], 'failed'); self.assertEqual(r['ui_tests_ipad'], 'passed')

    def test_class_that_did_not_run_fails(self):
        self.assertEqual(merged('class')['ui_tests_iphone'], 'failed')

    def test_failed_audit_fails_accessibility(self):
        self.assertEqual(merged('audit')['accessibility_audits'], 'failed')

    def test_quick_part_is_not_full(self):
        self.assertNotEqual(merged('quick')['ui_scope'], 'full')


if __name__ == '__main__':
    unittest.main(verbosity=1)

#!/usr/bin/env python3
"""Regression tests for scripts/pick_simulators.py (offline, synthetic simctl JSON). Run: python3 scripts/test_pick_simulators.py"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pick_simulators as P

RT_DEV = 'com.apple.CoreSimulator.SimRuntime.iOS-27-2-iPhone19-4'      # device-specific runtime seen on Codemagic (build #1)
RT_27 = 'com.apple.CoreSimulator.SimRuntime.iOS-27-1'
RT_26 = 'com.apple.CoreSimulator.SimRuntime.iOS-26-4'
dev = lambda n, u: {'name': n, 'udid': u, 'isAvailable': True}

class PickSimulators(unittest.TestCase):
    def run_choose(self, devices, runtimes=()):
        made = []
        def run(cmd): made.append(cmd); return 'NEW-' + cmd[3]
        return P.choose(devices, list(runtimes), run), made

    def test_build1_shape_device_specific_runtime_without_matches(self):
        # newest-looking runtime has nothing usable; the real devices live under other runtimes
        devices = {RT_DEV: [], RT_27: [dev('iPhone 17 Pro', 'A'), dev('iPad Pro 13-inch (M5)', 'B')], RT_26: [dev('iPhone 16', 'C')]}
        (iphone, ipad, duo), made = self.run_choose(devices)
        self.assertEqual(iphone[2]['udid'], 'A'); self.assertEqual(ipad[2]['udid'], 'B'); self.assertIsNone(duo); self.assertEqual(made, [])

    def test_versions_use_ios_part_only(self):
        self.assertEqual(P.version(RT_DEV), (27, 2, 0))
        self.assertGreater(P.version(RT_27), P.version(RT_26))
        self.assertIsNone(P.version('com.apple.CoreSimulator.SimRuntime.watchOS-12-0'))

    def test_ipad_prefers_iphone_version_and_pro(self):
        devices = {RT_27: [dev('iPhone 17', 'A'), dev('iPad (A17)', 'B'), dev('iPad Pro 11-inch (M5)', 'C')], RT_26: [dev('iPad Pro 13-inch (M4)', 'D')]}
        (iphone, ipad, _), _ = self.run_choose(devices)
        self.assertEqual(iphone[2]['udid'], 'A'); self.assertEqual(ipad[2]['udid'], 'C')

    def test_unavailable_devices_ignored(self):
        devices = {RT_27: [{'name': 'iPhone 17 Pro', 'udid': 'X', 'isAvailable': False}, dev('iPhone 17', 'Y'), dev('iPad Air 13-inch (M3)', 'Z')]}
        (iphone, ipad, _), _ = self.run_choose(devices)
        self.assertEqual(iphone[2]['udid'], 'Y'); self.assertEqual(ipad[2]['udid'], 'Z')

    def test_creates_when_no_devices_exist(self):
        runtimes = [{'identifier': RT_DEV, 'isAvailable': True, 'platform': 'iOS',
                     'supportedDeviceTypes': [{'name': 'iPhone 17 Pro', 'identifier': 'type.iPhone-17-Pro'}]},
                    {'identifier': RT_27, 'isAvailable': True, 'platform': 'iOS',
                     'supportedDeviceTypes': [{'name': 'iPhone 17', 'identifier': 'type.iPhone-17'}, {'name': 'iPad Pro 13-inch (M5)', 'identifier': 'type.iPadPro13'}]}]
        (iphone, ipad, duo), made = self.run_choose({RT_DEV: [], RT_27: []}, runtimes)
        self.assertTrue(iphone and ipad); self.assertIsNone(duo)
        self.assertEqual([m[4] for m in made], ['type.iPhone-17-Pro', 'type.iPadPro13'])
        self.assertEqual(made[1][5], RT_27, 'iPad created on a runtime that supports iPads')

    def test_missing_ipad_is_fatal(self):
        (iphone, ipad, _), _ = self.run_choose({RT_27: [dev('iPhone 17', 'A')]}, [])
        self.assertTrue(iphone); self.assertIsNone(ipad)

    def test_duo_only_when_present(self):
        (_, _, duo), _ = self.run_choose({RT_27: [dev('iPhone 17', 'A'), dev('iPad Air 11-inch (M3)', 'B'), dev('iPhone Duo', 'D')]})
        self.assertEqual(duo[2]['udid'], 'D')

if __name__ == '__main__':
    unittest.main(verbosity=1)

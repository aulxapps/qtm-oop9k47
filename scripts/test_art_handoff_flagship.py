#!/usr/bin/env python3
"""Regression tests: the art hand-off takes flagship sizes from art/handoff/flagship_assets.csv (via the flagship
checker's own parser), not the generic default, and leaves everything else alone.
Offline; reads the repo, writes only to a temp folder. Usage: python3 scripts/test_art_handoff_flagship.py"""
import ast, csv, io, contextlib, os, runpy, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
# load only the helper functions from the generator (running the whole script would rewrite the hand-off files)
with open(R('scripts/art_handoff.py'), encoding='utf-8') as _f: _src = _f.read()
_mod = ast.Module(body=[n for n in ast.parse(_src).body if isinstance(n, ast.FunctionDef)
                        or (isinstance(n, (ast.Import, ast.ImportFrom)))
                        or (isinstance(n, ast.Assign) and any(getattr(t, 'id', '') in ('DEFAULT', 'FLAGSHIP_CSV') for t in n.targets))], type_ignores=[])
H = {'__name__': 'art_handoff_helpers'}; exec(compile(_mod, 'art_handoff.py', 'exec'), H)
with contextlib.redirect_stdout(io.StringIO()): LOAD_SPEC = runpy.run_path(R('scripts/check_flagship_candidates.py'))['load_spec']
NEST = '1536×512 transparent PNG (RGBA), trimmed, 24 px clear margin (flagship_assets.csv)'


class TestFlagshipSpecResolution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.specs = H['flagship_specs'](R(H['FLAGSHIP_CSV']), LOAD_SPEC)
        with open(R('art/handoff/pending_art.csv'), encoding='utf-8') as f: cls.ledger = {r['file']: r for r in csv.DictReader(f)}

    def test_nest_exact_spec(self):
        self.assertEqual(self.specs['dino_nest'], NEST)
        self.assertEqual(self.specs['dino_tub'], '1024×768 transparent PNG (RGBA), trimmed, 24 px clear margin (flagship_assets.csv)')

    def test_nest_ledger_row(self):
        r = self.ledger['dino_nest.png']
        self.assertEqual((r['status'], r['size'], r['kind'], r['games'], r['bundled_as'], r['brief']),
                         ('candidate', NEST, 'sprite', 'dinoNursery', 'Art/Sprites', 'flagship_assets.csv'))
        self.assertNotIn('mint', r['size'])

    def test_generic_asset_unaffected(self):
        self.assertNotIn('obj_bubble_tub', self.specs)
        r = self.ledger['obj_bubble_tub.png']
        self.assertEqual((r['status'], r['size'], r['brief']), ('candidate', H['DEFAULT']['sprite'], 'dinoNursery-art.md'))

    def test_existing_files_keep_their_own_spec(self):
        self.assertNotIn('obj_egg_cracked', self.specs)          # marked '(exists)' on the sheet

    def test_opaque_scene_and_anchor(self):
        self.assertEqual(self.specs['upm_bg'], '2048×3072 opaque JPG (flagship_assets.csv)')
        self.assertIn('bottom-centre anchor', self.specs['upm_machine_body'])

    def test_fail_closed_on_unresolved_frames(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'f.csv')
            with open(p, 'w', newline='', encoding='utf-8') as f:
                w = csv.writer(f); w.writerow(['game', 'kind', 'path or key', 'pixels', 'format', 'animation clip (frames)', 'purpose / prompt'])
                w.writerow(['g', 'art', 'PoopMachine/Art/Sprites/baby_trex.png', '760x900', 'transparent PNG', 'baby_trex + _happy_00..07', ''])
            self.assertEqual(H['unresolved_flagship_frames']({'g': ['baby_trex_happy_03', 'obj_other_01', 'baby_trex']}, {}, p), ['baby_trex_happy_03'])
            self.assertEqual(H['unresolved_flagship_frames']({'g': ['baby_trex_happy_03']}, {'baby_trex_happy_03': 'x'}, p), [])

    def test_current_manifest_has_no_unresolved_frames(self):
        import json
        with open(R('art/manifest.json')) as f: m = json.load(f)['games']
        self.assertEqual(H['unresolved_flagship_frames']({g: [n for n, _ in m[g]['assets']] for g in m}, self.specs, R(H['FLAGSHIP_CSV'])), [])


_res = unittest.TextTestRunner(stream=io.StringIO()).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestFlagshipSpecResolution))
FAILS = [f'art hand-off flagship spec: {t.id().rsplit(".", 1)[-1]}' for t, _ in _res.failures + _res.errors]
print(f'Art hand-off flagship specs: {_res.testsRun} regression tests, {len(FAILS)} fails (dino_nest 1536×512 transparent, 24 px margin; obj_bubble_tub generic unchanged)')
if __name__ == '__main__':                      # check_logic loads this with runpy and reads FAILS: never exit there
    for f in FAILS: print('FAIL', f)
    raise SystemExit(1 if FAILS else 0)

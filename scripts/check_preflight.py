"""Runs the unit tests of scripts/preflight_candidates.py and scripts/compare_art_ledgers.py (Codex's read-only intake preflight; advisory only,
never a substitute for the exact intake gates). Exports FAILS for scripts/check_logic.py."""
import os, sys, io, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import test_preflight_candidates as T, test_compare_art_ledgers as T2
suite = unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(m) for m in (T, T2)])
res = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
FAILS = [f'preflight helper: {t.id()} failed' for t, _ in res.failures + res.errors]
print(f'Preflight and ledger-compare helpers: {res.testsRun} tests, {len(FAILS)} failing')

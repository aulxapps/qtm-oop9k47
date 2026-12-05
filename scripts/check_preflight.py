"""Runs the unit tests of scripts/preflight_candidates.py (Codex's read-only intake preflight; advisory only,
never a substitute for the exact intake gates). Exports FAILS for scripts/check_logic.py."""
import os, sys, io, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import test_preflight_candidates as T
res = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(unittest.defaultTestLoader.loadTestsFromModule(T))
FAILS = [f'preflight helper: {t.id()} failed' for t, _ in res.failures + res.errors]
print(f'Preflight helper: {res.testsRun} tests, {len(FAILS)} failing')

"""Runs the unit tests of scripts/preflight_candidates.py scripts/compare_art_ledgers.py scripts/release_readiness.py and scripts/validate_fact_packs.py (which also validates the bundled VocabularyFacts.json) (Codex's read-only intake preflight; advisory only,
never a substitute for the exact intake gates). Exports FAILS for scripts/check_logic.py."""
import os, sys, io, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import test_preflight_candidates as T, test_compare_art_ledgers as T2, test_release_readiness as T3, test_validate_fact_packs as T4
suite = unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(m) for m in (T, T2, T3, T4)])
res = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
FAILS = [f'preflight helper: {t.id()} failed' for t, _ in res.failures + res.errors]
import validate_fact_packs as V
v = V.validate(os.path.join(HERE, '..', 'art/handoff/pending_art.csv'), [os.path.join(HERE, '..', 'PoopMachine/Wonderverse/Learning/VocabularyFacts.json')])
FAILS += [f'vocabulary facts: {e}' for e in v['errors']]
print(f'Preflight, ledger-compare, release-evidence and fact-pack helpers ({v["unique_entries"]} bundled facts validated): {res.testsRun} tests, {len(FAILS)} failing')

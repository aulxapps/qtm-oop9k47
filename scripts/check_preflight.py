"""Runs the unit tests of scripts/preflight_candidates.py scripts/compare_art_ledgers.py scripts/release_readiness.py and scripts/validate_fact_packs.py (which also validates the bundled VocabularyFacts.json) (Codex's read-only intake preflight; advisory only,
never a substitute for the exact intake gates). Exports FAILS for scripts/check_logic.py."""
import os, sys, io, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import test_preflight_candidates as T, test_compare_art_ledgers as T2, test_release_readiness as T3, test_validate_fact_packs as T4, test_check_fact_lookup as T5, test_check_route_coverage as T6, test_check_explicit_replay as T7
suite = unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(m) for m in (T, T2, T3, T4, T5, T6, T7)])
res = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
FAILS = [f'preflight helper: {t.id()} failed' for t, _ in res.failures + res.errors]
import validate_fact_packs as V
v = V.validate(os.path.join(HERE, '..', 'art/handoff/pending_art.csv'), [os.path.join(HERE, '..', 'PoopMachine/Wonderverse/Learning/VocabularyFacts.json')])
FAILS += [f'vocabulary facts: {e}' for e in v['errors']]
import check_explicit_replay as X
_rx = X.check(os.path.join(HERE, '..'))
FAILS += [f'replay wiring: {k}: {v}' for k, v in _rx['failures'].items()]
import check_fact_lookup as L
lk = L.check(os.path.join(HERE, '..'))
FAILS += [f'First 500 Words fact lookup: {m["displayed_word"]!r} has no fact' for m in lk['missing_lookup']] + [f'First 500 Words fact lookup: {e}' for e in lk['errors']]
scene = open(os.path.join(HERE, '..', 'PoopMachine/Wonderverse/Games/FirstWordsScene.swift'), encoding='utf-8').read()
if not lk['scene_fact_lookup_present'] or 'if LearningNarration.enabled' not in scene: FAILS.append('First 500 Words: facts must be spoken through the developer-gated narrator')
print(f'Preflight, ledger-compare, release-evidence and fact-pack helpers ({v["unique_entries"]} bundled facts validated, First 500 Words lookup {lk["lookup_found"]}/{lk["catalogue_words"]}): {res.testsRun} tests, {len(FAILS)} failing')

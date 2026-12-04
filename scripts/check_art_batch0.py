"""The Living Storybooks cover (a candidate from before the numbered batches; record in art/review/batch0), through
scripts/artcheck.py. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
FAILS, line = artcheck.run('batch0', {}, ())
print('Art batch 0: ' + line)

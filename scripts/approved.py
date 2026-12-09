"""Owner-approved artwork: every path in art/approved_baseline.json (hash-locked), by path and by file stem."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = json.load(open(os.path.join(ROOT, 'art/approved_baseline.json')))
NAMES = {os.path.splitext(os.path.basename(p))[0] for p in BASE}

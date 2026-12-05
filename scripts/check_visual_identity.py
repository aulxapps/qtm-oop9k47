"""Owner direction (5 Dec 2026): every game has its own pictures. Runs scripts/visual_identity.py and fails if any
byte-identical picture is shown by unrelated games under different names (shared obj_* vocabulary is allowed on
purpose). Exports FAILS for scripts/check_logic.py."""
import os, json, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FAILS = []
subprocess.run([sys.executable, os.path.join(ROOT, 'scripts/visual_identity.py')], cwd=ROOT, check=True, capture_output=True)
v = json.load(open(os.path.join(ROOT, 'art/handoff/visual_identity.json')))
for d in v['identical_pictures_across_games']: FAILS.append(f"visual identity: {', '.join(d['files'])} are the same picture in {', '.join(d['games'])}")
print('Visual identity:', v['summary'], 'OK' if not FAILS else FAILS)

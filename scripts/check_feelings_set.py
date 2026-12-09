"""Feelings Village's four faces are one matched set (taken in all-or-nothing on 5 Dec 2026): the same round face,
scale and centre, only the expression changes. Their cut-outs must stay the same size (within 1%, the soft edge), and all four must be present
together. Exports FAILS for scripts/check_logic.py."""
import os, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FAILS = []
N = ['feelings_happy', 'feelings_sad', 'feelings_sleepy', 'feelings_surprised']
have = [n for n in N if os.path.exists(os.path.join(ROOT, 'PoopMachine/Art/Sprites', n + '.png'))]
if have and len(have) != 4: FAILS.append(f'feelings set: only {have} bundled; the four faces go in together')
if len(have) == 4:
    sizes = [Image.open(os.path.join(ROOT, 'PoopMachine/Art/Sprites', n + '.png')).size for n in N]   # trimming can differ by a pixel or two of soft edge
    for i in (0, 1):
        v = [s[i] for s in sizes]
        if max(v) - min(v) > 0.01 * max(v): FAILS.append(f'feelings set: faces differ in size {sizes}')
    pend = json.load(open(os.path.join(ROOT, 'art/manifest.json')))['games']['feelingsVillage'].get('pendingApproval', [])
    if not all(n in pend or n in __import__('approved').NAMES for n in N): FAILS.append('feelings set: not all faces are pending or owner-approved')
print('Feelings set:', 'OK' if not FAILS else FAILS)

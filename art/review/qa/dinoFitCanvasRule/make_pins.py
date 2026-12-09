#!/usr/bin/env python3
"""Pin the fit clips reviewed under the draft still-matched FIT canvas rule. Genuinely offline after checkout.

Six primary clips (latest repaired / expressive fit sets) plus three repaired-without-expression happy alternates.
Each pin: full ref, folder, frame SHA-256 values, the still's path/SHA-256/canvas. Writes fit_clip_pins.json.
It reads ONLY exact commit objects already present in the local object store (the full hashes listed below and the
production ref): no ls-remote, no fetch, no branch-name lookup, and lazy (promisor) fetching is disabled. The
branch names are recorded as provenance only. The output file is written only when every object is present.
Exit codes: 0 = pins written; 2 = usage error or a required object missing locally (message names the ref, branch
and path; fetch it, then rerun); 3 = internal error (e.g. git not runnable).
Usage: python3 make_pins.py <repo> <out_json>"""
import hashlib
import json
import os
import subprocess
import sys

ENV = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0')


class Missing(Exception):
    pass


def git(*a: str) -> bytes:
    return subprocess.check_output(['git', '-C', repo, *a], stderr=subprocess.DEVNULL, env=ENV)


def has(obj: str) -> bool:
    return subprocess.run(['git', '-C', repo, 'cat-file', '-e', obj], stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL, env=ENV).returncode == 0


def blob(ref: str, path: str, why: str) -> bytes:
    if not has(f'{ref}^{{commit}}'):
        raise Missing(f'commit {ref} ({why}) is not in the local object store')
    if not has(f'{ref}:{path}'):
        raise Missing(f'{path} is absent at {ref} ({why})')
    return git('show', f'{ref}:{path}')


CLIPS = [  # id, branch, ref, folder, clip, role
    ('longneck_happy', 'claude/dino-longneck-happy-expression', 'df24787bd7e42398fac9dba378d273c6314e0007', 'art/review/proposals/baby_longneck_happy_expression/fit', 'baby_longneck_happy', 'primary (repaired + expression)'),
    ('longneck_eat', 'claude/dino-longneck-eat-exact-contact', '54491054333b4b1044ed12b180e7f8a0951feb62', 'art/review/proposals/baby_longneck_eat_exact_contact/fit', 'baby_longneck_eat', 'primary (repaired)'),
    ('trex_happy', 'claude/dino-trex-happy-expression', '713b25c658ff5088888b3e2c344fece966fdc993', 'art/review/proposals/baby_trex_happy_expression/fit', 'baby_trex_happy', 'primary (repaired + expression)'),
    ('trex_eat', 'claude/dino-trex-eat-exact-contact', 'ea6ee5f5a9ee6bfb24ccee33042fcc8becae330b', 'art/review/proposals/baby_trex_eat_exact_contact/fit', 'baby_trex_eat', 'primary (repaired)'),
    ('triceratops_happy', 'claude/dino-trike-happy-expression', '84144ce6360739eee27ca7e556d1424b6e2279dd', 'art/review/proposals/baby_triceratops_happy_expression/fit', 'baby_triceratops_happy', 'primary (repaired + expression)'),
    ('triceratops_eat', 'claude/dino-trike-eat-exact-contact', 'fb156cec641b3ce7953db70111c14427e3d3efce', 'art/review/proposals/baby_triceratops_eat_exact_contact/fit', 'baby_triceratops_eat', 'primary (repaired)'),
    ('longneck_happy_repaired', 'claude/dino-longneck-happy-exact-contact', '1ef66150ec9c2cda6918880078b224b06d392bf7', 'art/review/proposals/baby_longneck_happy_fit', 'baby_longneck_happy', 'alternate (repaired, no expression)'),
    ('trex_happy_repaired', 'claude/dino-trex-happy-exact-contact', '88e2513ee7a84e99a3b3e4e5a18b4081ea8f0d76', 'art/review/proposals/baby_trex_happy_fit', 'baby_trex_happy', 'alternate (repaired, no expression)'),
    ('triceratops_happy_repaired', 'claude/dino-trike-happy-exact-contact', 'ac487e364f36b851735d484862e77c0d386ea8f3', 'art/review/proposals/baby_triceratops_happy_exact_contact/fit', 'baby_triceratops_happy', 'alternate (repaired, no expression)'),
]
PROD = '49326ac4a5487c8433b36b064008bad874e7e2ce'
CANVAS = {'longneck': '764x900', 'trex': '610x884', 'triceratops': '689x848'}


def build() -> dict:
    pins = {'production_ref': PROD, 'clips': {}}
    for cid, br, ref, folder, clip, role in CLIPS:
        char = clip.split('_')[1]; still = f'PoopMachine/Art/Objects/obj_baby_{char}.png'
        pins['clips'][cid] = {'branch': br, 'ref': ref, 'folder': folder, 'clip': clip, 'role': role, 'canvas': CANVAS[char],
                              'still': still, 'still_sha256': hashlib.sha256(blob(PROD, still, 'production ref')).hexdigest(),
                              'frames': {f'{clip}_{i:02d}.png': hashlib.sha256(blob(ref, f'{folder}/{clip}_{i:02d}.png', f'pin {cid}, branch {br}')).hexdigest()
                                         for i in range(8)}}
    return pins


def main() -> int:
    global repo
    if len(sys.argv) != 3:
        print('ERROR usage: python3 make_pins.py <repo> <out_json>', file=sys.stderr); return 2
    repo, out = sys.argv[1], sys.argv[2]
    if subprocess.run(['git', '-C', repo, 'rev-parse', '--git-dir'], capture_output=True, env=ENV).returncode != 0:
        print(f'ERROR usage: {repo} is not a git repository', file=sys.stderr); return 2
    try:
        pins = build()
    except Missing as e:
        print(f'ERROR missing ref: {e}; fetch it, then rerun (nothing written)', file=sys.stderr); return 2
    except (OSError, subprocess.CalledProcessError) as e:
        print(f'ERROR internal: {type(e).__name__}: {e} (nothing written)', file=sys.stderr); return 3
    with open(out, 'w') as f:
        json.dump(pins, f, indent=1)
    print(f'pinned {len(pins["clips"])} fit clips from exact local objects (offline) -> {out}')
    return 0


repo = ''
if __name__ == '__main__':
    sys.exit(main())

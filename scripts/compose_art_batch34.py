#!/usr/bin/env python3
"""Artwork batch 34, CANDIDATES: the complete My Little Dragon pose set (front, laugh, surprised, sleepy, wave, shy),
original artwork supplied by the owner's art contributor on 5 Dec 2026 as six 1024×1536 pictures on the flat mint
backdrop with a shared scale and foot line (row 1440). Taken in ALL-OR-NOTHING by scripts/ingest_pose_set.py, which
cut every pose with ONE shared box (so scale and foot line stay identical and the sitting sleepy pose stays shorter).
Originals are kept untouched in art/review/batch34/source/ with their hashes below. Nothing is redrawn.
Awaiting owner approval like every candidate.
Usage: python3 scripts/compose_art_batch34.py   (re-checks that the kept originals still match their hashes)"""
import os, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'art/review/batch34')
SHA = {'dragon_front': '1a2d29cda9c5877c171067693e623e09e9826d0ce1314e7bfe3f56eea80333d3',
       'dragon_laugh': '351928261240635adb949524b973c3ab8d1b1e75283bc8f3c4b5328e9f26314f',
       'dragon_surprised': 'e65f56e84034ffb1586d24fe105ae839489933304d6b7e64a8192d6f5655820c',
       'dragon_sleepy': '81250af1d673691522d7fd8bf88482fc41d1bcafbbbe3d73ac3f090f54244f5e',
       'dragon_wave': '4109b75699a8aa4d90bc04fed64b38946ea98caff186c1f55dd3d426df4fbbe0',
       'dragon_shy': '3e20072ab300c192b2842672fa84979ef143909e335b1cce0cc50442de1d046c'}
FILES = {n: ('myLittleDragon', f'supplied original pose (sha256 {h}), cut as one set with a shared box by scripts/ingest_pose_set.py') for n, h in SHA.items()}
if __name__ == '__main__':
    for n, h in SHA.items():
        assert hashlib.sha256(open(os.path.join(OUT, 'source', n + '.png'), 'rb').read()).hexdigest() == h, n
    print('the six kept originals match their hashes')

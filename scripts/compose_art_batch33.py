#!/usr/bin/env python3
"""Artwork batch 33, CANDIDATES: three supplied covers (original artwork from the owner's art contributor, 5 Dec 2026,
1024×1024 RGB, kept untouched in art/review/batch33/source/ with their hashes below): Squishy Monster Land, Happy Farm
and Puppet Theatre. They are already the cover size, so the bundled file is the same picture; nothing is redrawn.
Awaiting owner approval like every candidate. Writes art/review/batch33/<name>.png only.
Usage: python3 scripts/compose_art_batch33.py"""
import os, hashlib, shutil
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'art/review/batch33')
SHA = {'cover_squishyMonsterLand': 'fb912d36db605b770d2af8850907c6bf74207040a370ac6fa2a5374de4d14cb2',
       'cover_happyFarm': '75452ff5a3cac4721c8f36a9ce24a875df7424781301527e5d1d4cebc2254a02',
       'cover_puppetTheatre': 'aa0a7d8e10a1026730758c3588e9db0105c7c034e631646cb1c890b6d244680d'}
GAME = {'cover_squishyMonsterLand': 'squishyMonsterLand', 'cover_happyFarm': 'happyFarm', 'cover_puppetTheatre': 'puppetTheatre'}
FILES = {n: (GAME[n], f'supplied original (sha256 {h}), already 1024×1024, copied unchanged') for n, h in SHA.items()}
if __name__ == '__main__':
    for n, h in SHA.items():
        src = os.path.join(OUT, 'source', n + '.png')
        assert hashlib.sha256(open(src, 'rb').read()).hexdigest() == h, f'{n}: the kept original no longer matches its recorded hash'
        assert Image.open(src).size == (1024, 1024), f'{n}: a cover must be 1024×1024'
        shutil.copy(src, os.path.join(OUT, n + '.png')); print('wrote', n, '1024×1024')

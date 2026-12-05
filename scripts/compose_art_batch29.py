#!/usr/bin/env python3
"""Artwork batch 29, CANDIDATES: the supplied Animal Fashion Studio cover (the Animal Doctor cover supplied with it was rejected, see below) (original artwork from
the owner's art contributor, 5 Dec 2026, 1254×1254 RGB, kept untouched in art/review/batch29/source/ with their
hashes below). The only change is a high-quality resize to the 1024×1024 cover size; nothing is redrawn. Awaiting
owner approval like every candidate. Writes art/review/batch29/<name>.png only.
Usage: python3 scripts/compose_art_batch29.py"""
import os, hashlib
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'art/review/batch29')
# cover_animalDoctor (sha256 b5cde7ec45013420883dad052019e7545f9432b29ecb5c2e333b243c91e44107) was REJECTED: the left
# 51 px the library crops off are busy (lightness spread 38 > 34). Kept in art/review/rejected/, not bundled.
SHA = {'cover_animalFashionStudio': '415ba92fcf46409ae5f59a579efc5b2e5f08b05fe770296e5351f1a899272203'}
GAME = {'cover_animalFashionStudio': 'animalFashionStudio'}
FILES = {n: (GAME[n], f'supplied original (sha256 {h}), resized 1254→1024 with Lanczos, nothing redrawn') for n, h in SHA.items()}
if __name__ == '__main__':
    for n, h in SHA.items():
        src = os.path.join(OUT, 'source', n + '.png')
        assert hashlib.sha256(open(src, 'rb').read()).hexdigest() == h, f'{n}: the kept original no longer matches its recorded hash'
        im = Image.open(src).convert('RGB'); assert im.size[0] == im.size[1] >= 1024, f'{n}: a cover must be square and at least 1024 px'
        im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, n + '.png'), optimize=True); print('wrote', n, '1024×1024')

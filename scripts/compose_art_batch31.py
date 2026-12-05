#!/usr/bin/env python3
"""Artwork batch 31, CANDIDATE: the corrected Animal Doctor cover (resubmitted after batch 29's was rejected for a busy crop strip) (original artwork from
the owner's art contributor, 5 Dec 2026, 1254×1254 RGB, kept untouched in art/review/batch31/source/ with their
hashes below). The only change is a high-quality resize to the 1024×1024 cover size; nothing is redrawn. Awaiting
owner approval like every candidate. Writes art/review/batch31/<name>.png only.
Usage: python3 scripts/compose_art_batch31.py"""
import os, hashlib
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'art/review/batch31')
SHA = {'cover_animalDoctor': '84faf4a9e967f657cf62c90c3a5013abc1b2cdcba8adba800b49e38498310311'}
GAME = {'cover_animalDoctor': 'animalDoctor'}
FILES = {n: (GAME[n], f'supplied original (sha256 {h}), resized 1254→1024 with Lanczos, nothing redrawn') for n, h in SHA.items()}
if __name__ == '__main__':
    for n, h in SHA.items():
        src = os.path.join(OUT, 'source', n + '.png')
        assert hashlib.sha256(open(src, 'rb').read()).hexdigest() == h, f'{n}: the kept original no longer matches its recorded hash'
        im = Image.open(src).convert('RGB'); assert im.size[0] == im.size[1] >= 1024, f'{n}: a cover must be square and at least 1024 px'
        im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, n + '.png'), optimize=True); print('wrote', n, '1024×1024')

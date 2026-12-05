#!/usr/bin/env python3
"""Artwork batch46, CANDIDATES: the brighter resubmitted Ice Cream Factory cover (original artwork from the owner's art contributor, 5 Dec 2026, 1024×1024
RGB, kept untouched in art/review/batch46/source/ with their hashes below). Already the right size, so the bundled
file is the same picture; nothing is redrawn. Awaiting owner approval like every candidate.
Usage: python3 scripts/compose_art_batch46.py"""
import os, hashlib, shutil
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'art/review/batch46')
SHA = {"cover_iceCreamFactory": "f31bd1ce84bf7d3d0f2aa059bd770fe51a901429119bdec0ce152ca9f1aa1724"}
GAME = {"cover_constructionParadise": "constructionParadise", "cover_first500Words": "first500Words", "cover_iceCreamFactory": "iceCreamFactory", "cover_kineticSand": "kineticSand", "cover_littleBakery": "littleBakery"}
FILES = {n: (GAME[n], f'supplied original (sha256 {h}), already 1024×1024, copied unchanged') for n, h in SHA.items()}
if __name__ == '__main__':
    for n, h in SHA.items():
        src = os.path.join(OUT, 'source', n + '.png')
        assert hashlib.sha256(open(src, 'rb').read()).hexdigest() == h, f'{n}: the kept original no longer matches its recorded hash'
        assert Image.open(src).size == (1024, 1024), f'{n}: wrong size'
        shutil.copy(src, os.path.join(OUT, n + '.png')); print('wrote', n)

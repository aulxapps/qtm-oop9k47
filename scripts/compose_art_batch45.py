#!/usr/bin/env python3
"""Artwork batch45, CANDIDATES: the one of nine supplied stage backgrounds that passed the scenery checks, feelings_bg (original artwork from the owner's art contributor, 5 Dec 2026, 1024×1536
RGB, kept untouched in art/review/batch45/source/ with their hashes below). Already the right size, so the bundled
file is the same picture; nothing is redrawn. Awaiting owner approval like every candidate.
Usage: python3 scripts/compose_art_batch45.py"""
import os, hashlib, shutil
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'art/review/batch45')
SHA = {
 "feelings_bg": "612da69496bb22170421761785f184b5baaa8939227e77e18c24f36da7f1ecad"
}
GAME = {"bakery_bg": "littleBakery", "construction_bg": "constructionParadise", "feelings_bg": "feelingsVillage", "icecream_bg": "iceCreamFactory", "next_bg": "whatHappensNext", "opposites_bg": "oppositesAdventure", "sand_bg": "kineticSand", "village_bg": "alphabetVillage", "words_bg": "first500Words"}
FILES = {n: (GAME[n], f'supplied original (sha256 {h}), already 1024×1536, copied unchanged') for n, h in SHA.items()}
if __name__ == '__main__':
    for n, h in SHA.items():
        src = os.path.join(OUT, 'source', n + '.png')
        assert hashlib.sha256(open(src, 'rb').read()).hexdigest() == h, f'{n}: the kept original no longer matches its recorded hash'
        assert Image.open(src).size == (1024, 1536), f'{n}: wrong size'
        shutil.copy(src, os.path.join(OUT, n + '.png')); print('wrote', n)

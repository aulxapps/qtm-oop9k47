#!/usr/bin/env python3
"""Artwork batch44, CANDIDATES: four of the last five supplied covers (Construction Paradise, First 500 Words, Kinetic Sand, Little Bakery; Ice Cream Factory failed and was rolled back) (original artwork from the owner's art contributor, 5 Dec 2026, 1024×1024
RGB, kept untouched in art/review/batch44/source/ with their hashes below). Already the right size, so the bundled
file is the same picture; nothing is redrawn. Awaiting owner approval like every candidate.
Usage: python3 scripts/compose_art_batch44.py"""
import os, hashlib, shutil
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'art/review/batch44')
SHA = {
 "cover_constructionParadise": "e4302e8a333417b8fc08ccf9d3d596906f1289a58a206203d8462e954c373360",
 "cover_first500Words": "e3d72e814d0bc11cc39d6c95e12e262cc1a25838eab5b384d332921d423f02bc",
 "cover_kineticSand": "a71d9faaeb94d29d3c9b4eec5bcf7616337748103c64a213c05d1ca6517519ad",
 "cover_littleBakery": "2f58886aa69e0c95b4bf50017394c19e67904627b776faccf00c56ca5a44f3df"
}
GAME = {"cover_constructionParadise": "constructionParadise", "cover_first500Words": "first500Words", "cover_iceCreamFactory": "iceCreamFactory", "cover_kineticSand": "kineticSand", "cover_littleBakery": "littleBakery"}
FILES = {n: (GAME[n], f'supplied original (sha256 {h}), already 1024×1024, copied unchanged') for n, h in SHA.items()}
if __name__ == '__main__':
    for n, h in SHA.items():
        src = os.path.join(OUT, 'source', n + '.png')
        assert hashlib.sha256(open(src, 'rb').read()).hexdigest() == h, f'{n}: the kept original no longer matches its recorded hash'
        assert Image.open(src).size == (1024, 1024), f'{n}: wrong size'
        shutil.copy(src, os.path.join(OUT, n + '.png')); print('wrote', n)

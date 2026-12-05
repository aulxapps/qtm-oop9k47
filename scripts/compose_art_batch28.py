#!/usr/bin/env python3
"""Artwork batch 28, CANDIDATE: the supplied Pirate Island cover (original artwork supplied by the owner's art
contributor on 5 Dec 2026, 1254×1254 RGB, sha256 dde8e864899d94512a3099e67f9edf09e07706fefe42d136fbf37dbcc2531e06,
kept untouched in art/review/batch28/source/). The only change is a high-quality resize to the 1024×1024 cover size;
nothing is redrawn. Awaiting owner approval like every candidate.
Writes art/review/batch28/cover_pirateIsland.png only.
Usage: python3 scripts/compose_art_batch28.py"""
import os, hashlib
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'art/review/batch28')
SRC = os.path.join(OUT, 'source', 'cover_pirateIsland.png'); SHA = 'dde8e864899d94512a3099e67f9edf09e07706fefe42d136fbf37dbcc2531e06'
FILES = {'cover_pirateIsland': ('pirateIsland', f'supplied original (sha256 {SHA}), resized 1254→1024 with Lanczos, nothing redrawn')}
if __name__ == '__main__':
    assert hashlib.sha256(open(SRC, 'rb').read()).hexdigest() == SHA, 'the kept original no longer matches its recorded hash'
    im = Image.open(SRC).convert('RGB'); assert im.size[0] == im.size[1] >= 1024, 'a cover must be square and at least 1024 px'
    im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, 'cover_pirateIsland.png'), optimize=True); print('wrote cover_pirateIsland 1024×1024')

#!/usr/bin/env python3
"""Artwork batch 40, CANDIDATES: nine supplied covers (original artwork from the owner's art contributor, 5 Dec 2026,
1024×1024 RGB, kept untouched in art/review/batch40/source/ with their hashes below): Build a Robot, Robot Workshop,
Paint Studio, Toy Workshop, Feelings Village, What Happens Next, Australian Wildlife Discovery, Opposites Adventure and
Road Safety Town. Already cover size, so the bundled file is the same picture; nothing is redrawn. Awaiting owner
approval like every candidate. Writes art/review/batch40/<name>.png only.
Usage: python3 scripts/compose_art_batch40.py"""
import os, hashlib, shutil
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'art/review/batch40')
SHA = {'cover_buildARobot': '1ab406e60c49c88eb134c772f62b1447e6016dff2da4549d6b24f6c3a35e0fde',
       'cover_robotWorkshop': '2a9f32da0e1255dde6a2b39255a9f9ff3d2bb4f696683a0b743f9b5f3b83c2ce',
       'cover_paintStudio': '1dae3aa9c06d430ad7a70fcdbbdbdcc6c361b79bb62878d161f830aabf3d537c',
       'cover_toyWorkshop': '270151e3507a6132daea5c7e6cac1927741002de0f3ff063ed90759648f1aeec',
       'cover_feelingsVillage': '2f3f323f32dfe63e40bde25afe85a366daa6ca680ccb83859678e329c658becf',
       'cover_whatHappensNext': 'c0fc032f6c26ac34c8f5814de78ba60c508fe82dab52d9d6e2aecaa165f9c91d',
       'cover_wildlifeDiscovery': '404778db10329f6c71b038ba78e4f2ae36c13471e2f4ab94e43f735554f3bd8a',
       'cover_oppositesAdventure': 'c8d5f83c5e441b09f19d8745089868369a95ebd34c210142f119d3e80721db43',
       'cover_roadSafetyTown': '9d8cf87ec779a6dfd7103a098f09208db20842c74424a5cd0a6ec307456e97ba'}
FILES = {n: (n[6:], f'supplied original (sha256 {h}), already 1024×1024, copied unchanged') for n, h in SHA.items()}
if __name__ == '__main__':
    for n, h in SHA.items():
        src = os.path.join(OUT, 'source', n + '.png')
        assert hashlib.sha256(open(src, 'rb').read()).hexdigest() == h, f'{n}: the kept original no longer matches its recorded hash'
        assert Image.open(src).size == (1024, 1024), f'{n}: a cover must be 1024×1024'
        shutil.copy(src, os.path.join(OUT, n + '.png')); print('wrote', n, '1024×1024')

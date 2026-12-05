#!/usr/bin/env python3
"""Artwork batch 52, CANDIDATES: the twelve visual-differentiation alternatives the owner's review recommended
(5 Dec 2026), taken in as DEVELOPMENT candidates (not approved). They were drawn by scripts/compose_art_variants1.py
and scripts/compose_art_variants2.py and checked by scripts/variant_review.py; this script only copies each chosen
alternative under its in-game name into art/review/batch52/ so the normal intake (art/tools/process_incoming.py,
scripts/art_record.py batch52, scripts/check_art_batch52.py) can run. Eleven replace an earlier candidate (recorded with
their previous files in art/review/superseded.json for rollback); poopmachine_bg is NEW: Ultimate Poop Machine gets
its own scene instead of sharing Wonder Machine's machine_bg (which stays Wonder Machine's).
Usage: python3 scripts/compose_art_batch52.py"""
import os, shutil, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'art/review/batch52'); V = os.path.join(ROOT, 'art/review/optional/variants')
SRC = {'railway_bg': ('patternRailway', 'railway_bg_v2'), 'cover_patternRailway': ('patternRailway', 'cover_patternRailway_v2'),
       'phonics_bg': ('phonicsExpress', 'phonics_bg_v2'), 'cover_phonicsExpress': ('phonicsExpress', 'cover_phonicsExpress_v2'),
       'train_bg': ('trainJourney', 'train_bg_v2'), 'cover_trainJourney': ('trainJourney', 'cover_trainJourney_v2'),
       'bubbles_bg': ('bubbleUniverse', 'bubbles_bg_v2'), 'garden_bg': ('writingGarden', 'garden_bg_v2'),
       'spa_bg': ('animalSpa', 'spa_bg_v2'), 'colourlab_bg': ('colourLab', 'colourlab_bg_v2'), 'potty_bg': ('pottyAdventure', 'potty_bg_v2'),
       'poopmachine_bg': ('ultimatePoopMachine', 'poopmachine_bg')}
FILES = {n: (g, f'drawn in scripts/compose_art_variants{"2" if v in ("bubbles_bg_v2", "garden_bg_v2", "spa_bg_v2", "colourlab_bg_v2", "potty_bg_v2") else "1"}.py as {v} (visual differentiation alternative)') for n, (g, v) in SRC.items()}
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n, (g, v) in SRC.items():
        shutil.copy(os.path.join(V, v + '.png'), os.path.join(OUT, n + '.png')); print('copied', v, '->', n, hashlib.sha256(open(os.path.join(OUT, n + '.png'), 'rb').read()).hexdigest()[:16])

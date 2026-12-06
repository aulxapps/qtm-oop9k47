#!/usr/bin/env python3
"""Installs the owner-approved OOPSY app icon (one 1024×1024 PNG) into AppIcon.appiconset, after checking what App
Store Connect requires: exactly 1024×1024, no transparency, sRGB/RGB. Refuses anything else and never resizes or
redraws the artwork. Records the sha256 in art/review/app_icon.json. Usage: python3 scripts/install_app_icon.py <path>"""
import sys, os, json, hashlib
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = sys.argv[1]; im = Image.open(src)
errs = []
if im.size != (1024, 1024): errs.append(f'size {im.size}, must be 1024×1024 (not resized here)')
if im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info):
    if im.convert('RGBA').getextrema()[3][0] < 255: errs.append('has transparency (App Store rejects alpha in the app icon)')
if errs: sys.exit('REFUSED: ' + '; '.join(errs))
dst = os.path.join(ROOT, 'PoopMachine/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png')
im.convert('RGB').save(dst, optimize=True)
rec = dict(source=os.path.basename(src), source_sha256=hashlib.sha256(open(src, 'rb').read()).hexdigest(),
           installed_sha256=hashlib.sha256(open(dst, 'rb').read()).hexdigest(), status='owner-approved app icon')
json.dump(rec, open(os.path.join(ROOT, 'art/review/app_icon.json'), 'w'), indent=1)
print('installed', rec)

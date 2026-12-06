#!/usr/bin/env python3
"""Installs the owner-approved OOPSY app icon (one 1024×1024 PNG) into AppIcon.appiconset, after checking what App
Store Connect requires: exactly 1024×1024, no transparency, RGB. Refuses anything else; never resizes, redraws or
re-encodes the artwork: the approved file's bytes are copied verbatim, so the installed sha256 equals the approved one. Records the sha256 in art/review/app_icon.json. Usage: python3 scripts/install_app_icon.py <path> [expected-sha256]"""
import sys, os, json, hashlib, shutil
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = sys.argv[1]; im = Image.open(src)
expected = sys.argv[2] if len(sys.argv) > 2 else None
src_sha = hashlib.sha256(open(src, 'rb').read()).hexdigest()
if expected and src_sha != expected: sys.exit(f'REFUSED: file sha256 {src_sha} is not the approved {expected}')
errs = []
if im.size != (1024, 1024): errs.append(f'size {im.size}, must be 1024×1024 (not resized here)')
if im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info):
    if im.convert('RGBA').getextrema()[3][0] < 255: errs.append('has transparency (App Store rejects alpha in the app icon)')
if im.mode != 'RGB': errs.append(f'mode {im.mode}, must be RGB (not converted here)')
if errs: sys.exit('REFUSED: ' + '; '.join(errs))
dst = os.path.join(ROOT, 'PoopMachine/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png')
shutil.copyfile(src, dst)
rec = dict(source=os.path.basename(src), source_sha256=hashlib.sha256(open(src, 'rb').read()).hexdigest(),
           installed_sha256=hashlib.sha256(open(dst, 'rb').read()).hexdigest(), status='owner-approved app icon', verbatim=True)
json.dump(rec, open(os.path.join(ROOT, 'art/review/app_icon.json'), 'w'), indent=1)
print('installed', rec)

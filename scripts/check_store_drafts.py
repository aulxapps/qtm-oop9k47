#!/usr/bin/env python3
"""App Store draft limits (Apple: name/subtitle 30 chars, promotional text 170, keywords 100 bytes, description 4000)
and honesty guards (no unverifiable superlatives, no 'data collected'/'ever' absolutes, no premium count in variant A,
mockups labelled as drafts). Writes appstore/drafts/STORE_LISTING_RC.md. Usage: python3 scripts/check_store_drafts.py"""
import os, json, re, glob
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
FAILS = []
def fail(m): FAILS.append('store drafts: ' + m)
d = json.load(open(R('appstore/drafts/store_listing_rc.json'), encoding='utf-8'))
if len(d['app_name']) > 30: fail('app name over 30')
if 'oopsy' not in d['app_name'].lower(): fail('Oopsy branding missing')
rows = []
for k, v in d['variants'].items():
    lim = [('subtitle', len(v['subtitle']), 30), ('promotional_text', len(v['promotional_text']), 170),
           ('keywords', len(v['keywords'].encode()), 100), ('description', len(v['description']), 4000)]
    for f, n, m in lim:
        if n > m: fail(f'{k} {f} {n} > {m}')
        rows.append(f'| {k} | {f} | {n} / {m} |')
    kw = v['keywords'].split(',')
    if any(x != x.strip() or not x for x in kw) or len(set(kw)) != len(kw): fail(f'{k} keywords spacing/duplicates')
    if any(w.lower() in d['app_name'].lower() for w in kw): fail(f'{k} keyword repeats the app name')
    text = ' '.join([v['subtitle'], v['promotional_text'], v['description']])
    if re.search(r'\b(best|#1|number one|guaranteed|ever\b|award)', text, re.I): fail(f'{k} unverifiable claim')
    if re.search(r'data collected', text, re.I): fail(f'{k} absolute privacy claim; use the App Privacy label instead')
    if re.search(r'https?://', text): fail(f'{k} link in copy')
a = d['variants']['A_release_candidate_26_games']['description']
if '26' not in a or re.search(r'\b(63|89)\b', a): fail('variant A must describe the 26 child-visible games only')
for k in ('iphone', 'ipad'):
    want = (1320, 2868) if k == 'iphone' else (2064, 2752)
    fs = sorted(glob.glob(R(f'appstore/drafts/mockups/{k}/*.jpg')))
    if len(fs) != 8: fail(f'{k}: {len(fs)} mockups, expected 8')
    for f in fs:
        if Image.open(f).size != want: fail(f'{os.path.basename(f)} size')
if open(R('scripts/compose_store_mockups.py')).read().count('DRAFT MOCKUP') < 2: fail('mockups no longer labelled')
md = ['# OOPSY App Store listing — release candidate DRAFT (not submitted)', '',
      '> **SUPERSEDED (6 Dec 2026):** the current name (Oopsy: Kids Learning Games), subtitle, description and keywords were saved in App Store Connect by the owner/ChatGPT. This draft predates OOPSY Premium: its free-games and one-time-purchase lines are out of date. App Store Connect is the source of truth; `appstore/metadata.json` is stale too, so do not run the GitHub `appstore-metadata` workflow.', '',
      'Source: `appstore/drafts/store_listing_rc.json` (limits checked by `scripts/check_store_drafts.py`). The live upload source `appstore/metadata.json` and the existing 26-game screenshots are unchanged.', '',
      f'- **App name:** {d["app_name"]} ({len(d["app_name"])}/30) · **Age rating:** {d["age_rating"]} · **Kids Category band:** {d["kids_category_age_band"]} · **Categories:** {d["primary_category"]}; {d["secondary_category"]}', '',
      '| Variant | Field | Length |', '|---|---|---|'] + rows
for k, v in d['variants'].items():
    md += ['', f'## {k}', '', f'**Subtitle:** {v["subtitle"]}', '', f'**Promotional text:** {v["promotional_text"]}', '', f'**Keywords:** `{v["keywords"]}`', '',
           '**Description:**', '', v['description'], '', '**Verify on a device before use:** ' + '; '.join(v['verify_natively_before_use'])]
md += ['', '## Screenshots', '', '- `appstore/drafts/mockups/` — 8 iPhone 6.9" (1320×2868) + 8 iPad 13" (2064×2752) **draft mockups** for variant B, composed from candidate in-app art and labelled "DRAFT MOCKUP · not a device capture". Do not upload; replace with native captures of the tested build (storyboard: `mockups/storyboard.jpg`).',
       '- `appstore/screenshots/` — the existing 26-game set (variant A), unchanged.']
open(R('appstore/drafts/STORE_LISTING_RC.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
if __name__ == '__main__':
    for x in FAILS: print('FAIL', x)
    print(f'Store drafts: {len(d["variants"])} variants, {len(FAILS)} fails')

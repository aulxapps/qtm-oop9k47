#!/usr/bin/env python3
"""Stable-ID inventory of the whole catalogue, generated from the real source (no hand-kept status).
Writes docs/INVENTORY.md and checks the code against the approved tracker. Exports FAILS for scripts/check_logic.py.
Usage: python3 scripts/inventory.py"""
import os, re, json, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: open(os.path.join(ROOT, p)).read()
FAILS = []
def check(c, m):
    if not c: FAILS.append('inventory: ' + m)

tracker = re.findall(r'\.init\(id: "(\w+)", title: "([^"]+)", world: \.(\w+)\)', R('PoopMachine/Wonderverse/ApprovedCatalogue.swift'))
cat = R('PoopMachine/Wonderverse/GameCatalog.swift')
entries = re.findall(r'\.init\(id: "(\w+)", title: "([^"]+)", spokenName: "[^"]*", world: \.(\w+), kind: \.(\w+)\(\.(\w+)\), hero: "[^"]*"(, inDevelopment: true)?\)', cat)
E = {i: dict(title=t, world=w, kind=k, target=tg, dev=bool(d)) for i, t, w, k, tg, d in entries}
enum_cases = re.findall(r'\b(\w+)\b', re.search(r'enum PremiumGame: String \{(.*?)\}', cat, re.S).group(1).replace('case', ''))
host = R('PoopMachine/Wonderverse/Library/GamePlayerView.swift')
routes = dict(re.findall(r'case \.(\w+): s = (\w+)\(size: sz\)', host))
replaced = dict(re.findall(r'"(\w+)": "(\w+)"', re.search(r'static let replacedBy: \[String: String\] = \[(.*?)\]', cat, re.S).group(1)))
manifest = json.load(open(os.path.join(ROOT, 'art/manifest.json')))['games']
art = {os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(ROOT, 'PoopMachine/Art/**/*.*'), recursive=True)}
free = re.findall(r'\.(\w+)', re.search(r'freeTemplates: \[GameTemplate\] = \[(.*?)\]', R('PoopMachine/Support/Store.swift')).group(1))

# scene classes: file, body, how they take touches
scenes = {}
for f in glob.glob(os.path.join(ROOT, 'PoopMachine/Wonderverse/Games/*.swift')):
    src = open(f).read(); marks = [(m.start(), m.group(1), m.group(2)) for m in re.finditer(r'^final class (\w+): (\w+)', src, re.M)]
    for k, (pos, name, base) in enumerate(marks):
        body = src[pos:marks[k + 1][0] if k + 1 < len(marks) else len(src)]
        scenes[name] = dict(file=os.path.relpath(f, ROOT), base=base, loc=body.count('\n'),
                            touches=len(re.findall(r'override func touches(Began|Moved|Ended|Cancelled)', body)),
                            playground='Playground(' in body or base in ('PlaygroundScene', 'ChoiceGameScene', 'QuizGameScene', 'StepsGameScene'),
                            choice=base in ('ChoiceGameScene', 'QuizGameScene'), steps=base == 'StepsGameScene',
                            voice='accessibilityActionNames' in body or base in ('ChoiceGameScene', 'QuizGameScene', 'StepsGameScene'))

unit = {os.path.basename(f): open(f).read() for f in glob.glob(os.path.join(ROOT, 'PoopMachineTests/*.swift'))}
ui = {os.path.basename(f): open(f).read() for f in glob.glob(os.path.join(ROOT, 'PoopMachineUITests/*.swift'))}
local = {os.path.basename(f): open(f).read() for f in glob.glob(os.path.join(ROOT, 'scripts/check_*.py'))}
KEYS = {'alphabetVillage': ['AlphabetLoop', 'PlayRules', 'VillageControlsLayout', 'AlphabetVillageScene', 'alphabetVillage', 'Alphabet Village', 'A room', 'A-room'],
        'carWash': ['CarWash', 'carWash', 'Car Wash']}
def specific(pool, gid, scene):
    keys = KEYS.get(gid, [gid] + ([scene] if scene else []))
    return sorted(n for n, t in pool.items() if n not in ('CatalogAndAssetTests.swift', 'CatalogueByIDUITests.swift', 'check_logic.py') and any(k in t for k in keys))
byid = ui.get('CatalogueByIDUITests.swift', '')
def id_list(name):
    m = re.search(r'static let ' + name + r': \[\(id: String, world: String\)\] = \[(.*?)\n    \]', byid, re.S)
    return re.findall(r'\("(\w+)", "(\w+)"\)', m.group(1)) if m else []

def art_status(gid):
    g = manifest.get(gid)
    if not g: return None, None, []
    names = []
    for n, kind in g['assets']: names += [n + s for s in ('_body', '_wheel', '_paint')] if kind == 'vehicle' else [n]
    return sum(n in art for n in names), len(names), [n for n in names if n not in art]

# ---------- approved tracker ----------
rows, counts = [], dict(entry=0, route=0, play=0, art=0, cover=0, unit=0, ui=0, local=0, visible=0)
check(len(tracker) == 63 and sum(w == 'learn' for *_, w in tracker) == 32 and sum(w == 'fun' for *_, w in tracker) == 31, 'tracker must be 32 LEARN + 31 FUN')
check(len({i for i, *_ in tracker}) == 63 and len({t for _, t, _ in tracker}) == 63, 'tracker ids and titles must be unique')
for n, (gid, title, world) in enumerate(tracker, 1):
    e = E.get(gid); scene = routes.get(gid); sc = scenes.get(scene) if scene else None
    have, need, missing = art_status(gid)
    check(need is not None, f'{gid}: no manifest entry')
    if e:
        check(e['kind'] == 'premium' and e['title'] == title and e['world'] == world, f'{gid}: catalogue entry does not match the tracker')
        check(gid in enum_cases and scene and sc, f'{gid}: catalogue entry without a scene route')
        check(e['target'] == gid, f'{gid}: entry points at .{e["target"]}')
    else:
        check(gid not in enum_cases and gid not in routes, f'{gid}: has a route but no catalogue entry')
    playable = bool(sc and (sc['touches'] or sc['playground']))
    u = specific(unit, gid, scene); x = specific(ui, gid, scene); l = specific(local, gid, scene)
    in_byid = (gid, world) in id_list('builtPremium') or (gid, world) in id_list('planned')
    pending = [n for n in manifest.get(gid, {}).get('pendingApproval', []) if n in art]
    check(not pending or (e and e['dev']), f'{gid}: has art awaiting approval, so it must stay behind the developer switch')
    complete = need is not None and have == need and not pending
    visible = bool(e) and not e['dev'] and complete
    counts['entry'] += bool(e); counts['route'] += bool(scene); counts['play'] += playable; counts['art'] += complete
    counts['cover'] += f'cover_{gid}' in art; counts['unit'] += bool(u); counts['ui'] += bool(x); counts['local'] += bool(l); counts['visible'] += visible
    rows.append(dict(n=n, id=gid, title=title, world=world, entry=bool(e), scene=scene, sc=sc, playable=playable, have=have, need=need,
                     missing=missing, pending=pending, unit=u, ui=x, local=l, byid=in_byid, visible=visible, dev=bool(e and e['dev'])))
for gid in E:
    if E[gid]['kind'] == 'premium': check(any(r['id'] == gid for r in rows), f'{gid}: premium entry is not on the approved tracker')
check(sorted(id_list('builtPremium')) == sorted((r['id'], r['world']) for r in rows if r['entry']), 'CatalogueByIDUITests.builtPremium is out of date')
check(sorted(id_list('planned')) == sorted((r['id'], r['world']) for r in rows if not r['entry']), 'CatalogueByIDUITests.planned is out of date')
check(counts['visible'] == 0 or all(r['have'] == r['need'] for r in rows if r['visible']), 'a game is child-visible without complete art')

# ---------- original 26 ----------
engine = R('PoopMachine/Engine/ProceduralGameEngine.swift')
factory = dict(re.findall(r'case \.(\w+): return (\w+)\(config: c\)', engine))
allsrc = '\n'.join(open(f).read() for f in glob.glob(os.path.join(ROOT, 'PoopMachine/**/*.swift'), recursive=True))
legacy = []
for gid, e in E.items():
    if e['kind'] != 'classic': continue
    cls = factory.get(e['target'])
    check(cls is not None and re.search(r'\bclass ' + cls + r'\b', allsrc) is not None, f'{gid}: original game class missing')
    legacy.append(dict(id=gid, title=e['title'], world=e['world'], cls=cls, free=e['target'] in free, rep=replaced.get(gid)))
check(len(legacy) == 26, f'expected the original 26 games, found {len(legacy)}')
check(sorted(id_list('legacy')) == sorted((g['id'], g['world']) for g in legacy), 'CatalogueByIDUITests.legacy is out of date')
check(not any(g['free'] for g in legacy), 'no game may be free (OOPSY Premium hard gate, owner decision 6 Dec 2026)')
for old, new in replaced.items(): check(old in E and new in E and E[old]['world'] == E[new]['world'], f'replacement {old}→{new} invalid')
check(not ({g['id'] for g in legacy} & {i for i, *_ in tracker}), 'an original id collides with a tracker id')

# ---------- write docs/INVENTORY.md ----------
Y, N = 'yes', '—'
def tests_cell(r):
    parts = []
    if r['unit']: parts.append('unit: ' + ', '.join(x.replace('.swift', '') for x in r['unit']))
    if r['ui']: parts.append('UI: ' + ', '.join(x.replace('.swift', '') for x in r['ui']))
    if r['local']: parts.append('local: ' + ', '.join(r['local']))
    if r['byid']: parts.append('UI by id' if r['entry'] else 'UI by id (not playable)')
    return '; '.join(parts) or N
out = ['# OOPSY: stable-ID inventory', '',
       'Generated by `python3 scripts/inventory.py` from the source files (catalogue, routes, scenes, art manifest, tests). Do not edit by hand.', '',
       '**How to read the test column.** "local" checks were run in this workspace. "unit" and "UI" are Swift tests that are written but **not yet run**: they need Xcode, which is not available here.', '',
       '## Summary', '',
       f'- Approved tracker: **{len(tracker)}** titles (32 LEARN + 31 FUN), every one with a stable ID and an art-manifest entry.',
       f'- Catalogue entry + real route + playable scene: **{counts["play"]} of 63**. No route or gameplay yet: **{63 - counts["entry"]}**.',
       f'- Approved art complete: **{counts["art"]} of 63**. Cover present: **{counts["cover"]} of 63** (' + str(sum(bool(r["pending"]) for r in rows)) + ' of them a local candidate awaiting approval).',
       f'- Game-specific tests: local checks run for **{counts["local"]}**, Swift unit tests written for **{counts["unit"]}**, Swift UI tests written for **{counts["ui"]}**; open/play/return by ID written for all {counts["entry"]} built games.',
       f'- Visible to children: **{counts["visible"]}** premium games (unfinished games stay behind the developer switch) and all **{len(legacy)}** original games.', '']
for world, label in (('learn', 'LEARN (32)'), ('fun', 'FUN (31)')):
    out += [f'## {label}', '', '| # | Stable ID | Title | Route (scene) | Playable interactions | Approved art | Tests | Child-visible |', '|---|---|---|---|---|---|---|---|']
    for r in rows:
        if r['world'] != world: continue
        sc = r['sc']
        route = f"`{r['scene']}`" if r['scene'] else N
        inter = N if not sc else (f"{'Shared choice rounds (tap, pause, hint)' if sc['choice'] else 'Shared steps (carry or tap things, big button)' if sc['steps'] else 'Playground engine (tap, drag, feed)' if sc['playground'] else 'own touch handling'}"
                                  f"{', own handlers ×' + str(sc['touches']) if sc['touches'] and sc['playground'] else ''}, {sc['loc']} lines"
                                  f"{', VoiceOver actions' if sc['voice'] else ''}")
        artc = f"{r['have']}/{r['need']}" + (' (cover only listed)' if not r['entry'] else '') + (f" present, {len(r['pending'])} awaiting approval" if r['pending'] else '')
        vis = 'yes' if r['visible'] else ('no: developer switch' if r['entry'] else 'no: not built')
        out.append(f"| {r['n']} | `{r['id']}` | {r['title']} | {route} | {inter} | {artc} | {tests_cell(r)} | {vis} |")
    out.append('')
out += ['## Original 26 games (all kept)', '', '| Stable ID | Title | World | Game class | Free | Approved replacement (only once it is released) | Tests |', '|---|---|---|---|---|---|---|']
for g in legacy:
    out.append(f"| `{g['id']}` | {g['title']} | {g['world'].upper()} | `{g['cls']}` | {'free' if g['free'] else N} | {('`' + g['rep'] + '`') if g['rep'] else N} | UI by id (open, touch, return; listed for children) |")
first = {w: next((r for r in rows if r['world'] == w and not r['entry']), None) for w in ('learn', 'fun')}
out += ['', '## Next unbuilt title in tracker order', '']
for w in ('learn', 'fun'):
    if first[w]: out.append(f"- {w.upper()}: `{first[w]['id']}` ({first[w]['title']})")
out += ['', '## Present but awaiting owner approval', '']
for r in rows:
    if r['pending']: out.append(f"- `{r['id']}`: " + ', '.join(f'`{x}`' for x in r['pending']) + ' (locally composed candidate; see `art/incoming/LOG.md`)')
out += ['', '## Missing art for the built games', '']
for r in rows:
    if r['entry'] and r['missing']:
        out.append(f"- `{r['id']}` ({r['have']}/{r['need']}): " + ', '.join(f'`{m}`' for m in r['missing'][:12]) + (f" … and {len(r['missing']) - 12} more" if len(r['missing']) > 12 else ''))
open(os.path.join(ROOT, 'docs/INVENTORY.md'), 'w').write('\n'.join(out) + '\n')
print(f"Inventory: tracker {len(tracker)} (32+31) with stable ids; built+routed+playable {counts['play']}; planned {63 - counts['entry']}; "
      f"art complete {counts['art']}; covers {counts['cover']}; child-visible premium {counts['visible']}; original games {len(legacy)} kept; "
      f"UI-by-id lists in sync ({len(id_list('builtPremium'))}/{len(id_list('legacy'))}/{len(id_list('planned'))})")
if __name__ == '__main__':
    if FAILS: print('FAIL'); [print(' -', f) for f in FAILS]; raise SystemExit(1)
    print('OK: wrote docs/INVENTORY.md')

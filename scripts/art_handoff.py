#!/usr/bin/env python3
"""Writes the art hand-off for an outside graphics producer, from the real manifest, bundle and briefs:
art/handoff/pending_art.csv (one row per distinct file) and docs/ART_HANDOFF.md (summary and rules).
Status per file: missing (no file bundled), candidate (bundled, awaiting owner approval), approved.
Usage: python3 scripts/art_handoff.py"""
import os, re, json, csv, glob, runpy, io, contextlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
with contextlib.redirect_stdout(io.StringIO()): inv = runpy.run_path(R('scripts/inventory.py'))
m = json.load(open(R('art/manifest.json')))['games']
pending = {n for v in m.values() for n in v.get('pendingApproval', [])}
chars = set(re.findall(r'`((?:obj|spa|doctor|fashion|wildlife|orchestra|eggs_toy|dragon|seed|universe)_?\w*)`', open(R('art/specs/character-gaps.md')).read()))
chars |= {f'dragon_{p}' for p in ('front', 'laugh', 'surprised', 'sleepy', 'wave', 'shy')}
brief = {}
for spec in sorted(glob.glob(R('art/specs/*.md'))):
    for line in open(spec):
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if not line.startswith('| `') or len(cells) < 3: continue
        for n in re.findall(r'`(\w+)(?:\.png)?`', cells[0]): brief.setdefault(n, (cells[1], cells[2], os.path.basename(spec)))
DEFAULT = {'cover': '1024×1024 RGB', 'background': '1024×1536 RGB', 'sprite': '1024×1024 on mint', 'object': '1024×1024 on mint', 'vehicle': '1536×1024 on mint'}
WHERE = lambda n, k: ('Art/Covers (jpg)' if k == 'cover' else 'Art/Scenes (jpg)' if k == 'background' else 'Art/Vehicles (4 layers)' if k == 'vehicle'
                      else 'Art/Objects' if n.startswith('obj_') else 'Art/Sprites')
rows = {}
for g in m:
    have, need, missing = inv['art_status'](g)
    for name, kind in m[g]['assets']:
        r = rows.setdefault(name, dict(file=name + '.png', kind=kind, games=[], status='missing' if name in missing else ('candidate' if name in pending else 'approved')))
        r['games'].append(g)
ANIMALS = set('frog puppy kitten bunny rabbit cat dog bear cub cow pig sheep horse goat hen hens rooster goose turkey donkey lamb calf chick duck duckling fish dolphin turtle octopus crab whale penguin seal owl fox mouse lion tiger elephant zebra giraffe monkey parrot koala kangaroo wombat platypus kookaburra emu echidna possum cockatoo dragon unicorn robot monster blob jelly fluff panda baby teddy bee butterfly caterpillar ladybird snail squirrel hedgehog deer hippo camel snake dinosaur trex longneck triceratops bird chicken jellyfish shark starfish lobster swan flamingo peacock bat wolf gorilla leopard rhino yak pony seahorse otter guinea cats frogs bears walker roller helper dancer sleepy squeaky'.split())
# owner direction (5 Dec 2026): scenes and cards whose subject is an animal, a person or a body part go to the art
# contributor even when the description reads like a prop
CHARACTER = {'feelings_balloon', 'feelings_bedtime', 'feelings_birthday', 'feelings_broken', 'feelings_gift', 'feelings_hug', 'feelings_jackbox',
             'feelings_lost', 'feelings_rainpicnic', 'feelings_yawn', 'opposites_asleep', 'opposites_awake', 'opposites_big', 'opposites_small',
             'opposites_dry', 'opposites_wet', 'opposites_fast', 'opposites_slow', 'next_muddy', 'next_clean', 'next_tadpole'} | {'obj_' + b for b in
             'head hair eyes ears nose mouth teeth tongue chin neck shoulders arm hand fingers tummy back leg knee foot toes'.split()}
NOT_CHARACTER = {'road_zebra', 'toyshop_fluff', 'monster_hand', 'farm_hand', 'bakery_spoon', 'obj_antenna', 'obj_bird_cage', 'obj_fish_tank', 'obj_wheels', 'obj_roller'}  # reviewed: objects only
def is_character(name, kind, desc):
    if name in NOT_CHARACTER: return False
    if name in CHARACTER: return True
    if kind in ('cover', 'background') or name.endswith('_bg'): return False
    if name in chars: return True
    words = set(name.replace('.png', '').split('_')[1:])
    return bool(words & ANIMALS) or bool(re.search(r'\b(child|children|kid|face|faces|figure)\b', desc.lower()))
for name, r in rows.items():
    size, desc, spec = brief.get(name, (DEFAULT[r['kind']], '', ''))
    if name.startswith('dragon_') and name not in ('dragon_bg', 'dragon_box', 'dragon_moon'): size = '1024×1536 on mint (one shared canvas, scale and foot line)'
    r.update(size=size, description=desc, brief=spec, character=('PLOP: reuse the approved Plop, never redraw' if 'plop' in name else 'yes' if is_character(name, r['kind'], desc) else 'no'), bundled_as=WHERE(name, r['kind']))
order = {'missing': 0, 'candidate': 1, 'approved': 2}
out = sorted(rows.values(), key=lambda r: (order[r['status']], r['character'] != 'yes', r['kind'] != 'cover', r['file']))
os.makedirs(R('art/handoff'), exist_ok=True)
with open(R('art/handoff/pending_art.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['status', 'file', 'size', 'character', 'kind', 'games', 'bundled_as', 'description', 'brief'])
    for r in out: w.writerow([r['status'], r['file'], r['size'], r['character'], r['kind'], ' '.join(r['games']), r['bundled_as'], r['description'], r['brief']])
count = lambda **k: sum(all(r[a] == b for a, b in k.items()) for r in out)
missing_chars = [r['file'] for r in out if r['status'] == 'missing' and r['character'] == 'yes']
games_by_missing = sorted(((len(inv['art_status'](g)[2]), g) for g in m), reverse=True)
summary = dict(files=len(out), missing=count(status='missing'), candidate=count(status='candidate'), approved=count(status='approved'),
               missing_characters=len(missing_chars), complete_games=sum(1 for n, _ in games_by_missing if n == 0))
json.dump(summary, open(R('art/handoff/summary.json'), 'w'), indent=1)
print('art hand-off:', summary)
# the two short lists contributors work from are always regenerated with the full ledger, so they can never go stale
_rows = list(csv.DictReader(open(R('art/handoff/pending_art.csv'), encoding='utf-8')))
for _p, _keep in (('art/handoff/missing_only.csv', lambda x: x['status'] == 'missing'), ('art/handoff/missing_characters.csv', lambda x: x['status'] == 'missing' and x['character'] == 'yes')):
    with open(R(_p), 'w', newline='', encoding='utf-8') as _f:
        _w = csv.DictWriter(_f, fieldnames=list(_rows[0].keys())); _w.writeheader(); _w.writerows(x for x in _rows if _keep(x))

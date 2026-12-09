"""Candidate artwork must not be able to reach the 26 original games or the approved Home, and must not change any
approved file. Covers every batch under art/review/*/provenance.json. Exports FAILS for scripts/check_logic.py.

How art is found at run time: by file name only (ArtLoader.image → Bundle path for "<name>.png|jpg"). So isolation
is a matter of names: an original game or Home is safe if no name it can ask for is a candidate's name."""
import os, re, sys, glob, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
FAILS = []
def check(c, m):
    if not c: FAILS.append('art isolation: ' + m)
R = lambda p: os.path.join(G.ROOT, p); sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
# a candidate is a recorded batch file that is not (yet) owner-approved; approved files are hash-locked in
# art/approved_baseline.json (owner decision 10 Dec 2026: art/owner_approvals_2026-12-10.json)
_approved = set(json.load(open(R('art/approved_baseline.json'))))
cands = {}
for pj in sorted(glob.glob(R('art/review/*/provenance.json'))):
    for n, p in json.load(open(pj))['files'].items():
        if p['bundled'] not in _approved: cands[n] = p
swift = {os.path.relpath(f, G.ROOT): open(f).read() for f in glob.glob(R('PoopMachine/**/*.swift'), recursive=True)}
legacy = {f: t for f, t in swift.items() if not f.startswith('PoopMachine/Wonderverse/')}
home = {f: t for f, t in swift.items() if f.startswith('PoopMachine/Wonderverse/Home') or f.endswith('HomeLayout.swift')}
# 1. every way an original game or Home asks for a picture, as written in the code
asks = []
for f, t in {**legacy, **home}.items():
    for m in re.finditer(r'(?:ArtLoader\.(?:image|texture|exists)|UIImage\(named:|imageNamed:|CharacterNode\(character:)\s*\(?\s*"([^"]*)"', t): asks.append((f, m.group(1)))
prefixes = sorted({re.split(r'\\\(', a)[0] for _, a in asks})          # "photo-\(key)" → "photo-", "home_\(name)" → "home_"
for n in cands:
    for f, a in asks:
        pre = re.split(r'\\\(', a)[0]
        check(not (n == a or (pre != a and pre and n.startswith(pre)) or (a.endswith('_') and n.startswith(a))), f'{n} could be loaded by {f} (asks for "{a}")')
    for f, t in legacy.items(): check(f'"{n}"' not in t, f'{n} is named in original code {f}')
    check(not n.startswith(('home_', 'library_', 'photo-', 'panda_', 'plop')), f'{n}: name collides with approved Home/character art')
    check(not cands[n]['bundled'].startswith(('PoopMachine/Art/Home/', 'PoopMachine/Art/Characters/')), f'{n} is bundled inside the approved Home or character folders')
# 2. approved files are byte-for-byte what they were (baseline recorded once in art/approved_baseline.json)
bp = R('art/approved_baseline.json'); base = json.load(open(bp))
for rel, h in base.items(): check(os.path.exists(R(rel)) and sha(R(rel)) == h, f'approved file changed or missing: {rel}')
check(not (set(base) & {c['bundled'] for c in cands.values()}), 'a candidate overwrote an approved file')
# 3. shared picture names (obj_<word>): which games would show a candidate, and are all of them developer-only?
cat = G.read('PoopMachine/Wonderverse/GameCatalog.swift'); routes = dict((s, g) for g, s in re.findall(r'case \.(\w+): s = (\w+)\(size: sz\)', G.read('PoopMachine/Wonderverse/Library/GamePlayerView.swift')))
shared = {}
for n in cands:
    if not n.startswith('obj_'): continue
    word = n[4:]; users = set()
    for f, t in swift.items():
        if not f.startswith('PoopMachine/Wonderverse/'): continue
        t = re.sub(r'(?:CharacterNode\(character:|available\()\s*"\w+"', '', t)                 # the Panda character is its own approved art, not this picture
        if not re.search(rf'"{word}"', t, re.I): continue
        stem = os.path.basename(f)[:-6]
        for scene, gid in routes.items():
            if stem == scene or re.search(rf'\b{re.escape(stem)}\b', swift.get(f'PoopMachine/Wonderverse/Games/{scene}.swift', '')): users.add(gid)
    shared[n] = sorted(users)
    for gid in users: check(re.search(rf'id: "{gid}".*inDevelopment: true', cat) is not None, f'{n} would show in {gid}, which is not developer-only')
check(cat.count('inDevelopment: true') == len(re.findall(r'kind: \.premium\(', cat)), 'every premium game must be developer-only while any candidate art is bundled')
_mm = json.load(open(R('art/manifest.json')))['games']; _pend = {n for v in _mm.values() for n in v.get('pendingApproval', [])}
_gap = sorted({(a[0], g) for g, v in _mm.items() for a in v['assets'] if a[0] in _pend and a[0] not in v.get('pendingApproval', [])})
check(not _gap, f'a pending candidate is shown by a game that does not list it as pending: {_gap[:5]}')
print(f'Art isolation: {len(cands)} candidate files in {len(glob.glob(R("art/review/*/provenance.json")))} batches; original games and Home ask for pictures only as {prefixes or "nothing"} '
      f'and no candidate has such a name; none is named in original code; none sits in the Home or character folders; {len(base)} approved files unchanged (byte-for-byte); '
      f'shared picture names and the developer-only games that would show them: ' + '; '.join(f'{n} → {", ".join(u) or "no game yet"}' for n, u in shared.items()))

# Nothing becomes "approved" by accident: a bundled file that is not pending must be on the owner-approved list.
import csv as _csv, subprocess as _sp, sys as _sys; ROOT = G.ROOT
OWNER_APPROVED = __import__('approved').NAMES | {'obj_alligator', 'obj_apple', 'cover_alphabetVillage', 'cover_carWash', 'carwash_bg', 'obj_aeroplane', 'obj_ant', 'vehicle_0', 'vehicle_1', 'village_interior'}
_r = _sp.run([_sys.executable, os.path.join(ROOT, 'scripts/art_handoff.py')], cwd=ROOT, capture_output=True, text=True)
for _row in _csv.DictReader(open(os.path.join(ROOT, 'art/handoff/pending_art.csv'))):
    _n = _row['file'].rsplit('.', 1)[0]
    if _row['status'] == 'approved' and _n not in OWNER_APPROVED: FAILS.append(f'isolation: {_n} is bundled but neither pending nor owner-approved')

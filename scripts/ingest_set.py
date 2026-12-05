#!/usr/bin/env python3
"""Faster guarded intake of SEVERAL supplied character pictures at once (same checks as scripts/ingest_generated.py,
same thresholds, same rollback), for the hundreds still to come:
    python3 scripts/ingest_set.py <file>=<name>:<game> [<file>=<name>:<game> ...]
1. Every file is inspected (ingest_generated.inspect); refused ones change nothing.
2. The rest are kept untouched in art/review/batch4/source/, normalised ONE BY ONE (only the new ones: the earlier
   outputs are not re-rendered, and art_record re-verifies every source hash), cut out by art/tools/process_incoming.py,
   and the batch is recorded once.
3. check_art_batch4.py and check_art_isolation.py run once over the whole batch. A failure that names a file rejects
   that file: all its traces are removed and the batch is re-recorded and re-checked. Any failure that names no file,
   or a second failing check, undoes the WHOLE set (every file restored from the snapshot taken first).
Run scripts/check_logic.py and art/tools/check_assets.py afterwards, as always."""
import os, sys, json, shutil, subprocess, runpy, io, contextlib, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import ingest_generated as IG
B = IG.B; run = lambda *c: subprocess.run([sys.executable, *c], cwd=ROOT, check=True, capture_output=True, text=True)
KEPT = [os.path.join(ROOT, 'art/incoming/LOG.md'), os.path.join(ROOT, 'art/manifest.json')] + [os.path.join(B, x) for x in ('files.json', 'PROVENANCE.md', 'provenance.json', 'contact_sheet.png')]

def made(name): return [os.path.join(B, 'source', name + '.png'), os.path.join(B, name + '.png'), os.path.join(ROOT, 'art/incoming', name + '.png'),
                        os.path.join(ROOT, 'PoopMachine/Art/Objects', name + '.png'), os.path.join(ROOT, 'PoopMachine/Art/Sprites', name + '.png')]
def bundled(name): return [os.path.join(d, f) for d, _, fs in os.walk(os.path.join(ROOT, 'PoopMachine/Art')) for f in fs if os.path.splitext(f)[0] == name]
def checks():
    out = []
    for chk in ('check_art_batch4.py', 'check_art_isolation.py'):
        with contextlib.redirect_stdout(io.StringIO()): out += runpy.run_path(os.path.join(ROOT, 'scripts', chk))['FAILS']
    return out
def drop(names):
    for n in names:
        for m in made(n):
            if os.path.exists(m): os.remove(m)
    fj = os.path.join(B, 'files.json'); files = json.load(open(fj)); [files.pop(n, None) for n in names]; json.dump(files, open(fj, 'w'), indent=1)

if __name__ == '__main__':
    manifest = json.load(open(os.path.join(ROOT, 'art/manifest.json')))['games']; want = {}
    for arg in sys.argv[1:]:
        src, rest = arg.split('=', 1); name, game = rest.split(':', 1)
        assert re.fullmatch(r'[a-z][a-z0-9]*(_[a-z0-9]+)+', name) and not name.startswith(('cover_', 'vehicle_', 'home_', 'library_', 'panda_', 'dragon_')) and not name.endswith('_bg'), name
        assert game in manifest and any(a[0] == name for a in manifest[game]['assets']), f'{name} is not on the art list of {game}'
        assert not any(os.path.exists(m) for m in made(name)) and not bundled(name), f'{name} already exists; remove the earlier candidate first'
        bad, facts = IG.inspect(src)
        if bad: print(f'REFUSED {name}, nothing changed:', '; '.join(bad)); continue
        want[name] = (src, game)
    if not want: sys.exit(1)
    snap = {f: open(f, 'rb').read() for f in KEPT}
    try:
        fj = os.path.join(B, 'files.json'); files = json.load(open(fj))
        for n, (src, g) in want.items(): shutil.copy(src, os.path.join(B, 'source', n + '.png')); files[n] = g
        json.dump(files, open(fj, 'w'), indent=1)
        import compose_art_batch4 as C
        for n in want: C.normalise(n)                       # only the new ones; the earlier outputs stay as they were
        C.FILES = {n: (g, C.GEN) for n, g in files.items()}; C.contact_sheet()
        for n in want:
            shutil.copy(os.path.join(B, n + '.png'), os.path.join(ROOT, 'art/incoming', n + '.png'))
            run('art/tools/process_incoming.py', os.path.join('art/incoming', n + '.png'))
        run('scripts/art_record.py', 'batch4')
        fails = checks(); rejected = sorted({n for n in want for f in fails if re.search(rf'\b{n}\b', f)})
        unattributed = [f for f in fails if not any(re.search(rf'\b{n}\b', f) for n in want)]
        if unattributed: raise RuntimeError(f'a failure names no new file: {unattributed}')
        if rejected:
            for f in fails: print(' -', f)
            for f, data in snap.items(): open(f, 'wb').write(data)          # back to the snapshot, then add the good ones again
            drop(rejected); files = json.load(open(fj)); files.update({n: g for n, (s, g) in want.items() if n not in rejected}); json.dump(files, open(fj, 'w'), indent=1)
            C.FILES = {n: (g, C.GEN) for n, g in files.items()}; C.contact_sheet()
            run('scripts/art_record.py', 'batch4')
            again = checks()
            if again: raise RuntimeError(f'checks still fail after rejecting {rejected}: {again}')
            for n in rejected: assert not bundled(n), f'rejected {n} is still bundled'
        for n in want: print(('REJECTED ' if n in rejected else 'accepted ') + n)
    except Exception as e:
        for n in want: drop([n])
        for f, data in snap.items(): open(f, 'wb').write(data)
        for n in want: assert not bundled(n), f'{n} still bundled after undo'
        print('UNDONE, nothing changed:', e); sys.exit(1)

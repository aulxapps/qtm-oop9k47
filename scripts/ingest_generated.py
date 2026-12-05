#!/usr/bin/env python3
"""Safe intake of ONE generated character picture supplied by the owner (art/specs/character-gaps.md):
    python3 scripts/ingest_generated.py <received file> <target name, e.g. obj_penguin or spa_puppy> <game id for the pending list>
    python3 scripts/ingest_generated.py --inspect <received file>      (look only, change nothing)
It refuses the file, changing nothing, unless it is a square picture of at least 1024 px on a plain mint backdrop
(#8ED5A8, a small drift is allowed) with one subject of sensible size and no near-black subject areas.
Accepted files are kept untouched in art/review/batch4/source/, normalised (1024×1024, exact mint, 40 px clear
margin), cut out by art/tools/process_incoming.py, listed under pendingApproval (developer-only) and re-checked. If a cut-out check then fails, every change is undone
and the picture is rejected (exit 1)."""
import os, sys, json, shutil, subprocess, runpy, io, contextlib
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.path.join(ROOT, 'art/review/batch4'); MINT = np.array([0x8E, 0xD5, 0xA8], np.float32)

def inspect(path):
    """Returns (problems, facts) without changing anything."""
    im = Image.open(path); w, h = im.size; a = np.asarray(im.convert('RGB').resize((512, 512), Image.LANCZOS)).astype(np.float32); bad = []
    if w != h: bad.append(f'not square ({w}×{h})')
    if min(w, h) < 1024: bad.append(f'smaller than 1024 px ({w}×{h})')
    edge = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)]); bg = np.median(edge, axis=0)
    if np.abs(bg - MINT).max() > 40: bad.append(f'backdrop is {bg.round().astype(int).tolist()}, not mint [142, 213, 168]')
    if np.abs(edge - bg).max(axis=1).mean() > 10: bad.append('backdrop is not plain at the edges (texture, gradient, or the subject touches the edge)')
    subj = np.abs(a - bg).max(axis=2) >= 26; fill = float(subj.mean())
    if not 0.15 <= fill <= 0.80: bad.append(f'subject covers {fill:.0%} of the picture (expected 15–80%)')
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]; dark = float((lum[subj] < 45).mean()) if subj.any() else 0.0
    if dark > 0.06: bad.append(f'{dark:.0%} of the subject is near-black (the style has no black)')
    return bad, dict(size=f'{w}×{h}', backdrop=bg.round().astype(int).tolist(), subject=f'{fill:.0%}', near_black=f'{dark:.1%}')

if __name__ == '__main__':
    if sys.argv[1] == '--inspect':
        bad, facts = inspect(sys.argv[2]); print(os.path.basename(sys.argv[2]), facts, 'WOULD BE REFUSED: ' + '; '.join(bad) if bad else 'would be accepted'); sys.exit(1 if bad else 0)
    src, name, game = sys.argv[1:4]
    manifest = json.load(open(os.path.join(ROOT, 'art/manifest.json')))['games']
    # Any single cut-out picture on the game's art list (obj_teddy, spa_puppy, orchestra_cats, eggs_toy0 ...): never a
    # cover, scenery, vehicle, pose set or Home/character file. Only the NAME rule widened; every picture check is unchanged.
    import re
    assert re.fullmatch(r'[a-z][a-z0-9]*(_[a-z0-9]+)+', name) and not name.startswith(('cover_', 'vehicle_', 'home_', 'library_', 'panda_', 'dragon_')) \
        and not name.endswith('_bg'), 'target name must be a single cut-out picture name, e.g. obj_teddy or spa_puppy'
    assert game in manifest and [name, 'sprite'] in manifest[game]['assets'] + [[x[0], 'sprite'] for x in manifest[game]['assets'] if x[1] == 'object'], f'{name} is not a cut-out picture on the art list of {game}'
    bad, facts = inspect(src); print('inspected', os.path.basename(src), facts)
    if bad:
        print('REFUSED, nothing changed:'); [print(' -', b) for b in bad]; sys.exit(1)
    # everything below is undone if a cut-out check fails afterwards: the picture is then rejected, not kept
    made = [os.path.join(B, 'source', name + '.png'), os.path.join(B, name + '.png'), os.path.join(ROOT, 'art/incoming', name + '.png'), os.path.join(ROOT, 'PoopMachine/Art/Objects', name + '.png'), os.path.join(ROOT, 'PoopMachine/Art/Sprites', name + '.png')]   # objects or sprites, both undone on rejection
    assert not any(os.path.exists(m) for m in made), f'{name} already exists; remove the earlier candidate first'
    kept = {f: open(f, 'rb').read() for f in [os.path.join(ROOT, 'art/incoming/LOG.md'), os.path.join(ROOT, 'art/manifest.json')] + [os.path.join(B, x) for x in ('files.json', 'PROVENANCE.md', 'provenance.json', 'contact_sheet.png')]}
    shutil.copy(src, os.path.join(B, 'source', name + '.png')); fj = os.path.join(B, 'files.json'); files = json.load(open(fj)); files[name] = game; json.dump(files, open(fj, 'w'), indent=1)
    run = lambda *c: subprocess.run([sys.executable, *c], cwd=ROOT, check=True)
    run('scripts/compose_art_batch4.py'); shutil.copy(os.path.join(B, name + '.png'), os.path.join(ROOT, 'art/incoming', name + '.png'))
    run('art/tools/process_incoming.py', os.path.join('art/incoming', name + '.png')); run('scripts/art_record.py', 'batch4')
    failed = []
    for chk in ('check_art_batch4.py', 'check_art_isolation.py'):
        with contextlib.redirect_stdout(io.StringIO()): fails = runpy.run_path(os.path.join(ROOT, 'scripts', chk))['FAILS']
        print(chk, 'failures:', fails or 'none'); failed += fails
    if failed:
        for m in made:
            if os.path.exists(m): os.remove(m)
        for f, data in kept.items(): open(f, 'wb').write(data)
        left = [os.path.join(d, f) for d, _, fs in os.walk(os.path.join(ROOT, 'PoopMachine/Art')) for f in fs if os.path.splitext(f)[0] == name]
        assert not left, f'rejected {name} is still bundled: {left}'   # a rejected picture must never stay in the app
        print(f'REJECTED {name}: a mandatory cut-out check failed, every change was undone'); sys.exit(1)
    print(f'accepted {name} as a pending candidate for {game}; now run: python3 scripts/check_logic.py && python3 art/tools/check_assets.py')

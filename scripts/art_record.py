"""Records an artwork batch after it has been drawn and run through art/tools/process_incoming.py: hashes and layers
(art/review/<batch>/provenance.json + PROVENANCE.md) and the pendingApproval lists in art/manifest.json.
Usage: python3 scripts/art_record.py batch2   (reads FILES from scripts/compose_art_<batch>.py)"""
import os, sys, json, hashlib, importlib, io, contextlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
batch = sys.argv[1]; FILES = importlib.import_module(f'compose_art_{batch}').FILES; B = os.path.join(ROOT, 'art/review', batch)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
mp = os.path.join(ROOT, 'art/manifest.json'); m = json.load(open(mp)); prov = {}
_sp = os.path.join(ROOT, 'art/review/superseded.json'); SUP = json.load(open(_sp))['files'] if os.path.exists(_sp) else {}
for n, (g, made) in FILES.items():
    if n in SUP and SUP[n]['now_batch'] != batch: continue                                     # replaced by a later batch; the old record stays for rollback
    bundled = next((os.path.relpath(os.path.join(d, f), ROOT) for d, _, fs in os.walk(os.path.join(ROOT, 'PoopMachine/Art')) for f in fs if os.path.splitext(f)[0] == n), None)
    assert bundled, f'{n} is not bundled: run art/tools/process_incoming.py on it first'
    # a candidate is pending under EVERY game that shows it, not only the intake game, so no game can show it unapproved
    for gg, v in m['games'].items():
        if gg == g or any(a[0] == n for a in v['assets']):
            pend = v.setdefault('pendingApproval', [])
            if n not in pend: pend.append(n)
    prov[n] = dict(game=g, source_sha256=sha(os.path.join(B, n + '.png')), bundled=bundled, bundled_sha256=sha(os.path.join(ROOT, bundled)), bundled_bytes=os.path.getsize(os.path.join(ROOT, bundled)), made_from=made)
open(mp, 'w').write(json.dumps(m, indent=1, ensure_ascii=False) + '\n')
json.dump(dict(batch=batch, script=f'scripts/compose_art_{batch}.py', status='candidate, not owner-approved', files=prov), open(os.path.join(B, 'provenance.json'), 'w'), indent=1)
md = [f'# Artwork {batch}: provenance', '', 'Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).', '',
      f'Every file was produced by `python3 scripts/compose_art_{batch}.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.', '',
      '| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |', '|---|---|---|---|---|---|']
md += [f"| `{n}` | `{p['game']}` | {p['made_from']} | `{p['source_sha256'][:16]}…` | `{p['bundled']}` | {p['bundled_bytes']:,} |" for n, p in prov.items()]
md += ['', '## Reversing', '', 'One file: `git rm <bundled path>` and remove its name from the game\'s `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.',
       '', '## Review', '', '`contact_sheet.png` in this folder.']
open(os.path.join(B, 'PROVENANCE.md'), 'w').write('\n'.join(md) + '\n'); print(f'recorded {len(prov)} files for {batch}')

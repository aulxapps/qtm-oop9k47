#!/usr/bin/env python3
"""Dino Nursery fit-canvas DECISION PACKET generator (review-only evidence; selects, approves and integrates nothing).

Reads ONLY exact local commit objects with `git show` / `git ls-tree` (offline after checkout; lazy fetch disabled):
the nine clips pinned in art/review/qa/dinoFitCanvasRule/fit_clip_pins.json @ VALIDATOR, the production stills @
49326ac, and the validator's own checker / results. Writes lossless PNG contact sheets (every frame pasted at 1:1,
no resampling, no recolouring, transparent background), a machine-readable manifest and a text log.

Sheets per character <c> in longneck, trex, triceratops (identical 1:1 display scale for every frame):
  <c>_happy_variants.png  row A expression happy (pin <c>_happy), row B repaired-only happy (pin <c>_happy_repaired),
                          row C DERIVED evidence: pixels where A differs from B, drawn light blue on transparent;
  <c>_eat.png             the eat clip (pin <c>_eat), frames 00..07;
  <c>_contact_bands.png   full-width bottom band (still contact row - 23 .. last row) of the still and of every
                          frame of happy-expression, happy-repaired and eat, copied unaltered.
Checks recorded in packet_manifest.json: pinned SHA-256 per frame, 8-frame completeness/order at the ref, frame 00
byte identity, exact contact, canvas == still canvas (0 % size jump), expression = repaired + layer byte-exact
(reversible), all recorded 14-window layouts, the validator checker run on every clip with pins, the validator's
committed audit/regression/suite results, and that every pasted region equals its source pixels.
Usage: python3 make_packet.py <repo> <out_dir>          build
       python3 make_packet.py <repo> <out_dir> --check  rebuild into a temp folder and require byte-identical files"""
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

import PIL
from PIL import Image, ImageDraw, ImageFont, features

VALIDATOR = 'f3477f24f32a3cde366dfe9ac35b9c21542c657b'
PROD = '49326ac4a5487c8433b36b064008bad874e7e2ce'
RULE = 'art/review/qa/dinoFitCanvasRule'
CHECKER_SHA = 'a9c1a0ece9f6b91cac269659925282cd58e149beaa079cbf6b05cd094b346c8f'
CHARS = ('longneck', 'trex', 'triceratops')
QAOUT = {'longneck_happy': 'art/review/qa/dinoLongneckHappyExpression/layouts/qa_happy_output.txt',
         'longneck_eat': 'art/review/qa/dinoLongneckEatExactContact/layouts/qa_eat_output.txt',
         'trex_happy': 'art/review/qa/dinoTrexHappyExpression/layouts/qa_trex_happy_output.txt',
         'trex_eat': 'art/review/qa/dinoTrexEatExactContact/layouts/qa_trex_eat_output.txt',
         'triceratops_happy': 'art/review/qa/dinoTrikeHappyExpression/layouts/qa_trike_happy_output.txt',
         'triceratops_eat': 'art/review/qa/dinoTrikeEatExactContact/layouts/qa_trike_eat_output.txt',
         'longneck_happy_repaired': 'art/review/qa/dinoLongneckHappy/qa_happy_output.txt',
         'trex_happy_repaired': 'art/review/qa/dinoTrexHappy/qa_trex_happy_output.txt',
         'triceratops_happy_repaired': 'art/review/qa/dinoTrikeHappyExactContact/layouts/qa_trike_happy_output.txt'}
LAYOUT_OK = 'on screen 14/14, inside safe area 14/14, overlap-free 14/14'
CREAM, INK, MARK = (247, 241, 227, 255), (70, 110, 128, 255), (159, 211, 240, 255)  # label strip, label text, diff mask
GAP, LABEL_H, SIDE_W, BAND_ABOVE = 16, 30, 440, 23
ENV = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0')
sha = lambda b: hashlib.sha256(b).hexdigest()


def build(repo: str, out: str) -> dict:
    git = lambda *a: subprocess.check_output(['git', '-C', repo, *a], stderr=subprocess.DEVNULL, env=ENV)
    show = lambda ref, path: git('show', f'{ref}:{path}')
    log = []
    def say(s): print(s); log.append(s)
    pins = json.loads(show(VALIDATOR, f'{RULE}/fit_clip_pins.json'))['clips']
    font = ImageFont.load_default(size=18)
    rgba = lambda b: Image.open(io.BytesIO(b)).convert('RGBA')
    checks, fails = {'clips': {}, 'happy_pairs': {}, 'validator': {}}, []
    def need(cond, what):
        if not cond: fails.append(what)
        return bool(cond)

    def contact(im):
        a = im.getchannel('A').point(lambda v: 255 if v > 8 else 0)
        bb = a.getbbox(); y = bb[3] - 1; row = a.crop((0, y, im.width, y + 1)).tobytes()
        xs = [x for x, v in enumerate(row) if v]
        return [y, xs[0], xs[-1], len(xs)]

    stills = {c: show(PROD, f'PoopMachine/Art/Objects/obj_baby_{c}.png') for c in CHARS}
    simg = {c: rgba(b) for c, b in stills.items()}; scontact = {c: contact(simg[c]) for c in CHARS}
    frames = {}
    say(f'decision packet from validator {VALIDATOR[:7]} (pins), production stills {PROD[:7]}; Pillow {PIL.__version__}')
    # ---- per-clip checks ----
    for cid, p in pins.items():
        c = p['clip'].split('_')[1]; names = [f"{p['clip']}_{i:02d}.png" for i in range(8)]
        listed = sorted(git('ls-tree', '--name-only', p['ref'], p['folder'] + '/').decode().split())
        listed = [n.rsplit('/', 1)[-1] for n in listed]
        bs = [show(p['ref'], f"{p['folder']}/{n}") for n in names]; frames[cid] = [rgba(b) for b in bs]
        r = {'ref': p['ref'], 'branch': p['branch'], 'folder': p['folder'], 'role': p['role'],
             'frames_sha256': {n: sha(b) for n, b in zip(names, bs)},
             'pinned_sha256_match': need(all(sha(b) == p['frames'][n] for n, b in zip(names, bs)), f'{cid} pins'),
             'complete_ordered_8_frames': need(listed == sorted(names + ['manifest.json']), f'{cid} inventory'),
             'frame00_byte_identical_to_still': need(bs[0] == stills[c], f'{cid} frame00'),
             'still_sha256': sha(stills[c]), 'canvas': f'{simg[c].width}x{simg[c].height}',
             'size_jump_percent': 0.0 if all(f.size == simg[c].size for f in frames[cid]) else None,
             'contact_still': scontact[c], 'contact_all_frames_equal_still': need(all(contact(f) == scontact[c] for f in frames[cid]), f'{cid} contact')}
        need(r['size_jump_percent'] == 0.0, f'{cid} size jump')
        qa = show(p['ref'], QAOUT[cid]).decode().splitlines()
        pl = next((l for l in qa if l.startswith('placement:')), ''); fp = next((l for l in qa if l.startswith('fit proposal')), '')
        r['layouts_14'] = {'file': QAOUT[cid], 'file_sha256': sha(show(p['ref'], QAOUT[cid])), 'placement': pl, 'fit_line': fp,
                           'ok': need(LAYOUT_OK in pl and 'size jump 0 %' in fp and 'RESULT: pass' in qa, f'{cid} layouts')}
        checks['clips'][cid] = r
        say(f"{cid:27} {p['ref'][:7]} {r['canvas']} pins {r['pinned_sha256_match']} 8/ordered {r['complete_ordered_8_frames']} "
            f"f00==still {r['frame00_byte_identical_to_still']} contact {r['contact_all_frames_equal_still']} jump {r['size_jump_percent']} % layouts14 {r['layouts_14']['ok']}")
    # ---- expression vs repaired-only (reversible difference evidence) ----
    for c in CHARS:
        e, b = pins[f'{c}_happy'], pins[f'{c}_happy_repaired']
        man = json.loads(show(e['ref'], f"{e['folder']}/manifest.json")); lay = e['folder'].rsplit('/', 1)[0] + '/fit_layers'
        per = []
        for i, ent in enumerate(man['files']):
            E, B = frames[f'{c}_happy'][i], frames[f'{c}_happy_repaired'][i]
            eb, bb_ = E.tobytes(), B.tobytes()
            changed = [k // 4 for k in range(0, len(eb), 4) if eb[k:k + 4] != bb_[k:k + 4]] if i else []
            d = {'frame': ent['file'], 'manifest_base_sha256_equals_repaired_pin': need(ent.get('base_sha256') == b['frames'][ent['file']], f'{c} pair {i}'),
                 'changed_pixels': len(changed)}
            if changed:
                w = E.width; xs = [k % w for k in changed]; ys = [k // w for k in changed]
                d['changed_bbox'] = [min(xs), min(ys), max(xs) + 1, max(ys) + 1]
            if i:
                lb = show(e['ref'], f'{lay}/expr_{i:02d}.png'); L = rgba(lb)
                la = L.getchannel('A').tobytes()
                d.update({'layer': f'{lay}/expr_{i:02d}.png', 'layer_sha256': sha(lb), 'layer_alpha_bbox': list(L.getchannel('A').getbbox() or []),
                          'expression_equals_repaired_over_layer': need(Image.alpha_composite(B, L).tobytes() == E.tobytes(), f'{c} composite {i}'),
                          'changes_only_under_layer': need(all(la[k] for k in changed), f'{c} under layer {i}')})
            else:
                d['frame00_both_byte_identical_to_still'] = need(E.tobytes() == B.tobytes() == simg[c].tobytes(), f'{c} pair 00')
            per.append(d)
        checks['happy_pairs'][c] = {'expression_pin': f'{c}_happy', 'repaired_pin': f'{c}_happy_repaired', 'expression_base_ref': man.get('base_ref'), 'frames': per}
        say(f"{c:12} happy expression vs repaired-only: pairs {all(x['manifest_base_sha256_equals_repaired_pin'] for x in per)}, "
            f"expression = repaired + layer {all(x.get('expression_equals_repaired_over_layer', True) for x in per)}, changed px per frame {[x['changed_pixels'] for x in per]}")
    # ---- validator checker + committed results @ VALIDATOR ----
    tmp = tempfile.mkdtemp(prefix='packet_')
    try:
        chk = show(VALIDATOR, f'{RULE}/check_fit_canvas.py'); pinsb = show(VALIDATOR, f'{RULE}/fit_clip_pins.json')
        open(os.path.join(tmp, 'check_fit_canvas.py'), 'wb').write(chk); open(os.path.join(tmp, 'pins.json'), 'wb').write(pinsb)
        v = {'checker_sha256': sha(chk), 'checker_is_repaired_validator': need(sha(chk) == CHECKER_SHA, 'checker sha'), 'pins_sha256': sha(pinsb), 'runs': {}}
        for cid, p in pins.items():
            d = os.path.join(tmp, cid); os.makedirs(d); c = p['clip'].split('_')[1]
            for n in list(p['frames']) + ['manifest.json']: open(os.path.join(d, n), 'wb').write(show(p['ref'], f"{p['folder']}/{n}"))
            sp = os.path.join(tmp, f'still_{c}.png'); open(sp, 'wb').write(stills[c])
            rr = subprocess.run([sys.executable, '-I', os.path.join(tmp, 'check_fit_canvas.py'), d, sp, p['clip'], '--pins', os.path.join(tmp, 'pins.json'), '--pin', cid],
                                capture_output=True, text=True)
            v['runs'][cid] = {'exit': rr.returncode, 'last_line': rr.stdout.strip().splitlines()[-1].replace(tmp, '<tmp>')}
            need(rr.returncode == 0, f'{cid} checker')
        res = {k: json.loads(show(VALIDATOR, f'{RULE}/{k}')) for k in ('audit_after_results.json', 'regression_results.json', 'test_results.json')}
        v['committed_results'] = {
            'audit_after_results.json': {'sha256': sha(show(VALIDATOR, f'{RULE}/audit_after_results.json')), 'counts': res['audit_after_results.json']['counts']},
            'regression_results.json': {'sha256': sha(show(VALIDATOR, f'{RULE}/regression_results.json')), 'passed': res['regression_results.json']['passed'], 'total': res['regression_results.json']['total']},
            'test_results.json': {'sha256': sha(show(VALIDATOR, f'{RULE}/test_results.json')), 'result': res['test_results.json']['result'],
                                  'rejects_ok': sum(x['ok'] for x in res['test_results.json']['rejects']), 'rejects': len(res['test_results.json']['rejects'])}}
        cr = v['committed_results']
        need(cr['audit_after_results.json']['counts'].get('defect') == 0, 'audit defects'); need(cr['regression_results.json']['passed'] == cr['regression_results.json']['total'], 'regressions')
        need(cr['test_results.json']['result'] == 'pass', 'suite')
        checks['validator'] = v
        say(f"validator {VALIDATOR[:7]} checker sha {sha(chk)[:12]}: {sum(x['exit'] == 0 for x in v['runs'].values())}/9 clips PASS with pins; audit {cr['audit_after_results.json']['counts']}; "
            f"regressions {cr['regression_results.json']['passed']}/{cr['regression_results.json']['total']}; suite {cr['test_results.json']['result']} ({cr['test_results.json']['rejects_ok']}/{cr['test_results.json']['rejects']} rejects)")
    finally:
        shutil.rmtree(tmp)

    # ---- sheets (frames pasted 1:1, unaltered; labels only in cream strips) ----
    os.makedirs(out, exist_ok=True); placed = []
    def label(dr, xy, text, w):
        dr.rectangle([xy[0], xy[1], xy[0] + w - 1, xy[1] + LABEL_H - 1], fill=CREAM); dr.text((xy[0] + 6, xy[1] + 5), text, font=font, fill=INK)
    def grid(name, rows):  # rows: [(row title, [(caption, image, source tag)])]
        fw, fh = rows[0][1][0][1].size
        W = 8 * fw + 7 * GAP; H = sum(2 * LABEL_H + fh + GAP for _ in rows)
        sheet = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(sheet); y = 0
        for title, cells in rows:
            label(dr, (0, y), title, W); y += LABEL_H
            for i, (cap, im, tag) in enumerate(cells):
                x = i * (fw + GAP); label(dr, (x, y), cap, fw); sheet.paste(im, (x, y + LABEL_H)); placed.append((name, (x, y + LABEL_H), im, tag))
            y += LABEL_H + fh + GAP
        return sheet
    def save(name, im):
        p = os.path.join(out, name); im.save(p, format='PNG', optimize=False, compress_level=9); return p
    sheets = {}
    for c in CHARS:
        E, B, A = frames[f'{c}_happy'], frames[f'{c}_happy_repaired'], frames[f'{c}_eat']
        def caps(pid): return [(f"{i:02d}{'  = still (byte-identical)' if i == 0 else ''}", im, f'{pid}#{i:02d}') for i, im in enumerate(frames[pid])]
        masks = []
        for i in range(8):
            m = Image.new('RGBA', E[i].size, (0, 0, 0, 0))
            if i:
                eb, bb = E[i].tobytes(), B[i].tobytes(); px = m.load(); w = m.width
                for k in range(0, len(eb), 4):
                    if eb[k:k + 4] != bb[k:k + 4]: px[(k // 4) % w, (k // 4) // w] = MARK
            masks.append((f'{i:02d}  {checks["happy_pairs"][c]["frames"][i]["changed_pixels"]} px differ', m, f'mask:{c}#{i:02d}'))
        sheets[f'{c}_happy_variants.png'] = grid(f'{c}_happy_variants.png', [
            (f"A  EXPRESSION happy  pin {c}_happy @ {pins[f'{c}_happy']['ref'][:7]}  (1:1, unaltered)", caps(f'{c}_happy')),
            (f"B  REPAIRED-ONLY happy  pin {c}_happy_repaired @ {pins[f'{c}_happy_repaired']['ref'][:7]}  (1:1, unaltered)", caps(f'{c}_happy_repaired')),
            ('C  DERIVED EVIDENCE (not art): pixels where A differs from B; A = B + expression layer exactly (reversible)', masks)])
        sheets[f'{c}_eat.png'] = grid(f'{c}_eat.png', [(f"EAT  pin {c}_eat @ {pins[f'{c}_eat']['ref'][:7]}  (1:1, unaltered)", caps(f'{c}_eat'))])
        cy = scontact[c][0]; top = cy - BAND_ABOVE; w, h = simg[c].size; bh = h - top
        strips = [(f'still  contact {scontact[c]}', simg[c], 'still:' + c)] + \
                 [(f'{pid}  {i:02d}', im, f'{pid}#{i:02d}') for pid in (f'{c}_happy', f'{c}_happy_repaired', f'{c}_eat') for i, im in enumerate(frames[pid])]
        sheet = Image.new('RGBA', (SIDE_W + w, len(strips) * (bh + 6)), (0, 0, 0, 0)); dr = ImageDraw.Draw(sheet)
        for j, (cap, im, tag) in enumerate(strips):
            y = j * (bh + 6); dr.rectangle([0, y, SIDE_W - 1, y + bh - 1], fill=CREAM); dr.text((6, y + max(0, bh // 2 - 10)), cap, font=font, fill=INK)
            band = im.crop((0, top, w, h)); sheet.paste(band, (SIDE_W, y)); placed.append((f'{c}_contact_bands.png', (SIDE_W, y), band, tag + f' rows {top}..{h - 1}'))
        sheets[f'{c}_contact_bands.png'] = sheet
    for n, im in sheets.items(): save(n, im)
    # pixel-exactness of every pasted region, re-read from the saved files
    exact = all(Image.open(os.path.join(out, n)).convert('RGBA').crop((x, y, x + im.width, y + im.height)).tobytes() == im.tobytes() for n, (x, y), im, _ in placed)
    need(exact, 'pasted regions exact')
    say(f'sheets: {len(sheets)}; {len(placed)} pasted regions re-read byte-identical to their sources: {exact}')
    files = {n: {'sha256': sha(open(os.path.join(out, n), 'rb').read()), 'bytes': os.path.getsize(os.path.join(out, n)),
                 'size': list(sheets[n].size)} for n in sorted(sheets)}
    manifest = {
        'status': 'review-only decision packet; no recommendation, nothing selected, approved, adopted or integrated',
        'validator_ref': VALIDATOR, 'production_ref': PROD, 'generator': 'art/review/qa/dinoFitCanvasDecisionPacket/make_packet.py',
        'pillow': PIL.__version__, 'freetype': features.version('freetype2'),
        'display_scale': '1:1 for every frame in every sheet (no resampling, no recolouring, transparent background); labels only in separate cream strips',
        'evidence_labels': {'A/B rows, eat rows, contact bands': 'source pixels, unaltered', 'row C': 'derived evidence mask, not art'},
        'files': files, 'checks': checks, 'all_checks_pass': not fails, 'failed_checks': fails,
        'owner_decisions_open': [
            'adopt or reject the draft still-matched FIT canvas rule (sheet row + flagship checker change would be separate)',
            'per character: expression happy or repaired-only happy (this packet makes no recommendation)',
            'approve or reject the six baby clips as art (none approved; all Dino Nursery assets remain pendingApproval)',
            'integration and native/hosted gates (none run; A$0)']}
    open(os.path.join(out, 'packet_manifest.json'), 'w').write(json.dumps(manifest, indent=1, sort_keys=False) + '\n')
    say(f"RESULT: {'pass' if not fails else 'FAIL ' + ', '.join(fails)}")
    open(os.path.join(out, 'build_output.txt'), 'w').write('\n'.join(log) + '\n')
    return manifest


def main() -> int:
    a = sys.argv[1:]
    if len(a) not in (2, 3) or (len(a) == 3 and a[2] != '--check'):
        print(__doc__.splitlines()[-2].strip(), file=sys.stderr); return 2
    repo, out = os.path.abspath(a[0]), os.path.abspath(a[1])
    if len(a) == 2:
        return 0 if build(repo, out)['all_checks_pass'] else 1
    tmp = tempfile.mkdtemp(prefix='packet_rebuild_')
    try:
        build(repo, tmp)
        names = sorted(set(os.listdir(tmp)) | {n for n in os.listdir(out) if n.endswith(('.png', '.json', '.txt')) and n != 'rebuild_check.txt'})
        diff = [n for n in names if not (os.path.isfile(os.path.join(out, n)) and os.path.isfile(os.path.join(tmp, n))
                                         and open(os.path.join(out, n), 'rb').read() == open(os.path.join(tmp, n), 'rb').read())]
        lines = [f'{n}  {sha(open(os.path.join(tmp, n), "rb").read()) if os.path.isfile(os.path.join(tmp, n)) else "missing"}  '
                 f'{"identical" if n not in diff else "DIFFERS"}' for n in names]
        lines.append(f"REBUILD: {'byte-identical' if not diff else 'DIFFERS: ' + ', '.join(diff)} ({len(names)} files)")
        print('\n'.join(lines)); open(os.path.join(out, 'rebuild_check.txt'), 'w').write('\n'.join(lines) + '\n')
        return 0 if not diff else 1
    finally:
        shutil.rmtree(tmp)


if __name__ == '__main__':
    sys.exit(main())

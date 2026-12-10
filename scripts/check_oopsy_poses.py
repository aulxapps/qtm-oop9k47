#!/usr/bin/env python3
"""Phase 5 Oopsy poses (art/review/chatgpt_game_review/phase5_plan.txt, OOPSY POSES): the 8 ChatGPT full-body poses made
from the approved Oopsy reference are bundled, hash-pinned, owner-approved and traced to their source; the in-game
companion uses them (Home and onboarding keep their approved frames), shows a reaction at most once every 8 s for at
most 800 ms, never takes touches, and the posed art is never swapped for the old blink frame. Tampers prove each rule.
Exports FAILS for scripts/check_logic.py."""
import hashlib, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)
POSES = ['oopsy_pose_happy_dance', 'oopsy_pose_claps', 'oopsy_pose_big_hug', 'oopsy_pose_peekaboo',
         'oopsy_pose_curious', 'oopsy_pose_giggling', 'oopsy_pose_super_proud', 'oopsy_pose_sleepy']
MAP = {'clap': 'claps', 'encourage': 'big_hug', 'celebrate, .dance': 'happy_dance', 'giggle, .bellyLaugh': 'giggling',
       'thinking': 'curious', 'surprise': 'peekaboo', 'jump': 'super_proud'}
RULES = ['MascotStateView(state: state, startedAt: since, usePoses: true)', 'guard Self.allows(now: now, last: lastShown) else { return }',
         'now - last >= Phase5Polish.oopsyGap', 'min(s.duration, Phase5Polish.oopsyMaxLength)', 'Self.showFor(s)',
         'let blink = state.blinks && !posed', 'var usePoses = false', '.allowsHitTesting(false)']


def check(ms, base, appr, prov, files):
    fails = []
    for n in POSES:
        rel = f'PoopMachine/Art/Oopsy/{n}.png'
        if rel not in files: fails.append(f'{n}: not bundled'); continue
        if base.get(rel) != files[rel]: fails.append(f'{n}: not pinned in approved_baseline.json')
        if rel not in appr.get('files', {}): fails.append(f'{n}: no owner approval record')
        if n not in prov.get('files', {}) or 'onb_oopsy_reference_front' not in prov['files'][n].get('source', ''):
            fails.append(f'{n}: provenance does not trace it to the approved Oopsy reference')
    for case, pose in MAP.items():
        if f'case .{case}: return "oopsy_pose_{pose}"' not in ms: fails.append(f'{case} does not show {pose}')
    for r in RULES:
        if r not in ms: fails.append(f'MascotStates.swift: missing {r!r}')
    if ms.count('usePoses: true') != 1: fails.append('poses must be used by the in-game companion only (Home/onboarding unchanged)')
    return fails


def load():
    files = {}
    for n in POSES:
        rel = f'PoopMachine/Art/Oopsy/{n}.png'
        if os.path.exists(R(rel)): files[rel] = hashlib.sha256(open(R(rel), 'rb').read()).hexdigest()
    j = lambda p: json.load(open(R(p))) if os.path.exists(R(p)) else {}
    return (open(R('PoopMachine/Wonderverse/Premium/MascotStates.swift'), encoding='utf-8').read(), j('art/approved_baseline.json'),
            j('art/owner_approvals_2026-12-10_generated.json'), j('art/review/oopsy/poses/provenance.json'), files)


def tampers(a):
    ms, base, appr, prov, files = a
    f2 = dict(files); f2.pop('PoopMachine/Art/Oopsy/oopsy_pose_sleepy.png', None)
    b2 = dict(base); b2['PoopMachine/Art/Oopsy/oopsy_pose_claps.png'] = '0' * 64
    return [('missing pose', (ms, base, appr, prov, f2)), ('unpinned pose', (ms, b2, appr, prov, files)),
            ('no 8 s gate', (ms.replace('guard Self.allows(now: now, last: lastShown) else { return }', ''), base, appr, prov, files)),
            ('long reaction', (ms.replace('min(s.duration, Phase5Polish.oopsyMaxLength)', 'min(s.duration, 2.4)'), base, appr, prov, files)),
            ('home uses poses', (ms.replace('MascotStateView(state: state, startedAt: since)\n            .contentShape', 'MascotStateView(state: state, startedAt: since, usePoses: true)\n            .contentShape'), base, appr, prov, files)),
            ('wrong mapping', (ms.replace('case .clap: return "oopsy_pose_claps"', 'case .clap: return "oopsy_pose_sleepy"'), base, appr, prov, files))]


args = load()
FAILS = check(*args)
missed = [n for n, t in tampers(args) if not check(*t)]
FAILS += [f'tamper not caught: {m}' for m in missed]
if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    print(f'oopsy poses: {len(POSES)} poses, {len(tampers(args)) - len(missed)}/{len(tampers(args))} tampers caught, {len(FAILS)} fails')
    raise SystemExit(1 if FAILS else 0)

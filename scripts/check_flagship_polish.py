#!/usr/bin/env python3
"""Phase 2 of the ChatGPT per-game review (art/review/chatgpt_game_review/phase2_flagships.txt): the 15 flagship games get
a stronger feel and one clear "wow" beat, code-only with existing approved art and sounds.

art/handoff/phase2_flagships.json records each finished flagship: the commit that implemented it (must be on this
branch and must change that game's scene file), what changed, and its tests. Every art name a recorded scene loads
with PlayArt.sprite("...") must be bundled and owner-approved, and each recorded scene must branch on Reduce Motion.
The tracker shows the record. Tampers prove the rules fail when broken."""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)

FLAGSHIPS = ['ultimatePoopMachine', 'carWash', 'wonderMachine', 'dinoNursery', 'myLittleDragon', 'littleBakery', 'iceCreamFactory',
             'animalSpa', 'kineticSand', 'squishyMonsterLand', 'surpriseEggKingdom', 'alphabetVillage', 'themePark', 'trainJourney',
             'livingStorybooks']
SCENES = {r['route_id']: r['scene'] for r in json.load(open(R('art/handoff/route_audio_manifest.json')))['items']}


_KIT = open(R('PoopMachine/Wonderverse/Kit/PlayHelpers.swift'), encoding='utf-8').read()
_STEPS = _KIT[_KIT.index('class StepsGameScene'):]
KIT_SHOWCASE = 'showcase()' in _STEPS[_STEPS.index('case .allDone:'):_STEPS.index('case .ignored: return')]
KIT_CALM = 'guard !CalmMotion.enabled, let main = heroNode.childNode(withName: "main") else { return }' in _STEPS[_STEPS.index('func showcase()'):]


def scene_file(cls):
    for d, _, fs in os.walk(R('PoopMachine/Wonderverse')):
        for x in fs:
            p = os.path.join(d, x)
            if x.endswith('.swift') and re.search(r'\bclass ' + cls + r'\b', open(p, encoding='utf-8').read()): return os.path.relpath(p, ROOT)
    return None


def class_body(src, cls):
    i = src.find('class ' + cls); j = src.index('{', i); d = 0
    for k in range(j, len(src)):
        d += src[k] == '{'; d -= src[k] == '}'
        if d == 0: return src[j:k + 1]
    return src[j:]


def git(*a):
    return subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True)


def suite(record, approved, bundled, src_override=None, commit_files=None):
    bad = []
    need = lambda ok, why: ok or bad.append(why)
    for gid, rec in record.items():
        need(gid in FLAGSHIPS, f'{gid}: not one of the 15 flagships')
        cls = SCENES.get(gid); f = scene_file(cls) if cls else None
        if not f: bad.append(f'{gid}: scene not found'); continue
        sha = rec.get('commit', '')
        files = (commit_files or {}).get(sha)
        if files is None:
            ok = re.fullmatch(r'[0-9a-f]{7,40}', sha) and git('merge-base', '--is-ancestor', sha, 'HEAD').returncode == 0
            files = git('show', '--name-only', '--format=', sha).stdout.split() if ok else []
            need(ok, f'{gid}: commit {sha!r} is not on this branch')
        need(f in files, f'{gid}: commit {sha} does not change {f}')
        need(bool(rec.get('tests')) and bool(rec.get('what')), f'{gid}: record lacks what/tests')
        body = class_body((src_override or {}).get(f) or open(R(f), encoding='utf-8').read(), cls)
        kit = re.search(r'class ' + cls + r'\s*:\s*StepsGameScene', (src_override or {}).get(f) or open(R(f), encoding='utf-8').read())
        need('CalmMotion.enabled' in body or (kit and KIT_CALM), f'{gid}: ignores Reduce Motion')
        if kit: need(KIT_SHOWCASE and ('override var wowEffect' in body or 'override func showcase' in body or 'override var arrivalSquash' in body),
                     f'{gid}: a step-kit flagship must set its own wow (wowEffect / showcase / arrivalSquash)')
        if gid == 'alphabetVillage':                              # flowers are named in the logic, not the scene
            vb = open(R('PoopMachine/Wonderverse/Logic/VillageBloom.swift'), encoding='utf-8').read()
            m = re.search(r'static let flowers = \[([^\]]*)\]', vb)
            for art in re.findall(r'"(\w+)"', m.group(1) if m else ''):
                need(art in bundled and art in approved, f'{gid}: bloom flower {art} is not bundled and owner-approved')
            need(m is not None and 'VillageBloom.flower(for:' in body, f'{gid}: the street does not bloom with VillageBloom flowers')
        for art in set(re.findall(r'PlayArt\.sprite\("(\w+)"', body)):
            need(art in bundled and art in approved, f'{gid}: {art} is not bundled and owner-approved')
    return bad


if __name__ == '__main__':
    p = R('art/handoff/phase2_flagships.json')
    rec = json.load(open(p))['games'] if os.path.exists(p) else {}
    base = json.load(open(R('art/approved_baseline.json')))
    approved = {os.path.splitext(os.path.basename(x))[0] for x in base}
    bundled = {os.path.splitext(x)[0] for d, _, fs in os.walk(R('PoopMachine/Art')) for x in fs}
    bad = suite(rec, approved, bundled)
    T = {}
    if rec:
        g, r = next(iter(rec.items())); f = scene_file(SCENES[g]); src = open(R(f), encoding='utf-8').read()
        T['unknown commit'] = ({**rec, g: {**r, 'commit': 'deadbee'}}, approved, bundled)
        T['commit misses the scene'] = (rec, approved, bundled, None, {r['commit']: ['README.md']})
        T['ignores calm'] = (rec, approved, bundled, {f: src.replace('CalmMotion.enabled', 'false')})
        arts = re.findall(r'PlayArt\.sprite\("(\w+)"', class_body(src, SCENES[g]))
        if arts: T['unapproved art'] = (rec, approved - {arts[0]}, bundled)
        T['not a flagship'] = ({**rec, 'piano': r}, approved, bundled)
        if 'alphabetVillage' in rec: T['unapproved bloom flower'] = (rec, approved - {'obj_tulip'}, bundled)
    caught = {k: bool(suite(*v)) for k, v in T.items()}
    for b in bad: print('FAIL', b)
    missed = [k for k, v in caught.items() if not v]
    for k in missed: print('FAIL tamper not caught:', k)
    print(f'Flagship polish (phase 2): {len(rec)}/{len(FLAGSHIPS)} done ({", ".join(rec)}); tampers {sum(caught.values())}/{len(caught)}; {len(bad) + len(missed)} fails')
    sys.exit(1 if bad or missed else 0)

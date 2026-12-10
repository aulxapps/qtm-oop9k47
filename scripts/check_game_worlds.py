#!/usr/bin/env python3
"""Phase 1 of the ChatGPT per-game review (docs/CHATGPT_GAME_REVIEW.md, art/review/chatgpt_game_review/priorities.txt):
in the ten learning games that felt like the same picture quiz, every right answer must visibly change the game world.

Checks, from the sources (no build needed):
  - the shared kit (ChoiceGameScene) keeps a world layer behind the prompt, calls advanceWorld after every right answer
    (after celebrate), rebuilds it on rotation and starts a fresh world on a new trip;
  - each listed game overrides buildWorld AND advanceWorld, draws only bundled, owner-approved art (approved_baseline),
    and honours Reduce Motion (CalmMotion) in advanceWorld;
  - art/handoff/phase1_worlds.json records each finished game with its commit and tests (the tracker shows it).
Tampers prove each rule fails when broken."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()

PHASE1 = ['seedToFlower', 'weatherScientist', 'discoverUniverse', 'wildlifeDiscovery', 'oceanLab',
          'aroundTheWorld', 'whatHappensNext', 'feelingsVillage', 'bigSmallWorld', 'oppositesAdventure']


SCENES = {r['route_id']: r['scene'] for r in json.load(open(R('art/handoff/route_audio_manifest.json')))['items']}


def scene_of(gid, srcs):
    """The scene class for a route id (from the route audio manifest) and the file that defines it."""
    cls = SCENES.get(gid)
    for f, s in srcs.items():
        if cls and re.search(r'\bclass ' + cls + r'\b', s): return f, cls
    return None, None


def class_body(src, cls):
    i = src.find('class ' + cls); j = src.index('{', i); d = 0
    for k in range(j, len(src)):
        d += src[k] == '{'; d -= src[k] == '}'
        if d == 0: return src[j:k + 1]
    return src[j:]


def method(body, name):
    i = body.find('func ' + name + '(')
    if i < 0: return ''
    j = body.index('{', i); d = 0
    for k in range(j, len(body)):
        d += body[k] == '{'; d -= body[k] == '}'
        if d == 0: return body[j:k + 1]
    return ''


def suite(kit, srcs, approved, bundled, record):
    bad = []
    need = lambda ok, why: ok or bad.append(why)
    need('worldNode.zPosition = 3; addChild(worldNode)' in kit, 'kit: the world layer is not added behind the prompt')
    correct = kit[kit.find('case .correct:'):kit.find('case .tryAgain')]
    need('celebrate(k)' in correct and 'advanceWorld(worldNode, in: worldSides, to: worldSteps, of: roundsPerTrip)' in correct
         and correct.find('celebrate(k)') < correct.find('advanceWorld('), 'kit: a right answer does not advance the world (after celebrate)')
    need('if roundIndex == 0 && worldSteps > 0' in kit and 'worldSteps = 0' in kit, 'kit: a new trip does not start a fresh world')
    need('else if worldSize != size { layoutWorld() }' in kit, 'kit: the world is not rebuilt for a new window size')
    for gid in PHASE1:
        if gid not in record: continue
        f, cls = scene_of(gid, srcs)
        if not cls: bad.append(f'{gid}: scene not found'); continue
        body = class_body(srcs[f], cls)
        b, a = method(body, 'buildWorld'), method(body, 'advanceWorld')
        need('override func buildWorld(' in body and b, f'{gid}: no buildWorld')
        need('override func advanceWorld(' in body and a, f'{gid}: no advanceWorld (right answers change nothing)')
        need('CalmMotion.enabled' in a, f'{gid}: advanceWorld ignores Reduce Motion')
        for art in set(re.findall(r'PlayArt\.sprite\("(\w+)"', body)) | set(re.findall(r'PlayArt\.picture\("(\w+)"', body)):
            need(art in bundled, f'{gid}: world art {art} is not bundled')
            need(art in approved, f'{gid}: world art {art} is not owner-approved')
        for dyn in re.findall(r'PlayArt\.sprite\("(\w+)\\\(', body):
            pre = [a for a in bundled if a.startswith(dyn)]
            need(pre and all(a in approved for a in pre), f'{gid}: world art {dyn}* has unapproved files')
        rec = record[gid]
        need(re.fullmatch(r'[0-9a-f]{7,40}', rec.get('commit', '')) is not None and rec.get('tests'), f'{gid}: record lacks commit/tests')
    return bad


def load():
    srcs = {}
    for d, _, fs in os.walk(R('PoopMachine/Wonderverse')):
        for x in fs:
            if x.endswith('.swift'): p = os.path.join(d, x); srcs[os.path.relpath(p, ROOT)] = open(p, encoding='utf-8').read()
    base = json.load(open(R('art/approved_baseline.json')))
    approved = {os.path.splitext(os.path.basename(p))[0] for p in base}
    bundled = {os.path.splitext(x)[0] for d, _, fs in os.walk(R('PoopMachine/Art')) for x in fs}
    rec = json.load(open(R('art/handoff/phase1_worlds.json')))['games'] if os.path.exists(R('art/handoff/phase1_worlds.json')) else {}
    return read('PoopMachine/Wonderverse/Kit/PlayHelpers.swift'), srcs, approved, bundled, rec


if __name__ == '__main__':
    kit, srcs, approved, bundled, rec = load()
    bad = suite(kit, srcs, approved, bundled, rec)
    one = next(iter(rec), None)
    T = {'kit skips advance': (kit.replace('advanceWorld(worldNode, in: worldSides, to: worldSteps, of: roundsPerTrip)', ''), srcs, approved, bundled, rec),
         'kit never resets': (kit.replace('if roundIndex == 0 && worldSteps > 0', 'if false'), srcs, approved, bundled, rec),
         'kit ignores rotation': (kit.replace('else if worldSize != size { layoutWorld() }', ''), srcs, approved, bundled, rec)}
    if one:
        f, cls = scene_of(one, srcs)
        T['game drops advance'] = (kit, {**srcs, f: srcs[f].replace('override func advanceWorld(', 'func unusedWorld(')}, approved, bundled, rec)
        T['game ignores calm'] = (kit, {**srcs, f: srcs[f].replace('CalmMotion.enabled', 'false')}, approved, bundled, rec)
        art = sorted(set(re.findall(r'PlayArt\.sprite\("(\w+)"', class_body(srcs[f], cls))))[0]
        T['unapproved art'] = (kit, srcs, approved - {art}, bundled, rec)
        T['no record sha'] = (kit, srcs, approved, bundled, {**rec, one: {'commit': '', 'tests': []}})
    caught = {k: bool(suite(*v)) for k, v in T.items()}
    for b in bad: print('FAIL', b)
    missed = [k for k, v in caught.items() if not v]
    for k in missed: print('FAIL tamper not caught:', k)
    print(f'Game worlds (phase 1): {len(rec)}/{len(PHASE1)} games done ({", ".join(rec)}); tampers {sum(caught.values())}/{len(caught)}; {len(bad) + len(missed)} fails')
    sys.exit(1 if bad or missed else 0)

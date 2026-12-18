#!/usr/bin/env python3
"""Combines the parallel parts of a GitHub-hosted native verification (scripts/ui_shards.py) into ONE results file in
the single-job format that scripts/write_verification_record.py reads. Nothing counts as passed unless:
- every planned part reported results, all for the SAME commit, which is also this checkout's HEAD, all ui_scope=full;
- build passed in every part (each part compiled that commit), and the core part's checks passed as reported;
- ui_tests_<device> passed only if every UI part of that device passed AND, across those parts' xcresult data, every
  expected UI test class ran and both whole-catalogue tests are present (ui_shards.py cover);
- accessibility_audits / catalogue_tests_<device> are read from the xcresult data itself (audit_result.py), as in one job.
A missing part, a different commit or a failed part makes the affected checks 'failed' or 'missing' (never passed).
Usage: python3 scripts/merge_verification_parts.py <parts-dir> <out-results-file> <out-screenshots-dir>
<parts-dir> holds one folder per part (downloaded artifacts), each with oopsy_results.txt and xcresults/*-tests.json."""
import glob, json, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import ui_shards, audit_result


def read(path):
    return dict(l.rstrip('\n').split('=', 1) for l in open(path) if '=' in l)


def main(parts_dir, out_res, out_shots):
    plan = ui_shards.plan()
    head = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    found, problems = {}, []
    for f in glob.glob(os.path.join(parts_dir, '**', 'oopsy_results.txt'), recursive=True):
        r = read(f); found[r.get('part', '?')] = (r, os.path.dirname(f))
    for p in plan:
        if p not in found: problems.append(f'part {p} reported no results')
    commits = {r.get('commit') for r, _ in found.values()}
    same_commit = commits == {head} and bool(head)
    if not same_commit: problems.append(f'parts are not all for this commit {head}: {sorted(c or "?" for c in commits)}')
    scopes = {r.get('ui_scope') for r, _ in found.values()}
    core = found.get('core', ({}, None))[0]
    out = {'devices': core.get('devices', ''), 'ui_scope': 'full' if scopes == {'full'} and same_commit else 'mixed',
           'duo_availability': core.get('duo_availability', 'missing'), 'xcode': core.get('xcode', ''), 'part': 'merged',
           'commit': head}
    every = all(p in found for p in plan)
    out['build'] = 'passed' if every and same_commit and all(found[p][0].get('build') == 'passed' for p in plan) else 'failed'
    for k in ('release_internal_build', 'unit_tests', 'storekit_fixture_tests', 'release_smoke_iphone', 'release_smoke_ipad',
              'ui_tests_iphone_duo'):
        out[k] = core.get(k, 'missing') if same_commit else 'failed'
    merged = {}
    for dev in ('iphone', 'ipad'):
        dparts = [p for p in plan if p.startswith(dev + '-')]
        jsons = [j for p in dparts if p in found for j in glob.glob(os.path.join(found[p][1], 'xcresults', f'ui-{p}-tests.json'))]
        bundle = os.path.join(os.path.dirname(os.path.abspath(out_res)), f'ui-{dev}-merged-tests.json')
        json.dump({'parts': [json.load(open(j)) for j in jsons]}, open(bundle, 'w'))
        merged[dev] = bundle
        parts_ok = all(p in found and found[p][0].get(f'ui_part_{p}') == 'passed' for p in dparts)
        cover_ok = ui_shards.main(['cover', dev] + jsons) == 0 if jsons else False
        out[f'ui_tests_{dev}'] = 'passed' if parts_ok and cover_ok and same_commit else 'failed'
        for p in dparts:
            if p in found and found[p][0].get(f'ui_part_{p}') != 'passed':
                problems.append(f'{p}: {found[p][0].get(f"ui_part_{p}", "missing")}')
        need = ','.join(sorted(audit_result.CATALOGUE))
        out[f'catalogue_tests_{dev}'] = 'passed' if same_commit and audit_result.main(['--need', need, bundle]) == 0 else 'failed'
    out['accessibility_audits'] = 'passed' if same_commit and audit_result.main([merged['iphone'], merged['ipad']]) == 0 else 'failed'
    os.makedirs(out_shots, exist_ok=True)
    for p, (_, d) in found.items():
        src = os.path.join(d, 'screenshots')
        if os.path.isdir(src): shutil.copytree(src, os.path.join(out_shots, p), dirs_exist_ok=True)
    with open(out_res, 'w') as f:
        for k, v in out.items(): f.write(f'{k}={v}\n')
    print('\n'.join(f'{k}={v}' for k, v in out.items()))
    for x in problems: print('PROBLEM:', x)
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 4: print(__doc__); sys.exit(2)
    sys.exit(main(*sys.argv[1:]))

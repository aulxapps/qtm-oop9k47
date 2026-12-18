#!/usr/bin/env python3
"""Print what XCTest was doing just before each failed or timed-out test, from the full logs in logs/*.log.
The console only shows result lines; this shows the last activity lines ("t = …s Tap …", "Wait for … to idle",
"Find the …") and the failure messages of each failing test so a hang or assertion can be diagnosed from the CI log.
Usage: python3 scripts/print_test_context.py [logs-dir] [lines-per-test]"""
import glob, os, re, sys
d = sys.argv[1] if len(sys.argv) > 1 else 'logs'; n = int(sys.argv[2]) if len(sys.argv) > 2 else 25
start = re.compile(r"^Test Case '-\[(\S+) (\S+)\]' started")
end = re.compile(r"^Test Case '-\[(\S+) (\S+)\]' (failed|passed|skipped)|exceeded execution time allowance")
for path in sorted(glob.glob(os.path.join(d, '*.log'))):
    cur, buf = None, []
    for line in open(path, errors='replace'):
        line = line.rstrip('\n')
        m = start.match(line)
        if m: cur, buf = f'{m.group(1)}.{m.group(2)}', []; continue
        if cur is None: continue
        buf.append(line)
        if end.search(line):
            if 'passed' in line and 'exceeded' not in line or 'skipped' in line: cur = None; continue
            keep = [l for l in buf if re.search(r'\bt = |error:|XCT|idle|Unable|Failed|failed|ACCESSIBILITY AUDIT', l)]
            print(f'\n===== {os.path.basename(path)} :: {cur}'); print('\n'.join(x[:240] for x in keep[-n:]))
            if 'exceeded' not in line: cur = None

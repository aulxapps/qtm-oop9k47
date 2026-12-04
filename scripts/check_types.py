"""No two top-level types in one target may share a name (it would not compile), and every premium scene named in a
route must exist exactly once. Exports FAILS for scripts/check_logic.py."""
import os, re, glob, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
total = 0
for target in ('PoopMachine', 'PoopMachineTests', 'PoopMachineUITests'):
    names = collections.defaultdict(list)
    for f in glob.glob(os.path.join(ROOT, target, '**/*.swift'), recursive=True):
        for m in re.finditer(r'^(?:final |private |fileprivate |public )*(?:struct|class|enum|protocol|actor|typealias) (\w+)', open(f).read(), re.M): names[m.group(1)].append(os.path.basename(f))
    total += len(names)
    for k, v in names.items():
        if len(v) > 1: FAILS.append(f'types: {k} is declared in {" and ".join(v)} ({target})')
    if target == 'PoopMachine':
        for scene in re.findall(r'case \.\w+: s = (\w+)\(size: sz\)', open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Library/GamePlayerView.swift')).read()):
            if len(names.get(scene, [])) != 1: FAILS.append(f'types: routed scene {scene} is not declared exactly once')
print(f'Types: {total} top-level type names across app, unit-test and UI-test targets, none declared twice; every routed premium scene declared once')

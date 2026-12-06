#!/usr/bin/env python3
"""Offline Swift sanity checks for a branch that can't be compiled here (no Mac, no swiftc).

1. Syntax: every .swift file parses with tree-sitter-swift (skipped, not failed, when the
   parser isn't installed: `pip install tree-sitter tree-sitter-swift`).
2. Static members: every `ProjectType.member` reference names a member that type (or one of
   its extensions) declares. Only types declared in this repo with enum/struct/class are
   checked, so system types (Color, UIFont, …) never raise false alarms.
3. Labels: every `ProjectType.staticFunc(…)` / `ProjectType.shared.method(…)` call uses
   argument labels one of that function's declarations accepts (defaults may be skipped,
   a trailing closure may stand in for the last parameter).

It is a heuristic guard, not a compiler: it catches the slips a first native build would
otherwise spend a whole round trip on. Exit 1 on any finding.
"""
import collections
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
FILES = sorted(glob.glob('PoopMachine/**/*.swift', recursive=True)
               + glob.glob('PoopMachineTests/**/*.swift', recursive=True)
               + glob.glob('PoopMachineUITests/**/*.swift', recursive=True))
RAW = {f: open(f, encoding='utf-8').read() for f in FILES}
problems = []


def strip(s):
    s = re.sub(r'//[^\n]*', '', s)
    return re.sub(r'"(?:\\.|[^"\\\n])*"', '""', s)


SRC = {f: strip(s) for f, s in RAW.items()}
line_of = lambda s, i: s[:i].count('\n') + 1

# ---------- 1. syntax ----------
try:
    import tree_sitter_swift as tss
    from tree_sitter import Language, Parser
    parser = Parser(Language(tss.language()))

    def errors(n, out):
        if n.type == 'ERROR' or n.is_missing:
            out.append(n)
        elif n.has_error:
            for c in n.children:
                errors(c, out)

    for f, s in RAW.items():
        tree = parser.parse(s.encode())
        if tree.root_node.has_error:
            found = []
            errors(tree.root_node, found)
            for n in found[:3]:
                problems.append(f'{f}:{n.start_point[0] + 1}: syntax error near {s.encode()[n.start_byte:n.start_byte + 40]!r}')
    syntax = 'parsed'
except ImportError:
    syntax = 'SKIPPED (tree-sitter-swift not installed)'

# ---------- 2. members ----------
DECL = re.compile(r'\b(enum|struct|class|extension|actor)\s+([A-Z]\w*)[^{]*\{')
members = collections.defaultdict(set)
owned = set()            # types this repo declares (not just extends)
bodies = []
for f, s in SRC.items():
    for m in DECL.finditer(s):
        kind, name = m.groups()
        if kind != 'extension':
            owned.add(name)
        i = m.end(); d = 1; j = i
        while d and j < len(s):
            d += s[j] == '{'; d -= s[j] == '}'; j += 1
        body = s[i:j]
        bodies.append((name, body))
        top, d = [], 0
        for ch in body:
            if ch == '{': d += 1
            elif ch == '}': d -= 1
            elif d == 0: top.append(ch)
        top = ''.join(top)
        for mm in re.finditer(r'\b(?:func|var|let|case|typealias|enum|struct|class|init)\s+`?(\w+)', top):
            members[name].add(mm.group(1))
        for mm in re.finditer(r'\bcase\s+([^\n]+)', top):
            for part in mm.group(1).split(','):
                n = re.match(r'\s*`?(\w+)', part)
                if n: members[name].add(n.group(1))
        for mm in re.finditer(r'(?:^|[,(\s])(\w+)\s*(?:=|:)', top):
            members[name].add(mm.group(1))
        for mm in re.finditer(r'\bfunc\s+(\w+)', body):
            members[name].add(mm.group(1))
BUILTIN = {'self', 'shared', 'init', 'allCases', 'rawValue', 'Type', 'Element', 'ID'}
for f, s in SRC.items():
    for m in re.finditer(r'(?<![\w.])([A-Z]\w*)\.(\w+)', s):
        t, k = m.groups()
        if t in owned and k not in BUILTIN and k not in members[t]:
            problems.append(f'{f}:{line_of(s, m.start())}: {t}.{k} is not declared on {t}')


# ---------- 3. labels ----------
def args(s, i):
    d = 0; j = i; parts = []; cur = ''
    while j < len(s):
        c = s[j]
        if c in '([{': d += 1
        if c in ')]}': d -= 1
        if d == 0:
            parts.append(cur); return parts
        if c == ',' and d == 1:
            parts.append(cur); cur = ''
        elif not (d == 1 and c == '('):
            cur += c
        j += 1
    return parts


sigs = collections.defaultdict(list)
for t, body in bodies:
    for fm in re.finditer(r'\b(static\s+|class\s+)?func\s+(\w+)\s*(?:<[^>]*>)?\s*\(', body):
        lab = []
        for p in args(body, fm.end() - 1):
            p = p.strip()
            if not p: continue
            head = p.split(':')[0].split()
            ext = head[0] if head else ''
            rest = p.split(':', 1)[1] if ':' in p else ''
            lab.append((None if ext == '_' else ext, '=' in rest, '->' in rest or '@escaping' in rest))
        sigs[(t, fm.group(2), bool(fm.group(1)))].append(lab)


def accepts(sig, got):
    k = 0
    for ext, default, _ in sig:
        if k < len(got) and got[k] == ext: k += 1
        elif default: continue
        else: return False
    return k == len(got)


calls = 0
for f, s in SRC.items():
    for pattern, static in ((r'(?<![\w.])([A-Z]\w*)\.(\w+)\s*\(', True), (r'(?<![\w.])([A-Z]\w*)\.shared\.(\w+)\s*\(', False)):
        for m in re.finditer(pattern, s):
            key = (m.group(1), m.group(2), static)
            if key not in sigs: continue
            calls += 1
            got = []
            for p in args(s, m.end() - 1):
                p = p.strip()
                if not p: continue
                lm = re.match(r'(\w+)\s*:(?!:)', p)
                got.append(lm.group(1) if lm else None)   # `cond ? a : b` never starts with `word:`
            if not any(accepts(sg, got) or (sg and sg[-1][2] and accepts(sg[:-1], got)) for sg in sigs[key]):
                problems.append(f'{f}:{line_of(s, m.start())}: {key[0]}.{key[1]}({", ".join(str(g) for g in got)}) matches no declaration')

for p in problems:
    print(p)
print(f'{len(FILES)} Swift files; syntax {syntax}; {len(owned)} project types checked for members; '
      f'{calls} calls checked for labels; {len(problems)} problem(s)')
sys.exit(1 if problems else 0)

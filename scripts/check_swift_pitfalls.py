#!/usr/bin/env python3
"""Portable Swift checks that catch real compile errors without Xcode (exports FAILS for check_logic.py):
- syntax: every .swift file parses (tree-sitter Swift grammar; skipped with a note if the parser is not installed);
- `await` inside an XCTest autoclosure (XCTUnwrap/XCTAssert*(… await …)) — "async call in an autoclosure" error;
- SwiftUI/Foundation names that collide with newer SDK API above our iOS 17 target (`Color.mix(with:by:)` is iOS 18);
- a test that indexes an empty static list (crash at run time);
- the same attribute written twice in a row on one declaration (`@discardableResult` twice: "duplicate attribute").
Usage: python3 scripts/check_swift_pitfalls.py"""
import os, re, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS, NOTES = [], []
files = {os.path.relpath(f, ROOT): open(f, encoding='utf-8').read() for f in glob.glob(os.path.join(ROOT, 'Poop*/**/*.swift'), recursive=True)}
for f, s in files.items():
    for i, line in enumerate(s.splitlines(), 1):
        line = re.sub(r'//.*', '', line)
        if re.search(r'XCT(Unwrap|Assert\w*)\([^)]*\bawait\b', line): FAILS.append(f'swift: {f}:{i}: await inside an XCTest autoclosure (assign to a local first)')
        if re.search(r'\.mix\(with:', line) or re.search(r'func mix\(with', line): FAILS.append(f'swift: {f}:{i}: Color.mix(with:) is iOS 18 SwiftUI API; use blend(with:by:)')
        if re.search(r'Self\.planned\[0\]', line): FAILS.append(f'swift: {f}:{i}: indexes a list that may be empty')
    lines = s.splitlines()
    for i in range(1, len(lines)):
        a, b = lines[i - 1].strip(), lines[i].strip()
        if a == b and re.fullmatch(r'@\w+(\(.*\))?', a): FAILS.append(f'swift: {f}:{i + 1}: duplicate attribute {a}')
def _swift_parser():
    """A tree-sitter Swift parser from whichever package/API version is installed, or None (Codemagic build 6b15611a:
    the latest tree-sitter-language-pack dropped get_parser, and an AttributeError there stopped the whole preflight)."""
    try:
        import tree_sitter_language_pack as T
        if hasattr(T, 'get_parser'): return T.get_parser('swift')
        if hasattr(T, 'get_language'):
            from tree_sitter import Parser
            return Parser(T.get_language('swift'))
    except Exception:
        pass
    try:
        import tree_sitter_swift as TS
        from tree_sitter import Language, Parser
        return Parser(Language(TS.language()))
    except Exception:
        return None
try:
    parser = _swift_parser()
    if parser is None: raise ImportError
    bad = 0
    for f, s in files.items():
        tree = parser.parse(s.encode()); st = [tree.root_node]
        while st:
            n = st.pop()
            if n.type == 'ERROR' or n.is_missing:
                FAILS.append(f'swift: {f}:{n.start_point[0] + 1}: syntax error near {s.encode()[n.start_byte:n.end_byte][:40]!r}'); bad += 1; break
            st.extend(n.children)
    NOTES.append(f'{len(files)} files parsed, {bad} with syntax errors')
except ImportError:
    NOTES.append('syntax parse skipped (pip install tree-sitter tree-sitter-language-pack)')
if __name__ == '__main__':
    for x in FAILS: print('FAIL', x)
    print('Swift pitfalls:', len(FAILS), 'fails;', '; '.join(NOTES))

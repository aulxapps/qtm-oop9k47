"""Registers a built premium game everywhere it must appear (developer-only):
  python3 scripts/register_game.py <id> <world> <SceneClass> <hero> <asset:kind> [...]
Enum case, catalogue entry, route, UI-by-id lists, art manifest, and the counts + extras in scripts/check_logic.py
(expects scripts/check_<id>.py to be named by --check <file>)."""
import sys, re, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[1:]; chk = None
if '--check' in args: i = args.index('--check'); chk = args[i + 1]; del args[i:i + 2]
gid, world, scene, hero, *assets = args
def edit(rel, fn):
    p = os.path.join(ROOT, rel); s = open(p).read(); n = fn(s); assert n != s, f'{rel}: nothing changed'; open(p, 'w').write(n)
title = re.search(rf'\.init\(id: "{gid}", title: "([^"]+)", world: \.{world}\)', open(os.path.join(ROOT, 'PoopMachine/Wonderverse/ApprovedCatalogue.swift')).read()).group(1)
def cat(s):
    assert f'id: "{gid}"' not in s
    lines = s.split('\n'); k = next(i for i, l in enumerate(lines) if l.startswith('    case alphabetVillage,' if world == 'learn' else '    case carWash,')); lines[k] += f', {gid}'
    last = max(i for i, l in enumerate(lines) if f'world: .{world}, kind: .premium(' in l)
    lines.insert(last + 1, f'        .init(id: "{gid}", title: "{title}", spokenName: "{title}!", world: .{world}, kind: .premium(.{gid}), hero: "{hero}", inDevelopment: true),')
    return '\n'.join(lines)
edit('PoopMachine/Wonderverse/GameCatalog.swift', cat)
def route(s):
    lines = s.split('\n'); last = max(i for i, l in enumerate(lines) if re.search(r'case \.\w+: s = \w+Scene\(size: sz\)', l))
    lines.insert(last + 1, f'            case .{gid}: s = {scene}(size: sz)'); return '\n'.join(lines)
edit('PoopMachine/Wonderverse/Library/GamePlayerView.swift', route)
def ui(s):
    tup = f'("{gid}", "{world}")'; a, b = s.split('static let planned'); assert tup in b and tup not in a
    b = b.replace(tup + ', ', '', 1) if tup + ', ' in b else b.replace(tup + ',', '', 1)
    lines = a.split('\n'); start = next(i for i, l in enumerate(lines) if 'static let builtPremium' in l)
    k = next(i for i in range(start, len(lines)) if lines[i].strip() == ']'); lines[k - 1] += f' {tup},'
    return '\n'.join(lines) + 'static let planned' + b
edit('PoopMachineUITests/CatalogueByIDUITests.swift', ui)
p = os.path.join(ROOT, 'art/manifest.json'); raw = open(p).read(); m = json.loads(raw); g = m['games'][gid]; g.pop('status', None)
g['assets'] = [a.split(':') for a in assets]; open(p, 'w').write(json.dumps(m, indent=1, ensure_ascii=False) + ('\n' if raw.endswith('\n') else ''))
def logic(s):
    bump = lambda mo: str(int(mo.group(0)) + 1)
    s = re.sub(r"(?<=inDevelopment: true'\) == )\d+", bump, s); s = re.sub(r"(?<='all )\d+(?= premium games still)", bump, s); s = re.sub(r"(?<=no emoji labels; )\d+", bump, s)
    s = re.sub(rf"(?<=len\(dev\['{world}'\]\) == )\d+", bump, s)
    s = re.sub(r"\d+(?= \+ \d+ premium games'\))" if world == 'learn' else r"(?<= \+ )\d+(?= premium games'\))", bump, s)
    if chk: s = s.replace("'scripts/inventory.py', ", f"'scripts/{chk}', 'scripts/inventory.py', ", 1)
    return s
edit('scripts/check_logic.py', logic)
print(f'registered {gid} ({title}, {world}) → {scene}, {len(assets)} art files')

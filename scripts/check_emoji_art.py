"""Emoji drawn by games use owner-approved OOPSY art (PoopMachine/Engine/EmojiArt.swift); exports FAILS for check_logic.py.

Checks: every mapped file is bundled and listed (hash-locked) in art/approved_baseline.json; the two hooks are wired
(GraphicsContext.emoji before CartoonKit, FXTexture.cartoon before its drawn fallback); 💩 and 💨 are never mapped and the
welcome screen / Home / library covers draw no mapped emoji through a hooked path (approved homepage unchanged); every
REUSE row of art/handoff/priority_asset_manifest.csv is wired. Tampers that must fail: 💩 mapped, an unapproved file
mapped, a hook removed, a covers path routed through the hook."""
import csv
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)
FAILS = []


def table(src):
    return {''.join(chr(int(h, 16)) for h in re.findall(r'\\u\{([0-9A-F]+)\}', k)): v for k, v in re.findall(r'^\s*"((?:\\u\{[0-9A-F]+\})+)": "(\w+)",', src, re.M)}


def suite(art, draw, kit, library, welcome, balloon=None, games=None):
    bad = []
    def need(c, m):
        if not c: bad.append(m)
    t = table(art)
    base = json.load(open(R('art/approved_baseline.json')))
    by_name = {os.path.splitext(os.path.basename(p))[0]: p for p in base}
    need(len(t) >= 80, f'only {len(t)} emoji mapped')
    need(not [k for k in t if '\ufe0f' in k], 'a key keeps U+FE0F, which name(for:) strips before lookup, so it can never match')
    for e, n in t.items():
        p = by_name.get(n)
        need(p is not None, f'{e} -> {n}: not an owner-approved file')
        if p: need(os.path.exists(R(p)) and hashlib.sha256(open(R(p), 'rb').read()).hexdigest() == base[p], f'{e} -> {n}: bundled file differs from its approved hash')
    for e in ('💩', '💨'): need(e not in t, f'{e} must never be mapped (approved welcome screen / Home)')
    need('        if EmojiArt.draw(s, in: c, size: size) { return }' in draw and draw.index('EmojiArt.draw(s') < draw.index('if Cartoon.draw(s, in: c, size: size) { return }'),
         'GraphicsContext.emoji does not use the approved art first')
    need('if let n = EmojiArt.name(for: key), let t = ArtLoader.texture(n) { return t }' in kit, 'FXTexture.cartoon does not use the approved art')
    need('if !Cartoon.draw(e.hero, in: c, size: sz.width * 0.9) {' in library and 'EmojiArt' not in library and '.emoji(' not in library, 'library covers would change')
    used = set(re.findall(r'\.emoji\("([^"]+)"\)', welcome))
    need(not ({e.replace('\ufe0f', '') for e in used} & set(t)), f'welcome screen draws mapped emoji {used & set(t)}')
    rows = [r for r in csv.DictReader(open(R('art/handoff/priority_asset_manifest.csv'))) if r['action'].startswith('REUSE approved ') or r['action'].startswith('WIRED')]
    balloon_puff = '💨\u200d' in t and 'static let balloonPuff = "\\u{1F4A8}\\u{200D}"' in art and balloon is not None and '.emoji(EmojiArt.balloonPuff)' in balloon and '.emoji("💨")' not in balloon
    unwired = [r['replaces_emoji'] for r in rows if r['replaces_emoji'].replace('\ufe0f', '') not in t and r['replaces_emoji'] not in ('💩',)
               and not (r['replaces_emoji'] == '💨' and balloon_puff)]
    need(not unwired, f'reusable emoji not wired: {unwired}')
    need(balloon_puff, 'the balloon puff trail does not draw EmojiArt.balloonPuff (approved puff art)')
    need('💩\u200d' in t and 'static let poo = "\\u{1F4A9}\\u{200D}"' in art, 'the games\' poop key (EmojiArt.poo -> approved plain poop) is missing')
    for f, src in (games or {}).items():
        need('"💩"' not in src, f'{f} still draws a plain 💩 instead of EmojiArt.poo')
    return bad, t


SRC = [open(R(p), encoding='utf-8').read() for p in ('PoopMachine/Engine/EmojiArt.swift', 'PoopMachine/Engine/DrawingKit.swift',
                                                    'PoopMachine/Wonderverse/Kit/WonderKit.swift', 'PoopMachine/Wonderverse/Library/LibraryView.swift',
                                                    'PoopMachine/Feed/WelcomeView.swift', 'PoopMachine/Games/BalloonGame.swift')]
bad, T = suite(*SRC, games={f: open(R(f), encoding='utf-8').read() for f in ['PoopMachine/Games/' + g + '.swift' for g in 'PianoGame FlushGame PeekabooGame BalloonGame SpinningWheelGame BathGame LearningGames SpaceZoomGame'.split()] + ['PoopMachine/Engine/ProceduralGameEngine.swift']})
FAILS += ['emoji art: ' + b for b in bad]
art, draw, kit, lib, wel, bal = SRC
GAMES = {f: open(R(f), encoding='utf-8').read() for f in ['PoopMachine/Games/' + g + '.swift' for g in
         'PianoGame FlushGame PeekabooGame BalloonGame SpinningWheelGame BathGame LearningGames SpaceZoomGame'.split()] + ['PoopMachine/Engine/ProceduralGameEngine.swift']}
TAMP = {
    'poo mapped': (art.replace('    ]\n\n    /// Approved file name', '        "\\u{1F4A9}": "obj_apple",\n    ]\n\n    /// Approved file name'), draw, kit, lib, wel, bal),
    'dash mapped everywhere': (art.replace('"\\u{1F4A8}\\u{200D}": "obj_puff",', '"\\u{1F4A8}": "obj_puff",'), draw, kit, lib, wel, bal),
    'key keeps FE0F': (art.replace('"\\u{261D}":', '"\\u{261D}\\u{FE0F}":'), draw, kit, lib, wel, bal),
    'balloon draws plain dash': (art, draw, kit, lib, wel, bal.replace('.emoji(EmojiArt.balloonPuff)', '.emoji("💨")')),
    'unapproved file': (art.replace('"obj_apple",', '"oopsy_home_plate",', 1), draw, kit, lib, wel, bal),
    'context hook removed': (art, draw.replace('        if EmojiArt.draw(s, in: c, size: size) { return }', ''), kit, lib, wel, bal),
    'texture hook removed': (art, draw, kit.replace('if let n = EmojiArt.name(for: key), let t = ArtLoader.texture(n) { return t }', ''), lib, wel, bal),
    'covers routed through the hook': (art, draw, kit, lib.replace('if !Cartoon.draw(e.hero', 'if !EmojiArt.draw(e.hero, in: c, size: sz.width * 0.9), !Cartoon.draw(e.hero'), wel, bal),
}
TAMP['game draws plain poo'] = (art, draw, kit, lib, wel, bal, {**GAMES, 'PoopMachine/Games/BathGame.swift': GAMES['PoopMachine/Games/BathGame.swift'].replace('EmojiArt.poo]', '"💩"]')})
TAMP['poo key removed'] = (art.replace('"\\u{1F4A9}\\u{200D}": "obj_poop",', ''), draw, kit, lib, wel, bal, GAMES)
caught = {k: bool(suite(*(v if len(v) == 7 else (*v, GAMES)))[0]) for k, v in TAMP.items()}
for k, v in caught.items():
    if not v: FAILS.append(f'emoji art: tamper not caught: {k}')
print(f'Emoji art: {len(T)} emoji drawn with owner-approved OOPSY files (hash-checked) through GraphicsContext.emoji and FXTexture.cartoon; '
      f'💩/💨, welcome screen, Home and library covers unchanged; tampers caught {sum(caught.values())}/{len(caught)}; {len(FAILS)} fails')
if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    raise SystemExit(1 if FAILS else 0)

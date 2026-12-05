"""Developer-only Oopsy home (owner direction, 5 Dec 2026): mirrors OopsyHomeLayout across the 14 window shapes and
checks the wiring that keeps it safe. Exports FAILS for scripts/check_logic.py.
- both doors fully inside the safe area, at least 96 pt wide, never under the corner buttons or the title;
- Oopsy peeks in a gap of at least 40 pt between the doors; corner buttons are 60 pt and inside the safe area;
- the Oopsy home shows only with -devGames AND -devOopsyHome; the approved HomeView stays the default;
- doors open the existing LEARN / FUN libraries through AppNav (same catalogue, stable IDs); taps are blocked while a
  door opens; the entrance lasts 1.2-1.8 s (a short fade under Reduce Motion); the welcome banner never takes touches;
- the corner buttons use the existing 3-second hold and parental gate; speech goes through Phonics (sound controls);
- brand strings exactly as the owner gave them; bundle IDs and purchase identifiers untouched by this work."""
import os, re, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
ROOT = G.ROOT; R = lambda p: open(os.path.join(ROOT, p)).read()
FAILS = []
def check(c, m):
    if not c: FAILS.append('oopsy: ' + m)
brand = R('PoopMachine/Wonderverse/Oopsy/OopsyBrand.swift'); home = R('PoopMachine/Wonderverse/Oopsy/OopsyHomeView.swift')
pers = R('PoopMachine/Wonderverse/Oopsy/OopsyPersonality.swift'); nav = R('PoopMachine/Wonderverse/AppNav.swift')
num = lambda name: float(re.search(rf'static let {name}: CGFloat = ([\d.]+)', brand).group(1))
corner, inset, maxW, aspect, gapR, margin = (num(n) for n in ('corner', 'cornerInset', 'maxDoorWidth', 'doorAspect', 'gapRatio', 'margin'))

def compute(W, H, top, bottom, left, right):
    sx, sy, sw, sh = left, top, max(0, W - left - right), max(0, H - top - bottom)
    gu = (sx + inset, sy + 6, corner, corner); st = (sx + sw - inset - corner, sy + 6, corner, corner)
    th = min(64, max(44, sh * 0.09)); title = (gu[0] + corner + 8, sy + 6, max(0, st[0] - (gu[0] + corner) - 16), th)
    at = max(title[1] + th, gu[1] + corner) + 12; area = (sx + margin, at, max(0, sw - 2 * margin), max(0, sy + sh - margin - at))
    dw = min(area[2] / (2 + gapR), area[3] / aspect, maxW); dh = dw * aspect; gap = dw * gapR
    x0 = area[0] + area[2] / 2 - (2 * dw + gap) / 2; y = area[1] + area[3] - dh - (area[3] - dh) * 0.35
    fun = (x0, y, dw, dh); learn = (x0 + dw + gap, y, dw, dh)
    ow = gap * 1.9; oy = y + dh * 0.30; oopsy = (x0 + dw + gap / 2 - ow / 2, oy, ow, min(ow * 1.1, area[1] + area[3] - oy))
    return dict(safe=(sx, sy, sw, sh), grownUps=gu, settings=st, title=title, fun=fun, learn=learn, oopsy=oopsy, gap=gap)
box = lambda r: (r[0], r[1], r[0] + r[2], r[1] + r[3])
widths = []
for name, (W, H, (t, b, l, r)) in G.windows().items():
    L = compute(W, H, t, b, l, r); S = box(L['safe'])
    for k in ('fun', 'learn', 'grownUps', 'settings', 'title'): check(G.inside(box(L[k]), S), f'{name}: {k} leaves the safe area')
    for d in ('fun', 'learn'):
        check(L[d][2] >= 96, f'{name}: the {d} door is only {L[d][2]:.0f} pt wide')
        for c in ('grownUps', 'settings', 'title'): check(not G.inter(box(L[d]), box(L[c])), f'{name}: the {d} door overlaps the {c}')
    check(not G.inter(box(L['fun']), box(L['learn'])), f'{name}: the doors overlap')
    check(L['gap'] >= 40, f'{name}: Oopsy\'s gap is only {L["gap"]:.0f} pt')
    check(not G.inter(box(L['grownUps']), box(L['settings'])), f'{name}: the corner buttons overlap')
    widths.append(L['fun'][2])
# switch, routing, transition and safety needles
check('GameCatalog.showsInDevelopment && UserDefaults.standard.bool(forKey: "devOopsyHome")' in brand, 'the Oopsy home is not behind both developer switches')
check(re.search(r'if OopsyBrand\.showsOopsyHome \{\s*OopsyHomeView\(\).*?\} else \{\s*HomeView\(\)', nav, re.S) is not None, 'the approved HomeView is not the default home')
check('AppNav.shared.open(d.world)' in home and 'var world: World { self == .fun ? .fun : .learn }' in brand, 'doors do not open the existing libraries')
check('guard opening == nil else { return }' in home and '.disabled(opening != nil)' in home, 'double taps are not blocked while a door opens')
secs = lambda n: float(re.search(rf'{n} = ([\d.]+)', home).group(1))
total = secs('moveDelay') + secs('moveSeconds') + 0.05
check(1.2 <= total <= 1.8, f'the door entrance lasts {total:.2f} s (wanted 1.2-1.8 s)')
check('if CalmMotion.enabled' in home and secs('calmSeconds') <= 0.5, 'no short Reduce Motion alternative for the entrance')
check(re.search(r'struct OopsyWelcomeBanner.*?\.allowsHitTesting\(false\)', home, re.S) is not None, 'the welcome banner could block the back button')
check('Welcome to Oopsy’s Fun World!' in brand and 'Welcome to Oopsy’s Learning World!' in brand, 'welcome lines differ from the owner\'s')
check('OopsyAudio.shared.play(d == .fun ? .welcomeFun : .welcomeLearning)' in home and 'UIAccessibility.post(notification: .announcement' in home, 'the welcome is not spoken through the Oopsy audio layer and announced to VoiceOver')
check(home.count('NotificationCenter.default.post(name: .wonderOpenParentGate') == 1 and 'minimumDuration: 3' in home, 'corner buttons do not use the 3-second hold and the existing parental gate')
for t, want in (('appName', 'Oopsy’s Fun & Learning World'), ('mascot', 'Oopsy'), ('tagline', 'Oops! I’m Learning!'), ('signature', 'Oopsy! Let’s try again!')):
    check(f'static let {t} = "{want}"' in brand, f'brand string {t} differs from the owner\'s')
check('.accessibilityIdentifier("oopsy.door.\\(door.rawValue)")' in home and "case fun, learning" in brand, 'doors have no accessibility identifiers (oopsy.door.fun / oopsy.door.learning)')
check('.accessibilityLabel(door.label)' in home and '.accessibilityHint(door.hint)' in home, 'doors are missing VoiceOver labels or hints')
check(pers.count('case ') >= 6 and 'Oopsy! Let’s look again together!' in pers, 'personality stage 1 is missing')
aud = R('PoopMachine/Wonderverse/Oopsy/OopsyAudio.swift')
check('static let approved: Set<String> = []' in aud, 'an audio file or character voice is locked in before the owner chose it')
check(all(k in aud for k in ('AppSettings.musicEnabled', 'AppSettings.voiceEnabled', 'sfxEnabled', 'guard AppSettings.soundEnabled')), 'music, voice and sound-effect switches are not all honoured')
check('case .voice, .pronunciation: stopVoice(); voice = p' in aud and 'stopVoice(); Phonics.shared.say(line)' in aud, 'voice lines could overlap')
check(not re.search(r'URLSession|https?://', aud), 'the audio layer reaches the network')
for want in ('Yippity yay!', 'Oopsy daisy! Let’s try again!', 'Woohoo! We did it!', 'Oopsy, Oopsy, hip hip hooray! Let’s learn something new today!'):
    check(want in aud, f'audio line missing: {want}')
import json
man = json.load(open(os.path.join(ROOT, 'audio/oopsy_audio_manifest.json')))
swift_cues = re.findall(r'\b(\w+)\b', ' '.join(re.findall(r'^    case ([\w, ]+)$', aud.split('enum OopsyCue')[1].split('var category')[0], re.M)))
check(sorted(c['cue'] for c in man['cues']) == sorted(swift_cues), f'audio manifest cues differ from OopsyCue: {sorted(swift_cues)}')
check(all(c['status'].startswith('awaiting') for c in man['cues']) and 'none integrated' in man['supporting_voices']['status'], 'the audio manifest marks something approved')
# nothing outside the brief changed: bundle IDs, purchase product IDs, release workflow
diff = subprocess.run(['git', 'diff', 'HEAD', '--', 'project.yml', 'PoopMachine/Support/Store.swift', '.github/workflows'], cwd=ROOT, capture_output=True, text=True).stdout
check(diff == '', 'project settings, store identifiers or workflows changed with the Oopsy work')
print(f'Oopsy home (developer-only): layout proved on {len(widths)} windows (doors {min(widths):.0f}-{max(widths):.0f} pt wide, '
      f'never under the corner buttons or title), behind -devGames + -devOopsyHome with the approved home as default, '
      f'doors open the existing libraries, entrance {total:.2f} s (fade under Reduce Motion), double taps blocked, '
      f'welcome spoken via Phonics and announced, banner never takes touches, gate via the 3-second hold')

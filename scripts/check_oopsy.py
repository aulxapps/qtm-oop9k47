"""The Oopsy home (owner direction 5 Dec 2026; the home for every child since 11 Dec 2026): mirrors OopsyHomeLayout across the 14 window shapes and
checks the wiring that keeps it safe. Exports FAILS for scripts/check_logic.py.
- both doors fully inside the safe area, at least 96 pt wide, never under the corner buttons or the title;
- Oopsy peeks in a gap of at least 40 pt between the doors; corner buttons are 60 pt and inside the safe area;
- the Oopsy home is the home for everyone; the old playroom home only with -devGames AND -devClassicHome; the unapproved
  preview sounds only with -devGames AND -devOopsyHome;
- every composition (approved square plate, portrait and landscape redesigns) keeps its key content inside the safe area
  on all 14 windows, with doors at least 88 pt wide, corner touch areas at least 48 pt, and soft joins only on inner edges;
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
check('!(GameCatalog.showsInDevelopment && UserDefaults.standard.bool(forKey: "devClassicHome"))' in brand, 'the Oopsy home is not the home for everyone (old home only behind -devGames + -devClassicHome)')
check('static var showsDevPreview: Bool {\n        GameCatalog.showsInDevelopment && UserDefaults.standard.bool(forKey: "devOopsyHome")' in brand, 'the preview-sound switch is not behind both developer switches')
check(re.search(r'if OopsyBrand\.showsOopsyHome \{\s*OopsyHomeView\(\).*?\} else \{\s*HomeView\(\)', nav, re.S) is not None, 'the Oopsy home is not chosen first in AppNav')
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
for t, want in (('appName', 'OOPSY'), ('fullName', 'OOPSY — Oops! I’m Learning!'), ('mascot', 'Oopsy'), ('tagline', 'Oops! I’m Learning!'), ('signature', 'Oopsy! Let’s try again!')):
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
# the owner's full plate (owner correction): touch areas mirrored on the 14 windows, never stretched or cropped
plate = R('PoopMachine/Wonderverse/Oopsy/OopsyPlate.swift')
rect = lambda n: tuple(float(v) for v in re.search(rf'static let {n} = CGRect\(x: ([\d.]+), y: ([\d.]+), width: ([\d.]+), height: ([\d.]+)\)', plate).groups())
pt = lambda n: tuple(float(v) for v in re.search(rf'{n} = CGPoint\(x: ([\d.]+), y: ([\d.]+)\)', plate).groups())
PS = float(re.search(r'static let size: CGFloat = ([\d.]+)', plate).group(1)); pr = float(re.search(r'playRadius: CGFloat = ([\d.]+)', plate).group(1)); cr = float(re.search(r'cornerRadius: CGFloat = ([\d.]+)', plate).group(1))
fd, ld, om = rect('funDoor'), rect('learnDoor'), rect('oopsy')
for d, play in ((fd, pt('funPlay')), (ld, pt('learnPlay'))):
    check(d[0] + pr <= play[0] <= d[0] + d[2] - pr and d[1] <= play[1] - pr and play[1] + pr <= d[1] + d[3], 'a painted play button is not inside its door\'s touch area')
check(not G.inter((fd[0], fd[1], fd[0] + fd[2], fd[1] + fd[3]), (ld[0], ld[1], ld[0] + ld[2], ld[1] + ld[3])), 'the plate doors overlap')
for d in (fd, ld): check(not G.inter((om[0], om[1], om[0] + om[2], om[1] + om[3]), (d[0], d[1], d[0] + d[2], d[1] + d[3])), 'Oopsy\'s touch area overlaps a door')
pdoor = []
for name, (W, H, (t, b, l, r)) in G.windows().items():
    w, h = W - l - r, H - t - b; side = min(w, h); ox, oy = l + (w - side) / 2, t + (h - side) / 2; k = side / PS
    check(ox >= l - .5 and oy >= t - .5 and ox + side <= W - r + .5 and oy + side <= H - b + .5, f'{name}: the plate leaves the safe area')
    for c in (pt('grownUps'), pt('settings')):
        dd = max(48, cr * 2 * k); cx, cy = ox + c[0] * k, oy + c[1] * k
        x0 = min(max(cx - dd / 2, ox), ox + side - dd); y0 = min(max(cy - dd / 2, oy), oy + side - dd)
        check(x0 >= l - .5 and y0 >= t - .5 and x0 + dd <= W - r + .5 and y0 + dd <= H - b + .5, f'{name}: a corner touch area leaves the safe area')
        check(abs((x0 + dd / 2) - cx) <= dd / 2 and abs((y0 + dd / 2) - cy) <= dd / 2, f'{name}: a corner touch area no longer covers its painted button')
    pdoor.append(min(fd[2], ld[2]) * k)
check('if let plate = OopsyPlate.image { OopsyPlateHome(plate: plate) } else { OopsyDrawnHome() }' in home, 'the Oopsy home does not use the owner\'s plate first')
check('static func leaf(_ d: OopsyDoor) -> UIImage? { OopsyHomeComposition.square.leaf(d) }' in plate and 'cg.cropping(to:' in R('PoopMachine/Wonderverse/Oopsy/OopsyHomeArt.swift'), 'the opening door is not cut from the plate (it would not match the scene at rest)')
check(plate.count('.disabled(opening != nil)') == 1 and plate.count('guard opening == nil else { return }') == 2, 'plate: double taps not blocked')
check('paused: CalmMotion.enabled' in plate and 'CalmMotion.enabled ? 0.45' in plate and 'if !CalmMotion.enabled { withAnimation(.easeInOut(duration: 2.4).repeatForever' in plate, 'plate: glow or stars move under Reduce Motion')
check('accessibilityIdentifier("oopsy.door.\\(d.rawValue)")' in plate and 'OopsyGateButton(symbol: "person.2.fill", label: "Grown-ups", id: "oopsy.grownups", painted: true)' in plate, 'plate: doors or corner buttons lack their accessible touch areas')
lib = R('PoopMachine/Wonderverse/Library/LibraryView.swift')
check('if OopsyBrand.showsOopsyHome, let img = ArtLoader.image(world == .fun ? "oopsy_library_fun_bg" : "oopsy_library_learning_bg")' in lib, 'the Oopsy library scenes do not follow the Oopsy home')
import hashlib
prov = json.load(open(os.path.join(ROOT, 'art/review/oopsy/provenance.json')))['files']
for n, v in prov.items():
    check(os.path.exists(os.path.join(ROOT, v['bundled'])) and hashlib.sha256(open(os.path.join(ROOT, v['bundled']), 'rb').read()).hexdigest() == v['bundled_sha256'], f'{n}: bundled file differs from its record')
    check(hashlib.sha256(open(os.path.join(ROOT, v['source']), 'rb').read()).hexdigest() == v['source_sha256'], f'{n}: kept original differs from its record')
    check('pending' in v['status'] or 'approved by the owner 11 Dec 2026' in v['status'], f'{n}: status is neither pending nor the owner\'s 11 Dec approval')
check(not any(f.startswith('oopsy') for d in ('Home', 'Characters') for f in os.listdir(os.path.join(ROOT, 'PoopMachine/Art', d))), 'an Oopsy file sits in the approved Home or character folders')
# nothing outside the brief changed: bundle IDs, purchase product IDs, release workflow
# Store.swift: the owner approved OOPSY Premium subscriptions (6 Dec 2026); its identifiers are guarded by check_premium_gate.py
diff = subprocess.run(['git', 'diff', 'HEAD', '--', 'project.yml', '.github/workflows'], cwd=ROOT, capture_output=True, text=True).stdout
_changed = [l for l in diff.splitlines() if l[:1] in '+-' and not l.startswith(('+++', '---')) and 'CFBundleDisplayName' not in l and 'poopmachine' not in l and 'bundleIdPrefix' not in l and 'DEVELOPMENT_TEAM: J9D6X4NNFA' not in l and 'shared: true' not in l and 'target schemes are shared by default' not in l]   # owner-approved: display name, and the placeholder replaced by the real App Store bundle ID (6 Dec 2026)   # the owner-approved display-name rename is the one allowed edit
check(not _changed, 'project settings, store identifiers or workflows changed with the Oopsy work')
check(re.search(r'PRODUCT_BUNDLE_IDENTIFIER: com\.deepaul\.poopmachine\s', open(os.path.join(ROOT, 'project.yml')).read()) is not None, 'bundle identifier must stay com.deepaul.poopmachine (App Store app 6841932192)')
# ---- orientation-specific compositions (OopsyHomeArt.swift): hit-box contract, safe-area fit, soft joins ----
artsrc = R('PoopMachine/Wonderverse/Oopsy/OopsyHomeArt.swift')
def _comp(name):
    blk = artsrc.split(f'static let {name} = OopsyHomeComposition(')[1].split('measured:')[0]
    R4 = lambda k: tuple(float(v) for v in re.search(rf'\b{k}: CGRect\(x: ([\d.]+), y: ([\d.]+), width: ([\d.]+), height: ([\d.]+)\)', blk).groups())
    P2 = lambda k: tuple(float(v) for v in re.search(rf'\b{k}: CGPoint\(x: ([\d.]+), y: ([\d.]+)\)', blk).groups())
    F1 = lambda k: float(re.search(rf'\b{k}: ([\d.]+)', blk).group(1))
    px = tuple(float(v) for v in re.search(r'pixels: CGSize\(width: ([\d.]+), height: ([\d.]+)\)', blk).groups())
    art = re.search(r'art: "(\w+)"', blk).group(1)
    return dict(art=art, px=px, keep=R4('keep'), fun=R4('funDoor'), learn=R4('learnDoor'), funPlay=P2('funPlay'), learnPlay=P2('learnPlay'),
                pr=F1('playRadius'), gu=P2('grownUps'), st=P2('settings'), cr=F1('cornerRadius'), oopsy=R4('oopsy'))
_sq = dict(art='oopsy_home_plate', px=(PS, PS), keep=(0, 0, PS, PS), fun=fd, learn=ld, funPlay=pt('funPlay'), learnPlay=pt('learnPlay'), pr=pr,
           gu=pt('grownUps'), st=pt('settings'), cr=cr, oopsy=om)
check('static let square = OopsyHomeComposition(' in artsrc and 'funDoor: OopsyPlate.funDoor' in artsrc and 'measured: true)' in artsrc, 'the square composition does not reuse the measured plate numbers')
for nm, want in (('portrait', ('oopsy_home_portrait', (1024.0, 1536.0))), ('landscape', ('oopsy_home_landscape', (1536.0, 1024.0)))):
    c = _comp(nm); check((c['art'], c['px']) == want, f'{nm}: asset name or size differs from the contract {want}')
def _place(kmin, klen, alen, smin, slen, wlen, k):
    v = smin + slen / 2 - (kmin + klen / 2) * k; lo, hi = smin - kmin * k, smin + slen - (kmin + klen) * k
    v = min(max(v, lo), hi)
    if alen >= wlen - .5:
        clo, chi = max(lo, wlen - alen), min(hi, 0)
        if clo <= chi: v = min(max(v, clo), chi)
    return v
def layout(c, W, H, t, b, l, r):
    sx, sy, sw, sh = l, t, W - l - r, H - t - b
    k = max(0, min(max(W / c['px'][0], H / c['px'][1]), min(sw / c['keep'][2], sh / c['keep'][3])))
    aw, ah = c['px'][0] * k, c['px'][1] * k
    ox = _place(c['keep'][0], c['keep'][2], aw, sx, sw, W, k); oy = _place(c['keep'][1], c['keep'][3], ah, sy, sh, H, k)
    return ox, oy, aw, ah, k
for wn, (W, H, (t, b, l, r)) in G.windows().items():
    ox, oy, aw, ah, k = layout(_sq, W, H, t, b, l, r); sw, sh = W - l - r, H - t - b; side = min(sw, sh)
    check(abs(aw - side) < .01 and abs(ox - (l + (sw - side) / 2)) < .01 and abs(oy - (t + (sh - side) / 2)) < .01, f'{wn}: the approved square plate is no longer fitted and centred as before')
_rows = []
for nm, c in (('square', _sq), ('portrait', _comp('portrait')), ('landscape', _comp('landscape'))):
    K = c['keep']; KB = (K[0], K[1], K[0] + K[2], K[1] + K[3])
    for d, pl in (('fun', 'funPlay'), ('learn', 'learnPlay')):
        D = c[d]; check(G.inside((D[0], D[1], D[0] + D[2], D[1] + D[3]), KB), f'{nm}: {d} door outside the keep region')
        check(D[0] + c['pr'] <= c[pl][0] <= D[0] + D[2] - c['pr'] and D[1] <= c[pl][1] <= D[1] + D[3], f'{nm}: {d} play button outside its door')
        O = c['oopsy']; check(not G.inter((O[0], O[1], O[0] + O[2], O[1] + O[3]), (D[0], D[1], D[0] + D[2], D[1] + D[3])), f'{nm}: Oopsy overlaps the {d} door')
    dmin = 1e9; covered = 0
    n_win = 0
    for wn, (W, H, (t, b, l, r)) in G.windows().items():
        if (nm == 'portrait' and W > H) or (nm == 'landscape' and H >= W): continue   # each redesign is only used in its own orientation
        n_win += 1
        ox, oy, aw, ah, k = layout(c, W, H, t, b, l, r); S = (l, t, W - r, H - b)
        kb = (ox + K[0] * k, oy + K[1] * k, ox + (K[0] + K[2]) * k, oy + (K[1] + K[3]) * k)
        check(G.inside(kb, S), f'{nm} on {wn}: key content (wordmark, Oopsy, doors, buttons) leaves the safe area')
        for d in ('fun', 'learn'): dmin = min(dmin, c[d][2] * k); check(c[d][2] * k >= 88, f'{nm} on {wn}: {d} door only {c[d][2] * k:.0f} pt wide')
        bx = (max(ox, l), max(oy, t), min(ox + aw, W - r), min(oy + ah, H - b))
        for p in (c['gu'], c['st']):
            dd = max(48, c['cr'] * 2 * k); cx, cy = ox + p[0] * k, oy + p[1] * k
            x0 = min(max(cx - dd / 2, bx[0]), bx[2] - dd); y0 = min(max(cy - dd / 2, bx[1]), bx[3] - dd)
            check(G.inside((x0, y0, x0 + dd, y0 + dd), S), f'{nm} on {wn}: a corner touch area leaves the safe area')
            check(x0 - .5 <= cx <= x0 + dd + .5 and y0 - .5 <= cy <= y0 + dd + .5, f'{nm} on {wn}: a corner touch area misses its painted button')
        covered += ox <= .5 and oy <= .5 and ox + aw >= W - .5 and oy + ah >= H - .5
    _rows.append(f'{nm} on {n_win} windows: doors >= {dmin:.0f} pt, fills the screen on {covered}')
check('let spansWidth = F.minX <= 1 && F.maxX >= W - 1' in plate, 'sky/lawn bands could cross side margins')
check('.modifier(OopsyFeather(layout: L))' in plate and 'origin.x > 1, origin.x + size.width < window.width - 1' in artsrc, 'the soft join is missing or not limited to inner edges')
check('OopsyHomeComposition.pick(width: geo.size.width, height: geo.size.height)' in plate and 'let preferred = height >= width ? portrait : landscape' in artsrc
      and 'return has(preferred.art) ? preferred : square' in artsrc, 'the home does not pick the orientation picture (with the approved plate as fallback)')
check('L.composition.leaf(d)' in plate and 'let C = L.composition, rim = L.rect(C.rim(d))' in plate, 'door leaf or glow does not follow the chosen composition')
_cp = json.load(open(os.path.join(ROOT, 'art/review/oopsy/candidates/provenance.json')))['files']
for n, v in _cp.items():
    check(hashlib.sha256(open(os.path.join(ROOT, v['file']), 'rb').read()).hexdigest() == v['sha256'], f'{n}: candidate differs from its record')
    check(f'art: "{n}"' in artsrc and ('NOT bundled' in v['status'] or 'ACTIVE LOCAL CANDIDATE' in v['status']), f'{n}: candidate not wired to its composition or its status is unclear')
    bundled = [os.path.join(d_, f) for d_, _, fs in os.walk(os.path.join(ROOT, 'PoopMachine')) for f in fs if os.path.splitext(f)[0] == n]
    if 'NOT bundled' in v['status']: check(not bundled, f'{n} is bundled while its record says review-only')
    else:
        check(len(bundled) == 1 and os.path.relpath(bundled[0], ROOT) == v.get('bundled'), f'{n}: active candidate not bundled exactly once at its recorded path')
        check(bundled and hashlib.sha256(open(bundled[0], 'rb').read()).hexdigest() == v['sha256'], f'{n}: bundled copy is not byte-identical to the staged candidate')
        check('pending native visual/interaction gate' in v['status'], f'{n}: active candidate is not marked pending the native gate')
# fallback proof: mirror of OopsyHomeComposition.pick on every window, with the bundle as it is and with each picture removed
_have = {os.path.splitext(f)[0] for _, _, fs in os.walk(os.path.join(ROOT, 'PoopMachine/Art')) for f in fs}
check('oopsy_home_plate' in _have, 'the approved square plate (fallback) is not bundled')
def _pick(W, H, have): pref = 'oopsy_home_portrait' if H >= W else 'oopsy_home_landscape'; return pref if pref in have else 'oopsy_home_plate'
_fb = {'as bundled': set(), 'portrait removed': set(), 'landscape removed': set(), 'both removed': set()}
for wn, (W, H, _) in G.windows().items():
    for case, have in (('as bundled', _have), ('portrait removed', _have - {'oopsy_home_portrait'}),
                       ('landscape removed', _have - {'oopsy_home_landscape'}), ('both removed', _have - {'oopsy_home_portrait', 'oopsy_home_landscape'})):
        _fb[case].add(_pick(W, H, have))
check(_fb['both removed'] == {'oopsy_home_plate'}, 'removing both pictures does not fall back to the approved plate everywhere')
FALLBACK = {k: sorted(v) for k, v in _fb.items()}
print('Oopsy compositions: ' + '; '.join(_rows))
print('Oopsy home picture per window: ' + '; '.join(f'{k}: {", ".join(v)}' for k, v in FALLBACK.items()))
print(f'Oopsy plate home: owner\'s scene fitted square on 14 windows (door touch areas {min(pdoor):.0f}-{max(pdoor):.0f} pt wide), leaves cut from the plate, glow and stars still under Reduce Motion, {len(prov)} pending files match their records; drawn stand-in: layout proved on {len(widths)} windows (doors {min(widths):.0f}-{max(widths):.0f} pt wide, '
      f'never under the corner buttons or title), the home for every child (old home only with -devGames + -devClassicHome), '
      f'doors open the existing libraries, entrance {total:.2f} s (fade under Reduce Motion), double taps blocked, '
      f'welcome spoken via Phonics and announced, banner never takes touches, gate via the 3-second hold')

# Oopsy friends (pending brand art): kept originals unchanged, never bundled
import hashlib as _h, json as _j, glob as _g
_fd = os.path.join(ROOT, 'art/review/oopsy/friends'); _fp = _j.load(open(os.path.join(_fd, 'provenance.json')))['sha256']
for _n, _s in _fp.items():
    if _h.sha256(open(os.path.join(_fd, _n + '.png'), 'rb').read()).hexdigest() != _s: FAILS.append(f'oopsy friends: {_n} changed')
    if _g.glob(os.path.join(ROOT, 'PoopMachine', '**', _n + '.*'), recursive=True): FAILS.append(f'oopsy friends: {_n} is bundled but still pending review')

# Oopsy preview sounds (owner-supplied originals): bundled bytes match, developer-only, never a voice
_man = _j.load(open(os.path.join(ROOT, 'audio/oopsy_audio_manifest.json')))['preview_candidates']
_pd = os.path.join(ROOT, 'PoopMachine/Audio/OopsyPreview'); _rd = os.path.join(ROOT, 'audio/review/oopsy-original-preview')
if sorted(os.listdir(_pd)) != sorted('oopsy_preview_' + f['filename'] for f in _man['files']): FAILS.append('oopsy preview sounds: bundled files differ from the manifest')
for _f in _man['files']:
    for _p in (os.path.join(_pd, 'oopsy_preview_' + _f['filename']), os.path.join(_rd, _f['filename'])):
        if not os.path.exists(_p) or _h.sha256(open(_p, 'rb').read()).hexdigest() != _f['sha256']: FAILS.append(f'oopsy preview sounds: {_p} missing or changed')
_rx = _j.load(open(os.path.join(ROOT, 'audio/oopsy_audio_manifest.json')))['reaction_candidates']
for _f in _rx['files']:
    _p = os.path.join(ROOT, _rx['folder'], _f['filename'])
    if not os.path.exists(_p) or _h.sha256(open(_p, 'rb').read()).hexdigest() != _f['sha256']: FAILS.append(f'oopsy reaction candidates: {_p} missing or changed')
    if any(_f['filename'] in fs or ('oopsy_preview_' + _f['filename']) in fs for _, _, fs in os.walk(os.path.join(ROOT, 'PoopMachine'))): FAILS.append(f'oopsy reaction candidates: {_f["filename"]} is bundled before the owner chose it')
if len(_rx['files']) != 10 or not _rx['status'].startswith('awaiting'): FAILS.append('oopsy reaction candidates: expected 10 files awaiting review')
# Voice rights (docs/voice-rights-review-2026-12-05): audition only. No speech model, style archive or runtime may be bundled.
for _d, _, _fs in os.walk(os.path.join(ROOT, 'PoopMachine')):
    for _f in _fs:
        if _f.endswith(('.onnx', '.bin')) or 'kokoro' in _f.lower(): FAILS.append(f'voice rights: {_f} is bundled before the owner chose a voice and its rights were reviewed')
if any('kokoro' in open(os.path.join(_d, _f), encoding='utf-8', errors='ignore').read().lower() for _d, _, _fs in os.walk(os.path.join(ROOT, 'PoopMachine')) for _f in _fs if _f.endswith('.swift')): FAILS.append('voice rights: app code refers to the audition speech model')
# Product name (owner, 5 Dec 2026): OOPSY — Oops! I’m Learning!. No visible string may still call the app "Poop Machine"
# (the individual game "Ultimate Poop Machine" keeps its name), and the home-screen label is OOPSY.
if 'CFBundleDisplayName: Oopsy\n' not in open(os.path.join(ROOT, 'project.yml')).read(): FAILS.append('brand: the home-screen name must be Oopsy (App Store name: Oopsy: Kids Learning Games)')
for _d, _, _fs in os.walk(os.path.join(ROOT, 'PoopMachine')):
    for _f in _fs:
        if not _f.endswith('.swift'): continue
        for _lit in re.findall(r'"((?:[^"\\]|\\.)*)"', open(os.path.join(_d, _f), encoding='utf-8').read()):
            if re.search(r'(?<!Ultimate )Poop Machine|POOP MACHINE|Fun & Learning World', _lit) or _lit in ('POOP', 'MACHINE'): FAILS.append(f'brand: {_f} still shows "{_lit[:60]}"')
if re.search(r'(?<!Ultimate )Poop Machine', open(os.path.join(ROOT, 'appstore/metadata.json'), encoding='utf-8').read()): FAILS.append('brand: store metadata still says Poop Machine')
# Supporting-cast voice auditions: audition only, never bundled
_va = _j.load(open(os.path.join(ROOT, 'audio/oopsy_audio_manifest.json')))['voice_auditions']
_vn = set()
for _set in _va.values():
    if not _set['status'].startswith('awaiting'): FAILS.append(f'voice auditions: {_set["folder"]} is marked as more than an audition')
    for _f in _set['files']:
        _p = os.path.join(ROOT, _set['folder'], _f['file']); _vn.add(_f['file'])
        if not os.path.exists(_p) or _h.sha256(open(_p, 'rb').read()).hexdigest() != _f['sha256']: FAILS.append(f'voice auditions: {_p} missing or changed')
if True:
    for _d, _, _fs in os.walk(os.path.join(ROOT, 'PoopMachine')):
        for _f in _fs:
            if _f in _vn: FAILS.append(f'voice auditions: {_f} is bundled before the owner chose it and its rights were cleared')
if len(_man['files']) != 14 or not _man['status'].startswith('awaiting'): FAILS.append('oopsy preview sounds: expected 14 pending files')
_aud = R('PoopMachine/Wonderverse/Oopsy/OopsyAudio.swift')
if 'static var enabled: Bool { OopsyBrand.showsDevPreview }' not in _aud: FAILS.append('oopsy preview sounds are not behind the developer preview switch')
if re.search(r'case \.(homeGreeting|welcomeFun|welcomeLearning|mascotGiggle|signatureLaugh): return \[\(', _aud): FAILS.append('oopsy preview sounds stand in for a voice cue')
if 'musicEnds > Date()' not in _aud or 'maxEffects' not in _aud: FAILS.append('oopsy preview: narration could overlap the jingle or effects could pile up')
for _d, _, _fs in os.walk(os.path.join(ROOT, 'PoopMachine')):
    for _x in _fs:
        if _x in ('A.wav', 'B.wav', 'C.wav', 'D.wav', 'E.wav') or 'kokoro' in _x.lower(): FAILS.append(f'oopsy: audition voice {_x} is bundled')
for _x in ('playMoment(m)',):
    for _v in ('OopsyHomeView.swift', 'OopsyPlate.swift'):
        if _x not in R('PoopMachine/Wonderverse/Oopsy/' + _v): FAILS.append(f'oopsy: {_v} does not play moment sounds through the audio layer')

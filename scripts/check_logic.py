#!/usr/bin/env python3
"""Runs the game-logic rules against the real Swift data tables (no Mac needed). Mirrors AlphabetLoop.swift and
CarWashSurface.swift line for line; the XCTest versions run in the final native review."""
import re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def src(p): return open(os.path.join(ROOT, p)).read()
fails = []
def check(c, msg):
    if not c: fails.append(msg)

# ---------- Alphabet Village ----------
village = src('PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift')
rooms = [(l, re.findall(r'T\("([^"]+)"', t)) for l, t in re.findall(r'Letter\(letter: "(\w)", things: \[(.*?)\]\),?\n', village)]
loop = src('PoopMachine/Wonderverse/Logic/AlphabetLoop.swift')
phon = src('PoopMachine/Wonderverse/Kit/Phonics.swift')
ipa = {k: v.replace('ː', '') for k, v in re.findall(r'"(\w)": "([^"]+)"', re.search(r'static let ipa: \[Character: String\] = \[(.*?)\]', phon, re.S).group(1))}
exc = dict(re.findall(r'"([^"]+)": "([^"]+)"', re.search(r'onsetExceptions: \[String: String\] = \[(.*?)\]', loop, re.S).group(1)))
reacts = dict(re.findall(r'"([^"]+)": \.init\(voice: (nil|"\w+")', loop))
voices = set(re.search(r'enum AnimalVoice.*?case (.*?)\n', src('PoopMachine/Audio/Synth.swift'), re.S).group(1).replace(' ', '').split(',')) | {'squeak'}

def speech(word, l, mode):
    if mode == 'explore': return [('word', word)]
    if l == 'x': return [('word', word), ('sound', l)]
    onset = exc.get(word, ipa[l])
    return [('sound', l), ('sound', l), ('word', word)] if onset == ipa[l] else [('name', l), ('word', word)]

check(len(rooms) == 26 and ''.join(l for l, _ in rooms) == 'abcdefghijklmnopqrstuvwxyz', 'rooms a–z')
check(len(ipa) == 26 and not any('ə' in v for v in ipa.values()), 'letter sounds: 26, no schwa')
n = 0
for l, words in rooms:
    for w in words:
        n += 1
        check(speech(w, l, 'explore') == [('word', w)], f'explore {w}')
        sp = speech(w, l, 'sounds')
        if l != 'x' and ('sound', l) in sp: check(exc.get(w, ipa[l]) == ipa[l], f'wrong sound for {w}')
        check(w in reacts, f'no reaction for {w}')
        v = reacts.get(w, 'nil')
        check(v == 'nil' or v.strip('"') in voices, f'unknown voice {v} for {w}')
for w in ['aeroplane', 'eagle', 'giraffe', 'ice cream', 'owl', 'unicorn', 'UFO']:
    l = w[0].lower()
    check(speech(w, l, 'sounds')[0] == ('name', l), f'{w} must use the letter name')
check(speech('apple', 'a', 'sounds') == [('sound', 'a'), ('sound', 'a'), ('word', 'apple')], 'apple')
print(f'Alphabet Village: {n} objects in 26 rooms checked (speech in both modes, reactions, voices)')

# repeat behaviour (mirror of AlphabetLoop.shouldSpeak / roomGreeting)
iv = float(re.search(r'repeatSpeechInterval: TimeInterval = ([\d.]+)', loop).group(1))
should = lambda now, last: last is None or now - last >= iv
check(should(10, None) and not should(10.4, 10) and should(10 + iv, 10), 'repeat-tap speech rule')
check('firstVisit ? intro + words.map' in loop, 'return visits use the short greeting')
check('visitedRooms' in village and 'shouldSpeak(now: t, lastSpoken:' in village, 'scene uses repeat/revisit rules')
print(f'Alphabet Village repeat: same object re-speaks after {iv}s; return visits say only the letter (+ sound in Sounds mode)')

# offline + audio safety (static, whole app)
import glob
code = {f: open(f).read() for f in glob.glob(os.path.join(ROOT, 'PoopMachine/**/*.swift'), recursive=True)}
net = [os.path.relpath(f, ROOT) for f, t in code.items()
       if re.search(r'\b(URLSession|URLRequest|NWConnection|NWPathMonitor|WKWebView|SFSafariViewController)\b', re.sub(r'//.*', '', t))]
check(not net, f'network APIs in app code: {net}')
kit = code[os.path.join(ROOT, 'PoopMachine/Wonderverse/Kit/WonderKit.swift')]
check('Phonics.shared.stop()                       // leaving a game' in kit, 'speech stops when a game is left')
check(re.search(r'if isPaused \{ SoundEngine.shared.stopAllLoops\(\); Phonics.shared.stop\(\); LearningNarrator.shared.stop\(\) \}', kit) is not None, 'pause silences speech (both voices) and loops')
host = code[os.path.join(ROOT, 'PoopMachine/Wonderverse/Library/GamePlayerView.swift')]
check('PremiumGameHost(game: game, paused: paused)' in host and 'scene?.isPaused = now' in host, 'rest time pauses premium games')
check('padding(.leading, 14 + SafeArea.leading)' in host and 'padding(.top, 10 + SafeArea.top)' in host, 'back button inside safe area')
emoji = []
for f in ('PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift', 'PoopMachine/Wonderverse/Games/CarWashScene.swift'):
    for n, line in enumerate(open(os.path.join(ROOT, f)), 1):
        if 'T("' in line: continue                       # placeholder art keys (dev only; replaced by bundled art)
        for lit in re.findall(r'"([^"\\]*)"', line):
            if any(0x2600 <= ord(c) <= 0x27BF or ord(c) >= 0x1F300 for c in lit): emoji.append(f'{f.split("/")[-1]}:{n}')
check(not emoji, f'emoji in child-facing labels: {emoji}')
cat = code[os.path.join(ROOT, 'PoopMachine/Wonderverse/GameCatalog.swift')]
check(cat.count('inDevelopment: true') == 63, 'all 63 premium games still behind the developer switch')
print('Offline/audio: no network APIs; speech + loops stop on exit/pause; rest time pauses premium games; back button in safe area; '
      'no emoji labels; 63 premium games gated')

# both libraries: what a child sees vs the developer switch; free games; vehicle data integrity
ents = re.findall(r'id: "([^"]+)", title: "[^"]+", spokenName: "[^"]*", world: \.(\w+), kind: \.(\w+)\((?:\.(\w+))?.*?\)(.*?)\),\n', cat)
# ReleaseScope lists all 89 games (owner, 11 Dec 2026); originals show at once, premium games once their art is approved
# (or in OOPSY_INTERNAL builds). Shape Catcher moved FUN -> LEARN.
RSL = re.findall(r'"(\w+)"', re.search(r'static let learn: \[String\] = \[(.*?)\]', code[os.path.join(ROOT, 'PoopMachine/Wonderverse/ReleaseScope.swift')], re.S).group(1))
RSF = re.findall(r'"(\w+)"', re.search(r'static let fun: \[String\] = \[(.*?)\]', code[os.path.join(ROOT, 'PoopMachine/Wonderverse/ReleaseScope.swift')], re.S).group(1))
lib = {w: [i for i, ww, k, _, rest in ents if ww == w and i in (RSL if w == 'learn' else RSF) and (k == 'classic' or 'inDevelopment: true' not in rest)] for w in ('learn', 'fun')}
dev = {w: [i for i, ww, *_ in ents if ww == w] for w in ('learn', 'fun')}
# Release = all 89 (owner, 11 Dec 2026): in an App Store build before premium art approval a child sees all 26 originals
# (10 LEARN + 16 FUN, none hidden behind a successor); internal builds add every asset-complete premium game.
check(len(lib['learn']) == 10 and len(lib['fun']) == 16, f"before art approval an App Store build shows the 26 originals (10 LEARN + 16 FUN), got {len(lib['learn'])} + {len(lib['fun'])}")
check(sorted(RSL + RSF) == sorted(i for i, *_ in ents) and len(set(RSL + RSF)) == 89, 'the release list is not exactly the 89 catalogue games')
check(len(dev['learn']) == 42 and len(dev['fun']) == 47, 'developer switch (DEBUG) shows all 89: 32 + 10 LEARN, 31 + 16 FUN')
store = code[os.path.join(ROOT, 'PoopMachine/Support/Store.swift')]
check('static let freeTemplates: [GameTemplate] = []' in store, 'a free game crept back in (OOPSY Premium hard gate)')
veh = sorted(glob.glob(os.path.join(ROOT, 'PoopMachine/Art/Vehicles/vehicle_*_body.png')))
for b in veh:
    n = os.path.basename(b).split('_')[1]
    for part in ('_wheel.png', '_paint.png', '.json'):
        check(os.path.exists(os.path.join(ROOT, f'PoopMachine/Art/Vehicles/vehicle_{n}{part}')), f'vehicle_{n}{part} missing')
libv = code[os.path.join(ROOT, 'PoopMachine/Wonderverse/Library/LibraryView.swift')]
check("let minCover: CGFloat = wide ? 230 : 150" in libv, 'library cover minimum size changed')
print(f"Libraries: child LEARN {len(lib['learn'])} / FUN {len(lib['fun'])} originals (premium hidden); developer switch "
      f"{len(dev['learn'])} / {len(dev['fun'])}; free games unchanged; {len(veh)} layered vehicles complete; covers ≥150 pt")

import runpy
for extra in ('scripts/check_play_rules.py', 'scripts/check_carwash.py', 'scripts/check_carwash_layout.py', 'scripts/check_carwash_qa.py', 'scripts/check_carwash_mud_brush.py', 'scripts/check_emoji_art.py', 'scripts/check_game_worlds.py', 'scripts/check_flagship_polish.py', 'scripts/check_game_props.py', 'scripts/check_phase3_accuracy.py', 'scripts/check_phase4_sensory.py', 'scripts/check_classic_art.py', 'scripts/check_phase5_polish.py', 'scripts/check_oopsy_poses.py', 'scripts/check_final_assets.py', 'scripts/check_village_layout.py', 'scripts/check_village_house_nodes.py', 'scripts/check_village_street_layout.py', 'scripts/check_village_drag_scale.py', 'scripts/check_wordbook.py', 'scripts/check_bakery.py', 'scripts/check_story.py', 'scripts/check_supermarket.py', 'scripts/check_types.py', 'scripts/check_choice_kit.py', 'scripts/check_steps_kit.py', 'scripts/check_pattern.py', 'scripts/check_dragon.py', 'scripts/check_bigsmall.py', 'scripts/check_numcon.py', 'scripts/check_construction.py', 'scripts/check_themepark.py', 'scripts/check_puzzle.py', 'scripts/check_weatherScientist.py', 'scripts/check_iceCreamFactory.py', 'scripts/check_discoverUniverse.py', 'scripts/check_animalSpa.py', 'scripts/check_seedToFlower.py', 'scripts/check_bubbleUniverse.py', 'scripts/check_wildlifeDiscovery.py', 'scripts/check_oceanLab.py', 'scripts/check_feelingsVillage.py', 'scripts/check_recyclingCentre.py', 'scripts/check_shadowTheatre.py', 'scripts/check_whatHappensNext.py', 'scripts/check_oppositesAdventure.py', 'scripts/check_aroundTheWorld.py', 'scripts/check_roadSafetyTown.py', 'scripts/check_memoryMansion.py', 'scripts/check_musicalRainbow.py', 'scripts/check_animalDoctor.py', 'scripts/check_pottyAdventure.py', 'scripts/check_healthyHabits.py', 'scripts/check_animalOrchestra.py', 'scripts/check_buildARobot.py', 'scripts/check_squishyMonsterLand.py', 'scripts/check_snowWonderland.py', 'scripts/check_surpriseEggKingdom.py', 'scripts/check_ultimatePoopMachine.py', 'scripts/check_counting.py', 'scripts/test_flagship_candidates.py', 'scripts/check_miniatureAirport.py', 'scripts/check_interactiveDollhouse.py', 'scripts/check_magicalBeach.py', 'scripts/check_puppetTheatre.py', 'scripts/check_animalFashionStudio.py', 'scripts/check_robotWorkshop.py', 'scripts/check_pirateIsland.py', 'scripts/check_kineticSand.py', 'scripts/check_spaceStation.py', 'scripts/check_fantasyCastle.py', 'scripts/check_happyFarm.py', 'scripts/check_musicalWaterPark.py', 'scripts/check_toyWorkshop.py', 'scripts/check_paintStudio.py', 'scripts/check_art_batch1.py', 'scripts/check_art_batch2.py', 'scripts/check_art_batch3.py', 'scripts/check_art_batch4.py', 'scripts/check_art_batch5.py', 'scripts/check_art_batch6.py', 'scripts/check_art_batch7.py', 'scripts/check_art_batch8.py', 'scripts/check_art_batch9.py', 'scripts/check_art_batch10.py', 'scripts/check_art_batch11.py', 'scripts/check_art_batch12.py', 'scripts/check_art_batch13.py', 'scripts/check_art_batch14.py', 'scripts/check_art_batch15.py', 'scripts/check_art_batch16.py', 'scripts/check_art_batch17.py', 'scripts/check_art_batch18.py', 'scripts/check_art_batch19.py', 'scripts/check_art_batch20.py', 'scripts/check_art_batch21.py', 'scripts/check_art_batch22.py', 'scripts/check_art_batch23.py', 'scripts/check_art_batch24.py', 'scripts/check_art_batch25.py', 'scripts/check_art_batch26.py', 'scripts/check_art_batch27.py', 'scripts/check_art_batch28.py', 'scripts/check_art_batch29.py', 'scripts/check_art_batch30.py', 'scripts/check_art_batch31.py', 'scripts/check_art_batch32.py', 'scripts/check_art_batch33.py', 'scripts/check_art_batch34.py', 'scripts/check_art_batch35.py', 'scripts/check_art_batch36.py', 'scripts/check_art_batch37.py', 'scripts/check_art_batch38.py', 'scripts/check_art_batch39.py', 'scripts/check_art_batch40.py', 'scripts/check_art_batch41.py', 'scripts/check_art_batch42.py', 'scripts/check_art_batch43.py', 'scripts/check_art_batch44.py', 'scripts/check_art_batch45.py', 'scripts/check_art_batch46.py', 'scripts/check_art_batch47.py', 'scripts/check_art_batch48.py', 'scripts/check_art_batch49.py', 'scripts/check_art_batch50.py', 'scripts/check_art_batch51.py', 'scripts/check_art_batch52.py', 'scripts/check_feelings_set.py', 'scripts/check_learning.py', 'scripts/check_preflight.py', 'scripts/check_milestones.py', 'scripts/check_classic_replay_preview.py', 'scripts/voice_coverage.py', 'scripts/route_matrix.py', 'scripts/check_visual_identity.py', 'scripts/check_oopsy.py', 'scripts/check_route_audio.py', 'scripts/check_character_voices.py', 'scripts/check_store_drafts.py', 'scripts/check_premium_gate.py', 'scripts/check_release_workflow.py', 'scripts/check_release_smoke.py', 'scripts/check_swift_pitfalls.py', 'scripts/check_voice_library.py', 'scripts/check_prototypes.py', 'scripts/check_art_batch0.py', 'scripts/check_art_isolation.py', 'scripts/inventory.py', 'scripts/check_pose_pipeline.py'):
    if os.path.exists(os.path.join(ROOT, extra)): fails += runpy.run_path(os.path.join(ROOT, extra)).get('FAILS', [])

if fails:
    print('FAIL'); [print(' -', f) for f in fails]; sys.exit(1)
print('OK: all logic checks passed')

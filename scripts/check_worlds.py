#!/usr/bin/env python3
"""Static checks for the premium FUN / LEARN worlds and the living Oopsy (owner, 6 Dec 2026 17:02). Portable (no Xcode)."""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()
FAILS = []
def check(ok, msg):
    if not ok: FAILS.append(msg)
LIB, MS, NAV = read('PoopMachine/Wonderverse/Library/LibraryView.swift'), read('PoopMachine/Wonderverse/Premium/MascotStates.swift'), read('PoopMachine/Wonderverse/AppNav.swift')
# worlds
check('WorldMotifs(world: world)' in LIB and 'EnamelSlab(shape: Capsule(), face: world.enamel' in LIB and 'face: target.enamel' in LIB, 'worlds do not use their own enamel plaque, switch and motifs')
mot = LIB[LIB.index('struct WorldMotifs'):]
check('.allowsHitTesting(false)' in mot and '.accessibilityHidden(true)' in mot and 'paused: Wonder.calm(reduceMotion)' in mot, 'motifs must be decoration only and still under Reduce Motion')
check('ArtLoader.image("library_\\(world.rawValue)")' in LIB, 'the approved library art must stay the world backdrop')
# Oopsy in the worlds
check('OopsyCharacter(reaction: oopsyReaction, cue: oopsyCue)' in LIB, 'Oopsy missing from the worlds')
check(LIB.count('oopsyCue += 1') == 2, 'Oopsy should react to picking a game and to a locked cover only')
oc = MS[MS.index('struct OopsyCharacter'):]
check('accessibilityLabel("Oopsy")' in oc and 'accessibilityAction' in oc and '.isButton' in oc, 'Oopsy must be a VoiceOver button')
check('FunnyVoice' not in oc and 'Phonics' not in oc and 'VoiceLibrary' not in oc, 'tapping Oopsy must never start a voice (no overlaps)')
check('MascotState.blend(' in MS and 'MascotState.isBlinking(' in MS and 'opacity(1 - u)' in MS, 'state changes must blend (pose ease + frame cross-fade)')
# preserved: parental gates, purchase only behind the grown-up gate, Home, accessibility labels
check('GrownUpUnlockPill' in NAV and 'PremiumFlow(startAtGate: true)' in NAV, 'grown-up gate route changed')
check('accessibilityLabel("Home")' in LIB and 'accessibilityLabel("Go to \\(target.title)")' in LIB, 'library navigation labels changed')
check('No purchase prompts for children' in LIB, 'locked covers must not prompt children to buy')
check(re.search(r'if OopsyBrand\.showsOopsyHome \{\s*OopsyHomeView\(\)', NAV) and 'HomeView()' in NAV, 'the Oopsy home must be the home, with the old home kept for developers')
if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    print(f'Worlds + living Oopsy: {len(FAILS)} fails')
    sys.exit(1 if FAILS else 0)

#!/usr/bin/env python3
"""OOPSY Premium hard gate + first-launch flow (static, from source). Fails on any way to play without a verified plan,
a release-build override, a guessed product ID, a fake success, a celebration outside a new verified purchase,
unsupported marketing claims, missing renewal terms, or a missing onboarding piece.
Usage: python3 scripts/check_premium_gate.py"""
import os, re, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()
FAILS = []
def check(c, m):
    if not c: FAILS.append('premium gate: ' + m)
src = {f: open(f, encoding='utf-8').read() for f in glob.glob(R('PoopMachine/**/*.swift'), recursive=True)}
allsrc = '\n'.join(src.values())
store, cfg, rules = read('PoopMachine/Support/Store.swift'), read('PoopMachine/Wonderverse/Premium/SubscriptionConfig.swift'), read('PoopMachine/Wonderverse/Premium/EntitlementRules.swift')
nav, cat, lo = read('PoopMachine/Wonderverse/AppNav.swift'), read('PoopMachine/Wonderverse/GameCatalog.swift'), read('PoopMachine/Support/LaunchOptions.swift')
flow, onb, ui = read('PoopMachine/Wonderverse/Premium/PremiumFlow.swift'), read('PoopMachine/Wonderverse/Premium/OnboardingFlow.swift'), read('PoopMachine/Wonderverse/Premium/Dimensional.swift')

# 1. no free game, no free demo
check('static let freeTemplates: [GameTemplate] = []' in store, 'a free game template exists')
check('var isFree: Bool { false }' in cat and 'var isUnlocked: Bool { AccessState.fullAccess }' in cat, 'catalogue isFree/isUnlocked not hard-gated')
check('if !AccessState.fullAccess { return .lockedTeaser }' in read('PoopMachine/Engine/ProceduralGameEngine.swift'), 'feed can serve games without a plan')
# 2. every route through one gate
check(re.search(r'case \.game\(let id\):[\s\S]{0,600}if store\.hasFullAccess \|\| Self\.debugUnlock \{\s*GamePlayerView[\s\S]{0,300}else \{\s*LockedGameView', nav) is not None,
      'the root does not gate every game route (deep links / startScreen)')
check(re.search(r'func play\(_ entry: CatalogEntry\) \{\s*guard entry\.isUnlocked else \{ return \}', nav) is not None, 'AppNav.play is not gated')
check(allsrc.count('GamePlayerView(entry:') == 1, 'a second place creates GamePlayerView (bypass risk)')
# 3. no release override
check(re.search(r'static var unlockAll: Bool \{\s*#if DEBUG\s*return d\.bool\(forKey: "unlockAll"\)\s*#else\s*return false\s*#endif', lo) is not None, 'unlockAll works in Release')
check(re.search(r'#if DEBUG\s*full = full \|\| LaunchOptions\.unlockAll', store) is not None, 'store honours unlockAll outside DEBUG')
sets = [l for l in allsrc.splitlines() if re.search(r'AccessState\.fullAccess\s*=[^=]', l)]
check(len(sets) == 2, f'AccessState.fullAccess is assigned outside publishAccess/launch: {sets}')
check('OOPSY_INTERNAL' not in read('project.yml'), 'OOPSY_INTERNAL must never be in project.yml (App Store builds)')
check(set(re.findall(r'#if (\w+)', allsrc)) <= {'DEBUG', 'OOPSY_INTERNAL', 'targetEnvironment', 'canImport', 'os'}, 'unexpected compilation conditions')
internal = [f for f, s in src.items() if 'OOPSY_INTERNAL' in s]
check(sorted(os.path.basename(f) for f in internal) == ['GameCatalog.swift', 'Store.swift'], f'OOPSY_INTERNAL used in {internal}')
check('+ ".fullunlock"' in cfg and '+ ".trial7"' in cfg, 'the earlier purchase identifiers changed (existing customers must keep access)')
# 4. product IDs not guessed; StoreKit 2 verified flows
check(re.search(r'static let quarterlyProductID: String\? = (nil|"[\w.]+")', cfg) and re.search(r'static let weeklyProductID: String\? = (nil|"[\w.]+")', cfg), 'product ID config missing')
for qid in re.findall(r'ProductID: String\? = "([\w.]+)"', cfg):
    check(qid in read('docs/SUBSCRIPTIONS.md'), f'{qid} is not documented as the owner-created App Store Connect ID')
check('guard case .verified(let tx) = result else { continue }' in store, 'unverified entitlements are not dropped')
check(re.search(r'case \.success\(let verification\):\s*guard case \.verified\(let tx\) = verification else', store) is not None, 'success is not tied to verification')
check(store.count('purchaseState = .activated(') == 1 and re.search(r'if a\.canPlay \{[\s\S]{0,400}purchaseState = \.activated', store) is not None, 'activation reported without a playable verified entitlement')
check('case .pending:\n                purchaseState = .pending' in store and 'purchaseState = .cancelled' in store, 'pending / cancel not handled')
check('Transaction.updates' in store and 'scheduleExpiryCheck' in store and 'revocationDate == nil' in rules and 'isUpgraded' in rules, 'updates / expiry / revocation handling missing')
check('isEligibleForIntroOffer' in store and 'offer.paymentMode == .freeTrial' in store, 'trial not tied to StoreKit eligibility')
check('AppStore.sync()' in store, 'restore missing')
# 5. celebration only after a new verified activation
check('origin == .purchase && verified && nowCanPlay && !celebrated.contains(transactionID)' in rules, 'celebration rule weakened')
check(re.search(r'case \.activated\(let celebrate\):\s*if celebrate \{ CelebrationView', flow) is not None, 'celebration not gated on the rule')
check('CelebrationView' not in onb.replace('PremiumFlow', ''), 'onboarding celebrates without a purchase')
# 6. paywall content and honesty
for need in ['Restore purchases', 'Terms of Use', 'renewalTerms(', 'callToAction(', 'GoldRibbon(text: "BEST VALUE")', 'GoldMedallion(top: "SAVE"',
             'store.savingsPercent', 'MathChallengeView(onSuccess:', 'onClose: { onFinish(store.hasFullAccess) }']:
    check(need in flow, f'paywall missing {need}')
check('24 hours' in rules and 'renews automatically' in rules, 'renewal terms incomplete')
text = ' '.join(re.findall(r'"([^"\n]{3,})"', flow + onb + ui))
check(not re.search(r'if eligible|#1|number one|faster learn|smarter|guarantee|best app|Most Popular|strikethrough', text, re.I), 'unsupported claim or "if eligible" on screen')
check('.strikethrough' not in flow, 'struck-through prices')
# 7. first launch flow pieces
for need in ['Little minds.', 'Big wonders.', 'Turn curiosity', 'into confidence.', 'A whole new world', 'awaits.', 'AgePicker', 'NicknameField',
             'InterestPicker', 'StagePicker', 'PreparedWorldView', 'RainbowPortal', 'Recommender.picks(from: Recommender.visibleEntries()', 'PremiumFlow(startAtGate: true)',
             'Balloon3D', 'obj_bunny', 'SteppingStone', 'profile.save()']:
    check(need in onb, f'onboarding missing {need}')
check('UserDefaults.standard.set(true, forKey: Self.doneKey)' in onb, 'onboarding not shown once')
check(not re.search(r'URLSession|https?://(?!www\.apple\.com/legal)', '\n'.join(read(f) for f in glob.glob(R('PoopMachine/Wonderverse/Premium/*.swift')))), 'network or unexpected URL in premium code')
for art in ['onb_oopsy_peek', 'onb_oopsy_peek_wave', 'onb_oopsy_peek_blink', 'onb_oopsy_reference_front', 'onb_oopsy_reference_front_blink']:
    check(os.path.exists(R(f'PoopMachine/Art/Onboarding/{art}.png')), f'onboarding art {art} missing')
check('accessibilityReduceMotion' in ui and 'Wonder.calm(' in onb and 'Wonder.calm(' in flow, 'Reduce Motion not respected')
tests = read('PoopMachineTests/EntitlementRulesTests.swift')
for t in ['testExpiredPlanLocks', 'testRevokedPlanLocks', 'testUnknownProductNeverUnlocks', 'testCelebrateOnlyNewVerifiedPurchases', 'testSavingsIsComputedAndRoundedDown', 'testPicksFollowInterestsAgeAndStage']:
    check(t in tests, f'unit test {t} missing')

if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    print(f'Premium gate: {len(FAILS)} fails')

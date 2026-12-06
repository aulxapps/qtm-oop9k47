import XCTest
@testable import PoopMachine

/// OOPSY Premium hard gate: only verified, unexpired, unrevoked plans (or the earlier one-time unlock) can play.
final class EntitlementRulesTests: XCTestCase {
    private let now = Date(timeIntervalSince1970: 2_000_000_000)
    private let subs: Set<String> = ["q", "w"]
    private func rec(_ id: String, _ kind: EntitlementRules.Record.Kind = .subscription, exp: TimeInterval? = 3600, revoked: Bool = false,
                     upgraded: Bool = false, intro: Bool = false, bought: TimeInterval = -60, tx: UInt64 = 1) -> EntitlementRules.Record {
        .init(productID: id, kind: kind, transactionID: tx, purchaseDate: now.addingTimeInterval(bought),
              expirationDate: exp.map { now.addingTimeInterval($0) }, revocationDate: revoked ? now : nil, isUpgraded: upgraded, isIntroOffer: intro)
    }
    private func access(_ r: [EntitlementRules.Record]) -> EntitlementRules.Access {
        EntitlementRules.access(r, now: now, subscriptionIDs: subs, legacyUnlockID: "legacy", legacyTrialID: "trial7", legacyTrialDays: 7)
    }

    func testNothingMeansLocked() { XCTAssertEqual(access([]), .locked); XCTAssertFalse(access([]).canPlay) }
    func testActivePlanPlays() { XCTAssertTrue(access([rec("q")]).canPlay) }
    func testTrialIsReportedAsTrial() {
        XCTAssertEqual(access([rec("q", intro: true)]), .subscribed(productID: "q", until: now.addingTimeInterval(3600), inTrial: true))
    }
    func testExpiredPlanLocks() { XCTAssertEqual(access([rec("w", exp: -1)]), .locked) }
    func testRevokedPlanLocks() { XCTAssertEqual(access([rec("q", revoked: true)]), .locked) }
    func testUpgradedAwayTransactionIgnored() { XCTAssertEqual(access([rec("w", upgraded: true)]), .locked) }
    func testUnknownProductNeverUnlocks() { XCTAssertEqual(access([rec("someOtherApp.pro")]), .locked) }
    func testSubscriptionWithoutExpiryNeverUnlocks() { XCTAssertEqual(access([rec("q", exp: nil)]), .locked) }
    func testLaterExpiryWins() {
        XCTAssertEqual(access([rec("w", exp: 100), rec("q", exp: 9000)]), .subscribed(productID: "q", until: now.addingTimeInterval(9000), inTrial: false))
    }
    func testEarlierUnlockKeepsPlaying() { XCTAssertEqual(access([rec("legacy", .nonConsumable, exp: nil)]), .legacyUnlock) }
    func testRevokedEarlierUnlockLocks() { XCTAssertEqual(access([rec("legacy", .nonConsumable, exp: nil, revoked: true)]), .locked) }
    func testOldTrialOnlyUntilItEnds() {
        XCTAssertTrue(access([rec("trial7", .nonConsumable, exp: nil, bought: -86_400)]).canPlay)
        XCTAssertEqual(access([rec("trial7", .nonConsumable, exp: nil, bought: -8 * 86_400)]), .locked)
    }

    func testCelebrateOnlyNewVerifiedPurchases() {
        XCTAssertTrue(EntitlementRules.shouldCelebrate(origin: .purchase, verified: true, transactionID: 9, celebrated: [], nowCanPlay: true))
        XCTAssertFalse(EntitlementRules.shouldCelebrate(origin: .purchase, verified: true, transactionID: 9, celebrated: [9], nowCanPlay: true), "never twice")
        XCTAssertFalse(EntitlementRules.shouldCelebrate(origin: .restore, verified: true, transactionID: 9, celebrated: [], nowCanPlay: true))
        XCTAssertFalse(EntitlementRules.shouldCelebrate(origin: .launch, verified: true, transactionID: 9, celebrated: [], nowCanPlay: true))
        XCTAssertFalse(EntitlementRules.shouldCelebrate(origin: .update, verified: true, transactionID: 9, celebrated: [], nowCanPlay: true))
        XCTAssertFalse(EntitlementRules.shouldCelebrate(origin: .purchase, verified: false, transactionID: 9, celebrated: [], nowCanPlay: true))
        XCTAssertFalse(EntitlementRules.shouldCelebrate(origin: .purchase, verified: true, transactionID: 9, celebrated: [], nowCanPlay: false))
    }

    func testSavingsIsComputedAndRoundedDown() {
        XCTAssertEqual(EntitlementRules.quarterlySavingsPercent(quarterly: Decimal(string: "38.99")!, weekly: Decimal(string: "6.99")!), 57)
        XCTAssertNil(EntitlementRules.quarterlySavingsPercent(quarterly: 100, weekly: 5), "no saving, no badge")
        XCTAssertNil(EntitlementRules.quarterlySavingsPercent(quarterly: 0, weekly: 6.99))
    }

    func testTermsAndButtons() {
        let trial = EntitlementRules.renewalTerms(planName: "OOPSY Premium", price: "A$38.99", period: "3 months", trialDays: 3)
        XCTAssertTrue(trial.hasPrefix("Free for 3 days, then A$38.99 every 3 months."))
        XCTAssertTrue(trial.contains("24 hours"))
        XCTAssertTrue(EntitlementRules.renewalTerms(planName: "OOPSY Premium", price: "A$6.99", period: "week", trialDays: nil).hasPrefix("A$6.99 every week."))
        XCTAssertEqual(EntitlementRules.callToAction(trialDays: 3, price: "A$38.99", period: "3 months"), "Start 3-day free trial")
        XCTAssertEqual(EntitlementRules.callToAction(trialDays: nil, price: "A$6.99", period: "week"), "Subscribe for A$6.99/week")
    }

    func testNoFreeGameAndNoReleaseOverride() {
        XCTAssertTrue(AccessState.freeTemplates.isEmpty)
        XCTAssertTrue(GameCatalog.all.allSatisfy { !$0.isFree })
    }
}

final class LearningProfileTests: XCTestCase {
    func testNicknameIsCleanedAndOptional() {
        XCTAssertNil(LearningProfile.clean(nil)); XCTAssertNil(LearningProfile.clean("   ")); XCTAssertNil(LearningProfile.clean("123 <>"))
        XCTAssertEqual(LearningProfile.clean(" Mia-Rose "), "Mia-Rose")
        XCTAssertEqual(LearningProfile.clean(String(repeating: "a", count: 40))?.count, 16)
    }

    func testPicksFollowInterestsAgeAndStage() {
        let ids = ["abc", "counting", "fingerPaint", "shadowMatch", "traceLetters"]
        let entries = ids.compactMap(GameCatalog.entry(id:))
        var p = LearningProfile(age: 2, nickname: nil, interests: [.lettersWords], stage: .starting)
        XCTAssertEqual(Recommender.picks(from: entries, profile: p, limit: 1).first?.id, "abc", "letters, age 2, starting")
        p.interests = [.creativity]
        XCTAssertEqual(Recommender.picks(from: entries, profile: p, limit: 1).first?.id, "fingerPaint")
        p.interests = [.lettersWords]; p.age = 5; p.stage = .confident
        XCTAssertEqual(Recommender.picks(from: entries, profile: p, limit: 1).first?.id, "traceLetters", "older and confident: the harder letters game")
    }

    func testPicksOnlyComeFromWhatIsPassedIn() {
        let visible = [GameCatalog.entry(id: "abc")!]
        let p = LearningProfile(age: 4, nickname: nil, interests: [.numbersShapes], stage: .exploring)
        XCTAssertEqual(Recommender.picks(from: visible, profile: p).map(\.id), ["abc"], "never suggests a hidden route")
    }

    func testEveryRouteHasTagsOrSafeDefaults() {
        for e in GameCatalog.all { XCTAssertFalse(Recommender.tags(for: e.id).interests.isEmpty, e.id) }
    }
}

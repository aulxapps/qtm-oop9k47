import XCTest
import StoreKit
import StoreKitTest
@testable import PoopMachine

/// OOPSY Premium against a LOCAL StoreKit fixture (PoopMachineTests/OOPSYPremium.storekit, test IDs only): no network,
/// no App Store Connect, no real money. Proves the same mapping the app uses (Store.record → EntitlementRules).
@MainActor
final class StoreKitFixtureTests: XCTestCase {
    private let q = "oopsy.test.premium.quarterly", w = "oopsy.test.premium.weekly", legacy = "oopsy.test.legacy.fullunlock"
    private var session: SKTestSession!

    override func setUp() async throws {
        session = try SKTestSession(configurationFileNamed: "OOPSYPremium")
        session.resetToDefaultState()
        session.clearTransactions()
        session.disableDialogs = true
        session.askToBuyEnabled = false
        // Diagnostic only: if StoreKit returns no fixture products, say where the configuration came from.
        let loaded = try await Product.products(for: [q, w, legacy])
        if loaded.isEmpty {
            let url = Bundle(for: Self.self).url(forResource: "OOPSYPremium", withExtension: "storekit")
            print("STOREKIT-DIAG products=0 configURL=\(url?.path ?? "nil") storefront=\(session.storefront) locale=\(session.locale.identifier)")
        }
    }

    private func access() async -> EntitlementRules.Access {
        var recs: [EntitlementRules.Record] = []
        for await r in Transaction.currentEntitlements { if case .verified(let tx) = r { recs.append(Store.record(tx)) } }
        return EntitlementRules.access(recs, now: Date(), subscriptionIDs: [q, w], legacyUnlockID: legacy, legacyTrialID: "none", legacyTrialDays: 7)
    }

    private func buy(_ id: String) async throws -> Transaction? {
        guard let p = try await Product.products(for: [id]).first else { XCTFail("fixture product \(id) missing"); return nil }
        guard case .success(.verified(let tx)) = try await p.purchase() else { return nil }
        await tx.finish()
        return tx
    }

    func testPricesTrialAndSavingsComeFromStoreKit() async throws {
        let ps = try await Product.products(for: [q, w])
        let qp = try XCTUnwrap(ps.first { $0.id == q }), wp = try XCTUnwrap(ps.first { $0.id == w })
        XCTAssertEqual(qp.subscription?.introductoryOffer?.paymentMode, .freeTrial)
        XCTAssertNil(wp.subscription?.introductoryOffer, "weekly has no trial")
        let eligible = await qp.subscription?.isEligibleForIntroOffer
        XCTAssertEqual(eligible, true)
        XCTAssertEqual(EntitlementRules.quarterlySavingsPercent(quarterly: qp.price, weekly: wp.price), 57)
    }

    func testLockedThenTrialThenExpiryLocksAgain() async throws {
        let before = await access(); XCTAssertEqual(before, .locked)
        _ = try await buy(q)
        let during = await access()
        guard case .subscribed(let id, _, let trial) = during else { return XCTFail("not subscribed: \(during)") }
        XCTAssertEqual(id, q); XCTAssertTrue(trial, "first 3-month purchase starts the free trial")
        try session.expireSubscription(productIdentifier: q)
        // StoreKit delivers expiration asynchronously, just like revocation. Require the same locked state.
        var after = await access()
        for _ in 0..<40 where after != .locked { try await Task.sleep(nanoseconds: 250_000_000); after = await access() }
        XCTAssertEqual(after, .locked)
    }

    func testRefundLocks() async throws {
        let bought = try await buy(w)                       // await cannot run inside XCTUnwrap's autoclosure
        let tx = try XCTUnwrap(bought)
        let paid = await access(); XCTAssertTrue(paid.canPlay)
        try session.refundTransaction(identifier: UInt(tx.id))
        // StoreKit delivers the revocation asynchronously (build 6b158dec read the entitlement ~immediately and still
        // saw it): wait up to 10 s for it to land, as the app does via Transaction.updates, then require locked.
        var after = await access()
        for _ in 0..<40 where after != .locked { try await Task.sleep(nanoseconds: 250_000_000); after = await access() }
        XCTAssertEqual(after, .locked)
    }

    func testAskToBuyIsPendingAndUnlocksNothing() async throws {
        session.askToBuyEnabled = true
        let found = try await Product.products(for: [w])
        let p = try XCTUnwrap(found.first)
        let result = try await p.purchase()
        guard case .pending = result else { return XCTFail("expected pending, got \(result)") }
        let a = await access(); XCTAssertEqual(a, .locked)
    }

    func testEarlierOneTimeUnlockKeepsPlaying() async throws {
        _ = try await buy(legacy)
        let a = await access(); XCTAssertEqual(a, .legacyUnlock)
    }
}

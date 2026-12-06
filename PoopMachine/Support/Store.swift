import Foundation
import StoreKit

/// OOPSY Premium (StoreKit 2). Every game needs an active entitlement: a verified, unexpired, unrevoked
/// subscription to one of the plans in `SubscriptionConfig`, or the earlier one-time unlock (kept forever for families
/// who bought it; the old free 7-day trial product is honoured only until it ends). There is no free game, no free
/// demo, and release builds have no developer override. Purchases only start from the paywall, which sits behind the
/// parental gate (Kids category rule). Success is only ever reported for a transaction StoreKit verified.
@MainActor
final class Store: ObservableObject {
    static let shared = Store()

    enum PurchaseState: Equatable {
        case idle
        case purchasing(String)                 // product ID: Oopsy's wand is waving, waiting for StoreKit
        case pending                            // Ask to Buy / SCA: waiting for approval, nothing unlocked
        case cancelled
        case failed(String)
        case activated(celebrate: Bool)         // verified and playable
    }

    /// Internal TestFlight builds only, while the subscription IDs are not configured: the EXISTING one-time unlock
    /// product, bought for free in the TestFlight sandbox, so testers get a real verified entitlement. Never in App
    /// Store builds (OOPSY_INTERNAL is set only by the Codemagic internal workflow).
    @Published private(set) var internalTesterUnlock: Product?
    @Published private(set) var quarterly: Product?
    @Published private(set) var weekly: Product?
    @Published private(set) var trialEligible = false
    @Published private(set) var access: EntitlementRules.Access = .locked
    @Published private(set) var productsLoaded = false
    @Published private(set) var productsError: String?
    @Published private(set) var purchaseState: PurchaseState = .idle
    @Published private(set) var busy = false
    @Published var message: String?

    private var updatesTask: Task<Void, Never>?
    private var expiryTask: Task<Void, Never>?
    private static let celebratedKey = "oopsyCelebratedTransactions"

    var hasFullAccess: Bool { access.canPlay }
    var products: [Product] { [quarterly, weekly].compactMap { $0 } }

    /// Days of the 3-month plan's free trial, only when StoreKit says this Apple ID is eligible.
    var quarterlyTrialDays: Int? {
        guard trialEligible, let offer = quarterly?.subscription?.introductoryOffer, offer.paymentMode == .freeTrial else { return nil }
        return Self.days(offer.period)
    }

    var savingsPercent: Int? {
        guard let q = quarterly, let w = weekly, q.priceFormatStyle.currencyCode == w.priceFormatStyle.currencyCode else { return nil }
        return EntitlementRules.quarterlySavingsPercent(quarterly: q.price, weekly: w.price)
    }

    func start() {
        guard updatesTask == nil else { return }
        updatesTask = Task { [weak self] in
            for await result in Transaction.updates {
                if case .verified(let tx) = result { await tx.finish() }
                await self?.refresh(origin: .update)
            }
        }
        Task {
            await refresh(origin: .launch)
            await loadProducts()
        }
    }

    func loadProducts() async {
        productsError = nil
        guard SubscriptionConfig.configured, let qid = SubscriptionConfig.quarterlyID, let wid = SubscriptionConfig.weeklyID else {
            #if OOPSY_INTERNAL
            internalTesterUnlock = try? await Product.products(for: [SubscriptionConfig.legacyUnlockID]).first
            #endif
            productsLoaded = true
            productsError = "Plans aren't available yet. Please try again later."
            return
        }
        do {
            let found = try await Product.products(for: [qid, wid])
            quarterly = found.first { $0.id == qid }
            weekly = found.first { $0.id == wid }
            if let q = quarterly { trialEligible = await q.subscription?.isEligibleForIntroOffer ?? false }
            if quarterly == nil || weekly == nil { productsError = "Plans aren't available right now. Please try again later." }
        } catch {
            productsError = "Couldn't reach the App Store. Check the internet connection and try again."
        }
        productsLoaded = true
    }

    /// Reads every current entitlement, keeps only verified ones, and decides access with `EntitlementRules`.
    @discardableResult
    func refresh(origin: EntitlementRules.Origin = .launch) async -> EntitlementRules.Access {
        var records: [EntitlementRules.Record] = []
        for await result in Transaction.currentEntitlements {
            guard case .verified(let tx) = result else { continue }        // unverified never unlocks anything
            records.append(Self.record(tx))
        }
        let a = EntitlementRules.access(records, now: Date(), subscriptionIDs: SubscriptionConfig.subscriptionIDs,
                                        legacyUnlockID: SubscriptionConfig.legacyUnlockID, legacyTrialID: SubscriptionConfig.legacyTrialID,
                                        legacyTrialDays: SubscriptionConfig.legacyTrialDays)
        access = a
        publishAccess()
        scheduleExpiryCheck()
        return a
    }

    /// Locks again the moment a subscription or the old trial runs out while the app is open.
    private func scheduleExpiryCheck() {
        expiryTask?.cancel()
        let until: Date?
        switch access {
        case .subscribed(_, let u, _): until = u
        case .legacyTrial(let u): until = u
        default: until = nil
        }
        guard let end = until else { return }
        expiryTask = Task { [weak self] in
            let wait = max(1, end.timeIntervalSinceNow + 1)
            try? await Task.sleep(nanoseconds: UInt64(min(wait, 86_400) * 1_000_000_000))
            guard !Task.isCancelled else { return }
            await self?.refresh(origin: .update)
        }
    }

    func publishAccess() {
        var full = access.canPlay
        #if DEBUG
        full = full || LaunchOptions.unlockAll                  // screenshots/UI tests only; never in Release
        #endif
        if AccessState.fullAccess != full {
            AccessState.fullAccess = full
            NotificationCenter.default.post(name: AccessState.changed, object: nil)
        }
        objectWillChange.send()
    }

    func buy(_ product: Product) async {
        guard !busy else { return }
        busy = true
        purchaseState = .purchasing(product.id)
        defer { busy = false }
        do {
            switch try await product.purchase() {
            case .success(let verification):
                guard case .verified(let tx) = verification else {
                    purchaseState = .failed("The App Store couldn't confirm this purchase, so nothing was unlocked. Please try again or restore purchases.")
                    return
                }
                await tx.finish()
                let a = await refresh(origin: .purchase)
                if a.canPlay {
                    let celebrate = EntitlementRules.shouldCelebrate(origin: .purchase, verified: true, transactionID: tx.id,
                                                                     celebrated: celebrated, nowCanPlay: true)
                    if celebrate { markCelebrated(tx.id) }
                    purchaseState = .activated(celebrate: celebrate)
                } else {
                    purchaseState = .failed("The purchase finished but no active plan was found. Please try Restore purchases.")
                }
            case .pending:
                purchaseState = .pending
            case .userCancelled:
                purchaseState = .cancelled
            @unknown default:
                purchaseState = .failed("Something unexpected happened. Nothing was charged by OOPSY. Please try again.")
            }
        } catch {
            purchaseState = .failed("The purchase didn't go through. Please check the connection and try again.")
        }
    }

    func restore() async {
        guard !busy else { return }
        busy = true
        defer { busy = false }
        do { try await AppStore.sync() } catch {
            message = "Couldn't reach the App Store to restore. Please try again."
            return
        }
        let a = await refresh(origin: .restore)
        message = a.canPlay ? "Welcome back! Your plan is active again." : "No active plan was found for this Apple ID."
    }

    func resetPurchaseState() { purchaseState = .idle }

    // MARK: Helpers

    private var celebrated: Set<UInt64> {
        Set((UserDefaults.standard.stringArray(forKey: Self.celebratedKey) ?? []).compactMap(UInt64.init))
    }
    private func markCelebrated(_ id: UInt64) {
        var s = UserDefaults.standard.stringArray(forKey: Self.celebratedKey) ?? []
        s.append(String(id)); UserDefaults.standard.set(Array(s.suffix(20)), forKey: Self.celebratedKey)
    }

    /// Internal (not private) so the StoreKit fixture tests map real test transactions with the same code.
    static func record(_ tx: Transaction) -> EntitlementRules.Record {
        let kind: EntitlementRules.Record.Kind
        switch tx.productType {
        case .autoRenewable: kind = .subscription
        case .nonConsumable: kind = .nonConsumable
        default: kind = .other
        }
        var intro = false
        if #available(iOS 17.2, *) { intro = tx.offer?.type == .introductory } else { intro = tx.offerType == .introductory }
        return .init(productID: tx.productID, kind: kind, transactionID: tx.id, purchaseDate: tx.purchaseDate,
                     expirationDate: tx.expirationDate, revocationDate: tx.revocationDate, isUpgraded: tx.isUpgraded, isIntroOffer: intro)
    }

    static func days(_ p: Product.SubscriptionPeriod) -> Int {
        switch p.unit {
        case .day: return p.value
        case .week: return p.value * 7
        case .month: return p.value * 30
        case .year: return p.value * 365
        @unknown default: return p.value
        }
    }

    static func periodText(_ p: Product.SubscriptionPeriod?) -> String {
        guard let p else { return "period" }
        let unit: String
        switch p.unit {
        case .day: unit = "day"
        case .week: unit = "week"
        case .month: unit = "month"
        case .year: unit = "year"
        @unknown default: unit = "period"
        }
        return p.value == 1 ? unit : "\(p.value) \(unit)s"
    }
}

/// Snapshot of access that the (non-isolated) game engine can read on the main thread.
enum AccessState {
    static var fullAccess = false
    static let changed = Notification.Name("AccessStateChanged")
    /// No game is free: every game needs OOPSY Premium (owner decision, 6 Dec 2026).
    static let freeTemplates: [GameTemplate] = []
}

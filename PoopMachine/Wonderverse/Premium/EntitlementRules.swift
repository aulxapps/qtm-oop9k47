import Foundation

/// Pure rules for who may play (no StoreKit types, so they are unit-tested directly).
enum EntitlementRules {
    struct Record: Equatable {
        enum Kind: Equatable { case subscription, nonConsumable, other }
        let productID: String
        let kind: Kind
        let transactionID: UInt64
        let purchaseDate: Date
        let expirationDate: Date?
        let revocationDate: Date?
        let isUpgraded: Bool
        let isIntroOffer: Bool
    }

    enum Access: Equatable {
        case locked
        case subscribed(productID: String, until: Date, inTrial: Bool)
        case legacyUnlock
        case legacyTrial(until: Date)
        var canPlay: Bool { self != .locked }
    }

    /// Only VERIFIED transactions reach this function (the Store drops unverified ones).
    static func access(_ records: [Record], now: Date, subscriptionIDs: Set<String>, legacyUnlockID: String,
                       legacyTrialID: String, legacyTrialDays: Int) -> Access {
        let live = records.filter { $0.revocationDate == nil && !$0.isUpgraded }
        if let s = live.filter({ $0.kind == .subscription && subscriptionIDs.contains($0.productID) })
            .compactMap({ r -> (Record, Date)? in r.expirationDate.map { (r, $0) } })
            .filter({ $0.1 > now }).max(by: { $0.1 < $1.1 }) {
            return .subscribed(productID: s.0.productID, until: s.1, inTrial: s.0.isIntroOffer)
        }
        if live.contains(where: { $0.productID == legacyUnlockID && $0.kind == .nonConsumable }) { return .legacyUnlock }
        if let t = live.first(where: { $0.productID == legacyTrialID }) {
            let end = t.purchaseDate.addingTimeInterval(Double(legacyTrialDays) * 86_400)
            if end > now { return .legacyTrial(until: end) }
        }
        return .locked
    }

    /// The dance plays only for a brand-new activation the child's grown-up just bought: never for a restore, a
    /// renewal, a relaunch, or a transaction that was already celebrated.
    enum Origin { case purchase, restore, update, launch }
    static func shouldCelebrate(origin: Origin, verified: Bool, transactionID: UInt64, celebrated: Set<UInt64>, nowCanPlay: Bool) -> Bool {
        origin == .purchase && verified && nowCanPlay && !celebrated.contains(transactionID)
    }

    /// Whole-percent saving of the 3-month plan against 13 weeks of the weekly plan, rounded DOWN so it is never
    /// overstated. nil if there is no real saving (or prices are missing). A$38.99 vs A$6.99 → 57.
    static func quarterlySavingsPercent(quarterly: Decimal, weekly: Decimal) -> Int? {
        guard quarterly > 0, weekly > 0 else { return nil }
        let thirteenWeeks = weekly * 13
        let ratio = NSDecimalNumber(decimal: quarterly / thirteenWeeks).doubleValue
        let pct = Int(floor((1 - ratio) * 100))
        return pct > 0 ? pct : nil
    }

    /// The plan text the parent reads before buying. Prices come from StoreKit (localised); nothing is struck through.
    static func renewalTerms(planName: String, price: String, period: String, trialDays: Int?) -> String {
        let start = trialDays.map { "Free for \($0) days, then \(price) every \(period)." } ?? "\(price) every \(period)."
        return start + " Payment is charged to your Apple ID" + (trialDays == nil ? " when you confirm" : " when the trial ends")
            + ". \(planName) renews automatically unless cancelled at least 24 hours before the end of the current period."
            + " Manage or cancel any time in your Apple ID settings."
    }

    static func callToAction(trialDays: Int?, price: String, period: String) -> String {
        trialDays.map { "Start \($0)-day free trial" } ?? "Subscribe for \(price)/\(period)"
    }
}

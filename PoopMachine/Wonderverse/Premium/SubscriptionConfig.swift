import Foundation

/// The OOPSY Premium plans (owner-approved, 6 Dec 2026). Both products exist in App Store Connect (app 6841932192,
/// subscription group "OOPSY Premium" 22669033), created 6 Dec 2026 under the owner's written permission; the IDs below
/// are copied exactly from App Store Connect (see docs/SUBSCRIPTIONS.md). Nothing is guessed or faked.
enum SubscriptionConfig {
    /// A$38.99 every 3 months, 3-day free trial (introductory offer) for eligible new subscribers. Default plan.
    static let quarterlyProductID: String? = "com.deepaul.poopmachine.premium.quarterly"   // Apple ID 6843649885
    /// A$6.99 every week, no trial.
    static let weeklyProductID: String? = "com.deepaul.poopmachine.premium.weekly"         // Apple ID 6843651692
    /// Both plans must live in ONE subscription group so a family can switch plans without double billing.
    static let subscriptionGroupNote = "OOPSY Premium"

    /// Earlier one-time products. Not sold any more, but families who already bought the unlock keep every game.
    /// (The old free 7-day trial product is honoured only until it runs out.)
    static var legacyUnlockID: String { (Bundle.main.bundleIdentifier ?? "com.example.poopmachine") + ".fullunlock" }
    static var legacyTrialID: String { (Bundle.main.bundleIdentifier ?? "com.example.poopmachine") + ".trial7" }
    static let legacyTrialDays = 7

    #if DEBUG
    /// Debug builds only: IDs from docs/storekit/OOPSY-Test.storekit, used with `-storeKitTest YES` while that file
    /// is selected in the Xcode scheme. Release builds never see these.
    static let testQuarterlyID = "oopsy.test.premium.quarterly"
    static let testWeeklyID = "oopsy.test.premium.weekly"
    static var usesTestProducts: Bool { UserDefaults.standard.bool(forKey: "storeKitTest") }
    #endif

    static var quarterlyID: String? {
        #if DEBUG
        if usesTestProducts { return testQuarterlyID }
        #endif
        return quarterlyProductID
    }
    static var weeklyID: String? {
        #if DEBUG
        if usesTestProducts { return testWeeklyID }
        #endif
        return weeklyProductID
    }
    static var subscriptionIDs: Set<String> { Set([quarterlyID, weeklyID].compactMap { $0 }) }
    static var configured: Bool { quarterlyID != nil && weeklyID != nil }

    /// Grown-up links shown on the paywall (behind the parental gate). The App Store standard licence applies unless
    /// the owner supplies a custom EULA. The privacy policy must be hosted by the owner before release (nil = not yet).
    static let termsURL = URL(string: "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/")!
    static let privacyPolicyURL: URL? = nil
}

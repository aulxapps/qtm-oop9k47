import Foundation
import StoreKit

/// One-time purchase model (StoreKit 2), following App Review Guideline 3.1.1:
///  • "7-day Trial": a FREE non-consumable in-app purchase. Starting it unlocks every game for 7 days.
///    Because it's an App Store transaction, the trial survives reinstalls and can't be restarted.
///  • "Unlock All Games": a paid non-consumable (A$11.99), yours forever, restorable.
///  • Free forever, no purchase: Bubble Pop, ABC and Flush the Toilet.
/// Purchases only happen inside Parent Settings, behind the parental gate (Kids category rule).
@MainActor
final class Store: ObservableObject {
    static let shared = Store()

    static var unlockID: String { (Bundle.main.bundleIdentifier ?? "com.example.poopmachine") + ".fullunlock" }
    static var trialID: String { (Bundle.main.bundleIdentifier ?? "com.example.poopmachine") + ".trial7" }
    static let trialDays = 7

    @Published private(set) var unlockProduct: Product?
    @Published private(set) var trialProduct: Product?
    @Published private(set) var purchased = false
    @Published private(set) var trialStart: Date?
    @Published private(set) var busy = false
    @Published var message: String?

    private var updatesTask: Task<Void, Never>?

    var trialEnd: Date? { trialStart?.addingTimeInterval(Double(Self.trialDays) * 86_400) }
    var trialActive: Bool { trialEnd.map { Date() < $0 } ?? false }
    var trialUsed: Bool { trialStart != nil }
    var trialDaysLeft: Int {
        guard let end = trialEnd else { return 0 }
        return max(0, Int(ceil(end.timeIntervalSinceNow / 86_400)))
    }
    var hasFullAccess: Bool { purchased || trialActive }

    func start() {
        guard updatesTask == nil else { return }
        updatesTask = Task { [weak self] in
            for await result in Transaction.updates {
                if case .verified(let tx) = result { await tx.finish() }
                await self?.refresh()
            }
        }
        Task {
            await refresh()
            await loadProducts()
        }
    }

    func loadProducts() async {
        do {
            let products = try await Product.products(for: [Self.unlockID, Self.trialID])
            unlockProduct = products.first { $0.id == Self.unlockID }
            trialProduct = products.first { $0.id == Self.trialID }
        } catch {
            message = "Couldn't reach the App Store. Check your internet connection."
        }
    }

    func refresh() async {
        var bought = false
        var trial: Date?
        for await result in Transaction.currentEntitlements {
            guard case .verified(let tx) = result, tx.revocationDate == nil else { continue }
            if tx.productID == Self.unlockID { bought = true }
            if tx.productID == Self.trialID { trial = tx.purchaseDate }
        }
        purchased = bought
        trialStart = trial
        publishAccess()
    }

    /// Re-check after the trial may have expired (e.g. coming back to the app days later).
    func publishAccess() {
        let full = hasFullAccess || LaunchOptions.unlockAll
        if AccessState.fullAccess != full {
            AccessState.fullAccess = full
            NotificationCenter.default.post(name: AccessState.changed, object: nil)
        }
    }

    func buy(_ product: Product) async {
        busy = true
        defer { busy = false }
        do {
            switch try await product.purchase() {
            case .success(let verification):
                if case .verified(let tx) = verification { await tx.finish() }
                await refresh()
                if purchased { message = "Thank you! Every game is unlocked forever. 🎉" }
                else if trialActive { message = "Your 7-day free trial has started. Enjoy every game! 🎉" }
            case .pending:
                message = "Waiting for approval (Ask to Buy)."
            case .userCancelled:
                break
            @unknown default:
                break
            }
        } catch {
            message = "Purchase didn't go through. Please try again."
        }
    }

    func restore() async {
        busy = true
        defer { busy = false }
        try? await AppStore.sync()
        await refresh()
        message = purchased ? "Purchase restored. Every game is unlocked. 🎉" : "No previous purchase found for this Apple ID."
    }
}

/// Snapshot of access that the (non-isolated) game engine can read on the main thread.
enum AccessState {
    static var fullAccess = false
    static let changed = Notification.Name("AccessStateChanged")
    static let freeTemplates: [GameTemplate] = [.bubblePop, .abc, .flush]
}

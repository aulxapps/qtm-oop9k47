import Foundation

/// Optional launch arguments, used by the screenshot workflow (e.g. `-forceTemplate 3 -skipWelcome YES`).
/// iOS puts `-key value` launch arguments into UserDefaults automatically. Normal launches have none.
enum LaunchOptions {
    private static let d = UserDefaults.standard

    static var forcedTemplate: GameTemplate? {
        guard let s = d.string(forKey: "forceTemplate"), let i = Int(s) else { return nil }
        return GameTemplate(rawValue: i)
    }

    static var fixedSeed: UInt64? {
        guard let s = d.string(forKey: "screenshotSeed"), let v = UInt64(s) else { return nil }
        return v
    }

    static var skipWelcome: Bool { d.bool(forKey: "skipWelcome") }
    static var demo: Bool { d.bool(forKey: "demo") }
    static var unlockAll: Bool { d.bool(forKey: "unlockAll") }
    static var openScreen: String? { d.string(forKey: "openScreen") }
}

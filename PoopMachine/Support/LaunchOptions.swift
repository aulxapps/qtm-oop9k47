import Foundation

/// Optional launch arguments, used by the screenshot workflow (e.g. `-forceTemplate 3 -skipWelcome YES`).
/// iOS puts `-key value` launch arguments into UserDefaults automatically. Normal launches have none.
enum LaunchOptions {
    private static let d = UserDefaults.standard

    /// Screenshot pipeline only (Debug builds): a Release build never opens the old feed or a game outside the release.
    static var forcedTemplate: GameTemplate? {
        #if DEBUG
        guard let s = d.string(forKey: "forceTemplate"), let i = Int(s) else { return nil }
        return GameTemplate(rawValue: i)
        #else
        return nil
        #endif
    }

    static var fixedSeed: UInt64? {
        guard let s = d.string(forKey: "screenshotSeed"), let v = UInt64(s) else { return nil }
        return v
    }

    static var skipWelcome: Bool { d.bool(forKey: "skipWelcome") }
    /// Developer art gallery (Debug builds only).
    static var cartoonGallery: Bool {
        #if DEBUG
        return d.bool(forKey: "cartoonGallery")
        #else
        return false
        #endif
    }
    static var demo: Bool { d.bool(forKey: "demo") }
    /// Screenshot/UI-test unlock. DEBUG builds only: a Release build can never unlock games without a real plan.
    static var unlockAll: Bool {
        #if DEBUG
        return d.bool(forKey: "unlockAll")
        #else
        return false
        #endif
    }
    /// 0 night, 1 pastel, 2 bold, 3 deep (screenshots use pastel for a light, consistent look).
    static var paletteStyle: Int? {
        guard let s = d.string(forKey: "paletteStyle"), let v = Int(s), (0..<4).contains(v) else { return nil }
        return v
    }
    static var openScreen: String? { d.string(forKey: "openScreen") }
    /// Wonderverse start screen for screenshots: "home", "learn", "fun" or "game:<catalogID>".
    static var startScreen: String? { d.string(forKey: "startScreen") }
    /// UI tests only: open an Alphabet Village room directly ("a"…"z") and place room objects deterministically.
    static var openRoom: Character? { d.string(forKey: "openRoom")?.lowercased().first }
    /// UI tests only: open a My First 500 Words group directly (group id, e.g. "farm").
    static var openGroup: String? { d.string(forKey: "openGroup") }
    static var uiTestLayout: Bool { d.bool(forKey: "uiTestLayout") }
}

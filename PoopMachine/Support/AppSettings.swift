import UIKit

/// Parent-controlled settings, stored in UserDefaults and read by @AppStorage in the parent screens.
enum AppSettings {
    enum Keys {
        static let soundEnabled = "soundEnabled"
        static let volume = "volume"
        static let hapticsEnabled = "hapticsEnabled"
        static let keepAwake = "keepAwake"
        static let musicEnabled = "musicEnabled"
        static let voiceEnabled = "voiceEnabled"
        static let hasSeenGuidedAccessGuide = "hasSeenGuidedAccessGuide"
        /// Optional parent play-time limit in minutes (0 = off).
        static let sessionLimitMinutes = "sessionLimitMinutes"
    }

    static func registerDefaults() {
        UserDefaults.standard.register(defaults: [
            Keys.soundEnabled: true,
            Keys.volume: 0.8,
            Keys.hapticsEnabled: true,
            Keys.keepAwake: true,
            Keys.musicEnabled: true,
            Keys.voiceEnabled: true,
            Keys.hasSeenGuidedAccessGuide: false,
            Keys.sessionLimitMinutes: 0,
        ])
    }

    static var soundEnabled: Bool { UserDefaults.standard.bool(forKey: Keys.soundEnabled) }
    static var volume: Double { UserDefaults.standard.double(forKey: Keys.volume) }
    static var musicEnabled: Bool { UserDefaults.standard.bool(forKey: Keys.musicEnabled) }
    static var voiceEnabled: Bool { UserDefaults.standard.bool(forKey: Keys.voiceEnabled) }
    static var hapticsEnabled: Bool { UserDefaults.standard.bool(forKey: Keys.hapticsEnabled) }
}

/// UIKit feedback generators live on the main actor.
@MainActor
private final class HapticsBox {
    static let shared = HapticsBox()
    let soft = UIImpactFeedbackGenerator(style: .soft)
    let rigid = UIImpactFeedbackGenerator(style: .rigid)
    let notifier = UINotificationFeedbackGenerator()
    var lastTap: CFTimeInterval = 0
}

/// Gentle haptics. All game code runs on the main thread (touches + Canvas rendering).
enum Haptics {
    static func tap() {
        guard AppSettings.hapticsEnabled else { return }
        MainActor.assumeIsolated {
            let box = HapticsBox.shared
            let now = CACurrentMediaTime()
            guard now - box.lastTap > 0.045 else { return }
            box.lastTap = now
            box.soft.impactOccurred(intensity: 0.7)
        }
    }

    static func thump() {
        guard AppSettings.hapticsEnabled else { return }
        MainActor.assumeIsolated { HapticsBox.shared.rigid.impactOccurred(intensity: 0.9) }
    }

    static func success() {
        guard AppSettings.hapticsEnabled else { return }
        MainActor.assumeIsolated { HapticsBox.shared.notifier.notificationOccurred(.success) }
    }

    static func error() {
        guard AppSettings.hapticsEnabled else { return }
        MainActor.assumeIsolated { HapticsBox.shared.notifier.notificationOccurred(.error) }
    }
}

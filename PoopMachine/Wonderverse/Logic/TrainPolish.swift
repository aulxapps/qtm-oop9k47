import CoreGraphics
import Foundation

/// Magical Train Journey (`trainJourney`) phase 2 polish (ChatGPT flagship review): steam from the engine and a held
/// arrival at the farm.
enum TrainPolish {
    /// A tap on the engine lets out this many puffs, each about this share of the screen width, fading over `puffFade`.
    static let tapPuffs = 3
    static let puffShare: CGFloat = 0.04
    static let puffFade: TimeInterval = 0.8
    /// While running, one puff at most this often at full speed; slower trains puff less (never when stopped).
    static func puffInterval(speed: CGFloat) -> TimeInterval? { speed < 0.2 ? nil : 0.55 / Double(min(1.1, speed)) }
    /// Passengers bounce one after another, then the farm view is held.
    static let bounceStagger: TimeInterval = 0.3
    static let arrivalHold: TimeInterval = 2.0
}

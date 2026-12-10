import CoreGraphics
import Foundation

/// Phase 2 polish for Dinosaur Nursery (art/review/chatgpt_game_review/phase2_flagships.txt): a hatched baby rises out
/// of its shell and stretches while it says hello, and the other eggs wait a moment so the hatch is enjoyed. Pure.
enum DinoNurseryPolish {
    /// How far the baby rises, as a share of its size, and how much it stretches upward.
    static let rise: CGFloat = 0.15
    static let stretch: CGFloat = 0.1
    /// The other eggs rest this long after a hatch (taps meanwhile only twinkle).
    static let hold: TimeInterval = 2
    static func eggsRest(now: TimeInterval, until: TimeInterval) -> Bool { now < until }
}

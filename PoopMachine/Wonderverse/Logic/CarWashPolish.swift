import CoreGraphics
import Foundation

/// Phase 2 polish for Car Wash (art/review/chatgpt_game_review/phase2_flagships.txt): when the last dirty patch is
/// gone, one soft reflection sweeps across the whole car, the suspension bounces, and the clean car is held a moment
/// before the paint tools come up. Pure.
enum CarWashPolish {
    /// The sweep crosses the car once in this time, from just left of the body to just right of it.
    static let sweep: TimeInterval = 0.8
    static func sweepPath(carWidth w: CGFloat) -> (from: CGFloat, to: CGFloat) { (-w * 0.55, w * 0.55) }
    /// The clean car is held before the paint tool is chosen for the child.
    static let hold: TimeInterval = 2
}

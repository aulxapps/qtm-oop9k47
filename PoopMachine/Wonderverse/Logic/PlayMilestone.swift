import Foundation

/// Gentle milestones for open free-play games: the play never ends and nothing is ever lost or "wrong", but a
/// natural goal the child reaches on their own gets one warm celebration (once per visit, never a fail state).
enum PlayMilestone {
    /// Colour Lab: the three colours you can only make by mixing.
    static let mixedColours: Set<String> = ["orange", "green", "purple"]
    static func allColoursMixed(_ made: Set<String>) -> Bool { mixedColours.isSubset(of: made) }
    /// Ocean Paradise: every sea friend has had a hello (a tap).
    static let seaFriends: Set<String> = ["fish", "dolphin", "turtle", "octopus", "crab"]
    static func everyoneMet(_ met: Set<String>, of all: Set<String>) -> Bool { !all.isEmpty && all.isSubset(of: met) }
    /// Animal Kingdom: every animal hiding in the bushes has been found.
    static func allFound(hiddenLeft: Int) -> Bool { hiddenLeft == 0 }
    /// Dino Nursery: every egg in the nest has hatched.
    static func allHatched(_ hatched: Int, of eggs: Int) -> Bool { eggs > 0 && hatched >= eggs }
    /// Particle count for a celebration: smaller under Reduce Motion.
    static func burst(calm: Bool) -> Int { calm ? 6 : 22 }
}

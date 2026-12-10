import Foundation

/// The Wonder Machine (`wonderMachine`) rules behind the phase 2 polish (ChatGPT flagship review, adapted to the marble
/// run): one rim light per marble caught, a party and a present reveal at the goal, held long enough to enjoy.
enum WonderMachineLogic {
    /// Marbles in the bucket that start the party.
    static let goal = 10
    /// How many rim lights are on for `inBucket` marbles.
    static func lit(_ inBucket: Int) -> Int { min(max(0, inBucket), goal) }
    static func isParty(_ inBucket: Int) -> Bool { inBucket >= goal }
    /// The present's width as a share of the screen width, and how long the reveal is held.
    static let prizeShare: CGFloat = 0.22
    static let revealHold: TimeInterval = 2.0
}

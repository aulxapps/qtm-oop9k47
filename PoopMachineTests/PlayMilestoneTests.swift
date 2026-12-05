import XCTest
@testable import PoopMachine

/// The gentle free-play milestones (Colour Lab, Ocean Paradise, Animal Kingdom, Dino Nursery).
final class PlayMilestoneTests: XCTestCase {
    func testColourLabNeedsAllThreeMixedColours() {
        XCTAssertFalse(PlayMilestone.allColoursMixed(["orange", "green"]))
        XCTAssertFalse(PlayMilestone.allColoursMixed(["red", "yellow", "blue"]))          // primaries are poured, not mixed
        XCTAssertTrue(PlayMilestone.allColoursMixed(["orange", "green", "purple", "pink"]))
    }
    func testOceanParadiseNeedsEverySeaFriend() {
        XCTAssertFalse(PlayMilestone.everyoneMet(["fish", "dolphin", "turtle", "octopus"], of: PlayMilestone.seaFriends))
        XCTAssertTrue(PlayMilestone.everyoneMet(PlayMilestone.seaFriends.union(["treasure chest"]), of: PlayMilestone.seaFriends))
        XCTAssertFalse(PlayMilestone.everyoneMet(["fish"], of: []))                           // nothing to meet is never a milestone
    }
    func testAnimalKingdomAndDinoNursery() {
        XCTAssertFalse(PlayMilestone.allFound(hiddenLeft: 1)); XCTAssertTrue(PlayMilestone.allFound(hiddenLeft: 0))
        XCTAssertFalse(PlayMilestone.allHatched(2, of: 3)); XCTAssertTrue(PlayMilestone.allHatched(3, of: 3)); XCTAssertFalse(PlayMilestone.allHatched(0, of: 0))
    }
    func testCelebrationIsSmallerUnderReduceMotion() { XCTAssertLessThan(PlayMilestone.burst(calm: true), PlayMilestone.burst(calm: false)) }
}

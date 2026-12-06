import SpriteKit
import XCTest
@testable import PoopMachine

/// Shared particle bursts: Reduce Motion keeps every burst small, and a count of 0 really means none.
final class BurstBudgetTests: XCTestCase {
    func testReduceMotionCapsEveryBurst() {
        XCTAssertEqual(Burst.budget(30, calm: true), 4)
        XCTAssertEqual(Burst.budget(3, calm: true), 3)
        XCTAssertEqual(Burst.budget(30, calm: false), 30)
    }

    func testZeroMeansNoBurst() {
        XCTAssertEqual(Burst.budget(0, calm: false), 0)
        XCTAssertEqual(Burst.budget(-2, calm: true), 0)
        let parent = SKNode()
        Burst.emit(.sparkles, at: .zero, in: parent, count: 0)
        XCTAssertTrue(parent.children.isEmpty, "count 0 used to still emit one particle per colour")
        Burst.emit(.sparkles, at: .zero, in: parent, count: 6)
        XCTAssertEqual(parent.children.count, 1)
    }
}

import XCTest
@testable import PoopMachine

/// `bubbleUniverse` (BubbleUniverseScene): native twin of scripts/check_bubbleUniverse.py.
final class BubbleUniverseGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(BubbleUniverseGame.plans)
        for step in BubbleUniverseGame.plans.joined() {
            XCTAssertNotNil(BubbleUniverseGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(BubbleUniverseGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(BubbleUniverseGame.tools[step.id].flatMap { BubbleUniverseGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

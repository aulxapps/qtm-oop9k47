import XCTest
@testable import PoopMachine

/// `pirateIsland` (PirateIslandScene): native twin of scripts/check_pirateIsland.py.
final class PirateGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(PirateGame.plans)
        for step in PirateGame.plans.joined() {
            XCTAssertNotNil(PirateGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(PirateGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(PirateGame.tools[step.id].flatMap { PirateGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

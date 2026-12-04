import XCTest
@testable import PoopMachine

/// `happyFarm` (HappyFarmScene): native twin of scripts/check_happyFarm.py.
final class FarmGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(FarmGame.plans)
        for step in FarmGame.plans.joined() {
            XCTAssertNotNil(FarmGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(FarmGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(FarmGame.tools[step.id].flatMap { FarmGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

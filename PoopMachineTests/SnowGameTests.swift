import XCTest
@testable import PoopMachine

/// `snowWonderland` (SnowWonderlandScene): native twin of scripts/check_snowWonderland.py.
final class SnowGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(SnowGame.plans)
        for step in SnowGame.plans.joined() {
            XCTAssertNotNil(SnowGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(SnowGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(SnowGame.tools[step.id].flatMap { SnowGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

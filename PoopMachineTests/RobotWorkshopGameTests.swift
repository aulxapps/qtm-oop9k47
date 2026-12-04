import XCTest
@testable import PoopMachine

/// `robotWorkshop` (RobotWorkshopScene): native twin of scripts/check_robotWorkshop.py.
final class RobotWorkshopGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(RobotWorkshopGame.plans)
        for step in RobotWorkshopGame.plans.joined() {
            XCTAssertNotNil(RobotWorkshopGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(RobotWorkshopGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(RobotWorkshopGame.tools[step.id].flatMap { RobotWorkshopGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

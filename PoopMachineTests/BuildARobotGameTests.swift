import XCTest
@testable import PoopMachine

/// `buildARobot` (BuildARobotScene): native twin of scripts/check_buildARobot.py.
final class BuildARobotGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(BuildARobotGame.plans)
        for step in BuildARobotGame.plans.joined() {
            XCTAssertNotNil(BuildARobotGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(BuildARobotGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(BuildARobotGame.tools[step.id].flatMap { BuildARobotGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

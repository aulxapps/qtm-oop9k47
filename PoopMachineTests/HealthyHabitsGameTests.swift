import XCTest
@testable import PoopMachine

/// `healthyHabits` (HealthyHabitsScene): native twin of scripts/check_healthyHabits.py.
final class HealthyHabitsGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(HealthyHabitsGame.plans)
        for step in HealthyHabitsGame.plans.joined() {
            XCTAssertNotNil(HealthyHabitsGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(HealthyHabitsGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(HealthyHabitsGame.tools[step.id].flatMap { HealthyHabitsGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

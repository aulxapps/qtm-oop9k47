import XCTest
@testable import PoopMachine

/// `ultimatePoopMachine` (UltimatePoopMachineScene): native twin of scripts/check_ultimatePoopMachine.py.
final class PoopMachineGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(PoopMachineGame.plans)
        for step in PoopMachineGame.plans.joined() {
            XCTAssertNotNil(PoopMachineGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(PoopMachineGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(PoopMachineGame.tools[step.id].flatMap { PoopMachineGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

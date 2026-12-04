import XCTest
@testable import PoopMachine

/// `kineticSand` (KineticSandScene): native twin of scripts/check_kineticSand.py.
final class KineticSandGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(KineticSandGame.plans)
        for step in KineticSandGame.plans.joined() {
            XCTAssertNotNil(KineticSandGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(KineticSandGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(KineticSandGame.tools[step.id].flatMap { KineticSandGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

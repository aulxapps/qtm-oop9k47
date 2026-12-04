import XCTest
@testable import PoopMachine

/// `animalOrchestra` (AnimalOrchestraScene): native twin of scripts/check_animalOrchestra.py.
final class OrchestraGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(OrchestraGame.plans)
        for step in OrchestraGame.plans.joined() {
            XCTAssertNotNil(OrchestraGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(OrchestraGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(OrchestraGame.tools[step.id].flatMap { OrchestraGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

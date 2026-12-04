import XCTest
@testable import PoopMachine

/// `toyWorkshop` (ToyWorkshopScene): native twin of scripts/check_toyWorkshop.py.
final class ToyWorkshopGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(ToyWorkshopGame.plans)
        for step in ToyWorkshopGame.plans.joined() {
            XCTAssertNotNil(ToyWorkshopGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(ToyWorkshopGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(ToyWorkshopGame.tools[step.id].flatMap { ToyWorkshopGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

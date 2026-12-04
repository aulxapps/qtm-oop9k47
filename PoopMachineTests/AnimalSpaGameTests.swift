import XCTest
@testable import PoopMachine

/// `animalSpa` (AnimalSpaScene): native twin of scripts/check_animalSpa.py.
final class AnimalSpaGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(AnimalSpaGame.plans)
        for step in AnimalSpaGame.plans.joined() {
            XCTAssertNotNil(AnimalSpaGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(AnimalSpaGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(AnimalSpaGame.tools[step.id].flatMap { AnimalSpaGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

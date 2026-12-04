import XCTest
@testable import PoopMachine

/// `animalFashionStudio` (AnimalFashionStudioScene): native twin of scripts/check_animalFashionStudio.py.
final class FashionGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(FashionGame.plans)
        for step in FashionGame.plans.joined() {
            XCTAssertNotNil(FashionGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(FashionGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(FashionGame.tools[step.id].flatMap { FashionGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

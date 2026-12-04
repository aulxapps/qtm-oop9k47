import XCTest
@testable import PoopMachine

/// `constructionParadise` (ConstructionParadiseScene): native twin of scripts/check_construction.py.
final class ConstructionGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(ConstructionGame.plans)
        for step in ConstructionGame.plans.joined() {
            XCTAssertNotNil(ConstructionGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(ConstructionGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(ConstructionGame.tools[step.id], step.id)
            }
        }
    }
}

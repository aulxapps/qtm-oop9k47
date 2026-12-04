import XCTest
@testable import PoopMachine

/// `pottyAdventure` (PottyAdventureScene): native twin of scripts/check_pottyAdventure.py.
final class PottyGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(PottyGame.plans)
        for step in PottyGame.plans.joined() {
            XCTAssertNotNil(PottyGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(PottyGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(PottyGame.tools[step.id].flatMap { PottyGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

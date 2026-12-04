import XCTest
@testable import PoopMachine

/// `surpriseEggKingdom` (SurpriseEggKingdomScene): native twin of scripts/check_surpriseEggKingdom.py.
final class SurpriseEggGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(SurpriseEggGame.plans)
        for step in SurpriseEggGame.plans.joined() {
            XCTAssertNotNil(SurpriseEggGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(SurpriseEggGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(SurpriseEggGame.tools[step.id].flatMap { SurpriseEggGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

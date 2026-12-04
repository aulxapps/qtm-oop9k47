import XCTest
@testable import PoopMachine

/// `fantasyCastle` (FantasyCastleScene): native twin of scripts/check_fantasyCastle.py.
final class CastleGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(CastleGame.plans)
        for step in CastleGame.plans.joined() {
            XCTAssertNotNil(CastleGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(CastleGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(CastleGame.tools[step.id].flatMap { CastleGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

import XCTest
@testable import PoopMachine

/// `squishyMonsterLand` (SquishyMonsterLandScene): native twin of scripts/check_squishyMonsterLand.py.
final class SquishyMonsterGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(SquishyMonsterGame.plans)
        for step in SquishyMonsterGame.plans.joined() {
            XCTAssertNotNil(SquishyMonsterGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(SquishyMonsterGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(SquishyMonsterGame.tools[step.id].flatMap { SquishyMonsterGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

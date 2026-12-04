import XCTest
@testable import PoopMachine

/// `magicalBeach` (MagicalBeachScene): native twin of scripts/check_magicalBeach.py.
final class BeachGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(BeachGame.plans)
        for step in BeachGame.plans.joined() {
            XCTAssertNotNil(BeachGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(BeachGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(BeachGame.tools[step.id].flatMap { BeachGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

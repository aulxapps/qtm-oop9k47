import XCTest
@testable import PoopMachine

/// `puppetTheatre` (PuppetTheatreScene): native twin of scripts/check_puppetTheatre.py.
final class PuppetGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(PuppetGame.plans)
        for step in PuppetGame.plans.joined() {
            XCTAssertNotNil(PuppetGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(PuppetGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(PuppetGame.tools[step.id].flatMap { PuppetGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

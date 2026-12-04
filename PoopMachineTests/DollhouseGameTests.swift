import XCTest
@testable import PoopMachine

/// `interactiveDollhouse` (InteractiveDollhouseScene): native twin of scripts/check_interactiveDollhouse.py.
final class DollhouseGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(DollhouseGame.plans)
        for step in DollhouseGame.plans.joined() {
            XCTAssertNotNil(DollhouseGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(DollhouseGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(DollhouseGame.tools[step.id].flatMap { DollhouseGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

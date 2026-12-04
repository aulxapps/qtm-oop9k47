import XCTest
@testable import PoopMachine

/// `paintStudio` (PaintStudioScene): native twin of scripts/check_paintStudio.py.
final class PaintStudioGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(PaintStudioGame.plans)
        for step in PaintStudioGame.plans.joined() {
            XCTAssertNotNil(PaintStudioGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(PaintStudioGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(PaintStudioGame.tools[step.id].flatMap { PaintStudioGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

import XCTest
@testable import PoopMachine

/// `spaceStation` (SpaceStationScene): native twin of scripts/check_spaceStation.py.
final class SpaceStationGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(SpaceStationGame.plans)
        for step in SpaceStationGame.plans.joined() {
            XCTAssertNotNil(SpaceStationGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(SpaceStationGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(SpaceStationGame.tools[step.id].flatMap { SpaceStationGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

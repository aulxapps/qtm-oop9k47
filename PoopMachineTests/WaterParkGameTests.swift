import XCTest
@testable import PoopMachine

/// `musicalWaterPark` (MusicalWaterParkScene): native twin of scripts/check_musicalWaterPark.py.
final class WaterParkGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(WaterParkGame.plans)
        for step in WaterParkGame.plans.joined() {
            XCTAssertNotNil(WaterParkGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(WaterParkGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(WaterParkGame.tools[step.id].flatMap { WaterParkGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

import XCTest
@testable import PoopMachine

/// `miniatureAirport` (MiniatureAirportScene): native twin of scripts/check_miniatureAirport.py.
final class AirportGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(AirportGame.plans)
        for step in AirportGame.plans.joined() {
            XCTAssertNotNil(AirportGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(AirportGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(AirportGame.tools[step.id].flatMap { AirportGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

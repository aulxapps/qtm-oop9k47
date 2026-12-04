import XCTest
@testable import PoopMachine

/// `iceCreamFactory` (IceCreamFactoryScene): native twin of scripts/check_iceCreamFactory.py.
final class IceCreamGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(IceCreamGame.plans)
        for step in IceCreamGame.plans.joined() {
            XCTAssertNotNil(IceCreamGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(IceCreamGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(IceCreamGame.tools[step.id].flatMap { IceCreamGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}

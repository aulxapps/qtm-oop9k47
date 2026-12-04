import XCTest
@testable import PoopMachine

/// `themePark` (ThemeParkScene): native twin of scripts/check_themepark.py.
final class ThemeParkGameTests: XCTestCase {
    func testRides() {
        StepsProof.play(ThemeParkGame.plans)
        for step in ThemeParkGame.plans.joined() {
            XCTAssertNotNil(ThemeParkGame.lines[step.id], step.id)
            if case .carry(let items) = step.kind { for i in items { XCTAssertNotNil(ThemeParkGame.standIns[i], i) } }
        }
    }
}

import XCTest
@testable import PoopMachine

/// `discoverUniverse` (DiscoverUniverseScene): native twin of scripts/check_discoverUniverse.py.
final class UniverseGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(UniverseGame.rounds, perTrip: 5)
        for r in UniverseGame.rounds {
            XCTAssertNotNil(UniverseGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(UniverseGame.standIns[c] != nil || UniverseGame.arts[c] != nil, c) }
            XCTAssertEqual(UniverseGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

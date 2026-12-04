import XCTest
@testable import PoopMachine

/// `numberConstruction` (NumberConstructionScene): native twin of scripts/check_numcon.py.
final class NumberConstructionTests: XCTestCase {
    func testTable() {
        QuizProof.check(NumberConstructionGame.rounds, perTrip: 5)
        for r in NumberConstructionGame.rounds { XCTAssertEqual(r.prompt, r.choices[r.answer]); XCTAssertNotNil(NumberConstructionGame.words[r.prompt]) }
        XCTAssertEqual(Set(NumberConstructionGame.rounds.map(\.prompt)), Set(NumberConstructionGame.words.keys))
    }
}

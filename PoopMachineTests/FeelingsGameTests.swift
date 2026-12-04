import XCTest
@testable import PoopMachine

/// `feelingsVillage` (FeelingsVillageScene): native twin of scripts/check_feelingsVillage.py.
final class FeelingsGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(FeelingsGame.rounds, perTrip: 5)
        for r in FeelingsGame.rounds {
            XCTAssertNotNil(FeelingsGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(FeelingsGame.standIns[c] != nil || FeelingsGame.arts[c] != nil || FeelingsGame.drawn[c] != nil, c) }
            XCTAssertEqual(FeelingsGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

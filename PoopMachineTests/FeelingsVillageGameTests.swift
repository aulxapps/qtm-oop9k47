import XCTest
@testable import PoopMachine

/// `feelingsVillage` (FeelingsVillageScene): native twin of scripts/check_feelingsVillage.py.
final class FeelingsVillageGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(FeelingsVillageGame.rounds, perTrip: 5)
        for r in FeelingsVillageGame.rounds {
            XCTAssertNotNil(FeelingsVillageGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(FeelingsVillageGame.standIns[c] != nil || FeelingsVillageGame.arts[c] != nil || FeelingsVillageGame.drawn[c] != nil, c) }
            XCTAssertEqual(FeelingsVillageGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

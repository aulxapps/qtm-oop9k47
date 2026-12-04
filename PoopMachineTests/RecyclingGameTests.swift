import XCTest
@testable import PoopMachine

/// `recyclingCentre` (RecyclingCentreScene): native twin of scripts/check_recyclingCentre.py.
final class RecyclingGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(RecyclingGame.rounds, perTrip: 5)
        for r in RecyclingGame.rounds {
            XCTAssertNotNil(RecyclingGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(RecyclingGame.standIns[c] != nil || RecyclingGame.arts[c] != nil || RecyclingGame.drawn[c] != nil, c) }
            XCTAssertEqual(RecyclingGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

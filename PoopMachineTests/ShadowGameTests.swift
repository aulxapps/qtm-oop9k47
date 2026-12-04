import XCTest
@testable import PoopMachine

/// `shadowTheatre` (ShadowTheatreScene): native twin of scripts/check_shadowTheatre.py.
final class ShadowGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(ShadowGame.rounds, perTrip: 5)
        for r in ShadowGame.rounds {
            XCTAssertNotNil(ShadowGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(ShadowGame.standIns[c] != nil || ShadowGame.arts[c] != nil || ShadowGame.drawn[c] != nil, c) }
            XCTAssertEqual(ShadowGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

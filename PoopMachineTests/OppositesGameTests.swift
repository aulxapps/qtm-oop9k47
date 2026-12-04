import XCTest
@testable import PoopMachine

/// `oppositesAdventure` (OppositesAdventureScene): native twin of scripts/check_oppositesAdventure.py.
final class OppositesGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(OppositesGame.rounds, perTrip: 5)
        for r in OppositesGame.rounds {
            XCTAssertNotNil(OppositesGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(OppositesGame.standIns[c] != nil || OppositesGame.arts[c] != nil || OppositesGame.drawn[c] != nil, c) }
            XCTAssertEqual(OppositesGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

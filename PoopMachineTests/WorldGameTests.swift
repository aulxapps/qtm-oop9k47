import XCTest
@testable import PoopMachine

/// `aroundTheWorld` (AroundTheWorldScene): native twin of scripts/check_aroundTheWorld.py.
final class WorldGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(WorldGame.rounds, perTrip: 5)
        for r in WorldGame.rounds {
            XCTAssertNotNil(WorldGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(WorldGame.standIns[c] != nil || WorldGame.arts[c] != nil || WorldGame.drawn[c] != nil, c) }
            XCTAssertEqual(WorldGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

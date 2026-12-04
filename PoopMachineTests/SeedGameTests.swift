import XCTest
@testable import PoopMachine

/// `seedToFlower` (SeedToFlowerScene): native twin of scripts/check_seedToFlower.py.
final class SeedGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(SeedGame.rounds, perTrip: 5)
        for r in SeedGame.rounds {
            XCTAssertNotNil(SeedGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(SeedGame.standIns[c] != nil || SeedGame.arts[c] != nil, c) }
            XCTAssertEqual(SeedGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

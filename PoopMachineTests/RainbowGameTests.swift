import XCTest
@testable import PoopMachine

/// `musicalRainbow` (MusicalRainbowScene): native twin of scripts/check_musicalRainbow.py.
final class RainbowGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(RainbowGame.rounds, perTrip: 5)
        for r in RainbowGame.rounds {
            XCTAssertNotNil(RainbowGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(RainbowGame.standIns[c] != nil || RainbowGame.arts[c] != nil || RainbowGame.drawn[c] != nil, c) }
            XCTAssertEqual(RainbowGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

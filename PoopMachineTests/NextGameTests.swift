import XCTest
@testable import PoopMachine

/// `whatHappensNext` (WhatHappensNextScene): native twin of scripts/check_whatHappensNext.py.
final class NextGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(NextGame.rounds, perTrip: 5)
        for r in NextGame.rounds {
            XCTAssertNotNil(NextGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(NextGame.standIns[c] != nil || NextGame.arts[c] != nil || NextGame.drawn[c] != nil, c) }
            XCTAssertEqual(NextGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

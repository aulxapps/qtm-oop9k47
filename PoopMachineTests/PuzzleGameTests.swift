import XCTest
@testable import PoopMachine

/// `puzzleKingdom` (PuzzleKingdomScene): native twin of scripts/check_puzzle.py.
final class PuzzleGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(PuzzleGame.rounds, perTrip: 5)
        for r in PuzzleGame.rounds {
            XCTAssertEqual(r.choices[r.answer], r.prompt)
            for c in r.choices { let p = PuzzleGame.parts(c); XCTAssertTrue(PuzzleGame.pictures.contains(p.picture)); XCTAssertTrue((0...3).contains(p.quarter)) }
        }
        XCTAssertEqual(PuzzleGame.parts("ant 3").picture, "ant"); XCTAssertEqual(PuzzleGame.parts("ant 3").quarter, 3)
    }
}

import XCTest
@testable import PoopMachine

/// `memoryMansion` (MemoryMansionScene): native twin of scripts/check_memoryMansion.py.
final class MemoryGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(MemoryGame.rounds, perTrip: 5)
        for r in MemoryGame.rounds {
            XCTAssertNotNil(MemoryGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(MemoryGame.standIns[c] != nil || MemoryGame.arts[c] != nil || MemoryGame.drawn[c] != nil, c) }
            XCTAssertEqual(MemoryGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

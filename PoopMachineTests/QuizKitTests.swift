import XCTest
@testable import PoopMachine

/// Shared table-driven question kit (QuizGame): rules, and the helper every quiz game uses to prove its own table.
enum QuizProof {
    static func check(_ rounds: [QuizRound], perTrip: Int, file: StaticString = #filePath, line: UInt = #line) {
        XCTAssertTrue(rounds.count >= 2 * perTrip && rounds.count % perTrip == 0, file: file, line: line)
        for r in rounds {
            XCTAssertTrue((2...4).contains(r.choices.count), file: file, line: line); XCTAssertEqual(Set(r.choices).count, r.choices.count, file: file, line: line)
            XCTAssertTrue(r.choices.indices.contains(r.answer), file: file, line: line)
        }
        var g = QuizGame(rounds: rounds, perTrip: perTrip)
        for n in 0..<(rounds.count * 2) {
            let s = g.shown, base = rounds[n % rounds.count]
            XCTAssertEqual(s.prompt, base.prompt, file: file, line: line); XCTAssertEqual(s.choices.sorted(), base.choices.sorted(), file: file, line: line)
            XCTAssertEqual(s.choices[s.answer], base.choices[base.answer], file: file, line: line); XCTAssertEqual(s, g.shown, file: file, line: line)
            XCTAssertEqual(g.advance(), (n + 1) % perTrip == 0, file: file, line: line)
        }
        XCTAssertEqual(g.tripsDone, rounds.count * 2 / perTrip, file: file, line: line)
    }
}

final class QuizKitTests: XCTestCase {
    func testTableRules() {
        QuizProof.check((0..<10).map { QuizRound("q\($0)", ["a", "b", "c"], $0 % 3) }, perTrip: 5)
    }
}

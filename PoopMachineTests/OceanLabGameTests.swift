import XCTest
@testable import PoopMachine

/// `oceanLab` (OceanLabScene): native twin of scripts/check_oceanLab.py.
final class OceanLabGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(OceanLabGame.rounds, perTrip: 5)
        for r in OceanLabGame.rounds {
            XCTAssertNotNil(OceanLabGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(OceanLabGame.standIns[c] != nil || OceanLabGame.arts[c] != nil || OceanLabGame.drawn[c] != nil, c) }
            XCTAssertEqual(OceanLabGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

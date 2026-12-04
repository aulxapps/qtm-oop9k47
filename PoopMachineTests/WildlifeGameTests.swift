import XCTest
@testable import PoopMachine

/// `wildlifeDiscovery` (WildlifeDiscoveryScene): native twin of scripts/check_wildlifeDiscovery.py.
final class WildlifeGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(WildlifeGame.rounds, perTrip: 5)
        for r in WildlifeGame.rounds {
            XCTAssertNotNil(WildlifeGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(WildlifeGame.standIns[c] != nil || WildlifeGame.arts[c] != nil || WildlifeGame.drawn[c] != nil, c) }
            XCTAssertEqual(WildlifeGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

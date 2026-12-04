import XCTest
@testable import PoopMachine

/// `roadSafetyTown` (RoadSafetyTownScene): native twin of scripts/check_roadSafetyTown.py.
final class RoadSafetyGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(RoadSafetyGame.rounds, perTrip: 5)
        for r in RoadSafetyGame.rounds {
            XCTAssertNotNil(RoadSafetyGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(RoadSafetyGame.standIns[c] != nil || RoadSafetyGame.arts[c] != nil || RoadSafetyGame.drawn[c] != nil, c) }
            XCTAssertEqual(RoadSafetyGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

import XCTest
@testable import PoopMachine

/// `weatherScientist` (WeatherScientistScene): native twin of scripts/check_weatherScientist.py.
final class WeatherGameTests: XCTestCase {
    func testTable() {
        QuizProof.check(WeatherGame.rounds, perTrip: 4)
        for r in WeatherGame.rounds {
            XCTAssertNotNil(WeatherGame.questions[r.prompt], r.prompt)
            for c in r.choices { XCTAssertTrue(WeatherGame.standIns[c] != nil || WeatherGame.arts[c] != nil, c) }
            XCTAssertEqual(WeatherGame.answers[r.prompt], r.choices[r.answer], r.prompt)
        }
    }
}

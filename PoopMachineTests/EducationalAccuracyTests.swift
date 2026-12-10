import XCTest
import CoreGraphics
@testable import PoopMachine

/// Phase 3 of the ChatGPT review: the teaching games teach correctly (scripts/check_phase3_accuracy.py).
final class EducationalAccuracyTests: XCTestCase {
    func testEveryCapitalStartsAtTheTopWithARealDirection() {
        for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" {
            guard let st = WritingFormation.start(for: ch) else { return XCTFail("\(ch) has no start") }
            XCTAssertLessThanOrEqual(st.y, 0.2, "\(ch) starts at the top")
            XCTAssertTrue((0...1).contains(st.x))
            XCTAssertEqual(hypot(st.dx, st.dy), 1, accuracy: 0.02, "\(ch) direction is a unit vector")
        }
        XCTAssertEqual(WritingFormation.start(for: "a"), WritingFormation.start(for: "A"), "lower case asks for the same capital")
    }

    func testRoundLettersGoAnticlockwiseAndTheStartPointMapsIntoTheBox() {
        for ch in "OCGQS" { XCTAssertLessThan(WritingFormation.start(for: ch)!.dx, 0, "\(ch) starts leftward") }
        let box = CGRect(x: -100, y: -100, width: 200, height: 200)
        let p = WritingFormation.point(WritingFormation.start(for: "B")!, in: box)
        XCTAssertTrue(box.contains(p))
        XCTAssertGreaterThan(p.y, 50, "y is down in the table, up in the scene: B starts near the top")
        XCTAssertEqual(WritingFormation.angle(WritingFormation.start(for: "B")!), -.pi / 2, accuracy: 0.01, "B's first stroke goes down")
    }

    func testTrickyWordsHaveAPronunciation() {
        XCTAssertEqual(WordBook.pronunciation["lead"], "liːd", "a dog's lead, not the metal")
        for w in WordBook.pronunciation.keys { XCTAssertTrue(WordBook.categories.contains { $0.words.contains { $0.word == w } }, "\(w) is in the word book") }
    }

    func testSafetyAndCareWordsAreAccurate() {
        XCTAssertTrue(RoadSafetyGame.questions["redlight"]!.contains("person"))
        XCTAssertTrue(RoadSafetyGame.names["walk"]!.contains("look"))
        XCTAssertTrue(RoadSafetyGame.names["seatbelt"]!.contains("car seat"))
        XCTAssertTrue(PottyGame.lines["wipe"]!.contains("front to back"))
        XCTAssertTrue(HealthyHabitsGame.lines["rinse"]!.contains("No need to rinse"))
        XCTAssertTrue(AnimalDoctorGame.lines.values.contains { $0.contains("tell a grown-up") })
        for n in RecyclingGame.names.values { XCTAssertFalse(n.contains("yellow") || n.contains("blue") || n.contains("green")) }
    }
}

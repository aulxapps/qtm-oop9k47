import XCTest
@testable import PoopMachine

final class AlphabetLoopTests: XCTestCase {
    private var allWords: [(Character, String)] {
        AlphabetVillageScene.letters.flatMap { r in r.things.map { (r.letter, $0.word) } }
    }

    func testExploreSaysOnlyTheName() {
        for (l, w) in allWords { XCTAssertEqual(AlphabetLoop.speech(for: w, letter: l, mode: .explore), [.word(w)]) }
    }

    func testSoundsModeNeverTeachesAWrongFirstSound() {
        XCTAssertEqual(AlphabetLoop.speech(for: "apple", letter: "a", mode: .sounds), [.sound("a"), .sound("a"), .word("apple")])
        XCTAssertEqual(AlphabetLoop.speech(for: "aeroplane", letter: "a", mode: .sounds), [.letterName("a"), .word("aeroplane")])
        XCTAssertEqual(AlphabetLoop.speech(for: "giraffe", letter: "g", mode: .sounds), [.letterName("g"), .word("giraffe")])
        XCTAssertEqual(AlphabetLoop.speech(for: "fox", letter: "x", mode: .sounds), [.word("fox"), .sound("x")])
        for (l, w) in allWords where l != "x" {
            let parts = AlphabetLoop.speech(for: w, letter: l, mode: .sounds)
            if parts.contains(.sound(l)) { XCTAssertTrue(AlphabetLoop.startsWithLetterSound(w, letter: l), "\(w) would get /\(l)/") }
        }
    }

    func testEveryObjectHasItsOwnReactionAndPlayableVoice() {
        let voices = Set(AnimalVoice.allCases.map { "\($0)" } + ["squeak"])
        for (_, w) in allWords {
            XCTAssertNotNil(AlphabetLoop.reactions[w], "\(w) has no specific reaction")
            if let v = AlphabetLoop.reactions[w]?.voice { XCTAssertTrue(voices.contains(v), "\(w): unknown voice \(v)") }
        }
    }

    func testRepeatTapsAndReturnVisitsStayCalm() {
        XCTAssertTrue(AlphabetLoop.shouldSpeak(now: 10, lastSpoken: nil))
        XCTAssertFalse(AlphabetLoop.shouldSpeak(now: 10.4, lastSpoken: 10))
        XCTAssertTrue(AlphabetLoop.shouldSpeak(now: 11.6, lastSpoken: 10))
        XCTAssertEqual(AlphabetLoop.roomGreeting(letter: "a", words: ["apple", "ant"], mode: .explore, firstVisit: false), [.letterName("a")])
        XCTAssertEqual(AlphabetLoop.roomGreeting(letter: "a", words: ["apple"], mode: .sounds, firstVisit: false), [.letterName("a"), .sound("a")])
    }

    func testRoomGreetingFollowsMode() {
        XCTAssertEqual(AlphabetLoop.roomGreeting(letter: "b", words: ["ball"], mode: .explore), [.letterName("b"), .word("ball")])
        XCTAssertEqual(AlphabetLoop.roomGreeting(letter: "b", words: ["ball"], mode: .sounds), [.letterName("b"), .sound("b"), .word("ball")])
    }
}

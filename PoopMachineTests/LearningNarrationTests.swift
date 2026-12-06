import XCTest
@testable import PoopMachine

/// Developer learning narration, the optional child name, and per-game music.
final class LearningNarrationTests: XCTestCase {
    private var d: UserDefaults!
    override func setUp() { d = UserDefaults(suiteName: "LearningNarrationTests"); d.removePersistentDomain(forName: "LearningNarrationTests") }

    private func withDev(_ on: Bool, _ body: () -> Void) {
        let s = UserDefaults.standard, keep = s.object(forKey: "devGames"); defer { s.set(keep, forKey: "devGames") }
        s.set(on, forKey: "devGames"); body()
    }

    func testNameIsCleanedAndOnlyPlainNamesAreKept() {
        XCTAssertEqual(ChildName.clean("  Alex  "), "Alex")
        XCTAssertEqual(ChildName.clean("Mary  Jo"), "Mary Jo")
        XCTAssertEqual(ChildName.clean("Zoë-Anne"), "Zoë-Anne")
        XCTAssertEqual(ChildName.clean("O'Neil"), "O'Neil")
        XCTAssertNil(ChildName.clean(""))
        XCTAssertNil(ChildName.clean("   "))
        XCTAssertNil(ChildName.clean("alex@mail.com"))
        XCTAssertNil(ChildName.clean("Alex 2019"))
        XCTAssertNil(ChildName.clean(String(repeating: "a", count: ChildName.maxLength + 1)))
    }

    func testNameIsOptInLocalAndClearable() {
        withDev(true) {
            XCTAssertNil(ChildName.forRemarks(d), "nothing is said before a grown-up sets it up")
            XCTAssertTrue(ChildName.save("Alex", defaults: d))
            XCTAssertNil(ChildName.forRemarks(d), "a saved name stays unused until personal remarks are switched on")
            d.set(true, forKey: ChildName.remarksKey)
            XCTAssertEqual(ChildName.forRemarks(d), "Alex")
            XCTAssertFalse(ChildName.save("Alex!!", defaults: d)); XCTAssertEqual(d.string(forKey: ChildName.nameKey), "Alex", "a bad edit keeps the old name")
            ChildName.clear(defaults: d)
            XCTAssertNil(d.string(forKey: ChildName.nameKey)); XCTAssertFalse(ChildName.remarksOn(d)); XCTAssertNil(ChildName.forRemarks(d))
        }
        withDev(false) {
            // Owner direction 6 Dec 2026: the parent-entered nickname is used in release builds too (still opt-in,
            // still local only, still erasable); the teacher narration itself stays developer-only.
            ChildName.save("Alex", defaults: d); d.set(true, forKey: ChildName.remarksKey)
            XCTAssertEqual(ChildName.forRemarks(d), "Alex")
            XCTAssertFalse(LearningNarration.enabled)
        }
    }

    func testTeachingSaysTheWordClearlyThenOnItsOwn() {
        XCTAssertEqual(LearningLines.teach("lion"), ["This is a lion.", "Lion!"])
        XCTAssertEqual(LearningLines.teach("elephant"), ["This is an elephant.", "Elephant!"])
        XCTAssertEqual(LearningLines.teach("red", kind: .colour), ["This colour is red.", "Red!"])
        XCTAssertEqual(LearningLines.teach("circle", kind: .shape), ["This shape is a circle.", "Circle!"])
        XCTAssertEqual(LearningLines.teach("m", kind: .letter), ["This is the letter M."], "the sound comes from IPA, not the letter name")
        XCTAssertEqual(LearningLines.count(3, of: "apple"), ["one, two, three.", "Three apples!"])
        XCTAssertEqual(LearningLines.count(1, of: "duck"), ["one.", "One duck!"])
        XCTAssertTrue(LearningLines.teach("").isEmpty)
    }

    func testPhonicsSoundsDifferFromLetterNames() {
        XCTAssertEqual(Phonics.ipa["m"], "mː"); XCTAssertEqual(Phonics.ipa["a"], "æ"); XCTAssertEqual(Phonics.ipa.count, 26)
    }

    func testPraiseUsesTheNameOnlyNowAndThenAndReadsNaturallyWithout() {
        let named = (0..<9).map { LearningLines.praise($0, name: "Alex") }
        XCTAssertEqual(named.filter { $0.contains("Alex") }.count, 3)
        XCTAssertTrue(named.contains("Good job, Alex! You're doing really well!"))
        for n in 0..<9 { XCTAssertFalse(LearningLines.praise(n, name: nil).contains("%@")) }
    }

    func testWrongAnswersAreModelledWarmly() {
        let lines = LearningLines.model("the lion")
        XCTAssertEqual(lines, ["Nearly! This one is the lion.", "Let's try again."])
        for w in ["wrong", "no!", "bad", "silly"] { XCTAssertFalse(lines.joined().lowercased().contains(w)) }
    }

    func testMusicFitsEachActivityAndStaysQuietForTeachingAndCare() {
        for g in ["alphabetVillage", "phonicsExpress", "first500Words", "animalDoctor", "pottyAdventure", "healthyHabits"] { XCTAssertNil(GameMusic.loop(for: g), g) }
        XCTAssertEqual(GameMusic.loop(for: "paintStudio"), .artCreativity)
        XCTAssertEqual(GameMusic.loop(for: "pirateIsland"), .adventureExplorer)
        XCTAssertEqual(GameMusic.loop(for: "oceanLab"), .oceanBubbles)
        XCTAssertEqual(GameMusic.loop(for: "spaceStation"), .spaceStarlight)
        XCTAssertEqual(GameMusic.loop(for: "puzzleKingdom"), .puzzleCuriosity)
        XCTAssertEqual(OopsyLoop.allCases.count, 10)
        XCTAssertEqual(GameMusic.loop(for: "feelingsVillage"), .calmCare)
        XCTAssertNil(GameMusic.loop(for: "notAGame"))
        let all = GameMusic.byLoop.values.flatMap { $0 }
        XCTAssertEqual(all.count, Set(all).count, "a game has only one loop")
        XCTAssertTrue(Set(all).isDisjoint(with: GameMusic.silent))
        XCTAssertEqual(Set(GameMusic.byLoop.keys), Set(OopsyLoop.allCases), "every loop is used, none for everything")
        for l in OopsyLoop.allCases { XCTAssertNotNil(l.url, "\(l.resource).wav is bundled") }
    }

    func testMusicIsDeveloperOnly() {
        withDev(false) { XCTAssertFalse(OopsyMusic.allowed) }
    }

    func testVocabularyFactsAreBundledShortAndKind() {
        XCTAssertEqual(VocabularyFacts.fact("spaceship"), nil, "words without a reviewed fact are just named")
        XCTAssertEqual(VocabularyFacts.fact("Calf"), "A calf is a baby cow.")
        XCTAssertEqual(VocabularyFacts.byWord.count, 524)
        XCTAssertNotNil(VocabularyFacts.fact("yo-yo"))   // looked up by the word the First 500 Words card shows
        for f in VocabularyFacts.byWord.values { XCTAssertLessThanOrEqual(f.split(separator: " ").count, 14, f) }
    }

    func testInstrumentSoundsAreBundledAndOnlyForInstruments() {
        XCTAssertEqual(InstrumentSounds.words.count, 13)
        for w in InstrumentSounds.words { XCTAssertNotNil(InstrumentSounds.url(w), w) }
        XCTAssertFalse(InstrumentSounds.words.contains("microphone"), "the microphone must never suggest recording")
        XCTAssertEqual(InstrumentSounds.word(in: ["This is a harp.", "Harp!"]), "harp")
        XCTAssertNil(InstrumentSounds.word(in: ["This is a lion.", "Lion!"]))
        withDev(false) { XCTAssertFalse(InstrumentSounds.allowed) }
    }
}

/// Offline praise bank: context-specific, de-duplicated, nickname only now and then, never shaming.
final class PraiseBankTests: XCTestCase {
    func testNeverRepeatsWithinRecentHistory() {
        let h = PraiseBank.History(size: 6)
        var last: [String] = []
        for _ in 0..<40 {
            let l = PraiseBank.line(.correct, context: .init(kind: "shape", thing: "triangle"), history: h)
            XCTAssertFalse(last.suffix(6).contains(l), "repeated within the last 6: \(l)")
            last.append(l)
        }
    }
    func testNicknameOnlySometimesAndNeverTwiceInARow() {
        let h = PraiseBank.History()
        let lines = (0..<30).map { _ in PraiseBank.line(.correct, name: "Mia", history: h) }
        let named = lines.filter { $0.contains("Mia") }.count
        XCTAssertGreaterThan(named, 0); XCTAssertLessThanOrEqual(named, 10)
        for (a, b) in zip(lines, lines.dropFirst()) { XCTAssertFalse(a.contains("Mia") && b.contains("Mia")) }
    }
    func testContextSpecificLinesNameTheThing() {
        let c = PraiseBank.candidates(.correct, context: .init(kind: "shape", thing: "triangle"), name: nil)
        XCTAssertTrue(c.contains("You found the matching shape!")); XCTAssertTrue(c.contains("That's the triangle!"))
        XCTAssertGreaterThan(c.count, 90, "a large, varied bank from templates")
    }
    func testRetryIsGentleAndSpecific() {
        for i in 0..<3 {
            let l = PraiseBank.retry(context: .init(thing: "circle"), pick: { _ in i })
            XCTAssertTrue(l.contains("circle")); XCTAssertFalse(l.lowercased().contains("wrong"))
        }
    }
}

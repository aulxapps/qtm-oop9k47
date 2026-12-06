import XCTest
@testable import PoopMachine

final class CharacterVoiceTests: XCTestCase {
    func testProfilesStayInSafeLimits() {
        for c in CharacterVoice.allCases {
            let p = c.profile
            XCTAssertTrue(CharacterVoice.pitchRange.contains(p.pitch), c.rawValue)
            XCTAssertTrue(CharacterVoice.rateRange.contains(p.rate), c.rawValue)
            XCTAssertTrue(CharacterVoice.accents.contains(p.accent), c.rawValue)
            XCTAssertLessThanOrEqual(p.sample.split(separator: " ").count, 8, c.rawValue)
        }
    }

    func testEveryRouteHasACharacter() {
        let ids = GameCatalog.all.compactMap { e -> String? in if case .prototype = e.kind { return nil }; return e.id }
        XCTAssertEqual(Set(ids).count, 89)
        let used = Set(ids.map(CharacterVoice.forRoute))
        XCTAssertEqual(used, Set(CharacterVoice.allCases), "every character speaks somewhere")
        XCTAssertEqual(CharacterVoice.forRoute("alphabetVillage"), .teacher, "learning stays with the clear teacher")
        XCTAssertEqual(CharacterVoice.forRoute("not-a-route"), .oopsy)
    }

    func testCharactersSoundDistinct() {
        let all = CharacterVoice.allCases
        for i in all.indices { for j in all.indices where j > i {
            let a = all[i].profile, b = all[j].profile
            if a.accent == b.accent { XCTAssertGreaterThanOrEqual(abs(a.pitch - b.pitch), 0.099, "\(a.name) vs \(b.name)") }
        } }
    }

    func testNoveltyVoicesAreNeverPicked() {
        XCTAssertTrue(CharacterVoice.isNovelty(identifier: "com.apple.speech.synthesis.voice.Bahh"))
        XCTAssertTrue(CharacterVoice.isNovelty(identifier: "com.apple.eloquence.en-US.Grandpa"))
        XCTAssertFalse(CharacterVoice.isNovelty(identifier: "com.apple.voice.compact.en-AU.Karen"))
    }
}

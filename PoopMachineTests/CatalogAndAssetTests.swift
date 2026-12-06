import XCTest
@testable import PoopMachine

/// Fast checks for the final consolidated review (run with `xcodebuild test`). No network, no purchases.
final class CatalogAndAssetTests: XCTestCase {

    // MARK: Catalogue

    func testEveryClassicGameLivesInExactlyOneWorld() {
        let placed = GameCatalog.all.compactMap { e -> GameTemplate? in if case .classic(let t) = e.kind { return t }; return nil }
        XCTAssertEqual(Set(placed).count, placed.count, "a classic game appears twice")
        XCTAssertEqual(Set(placed), Set(GameTemplate.playable), "a classic game is missing from the libraries")
    }

    func testIdsAreUniqueAndPlannedTitlesDoNotRepeat() {
        let ids = GameCatalog.all.map(\.id)
        XCTAssertEqual(Set(ids).count, ids.count)
        XCTAssertTrue(Set(GameCatalog.plannedLearn).isDisjoint(with: GameCatalog.plannedFun))
        XCTAssertEqual(Set(GameCatalog.plannedLearn).count, GameCatalog.plannedLearn.count)
        XCTAssertEqual(Set(GameCatalog.plannedFun).count, GameCatalog.plannedFun.count)
    }

    func testAuthoritativeCatalogueIs32Plus31WithoutDuplicates() {
        XCTAssertEqual(GameCatalog.plannedLearn.count, 32)
        XCTAssertEqual(GameCatalog.plannedFun.count, 31)
        // every premium game already built is one of the authoritative titles, in its own world
        for e in GameCatalog.all {
            guard case .premium = e.kind else { continue }
            XCTAssertTrue((e.world == .learn ? GameCatalog.plannedLearn : GameCatalog.plannedFun).contains(e.title), e.title)
        }
        // the original 26 are kept and never collide with a new title
        let originals = GameCatalog.all.filter { if case .classic = $0.kind { return true }; return false }
        XCTAssertEqual(originals.count, 26)
        let planned = Set(GameCatalog.plannedLearn + GameCatalog.plannedFun)
        for o in originals { XCTAssertFalse(planned.contains(o.title), "\(o.title) duplicates a new title") }
    }

    // MARK: Approved tracker (stable ids)

    func testApprovedTrackerHas63UniqueStableIds() {
        XCTAssertEqual(GameCatalog.approvedLearn.count, 32); XCTAssertEqual(GameCatalog.approvedFun.count, 31)
        let ids = GameCatalog.approved.map(\.id)
        XCTAssertEqual(Set(ids).count, 63)
        XCTAssertEqual(Set(GameCatalog.approved.map(\.title)).count, 63)
        let legacy = Set(GameCatalog.all.compactMap { e -> String? in if case .classic = e.kind { return e.id }; return nil })
        XCTAssertTrue(legacy.isDisjoint(with: ids), "a tracker id collides with an original game id")
        for id in ids { XCTAssertNotNil(id.range(of: "^[a-z][A-Za-z0-9]+$", options: .regularExpression), id) }
        for g in GameCatalog.approvedLearn { XCTAssertEqual(g.world, .learn) }
        for g in GameCatalog.approvedFun { XCTAssertEqual(g.world, .fun) }
    }

    func testBuiltPremiumGamesMatchTheTrackerById() {
        var built = 0
        for e in GameCatalog.all {
            guard case .premium = e.kind else { continue }
            built += 1
            let g = GameCatalog.approvedGame(id: e.id)
            XCTAssertEqual(g?.title, e.title, e.id); XCTAssertEqual(g?.world, e.world, e.id)
            XCTAssertNotEqual(g?.status, .planned, e.id)
        }
        XCTAssertEqual(built + GameCatalog.approved.filter { $0.entry == nil }.count, 63)
    }

    func testPlannedTitlesHaveNoRouteAndAreNeverShownToChildren() {
        let planned = GameCatalog.approved.filter { $0.entry == nil }
        for g in planned {
            XCTAssertEqual(g.status, .planned)
            XCTAssertNil(PremiumGame(rawValue: g.id), "\(g.id) has a scene case but no catalogue entry")
            XCTAssertFalse(GameCatalog.entries(for: g.world).contains { $0.id == g.id })
        }
        UserDefaults.standard.set(false, forKey: "devGames")
        XCTAssertTrue(GameCatalog.roadmap(for: .learn).isEmpty && GameCatalog.roadmap(for: .fun).isEmpty, "roadmap tiles without the developer switch")
        UserDefaults.standard.set(true, forKey: "devGames")
        XCTAssertEqual(GameCatalog.roadmap(for: .learn).count + GameCatalog.roadmap(for: .fun).count, planned.count)
        UserDefaults.standard.removeObject(forKey: "devGames")
    }

    func testEveryApprovedIdHasAManifestEntryWithItsCover() {
        for g in GameCatalog.approved {
            XCTAssertTrue(AssetManifest.required[g.id]?.contains("cover_\(g.id)") == true, g.id)
        }
        XCTAssertFalse(AssetManifest.isComplete("notAGame"), "an unknown id must never count as asset-complete")
    }

    func testNoGameIsFree() {
        // OOPSY Premium hard gate (owner decision, 6 Dec 2026): every game needs an active plan.
        XCTAssertTrue(GameCatalog.all.filter(\.isFree).isEmpty)
        XCTAssertTrue(AccessState.freeTemplates.isEmpty)
    }

    func testReplacementsPointAtRealPremiumGamesInTheSameWorld() {
        for (old, new) in GameCatalog.replacedBy {
            guard let o = GameCatalog.entry(id: old), let n = GameCatalog.entry(id: new) else { return XCTFail("\(old)→\(new)") }
            XCTAssertEqual(o.world, n.world)
            if case .premium = n.kind {} else { XCTFail("\(new) is not premium") }
        }
    }

    func testUnfinishedPremiumGamesAreHiddenFromChildren() {
        for e in GameCatalog.all {
            guard case .premium = e.kind else { continue }
            if e.inDevelopment || !AssetManifest.isComplete(e.id) {
                XCTAssertFalse(GameCatalog.isChildVisible(e), "\(e.id) would be shown with unfinished art")
            }
        }
        // An original release game stays visible while its replacement is not ready (games outside the 25 never show).
        for (old, new) in GameCatalog.replacedBy where ReleaseScope.contains(old) {
            if let n = GameCatalog.entry(id: new), !GameCatalog.isChildVisible(n), let o = GameCatalog.entry(id: old) {
                XCTAssertTrue(GameCatalog.isChildVisible(o), "\(old) disappeared before \(new) was ready")
            }
        }
    }

    func testEveryPremiumGameHasAManifestEntry() {
        for e in GameCatalog.all { if case .premium = e.kind { XCTAssertNotNil(AssetManifest.required[e.id], e.id) } }
    }

    // MARK: Phonics (Australian English, no added "uh")

    func testLetterSoundsCoverAlphabetWithoutSchwa() {
        XCTAssertEqual(Phonics.ipa.count, 26)
        for (letter, ipa) in Phonics.ipa {
            XCTAssertFalse(ipa.contains("ə"), "\(letter) has an added schwa")
            XCTAssertFalse(ipa.isEmpty)
        }
    }

    func testAlphabetRoomsAreCompleteAndWordsStartWithTheirLetter() {
        let rooms = AlphabetVillageScene.letters
        XCTAssertEqual(rooms.map { String($0.letter) }.joined(), "abcdefghijklmnopqrstuvwxyz")
        for r in rooms {
            XCTAssertGreaterThanOrEqual(r.things.count, 2, "room \(r.letter) is too empty to explore")
            for t in r.things {
                // X uses its real /ks/ sound, which toddlers meet at the END of words (fox, box, T-rex).
                if r.letter == "x" { XCTAssertTrue(t.word.lowercased().contains("x"), t.word) }
                else { XCTAssertEqual(t.word.lowercased().first, r.letter, "\(t.word) in room \(r.letter)") }
            }
        }
    }

    // MARK: Bundled art data

    func testLayeredVehiclesAreConsistent() throws {
        var n = 0
        while let p = Bundle.main.path(forResource: "vehicle_\(n)", ofType: "json") {
            let m = try JSONDecoder().decode(CarWashScene.VehicleMeta.self, from: Data(contentsOf: URL(fileURLWithPath: p)))
            XCTAssertEqual(m.wheels.count, 2, "vehicle_\(n)")
            for w in m.wheels {
                XCTAssertTrue((0...m.size[0]).contains(w.x) && (0...m.size[1]).contains(w.y), "vehicle_\(n) wheel outside body")
                XCTAssertEqual(w.y + w.r, m.ground_y, accuracy: w.r * 0.1, "vehicle_\(n) wheel not on the ground line")
            }
            for part in ["body", "wheel", "paint"] { XCTAssertTrue(ArtLoader.exists("vehicle_\(n)_\(part)"), "vehicle_\(n)_\(part)") }
            n += 1
        }
    }

    func testObjectAnchorsAreInsideTheirArt() throws {
        guard let p = Bundle.main.path(forResource: "object_anchors", ofType: "json") else { return }
        let any = try JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: p))) as? [String: [String: Any]] ?? [:]
        for (word, a) in any {
            XCTAssertTrue(ArtLoader.exists("obj_\(word)"), "anchor for missing art obj_\(word)")
            if let m = a["mouth"] as? [Double] { XCTAssertTrue(m.count == 2 && m.allSatisfy { (0...1).contains($0) }, word) }
        }
    }
}

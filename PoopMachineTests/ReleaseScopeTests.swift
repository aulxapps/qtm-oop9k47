import XCTest
@testable import PoopMachine

/// The release ships all 89 games (owner, 11 Dec 2026): 42 LEARN + 47 FUN, exactly the catalogue.
final class ReleaseScopeTests: XCTestCase {
    func testAllEightyNineGamesFortyTwoLearnFortySevenFun() {
        XCTAssertEqual(ReleaseScope.learn.count, 42); XCTAssertEqual(ReleaseScope.fun.count, 47); XCTAssertEqual(ReleaseScope.ids.count, 89)
        XCTAssertEqual(ReleaseScope.learn + ReleaseScope.fun, GameCatalog.all.map(\.id).filter { ReleaseScope.learn.contains($0) } + GameCatalog.all.map(\.id).filter { ReleaseScope.fun.contains($0) })
        XCTAssertEqual(ReleaseScope.ids, Set(GameCatalog.all.map(\.id)), "the release is exactly the catalogue")
    }
    func testOriginalsAreNeverHiddenBehindTheirSuccessors() {
        XCTAssertFalse(ReleaseScope.replacementsHideOriginals)
        for (old, _) in GameCatalog.replacedBy { if let o = GameCatalog.entry(id: old) { XCTAssertTrue(GameCatalog.isChildVisible(o), old) } }
    }
    func testEveryReleaseGameExistsInItsOwnWorld() {
        for id in ReleaseScope.ids {
            let e = GameCatalog.entry(id: id)
            XCTAssertNotNil(e, "\(id) is not a real route")
            XCTAssertEqual(e?.world, ReleaseScope.world(of: id), "\(id) is in the wrong world")
        }
    }
    func testAllEightyNineGamesStayInSource() {
        XCTAssertEqual(GameCatalog.all.count, 89)
    }
    func testNothingOutsideTheReleaseIsVisibleOrRoutable() {
        guard !GameCatalog.showsInDevelopment else { return }          // the DEBUG developer switch lifts the list on purpose
        for e in GameCatalog.all where !ReleaseScope.contains(e.id) {
            XCTAssertFalse(GameCatalog.isChildVisible(e), "\(e.id) visible outside the release")
            XCTAssertNil(GameCatalog.routable(id: e.id), "\(e.id) routable outside the release")
        }
        for w in [World.learn, .fun] { for e in GameCatalog.entries(for: w) { XCTAssertTrue(ReleaseScope.contains(e.id)) } }
        for e in Recommender.visibleEntries() { XCTAssertTrue(ReleaseScope.contains(e.id), "\(e.id) suggested outside the release") }
    }
    func testFlagshipsAreInTheRelease() {
        for id in ReleaseScope.flagships { XCTAssertTrue(ReleaseScope.contains(id)) }
    }
}

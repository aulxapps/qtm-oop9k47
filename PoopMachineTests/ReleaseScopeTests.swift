import XCTest
@testable import PoopMachine

/// The first release ships exactly 25 games (owner, 6 Dec 2026): 15 LEARN + 10 FUN. All 89 stay in source.
final class ReleaseScopeTests: XCTestCase {
    func testTwentyFiveGamesFifteenLearnTenFun() {
        XCTAssertEqual(ReleaseScope.learn.count, 15); XCTAssertEqual(ReleaseScope.fun.count, 10); XCTAssertEqual(ReleaseScope.ids.count, 25)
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
        for e in LearningProfile.visibleEntries() { XCTAssertTrue(ReleaseScope.contains(e.id), "\(e.id) suggested outside the release") }
    }
    func testFlagshipsAreInTheRelease() {
        for id in ReleaseScope.flagships { XCTAssertTrue(ReleaseScope.contains(id)) }
    }
}

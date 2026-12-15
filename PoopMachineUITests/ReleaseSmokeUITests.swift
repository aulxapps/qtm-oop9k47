import XCTest

/// Smoke test of the ACTUAL internal product: Release configuration + OOPSY_INTERNAL, the exact flags of the
/// internal TestFlight archive, built by the verification step `release_internal_build` (scheme
/// PoopMachineReleaseSmoke, scripts/codemagic_verify.sh) and launched here without any DEBUG switch.
///
/// It runs ONLY in that Release smoke run (the runner gets OOPSY_RELEASE_SMOKE=1 through TEST_RUNNER_…); in every
/// Debug UI run it is skipped (and excluded with -skip-testing), so a Debug pass can never stand in for it.
///
/// Checks, on iPhone and iPad:
/// 1. the approved Oopsy home is the default screen;
/// 2. the default entitlement is LOCKED: no plan → a deep link shows "This game is locked", and the DEBUG-only
///    `-unlockAll` / `-devGames` switches have no effect (compiled out of Release);
/// 3. the catalogue is exactly the 89 release games: 42 LEARN + 47 FUN, by identifier, in their own library.
///
/// Not checked here (no production unlock override exists or is added): the UNLOCKED path of the Release product.
/// StoreKitFixtureTests cover the entitlement rules in-process (Debug); the remaining native check is listed in
/// docs/native-qa/RELEASE_SMOKE.md (internal TestFlight sandbox purchase of the tester unlock, then open a game).
final class ReleaseSmokeUITests: XCTestCase {
    static let enabled = ProcessInfo.processInfo.environment["OOPSY_RELEASE_SMOKE"] == "1"

    override func setUpWithError() throws {
        continueAfterFailure = true
        try XCTSkipUnless(Self.enabled, "Release + OOPSY_INTERNAL smoke run only (OOPSY_RELEASE_SMOKE=1)")
        executionTimeAllowance = 600
    }

    private func launch(_ args: [String]) -> XCUIApplication {
        let app = XCUIApplication.oopsy()
        app.launchArguments = args
        app.launch()
        return app
    }
    private func el(_ app: XCUIApplication, _ id: String) -> XCUIElement { app.descendants(matching: .any)[id] }

    func testApprovedHomeIsTheDefault() {
        let app = launch(["-skipWelcome", "YES"])
        XCTAssertTrue(el(app, "oopsy.door.learning").waitForExistence(timeout: 15), "the Oopsy home is not the default screen")
        for id in ["oopsy.door.fun", "oopsy.mascot"] { XCTAssertTrue(el(app, id).exists, "\(id) missing on the home") }
        XCTAssertFalse(el(app, "home").exists, "the old playroom home is showing")
        XCTAssertFalse(el(app, "back").exists)
    }

    func testLockedByDefaultAndDebugSwitchesHaveNoEffect() {
        // No plan, no DEBUG switches: an original and a premium game both stop at the locked screen.
        for id in ["counting", "carWash"] {
            let app = launch(["-skipWelcome", "YES", "-startScreen", "game:\(id)"])
            XCTAssertTrue(app.staticTexts["This game is locked"].waitForExistence(timeout: 15), "\(id): not locked without a plan")
            XCTAssertFalse(el(app, "back").exists, "\(id): game controls without a plan")
            app.terminate()
        }
        // The DEBUG test unlock and developer catalogue are compiled out of Release: still locked.
        let app = launch(["-skipWelcome", "YES", "-unlockAll", "YES", "-devGames", "YES", "-startScreen", "game:abc"])
        XCTAssertTrue(app.staticTexts["This game is locked"].waitForExistence(timeout: 15), "-unlockAll unlocked a Release build")
        XCTAssertFalse(el(app, "back").exists)
        app.terminate()
        // An id outside the catalogue never opens anything, even with the developer switch.
        let none = launch(["-skipWelcome", "YES", "-devGames", "YES", "-startScreen", "game:notAGame"])
        XCTAssertTrue(el(none, "oopsy.door.learning").waitForExistence(timeout: 15), "an unknown route did not stay on the home")
        XCTAssertFalse(none.staticTexts["This game is locked"].exists)
    }

    func testCatalogueIs42LearnAnd47Fun() {
        let expected = Dictionary(grouping: CatalogueByIDUITests.release, by: { $0.world }).mapValues { Set($0.map { "game.\($0.id)" }) }
        XCTAssertEqual(expected["learn"]?.count, 42); XCTAssertEqual(expected["fun"]?.count, 47)
        for world in ["learn", "fun"] {
            let app = launch(["-skipWelcome", "YES", "-startScreen", world])
            XCTAssertTrue(el(app, "library.\(world)").waitForExistence(timeout: 15), "\(world) library did not open")
            let seen = collectTiles(app)
            XCTAssertEqual(seen, expected[world] ?? [], "\(world): missing \(Array((expected[world] ?? []).subtracting(seen)).sorted()), unexpected \(Array(seen.subtracting(expected[world] ?? [])).sorted())")
            app.terminate()
        }
    }

    /// Every `game.*` tile in the lazy grid: scroll to the bottom, collecting identifiers, until two swipes add nothing.
    private func collectTiles(_ app: XCUIApplication) -> Set<String> {
        let q = app.descendants(matching: .any).matching(NSPredicate(format: "identifier BEGINSWITH 'game.'"))
        var seen = Set<String>(), still = 0
        let scroll = app.scrollViews.firstMatch
        for _ in 0..<40 {
            let before = seen.count
            for e in q.allElementsBoundByIndex { seen.insert(e.identifier) }
            still = seen.count == before ? still + 1 : 0
            if still >= 2 { break }
            if scroll.exists { scroll.swipeUp() } else { app.swipeUp() }
        }
        return seen
    }
}

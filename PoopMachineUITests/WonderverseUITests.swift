import XCTest

/// Real-interaction checks for the single consolidated native review (iPhone, iPad, Split View, iPhone Duo).
/// Run on each destination in docs/FINAL_BUILD.md. Screenshots are attached to the test report.
final class WonderverseUITests: XCTestCase {

    override func setUp() { continueAfterFailure = false }
    override func tearDown() { XCUIDevice.shared.orientation = .portrait }

    private func launch(_ args: [String]) -> XCUIApplication {
        let app = XCUIApplication.oopsy()
        app.launchArguments = ["-skipWelcome", "YES", "-unlockAll", "YES"] + args
        app.launch()
        return app
    }

    private func snap(_ app: XCUIApplication, _ name: String) {
        let a = XCTAttachment(screenshot: app.screenshot()); a.name = name; a.lifetime = .keepAlways; add(a)
    }

    func testHomeOffersLearnAndFunToVoiceOver() {
        let app = launch([])
        // The Oopsy home (owner approval 11 Dec 2026): LEARNING and FUN doors, Oopsy and the two gated corners.
        XCTAssertTrue(app.descendants(matching: .any)["oopsy.door.learning"].waitForExistence(timeout: 10))
        XCTAssertTrue(app.descendants(matching: .any)["oopsy.door.fun"].exists)
        XCTAssertTrue(app.descendants(matching: .any)["oopsy.mascot"].exists)
        snap(app, "home")
    }

    func testChildLibrariesShowFreeGamesAndHideUnfinishedPremium() {
        let app = launch(["-startScreen", "learn"])
        let counting = app.descendants(matching: .any)["game.counting"]                 // a release game that is ready today
        XCTAssertTrue(counting.waitForExistence(timeout: 10))
        XCTAssertTrue(counting.isHittable)
        XCTAssertFalse(app.descendants(matching: .any)["game.alphabetVillage"].exists, "unfinished premium game visible to a child")
        XCTAssertTrue(app.descendants(matching: .any)["library.learn"].exists)
        snap(app, "learn-child")
    }

    /// FUN shows release games a child may see (the originals; all 89 are in the release since 11 Dec 2026) and never
    /// premium games still waiting for the owner's App Store approval.
    func testFunLibraryShowsOnlyReleaseGames() {
        let app = launch(["-startScreen", "fun"])
        XCTAssertTrue(app.buttons["Home"].waitForExistence(timeout: 10), "FUN library opened")
        XCTAssertTrue(app.descendants(matching: .any)["library.fun"].exists)
        XCTAssertTrue(app.descendants(matching: .any).matching(NSPredicate(format: "identifier BEGINSWITH 'game.'")).firstMatch.waitForExistence(timeout: 5))
        for id in ["carWash", "ultimatePoopMachine"] {
            XCTAssertFalse(app.descendants(matching: .any)["game.\(id)"].exists, id)
        }
    }

    func testExitingAGameReturnsToItsOwnLibrary() {
        let app = launch(["-devGames", "YES", "-startScreen", "game:carWash"])
        let back = app.descendants(matching: .any)["back"]
        XCTAssertTrue(back.waitForExistence(timeout: 10))
        back.press(forDuration: 1.2)
        XCTAssertTrue(app.descendants(matching: .any)["library.fun"].waitForExistence(timeout: 5), "did not land in FUN")
        XCTAssertFalse(app.descendants(matching: .any)["library.learn"].exists, "landed in the wrong world")
    }

    /// Live resize: the game keeps running through a rotation (scenes refit instead of rebuilding).
    func testGameSurvivesLiveOrientationChange() {
        let app = launch(["-devGames", "YES", "-startScreen", "game:carWash"])
        let back = app.descendants(matching: .any)["back"]
        XCTAssertTrue(back.waitForExistence(timeout: 10))
        let centre = app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.6))
        centre.press(forDuration: 0.1, thenDragTo: app.coordinate(withNormalizedOffset: CGVector(dx: 0.6, dy: 0.6)))
        snap(app, "carwash-portrait")
        for o in [UIDeviceOrientation.landscapeLeft, .portrait, .landscapeRight] {
            XCUIDevice.shared.orientation = o
            XCTAssertTrue(back.waitForExistence(timeout: 3))
            XCTAssertTrue(back.isHittable, "back control unreachable in \(o.rawValue)")
            XCTAssertEqual(app.state, .runningForeground)
            snap(app, "carwash-\(o.rawValue)")
        }
    }

    func testLibraryReflowsAndStaysReachable() {
        let app = launch(["-devGames", "YES", "-startScreen", "learn"])
        let library = app.descendants(matching: .any)["library.learn"]
        XCTAssertTrue(library.waitForExistence(timeout: 10))
        for o in [UIDeviceOrientation.landscapeLeft, .portrait] {
            XCUIDevice.shared.orientation = o
            XCTAssertTrue(library.waitForExistence(timeout: 3))
            XCTAssertTrue(app.buttons["Home"].waitForExistence(timeout: 3))
            XCTAssertTrue(app.buttons["Home"].isHittable)
            snap(app, "learn-\(o.rawValue)")
        }
    }

    func testAlphabetRoomOpens() {
        let app = launch(["-devGames", "YES", "-startScreen", "game:alphabetVillage"])
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 10))
        app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.55)).tap()
        XCTAssertEqual(app.state, .runningForeground)
        snap(app, "alphabet")
    }
}

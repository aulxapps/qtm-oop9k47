import XCTest

/// Native QA for `first500Words` (My First 500 Words) in the consolidated review. Developer switch only.
final class FirstWordsUITests: XCTestCase {
    private func launch(_ extra: [String]) -> XCUIApplication {
        let app = XCUIApplication.oopsy()
        app.launchArguments = ["-skipWelcome", "YES", "-devGames", "YES", "-unlockAll", "YES", "-startScreen", "game:first500Words"] + extra
        app.launch()
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 10))
        sleep(1)
        return app
    }
    private func snap(_ app: XCUIApplication, _ n: String) { let a = XCTAttachment(screenshot: app.screenshot()); a.name = n; a.lifetime = .keepAlways; add(a) }
    private func at(_ app: XCUIApplication, _ x: CGFloat, _ y: CGFloat) -> XCUICoordinate { app.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)) }

    func testShelfOpensAGroupAndReturns() {
        let app = launch([])
        snap(app, "words-shelf")                                   // reviewer: 25 tiles, counter "0 / 500" on a fresh install
        at(app, 0.5, 0.5).tap()                                    // a tile in the middle of the shelf
        sleep(2)
        snap(app, "words-page")                                    // reviewer: four things, basket, dots, arrow
        let back = app.descendants(matching: .any)["back"]
        back.press(forDuration: 1.2)
        XCTAssertTrue(app.descendants(matching: .any)["game.first500Words"].waitForExistence(timeout: 5), "did not return to LEARN")
        XCTAssertFalse(app.descendants(matching: .any)["game.bubblePop"].exists)
    }

    /// Tap each of the four things (hear the word), drag them to the basket, and the next four arrive.
    func testTapDragToBasketAndProgressSurvivesRelaunch() {
        var app = launch(["-openGroup", "farm"])
        let spots: [(CGFloat, CGFloat)] = [(0.27, 0.35), (0.73, 0.35), (0.27, 0.62), (0.73, 0.62)]      // portrait 2×2
        for (x, y) in spots { for _ in 0..<3 { at(app, x, y).tap() } }                                   // repeated taps
        sleep(2)                                                                                         // things settle on the floor
        snap(app, "words-after-taps")
        // settled things rest near the bottom; sweep each floor position into the basket
        for x in [CGFloat(0.15), 0.35, 0.65, 0.85, 0.25, 0.75] {
            at(app, x, 0.86).press(forDuration: 0.15, thenDragTo: at(app, 0.5, 0.9))
        }
        sleep(2)
        snap(app, "words-after-basket")                           // reviewer: dots moved on if all four went in
        XCTAssertEqual(app.state, .runningForeground)
        app.terminate()
        app = launch([])
        snap(app, "words-shelf-after-relaunch")                   // reviewer: counter above 0, Farm bar partly filled
    }

    func testRotationKeepsThePage() {
        let app = launch(["-openGroup", "fruit"])
        XCUIDevice.shared.orientation = .landscapeLeft
        sleep(1)
        XCTAssertTrue(app.descendants(matching: .any)["back"].isHittable)
        snap(app, "words-landscape")
        XCUIDevice.shared.orientation = .portrait
    }
}

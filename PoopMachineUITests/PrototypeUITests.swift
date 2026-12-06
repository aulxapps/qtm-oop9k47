import XCTest

/// Native QA for the developer-only prototypes (both switches on). Each one opens, takes a few touches and
/// returns with the hold-to-go-back button. Screenshots are for the reviewer.
final class PrototypeUITests: XCTestCase {
    private func launch(_ id: String) -> XCUIApplication {
        continueAfterFailure = false
        let app = XCUIApplication.oopsy()
        app.launchArguments = ["-skipWelcome", "YES", "-devGames", "YES", "-devPrototypes", "YES", "-unlockAll", "YES", "-startScreen", "game:\(id)"]
        app.launch()
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 10))
        sleep(2)
        return app
    }
    private func snap(_ app: XCUIApplication, _ n: String) { let a = XCTAttachment(screenshot: app.screenshot()); a.name = n; a.lifetime = .keepAlways; add(a) }

    func testEachPrototypeOpensAndPlays() {
        for id in ["protoDotToDot", "protoFingerMaze", "protoHeavyLight"] {
            let app = launch(id)
            snap(app, "\(id)-1-open")
            let c = { (x: CGFloat, y: CGFloat) in app.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)) }
            c(0.5, 0.35).press(forDuration: 0.1, thenDragTo: c(0.7, 0.6))
            c(0.3, 0.8).tap()
            sleep(1)
            snap(app, "\(id)-2-played")
            app.descendants(matching: .any)["back"].press(forDuration: 1.0)
            XCTAssertFalse(app.descendants(matching: .any)["back"].waitForExistence(timeout: 2))
            app.terminate()
        }
    }
}

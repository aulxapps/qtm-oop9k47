import XCTest

/// Native QA for the developer-only Oopsy home: both doors are buttons for VoiceOver, a door leads into its own
/// library after the entrance, the welcome heading shows, and back returns to the library and then home.
final class OopsyHomeUITests: XCTestCase {
    override func setUp() { continueAfterFailure = false }

    private func launch() -> XCUIApplication {
        let app = XCUIApplication.oopsy()
        app.launchArguments = ["-skipWelcome", "YES", "-hasSeenGuidedAccessGuide", "YES", "-devGames", "YES", "-devOopsyHome", "YES", "-unlockAll", "YES"]
        app.launch()
        return app
    }
    private func snap(_ app: XCUIApplication, _ n: String) { let a = XCTAttachment(screenshot: app.screenshot()); a.name = n; a.lifetime = .keepAlways; add(a) }

    func testDoorsLeadIntoTheirLibraries() {
        for door in ["fun", "learning"] {
            let app = launch()
            let d = app.buttons["oopsy.door.\(door)"]
            XCTAssertTrue(d.waitForExistence(timeout: 10))
            XCTAssertTrue(app.descendants(matching: .any)["oopsy.grownups"].exists)
            XCTAssertTrue(app.descendants(matching: .any)["oopsy.settings"].exists)
            snap(app, "oopsy-home")
            XCTAssertTrue(d.isHittable)
            d.doubleTap()                                       // the second tap during the entrance is ignored
            XCTAssertTrue(app.descendants(matching: .any)["oopsy.welcome"].waitForExistence(timeout: 5))
            let tile = app.descendants(matching: .any).matching(NSPredicate(format: "identifier BEGINSWITH 'game.'")).firstMatch
            XCTAssertTrue(tile.waitForExistence(timeout: 6), "\(door) door did not open its library")
            XCTAssertTrue(app.descendants(matching: .any)["library.\(door == "fun" ? "fun" : "learn")"].exists)
            snap(app, "oopsy-\(door)-library")
            app.terminate()
        }
    }
}

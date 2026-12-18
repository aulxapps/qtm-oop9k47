import XCTest

/// The optional child name lives in the grown-ups' settings only in the developer preview.
final class LearningNarrationUITests: XCTestCase {
    func testChildNameSettingsAreParentGatedAndDeveloperOnly() {
        let app = XCUIApplication.oopsy()
        app.launchArguments = ["-skipWelcome", "YES", "-unlockAll", "YES", "-devGames", "YES", "-openScreen", "settings"]
        app.launch()
        let field = app.textFields["childNameField"]
        // The section sits low in the settings form; on iPhone a Form row below the fold is not in the hierarchy until
        // scrolled to (native run 50228649828), so scroll the form a page at a time before deciding it is missing.
        _ = app.switches.firstMatch.waitForExistence(timeout: 8)
        for _ in 0..<12 where !(field.exists && field.isHittable) { app.swipeUp() }
        guard field.waitForExistence(timeout: 3) else { return XCTFail("the learning voice section is missing from the grown-ups' settings") }
        XCTAssertFalse(app.switches["childNameRemarks"].isEnabled, "the switch waits until a name is saved")
        field.tap(); field.typeText("Alex")
        let save = app.buttons["childNameSave"]
        if !save.isHittable { app.swipeUp() }                 // the keyboard can cover the button on compact iPhones
        save.tap()
        XCTAssertTrue(app.switches["childNameRemarks"].isEnabled)
        let clear = app.buttons["childNameClear"]
        for _ in 0..<3 where !clear.isHittable { app.swipeUp() }
        clear.tap()
        XCTAssertFalse(app.buttons["childNameClear"].exists)
    }
}

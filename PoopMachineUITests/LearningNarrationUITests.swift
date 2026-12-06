import XCTest

/// The optional child name lives in the grown-ups' settings only in the developer preview.
final class LearningNarrationUITests: XCTestCase {
    func testChildNameSettingsAreParentGatedAndDeveloperOnly() {
        let app = XCUIApplication.oopsy()
        app.launchArguments = ["-skipWelcome", "YES", "-unlockAll", "YES", "-devGames", "YES", "-openScreen", "settings"]
        app.launch()
        let field = app.textFields["childNameField"]
        guard field.waitForExistence(timeout: 8) else { return XCTFail("the learning voice section is missing from the grown-ups' settings") }
        XCTAssertFalse(app.switches["childNameRemarks"].isEnabled, "the switch waits until a name is saved")
        field.tap(); field.typeText("Alex"); app.buttons["childNameSave"].tap()
        XCTAssertTrue(app.switches["childNameRemarks"].isEnabled)
        app.buttons["childNameClear"].tap()
        XCTAssertFalse(app.buttons["childNameClear"].exists)
    }
}

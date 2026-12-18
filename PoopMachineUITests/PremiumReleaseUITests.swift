import XCTest

/// Consolidated release verification (build-only Codemagic workflow): the hard gate at the UI, first-launch screens,
/// accessibility audits and genuine screenshots on whichever simulator runs the suite (iPhone, iPad, iPhone Duo where
/// the SDK has one). Screenshots are kept as attachments in the .xcresult (real captures, not mockups).
final class PremiumReleaseUITests: XCTestCase {
    override func setUp() { continueAfterFailure = false }
    override func tearDown() { XCUIDevice.shared.orientation = .portrait }

    private func launch(_ args: [String]) -> XCUIApplication {
        let app = XCUIApplication.oopsy(); app.launchArguments = args; app.launch(); return app
    }
    private func shot(_ app: XCUIApplication, _ name: String) {
        let a = XCTAttachment(screenshot: app.screenshot()); a.name = "release-\(name)"; a.lifetime = .keepAlways; add(a)
    }

    /// No plan: a deep link straight into a game shows the locked screen, never the game.
    func testDeepLinkWithoutPlanIsLocked() {
        let app = launch(["-skipWelcome", "YES", "-startScreen", "game:counting"])
        XCTAssertTrue(app.staticTexts["This game is locked"].waitForExistence(timeout: 10))
        XCTAssertFalse(app.descendants(matching: .any)["back"].exists, "no game controls without a plan")
        shot(app, "locked-game")
    }

    /// First launch: the three welcome scenes and the first question, captured on this device, then audited.
    func testFirstLaunchScreensAndAudit() throws {
        let app = launch(["-resetOnboarding", "YES"])
        XCTAssertTrue(app.staticTexts["Next"].waitForExistence(timeout: 10) || app.buttons["Next"].waitForExistence(timeout: 2))
        shot(app, "welcome-1")
        try app.auditPrintingIssues([.sufficientElementDescription, .hitRegion], "welcome-1")
        app.buttons["Next"].tap(); sleep(1); shot(app, "welcome-2")
        app.buttons["Next"].tap(); sleep(1); shot(app, "welcome-3")
        app.buttons["Let's set up"].tap(); sleep(1); shot(app, "question-age")
        XCTAssertTrue(app.buttons["3 years old"].exists)
        XCUIDevice.shared.orientation = .landscapeLeft; sleep(1); shot(app, "question-age-landscape")
    }

    /// With the DEBUG test unlock: both libraries render and pass the audit, in portrait and landscape.
    func testLibrariesRenderAndAudit() throws {
        for world in ["learn", "fun"] {
            let app = launch(["-skipWelcome", "YES", "-unlockAll", "YES", "-startScreen", world])
            sleep(2); shot(app, "library-\(world)")
            try app.auditPrintingIssues([.sufficientElementDescription, .hitRegion], "library-\(world)")
            XCUIDevice.shared.orientation = .landscapeLeft; sleep(1); shot(app, "library-\(world)-landscape")
            XCUIDevice.shared.orientation = .portrait
            app.terminate()
        }
    }
}

import XCTest

/// Native Car Wash QA for the consolidated review (approved van + family car + workshop art).
final class CarWashUITests: XCTestCase {
    private var app: XCUIApplication!

    override func setUp() {
        continueAfterFailure = false
        app = XCUIApplication.oopsy()
        app.launchArguments = ["-skipWelcome", "YES", "-unlockAll", "YES", "-devGames", "YES", "-startScreen", "game:carWash"]
        app.launch()
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 10))
        sleep(2)                                                   // car drives in
    }
    override func tearDown() { XCUIDevice.shared.orientation = .portrait }

    private var carCentre: XCUICoordinate { app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.62)) }
    private func snap(_ n: String) { let a = XCTAttachment(screenshot: app.screenshot()); a.name = n; a.lifetime = .keepAlways; add(a) }

    /// Soap and rinse, then leave the app mid-rinse: spray and water sound stop at once; washing resumes on return.
    func testInterruptedRinse() {
        carCentre.press(forDuration: 1.5)                          // soap (default tool)
        let tools = app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.93))
        tools.withOffset(CGVector(dx: -15, dy: 0)).tap()           // water sits left of centre in the portrait row
        carCentre.press(forDuration: 0.8)
        XCUIDevice.shared.press(.home)                             // cancels the touch, interrupts audio
        sleep(2)
        app.activate()
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 5))
        snap("carwash-after-interrupted-rinse")                    // reviewer: no frozen spray; ambience back
        carCentre.press(forDuration: 1.0)                          // rinsing works again
        XCTAssertEqual(app.state, .runningForeground)
    }

    /// Rotate while washing: the car, mud and tool stay; the finger keeps acting under itself.
    func testResizeWhileWashing() {
        carCentre.press(forDuration: 1.0)
        snap("carwash-portrait-soaped")
        XCUIDevice.shared.orientation = .landscapeLeft
        sleep(1)
        app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.55)).press(forDuration: 1.0)
        XCTAssertTrue(app.descendants(matching: .any)["back"].isHittable)
        snap("carwash-landscape-after-resize")                     // reviewer: same soap marks, car on the floor line
    }
}

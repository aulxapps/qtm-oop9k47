import XCTest

/// Native QA for `myLittleDragon` in the consolidated review (developer switch only). Portrait phone positions follow
/// DragonLayout: four care buttons along the bottom (feed, play, tidy, rest), three floor places above them, the
/// dragon in the middle with the toy box on its right.
final class MyLittleDragonUITests: XCTestCase {
    private var app: XCUIApplication!
    override func setUp() {
        continueAfterFailure = false
        app = XCUIApplication.oopsy()
        app.launchArguments = ["-skipWelcome", "YES", "-devGames", "YES", "-unlockAll", "YES", "-startScreen", "game:myLittleDragon"]
        app.launch()
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 10))
        sleep(2)
    }
    override func tearDown() { XCUIDevice.shared.orientation = .portrait }
    private func at(_ x: CGFloat, _ y: CGFloat) -> XCUICoordinate { app.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)) }
    private func snap(_ n: String) { let a = XCTAttachment(screenshot: app.screenshot()); a.name = n; a.lifetime = .keepAlways; add(a) }
    private let buttonX: [CGFloat] = [0.14, 0.38, 0.62, 0.86], buttonY: CGFloat = 0.91, spotX: [CGFloat] = [0.2, 0.5, 0.8], spotY: CGFloat = 0.72
    private let dragon = (x: CGFloat(0.5), y: CGFloat(0.42)), box = (x: CGFloat(0.86), y: CGFloat(0.5))

    /// Day one: feed (carry two foods, tap one), play (tap the ball), tidy (carry two, tap one), rest (wait for waking).
    func testAWholeDayOfCare() {
        snap("dragon-1-wish")
        at(buttonX[1], buttonY).tap(); sleep(1); snap("dragon-2-not-now")          // play is not the wish yet: gentle "not now"
        at(buttonX[0], buttonY).tap(); sleep(1)
        at(spotX[0], spotY).press(forDuration: 0.12, thenDragTo: at(dragon.x, dragon.y)); sleep(1)
        at(spotX[2], spotY).press(forDuration: 0.12, thenDragTo: at(dragon.x, dragon.y)); sleep(1)
        at(spotX[1], spotY).tap(); sleep(2); snap("dragon-3-fed")
        at(buttonX[1], buttonY).tap(); sleep(1)
        for _ in 0..<4 { at(spotX[1], spotY).tap(); sleep(1) }
        snap("dragon-4-played")
        at(buttonX[2], buttonY).tap(); sleep(1)
        at(spotX[0], spotY).press(forDuration: 0.12, thenDragTo: at(box.x, box.y)); sleep(1)
        at(spotX[1], spotY).press(forDuration: 0.12, thenDragTo: at(box.x, box.y)); sleep(1)
        at(spotX[2], spotY).tap(); sleep(2); snap("dragon-5-tidy")                 // reviewer: three hearts
        at(buttonX[3], buttonY).tap(); sleep(2); snap("dragon-6-asleep")           // reviewer: soft lavender light, sleeping pose
        at(dragon.x, dragon.y).tap()                                               // a pat does not wake it
        sleep(5); snap("dragon-7-new-day")                                         // reviewer: awake, hearts empty, a star
        XCTAssertEqual(app.state, .runningForeground)
    }

    func testInterruptionRotationAndReturnToFun() {
        at(buttonX[0], buttonY).tap(); sleep(1)
        at(spotX[0], spotY).press(forDuration: 0.3, thenDragTo: at(0.3, 0.6))      // let go elsewhere: glides back
        XCUIDevice.shared.press(.home); sleep(2); app.activate()
        let back = app.descendants(matching: .any)["back"]
        XCTAssertTrue(back.waitForExistence(timeout: 5))
        XCUIDevice.shared.orientation = .landscapeLeft; sleep(1)
        XCTAssertTrue(back.isHittable); snap("dragon-landscape")
        XCUIDevice.shared.orientation = .portrait; sleep(1)
        back.press(forDuration: 1.2)
        XCTAssertTrue(app.descendants(matching: .any)["game.myLittleDragon"].waitForExistence(timeout: 5))
        XCTAssertFalse(app.descendants(matching: .any)["game.abc"].exists, "landed in LEARN")
    }
}

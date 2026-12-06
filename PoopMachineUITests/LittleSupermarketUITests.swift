import XCTest

/// Native QA for `littleSupermarket` in the consolidated review (developer switch only). Portrait phone positions
/// follow SupermarketLayout: list strip under the header, shelf 3 × 2, basket bottom centre, till bottom right.
final class LittleSupermarketUITests: XCTestCase {
    private var app: XCUIApplication!
    override func setUp() {
        continueAfterFailure = false
        app = XCUIApplication.oopsy()
        app.launchArguments = ["-skipWelcome", "YES", "-devGames", "YES", "-unlockAll", "YES", "-startScreen", "game:littleSupermarket"]
        app.launch()
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 10))
        sleep(1)
    }
    override func tearDown() { XCUIDevice.shared.orientation = .portrait }
    private func at(_ x: CGFloat, _ y: CGFloat) -> XCUICoordinate { app.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)) }
    private func snap(_ n: String) { let a = XCTAttachment(screenshot: app.screenshot()); a.name = n; a.lifetime = .keepAlways; add(a) }
    private let cols: [CGFloat] = [0.19, 0.5, 0.81], rows: [CGFloat] = [0.40, 0.62], basket = (x: CGFloat(0.5), y: CGFloat(0.9))

    /// Fruit list: all six shelf things are carried to the basket; the two that are not wanted go back by themselves.
    func testShopTheFruitListEndToEnd() {
        snap("market-1-lists")
        at(cols[0], 0.5).tap(); sleep(2)                                   // first list card
        snap("market-2-shelf")
        for y in rows { for x in cols { at(x, y).press(forDuration: 0.12, thenDragTo: at(basket.x, basket.y)); sleep(1) } }
        snap("market-3-basket-full")                                       // reviewer: four ticks on the list, two things back on the shelf
        at(0.88, 0.9).tap()                                                // the till
        sleep(6)
        snap("market-4-after-till")                                        // reviewer: list cards again, a star on the lists button next time
        XCTAssertEqual(app.state, .runningForeground)
    }

    func testInterruptionRotationAndReturnToLearn() {
        at(cols[1], 0.5).tap(); sleep(2)
        at(cols[0], rows[0]).press(forDuration: 0.3, thenDragTo: at(0.5, 0.75))
        XCUIDevice.shared.press(.home); sleep(2); app.activate()
        let back = app.descendants(matching: .any)["back"]
        XCTAssertTrue(back.waitForExistence(timeout: 5))
        XCUIDevice.shared.orientation = .landscapeLeft; sleep(1)
        XCTAssertTrue(back.isHittable); snap("market-landscape")
        XCUIDevice.shared.orientation = .portrait; sleep(1)
        back.press(forDuration: 1.2)
        XCTAssertTrue(app.descendants(matching: .any)["game.littleSupermarket"].waitForExistence(timeout: 5))
        XCTAssertFalse(app.descendants(matching: .any)["game.bubblePop"].exists, "landed in FUN")
    }
}

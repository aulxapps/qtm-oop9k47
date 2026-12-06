import XCTest

/// Native QA for `littleBakery` in the consolidated review (developer switch only). Positions follow
/// BakeryLayout for a portrait phone: shelf (2×2) above the bowl, oven/serve button at the bottom centre.
final class LittleBakeryUITests: XCTestCase {
    private var app: XCUIApplication!
    override func setUp() {
        continueAfterFailure = false
        app = XCUIApplication.oopsy()
        app.launchArguments = ["-skipWelcome", "YES", "-devGames", "YES", "-unlockAll", "YES", "-startScreen", "game:littleBakery"]
        app.launch()
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 10))
        sleep(1)
    }
    override func tearDown() { XCUIDevice.shared.orientation = .portrait }
    private func at(_ x: CGFloat, _ y: CGFloat) -> XCUICoordinate { app.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)) }
    private func snap(_ n: String) { let a = XCTAttachment(screenshot: app.screenshot()); a.name = n; a.lifetime = .keepAlways; add(a) }
    private let bowl = (x: CGFloat(0.5), y: CGFloat(0.74)), button = (x: CGFloat(0.5), y: CGFloat(0.9))

    func testBakeACupcakeEndToEnd() {
        snap("bakery-1-recipes")
        at(0.27, 0.27).tap()                                         // first recipe card
        sleep(2)
        snap("bakery-2-ingredients")
        // ingredients settle on the floor of the play area; sweep along it into the bowl several times
        for _ in 0..<3 { for x in [CGFloat(0.12), 0.3, 0.5, 0.7, 0.88] { at(x, 0.93).press(forDuration: 0.12, thenDragTo: at(bowl.x, bowl.y)) } }
        for (x, y) in [(CGFloat(0.27), CGFloat(0.27)), (0.73, 0.27), (0.27, 0.45), (0.73, 0.45)] { at(x, y).press(forDuration: 0.12, thenDragTo: at(bowl.x, bowl.y)) }
        snap("bakery-3-after-ingredients")                           // reviewer: bowl shows batter, bar at 0
        for _ in 0..<8 {                                             // stir in circles inside the bowl
            at(bowl.x - 0.12, bowl.y).press(forDuration: 0.05, thenDragTo: at(bowl.x + 0.12, bowl.y))
            at(bowl.x + 0.12, bowl.y).press(forDuration: 0.05, thenDragTo: at(bowl.x - 0.12, bowl.y))
        }
        snap("bakery-4-after-stir")
        at(button.x, button.y).tap()                                 // oven
        sleep(6)                                                     // about 4 s of baking, then the ding
        snap("bakery-5-baked")
        at(0.27, 0.27).press(forDuration: 0.12, thenDragTo: at(bowl.x, bowl.y - 0.02))
        at(button.x, button.y).tap()                                 // serve
        sleep(4)
        snap("bakery-6-served")                                      // reviewer: back at the recipe cards, one gold star
        XCTAssertEqual(app.state, .runningForeground)
    }

    func testInterruptedStirAndRotation() {
        at(0.27, 0.27).tap(); sleep(2)
        at(bowl.x - 0.1, bowl.y).press(forDuration: 0.3, thenDragTo: at(bowl.x + 0.1, bowl.y))
        XCUIDevice.shared.press(.home); sleep(2); app.activate()
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 5))
        snap("bakery-after-background")                              // reviewer: same stage, no spoon left on screen, no stuck sound
        XCUIDevice.shared.orientation = .landscapeLeft; sleep(1)
        XCTAssertTrue(app.descendants(matching: .any)["back"].isHittable)
        snap("bakery-landscape")
    }

    func testReturnsToTheFunLibrary() {
        app.descendants(matching: .any)["back"].press(forDuration: 1.2)
        XCTAssertTrue(app.descendants(matching: .any)["game.littleBakery"].waitForExistence(timeout: 5))
        XCTAssertFalse(app.descendants(matching: .any)["game.abc"].exists, "landed in LEARN")
    }
}

import XCTest

/// Native QA for `patternRailway` in the consolidated review (developer switch only). Positions follow PatternLayout
/// on a portrait phone: train under the header (empty wagon far right), three choices along the bottom.
final class PatternRailwayUITests: XCTestCase {
    private var app: XCUIApplication!
    override func setUp() {
        continueAfterFailure = false
        app = XCUIApplication.oopsy()
        app.launchArguments = ["-skipWelcome", "YES", "-devGames", "YES", "-unlockAll", "YES", "-startScreen", "game:patternRailway"]
        app.launch()
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 10))
        sleep(2)
    }
    override func tearDown() { XCUIDevice.shared.orientation = .portrait }
    private func at(_ x: CGFloat, _ y: CGFloat) -> XCUICoordinate { app.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)) }
    private func snap(_ n: String) { let a = XCTAttachment(screenshot: app.screenshot()); a.name = n; a.lifetime = .keepAlways; add(a) }
    private let choiceX: [CGFloat] = [0.2, 0.5, 0.8], choiceY: CGFloat = 0.88, wagon = (x: CGFloat(0.9), y: CGFloat(0.2))

    /// Tries every choice on each train, by tap and by carrying: one of the three is right, so each train is finished
    /// and five trains complete a trip. Screenshots are for the reviewer (pacing, hint glow, train leaving/arriving).
    func testPlayAWholeTripByTappingAndCarrying() {
        snap("railway-1-first-train")
        for trainNumber in 0..<5 {
            for (k, x) in choiceX.enumerated() {
                if (trainNumber + k) % 2 == 0 { at(x, choiceY).tap() } else { at(x, choiceY).press(forDuration: 0.12, thenDragTo: at(wagon.x, wagon.y)) }
                sleep(1)                                                   // longer than the pause after a wrong choice
            }
            if trainNumber == 0 { snap("railway-2-first-train-done") }
            sleep(4)                                                       // finished train leaves, next one arrives
        }
        snap("railway-3-after-five-trains")                                // reviewer: a star under the dots, first dot white again
        XCTAssertEqual(app.state, .runningForeground)
    }

    func testCarryLetGoElsewhereInterruptionRotationAndReturnToLearn() {
        at(choiceX[0], choiceY).press(forDuration: 0.3, thenDragTo: at(0.5, 0.55)); sleep(1)
        snap("railway-let-go-elsewhere")                                   // reviewer: the choice is back on its plate
        at(choiceX[1], choiceY).press(forDuration: 0.3, thenDragTo: at(0.5, 0.5))
        XCUIDevice.shared.press(.home); sleep(2); app.activate()
        let back = app.descendants(matching: .any)["back"]
        XCTAssertTrue(back.waitForExistence(timeout: 5))
        XCUIDevice.shared.orientation = .landscapeLeft; sleep(1)
        XCTAssertTrue(back.isHittable); snap("railway-landscape")
        XCUIDevice.shared.orientation = .portrait; sleep(1)
        back.press(forDuration: 1.2)
        XCTAssertTrue(app.descendants(matching: .any)["game.patternRailway"].waitForExistence(timeout: 5))
        XCTAssertFalse(app.descendants(matching: .any)["game.bubblePop"].exists, "landed in FUN")
    }
}

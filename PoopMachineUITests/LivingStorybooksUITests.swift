import XCTest

/// Native QA for `livingStorybooks` in the consolidated review (developer switch only). Portrait phone positions:
/// characters stand on the stage floor (left 20%, centre 50%, right 80%), arrows in the bottom corners.
final class LivingStorybooksUITests: XCTestCase {
    private var app: XCUIApplication!
    override func setUp() {
        continueAfterFailure = false
        app = XCUIApplication.oopsy()
        app.launchArguments = ["-skipWelcome", "YES", "-devGames", "YES", "-unlockAll", "YES", "-startScreen", "game:livingStorybooks"]
        app.launch()
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 10))
        sleep(2)
    }
    override func tearDown() { XCUIDevice.shared.orientation = .portrait }
    private func at(_ x: CGFloat, _ y: CGFloat) -> XCUICoordinate { app.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)) }
    private func snap(_ n: String) { let a = XCTAttachment(screenshot: app.screenshot()); a.name = n; a.lifetime = .keepAlways; add(a) }
    private func next() { at(0.88, 0.9).tap(); sleep(2) }
    private let floor: CGFloat = 0.8

    /// The whole first story: tap the apple, carry it, greet the aeroplane, meet Alligator, feed him, The End.
    func testFirstStoryLoop() {
        snap("story-1")
        at(0.5, floor).tap(); next()                                          // 1: tap the apple
        snap("story-2")
        at(0.5, floor).press(forDuration: 0.15, thenDragTo: at(0.8, floor)); sleep(1); next()   // 2: carry it to the glowing spot
        snap("story-3")
        at(0.5, 0.42).tap(); at(0.5, 0.45).tap(); next()                       // 3: tap the aeroplane (it hovers)
        snap("story-4")
        for x in [CGFloat(0.8), 0.72, 0.88] { at(x, floor).tap() }; next()     // 4: tap Alligator
        snap("story-5")
        at(0.5, floor).press(forDuration: 0.15, thenDragTo: at(0.86, floor - 0.02)); sleep(2); next()   // 5: feed him
        snap("story-6-the-end")                                               // reviewer: last page, all dots filled, replay arrow
        XCTAssertEqual(app.state, .runningForeground)
        next()
        snap("story-restarted")                                               // reviewer: page 1 again
    }

    /// Nobody gets stuck: without touching anything a hint is spoken and the arrow arrives.
    func testArrowArrivesByItselfAndWordsCanBeReplayed() {
        at(0.5, 0.2).tap()                                                    // tap the words: read again
        sleep(16)
        snap("story-arrow-by-itself")
        next()
        snap("story-page-2-without-playing")
        at(0.12, 0.9).tap(); sleep(1)                                         // previous page
        snap("story-back-to-1")
    }

    func testInterruptionRotationAndReturnToLearn() {
        at(0.5, floor).press(forDuration: 0.3, thenDragTo: at(0.6, 0.6))
        XCUIDevice.shared.press(.home); sleep(2); app.activate()
        let back = app.descendants(matching: .any)["back"]
        XCTAssertTrue(back.waitForExistence(timeout: 5))
        XCUIDevice.shared.orientation = .landscapeLeft; sleep(1)
        XCTAssertTrue(back.isHittable); snap("story-landscape")
        XCUIDevice.shared.orientation = .portrait; sleep(1)
        back.press(forDuration: 1.2)
        XCTAssertTrue(app.descendants(matching: .any)["game.livingStorybooks"].waitForExistence(timeout: 5))
        XCTAssertFalse(app.descendants(matching: .any)["game.bubblePop"].exists, "landed in FUN")
    }
}

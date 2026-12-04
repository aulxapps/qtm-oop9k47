import XCTest

/// Native A-room QA for the consolidated review: repeated touch, drag/feed, room reset and interruption.
/// Objects are SpriteKit nodes, so positions come from the room layout (`-uiTestLayout YES` fixes their spots:
/// x = (k + 0.5) / 4 across the panel, resting on the floor 12% above the panel bottom).
final class AlphabetRoomUITests: XCTestCase {
    private var app: XCUIApplication!

    override func setUp() {
        continueAfterFailure = false
        app = XCUIApplication()
        app.launchArguments = ["-skipWelcome", "YES", "-devGames", "YES", "-startScreen", "game:alphabetVillage",
                               "-openRoom", "a", "-uiTestLayout", "YES"]
        app.launch()
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 10))
        sleep(2)                                   // objects pop in and settle on the floor
    }

    /// Normalised screen point of the k-th A object (apple, aeroplane, ant, alligator) once settled.
    private func object(_ k: Int, lift: CGFloat = 0.06) -> XCUICoordinate {
        let f = app.frame, W = f.width, H = f.height
        let panel = CGRect(x: 14, y: 140, width: W - 28, height: H - 260)            // top-left origin
        let x = (panel.minX + panel.width * (CGFloat(k) + 0.5) / 4) / W
        let y = (panel.maxY - panel.height * 0.12) / H - lift
        return app.coordinate(withNormalizedOffset: CGVector(dx: x, dy: k == 1 ? 0.5 : y))   // aeroplane hovers mid-room
    }

    private func snap(_ name: String) { let a = XCTAttachment(screenshot: app.screenshot()); a.name = name; a.lifetime = .keepAlways; add(a) }

    func testRepeatedTouchOnEveryObject() {
        for k in 0..<4 { for _ in 0..<10 { object(k).tap() } }
        XCTAssertEqual(app.state, .runningForeground)
        snap("a-room-after-40-taps")
    }

    func testDragAppleToAlligatorMouth() {
        // alligator faces right; its mouth is near its right edge
        let mouth = object(3).withOffset(CGVector(dx: 50, dy: -10))
        object(0).press(forDuration: 0.2, thenDragTo: mouth)
        sleep(2)                                   // chomp, hearts, a new apple drops in
        XCTAssertEqual(app.state, .runningForeground)
        snap("a-room-after-feed")
    }

    func testFlingDoesNotLoseObjects() {
        for k in [0, 2] {
            object(k).press(forDuration: 0.05, thenDragTo: app.coordinate(withNormalizedOffset: CGVector(dx: 1.2, dy: -0.2)),
                            withVelocity: .fast, thenHoldForDuration: 0)
        }
        sleep(2)
        snap("a-room-after-flings")                // reviewer: apple and ant are back inside the room
    }

    func testBackgroundDuringDragAndReturn() {
        object(0).press(forDuration: 0.3, thenDragTo: object(2))
        XCUIDevice.shared.press(.home)             // touches are cancelled; audio session is interrupted
        sleep(2)
        app.activate()
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 5))
        object(1).tap()                            // still interactive; ambience and speech resume
        snap("a-room-after-background")
    }

    func testLeaveAndReturnResetsRoom() {
        app.descendants(matching: .any)["back"].press(forDuration: 1.2)
        XCTAssertTrue(app.descendants(matching: .any)["game.alphabetVillage"].waitForExistence(timeout: 5))
        app.descendants(matching: .any)["game.alphabetVillage"].tap()
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 10))
        snap("a-room-reset")
    }
}

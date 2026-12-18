import XCTest

/// Shared base for the premium games' native QA (consolidated review, developer switch only): launch straight into
/// one game, tap by position, keep screenshots for the reviewer, and the common interruption/rotation/return check.
class GameUITestCase: XCTestCase {
    var app: XCUIApplication!
    /// Stable id of the game under test, and its library ("learn" or "fun").
    var gameID: String { "" }
    var world: String { "learn" }

    override func setUp() {
        continueAfterFailure = false
        app = XCUIApplication.oopsy()
        app.launchArguments = ["-skipWelcome", "YES", "-devGames", "YES", "-unlockAll", "YES", "-startScreen", "game:\(gameID)"]
        app.launch()
        XCTAssertTrue(app.descendants(matching: .any)["back"].waitForExistence(timeout: 10))
        sleep(2)
    }
    override func tearDown() { XCUIDevice.shared.orientation = .portrait }

    func at(_ x: CGFloat, _ y: CGFloat) -> XCUICoordinate { app.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)) }
    func snap(_ n: String) { let a = XCTAttachment(screenshot: app.screenshot()); a.name = "\(gameID)-\(n)"; a.lifetime = .keepAlways; add(a) }

    /// Where a ChoiceGameScene puts its choices (same arithmetic as ChoiceLayout, with the usual safe-area insets of
    /// the window's shape; close enough for taps on cards of 76 pt or more).
    func choicePoints(_ n: Int, share: CGFloat = 0.5) -> [XCUICoordinate] {
        let f = app.windows.firstMatch.frame, W = f.width, H = f.height, portrait = H > W
        let top: CGFloat = portrait ? (H >= 800 ? 59 : 20) : 0, bottom: CGFloat = portrait ? (H >= 800 ? 34 : 0) : 21, side: CGFloat = portrait || W > 1000 ? 0 : 59
        let bodyTop = top + 10 + 72 + 10, bodyBottom = H - bottom - 12, bodyW = W - 2 * side - 20, bodyH = bodyBottom - bodyTop
        let choicesH = bodyH * (1 - share), cols = bodyW / CGFloat(n) * 0.86 >= 84 ? n : (n + 1) / 2, rows = (n + cols - 1) / cols
        let cellW = bodyW / CGFloat(cols), cellH = choicesH / CGFloat(rows), size = min(cellW * 0.86, cellH * 0.86, 170), pitch = min(cellW, size * 1.3)
        return (0..<n).map { k in
            let r = k / cols, inRow = min(cols, n - r * cols), i = k % cols
            let x = W / 2 + (CGFloat(i) - CGFloat(inRow - 1) / 2) * pitch, y = bodyBottom - choicesH + (CGFloat(r) + 0.5) * cellH
            return app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: x, dy: y))
        }
    }

    /// Plays rounds of a choice game by tapping every choice in turn (one of them is right), waiting out the pause
    /// after a wrong choice and the change of round.
    func playChoiceRounds(_ rounds: Int, choices n: @autoclosure () -> Int, share: CGFloat = 0.5) {
        for r in 0..<rounds {
            for p in choicePoints(n(), share: share) { p.tap(); sleep(1) }
            if r == 0 { snap("first-round-done") }
            sleep(3)
        }
        XCTAssertEqual(app.state, .runningForeground)
    }

    /// Where a StepsGameScene keeps its tray (same arithmetic as StepsLayout, with the usual insets): `count` things
    /// centred in the tray; the big button is `trayPoints(1)[0]`.
    func trayPoints(_ count: Int) -> [XCUICoordinate] {
        let f = app.windows.firstMatch.frame, W = f.width, H = f.height, portrait = H > W
        let top: CGFloat = portrait ? (H >= 800 ? 59 : 20) : 0, bottom: CGFloat = portrait ? (H >= 800 ? 34 : 0) : 21, side: CGFloat = portrait || W > 1000 ? 0 : 59
        let bodyTop = top + 10 + 72 + 10, bodyBottom = H - bottom - 12, bodyW = W - 2 * side - 20, trayH = min((bodyBottom - bodyTop) * 0.36, 150)
        let cell = bodyW / 3, item = min(cell * 0.82, trayH * 0.86, 120), pitch = min(cell, item * 1.5)
        return (0..<count).map { k in
            app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: W / 2 + (CGFloat(k) - CGFloat(count - 1) / 2) * pitch, dy: bodyBottom - trayH / 2))
        }
    }

    /// Plays one round of a steps game. Each number is a step: positive = that many things to bring (the first is
    /// carried up to the stage, the rest are tapped), negative = that many presses of the big button.
    func playSteps(_ steps: [Int]) {
        for (n, s) in steps.enumerated() {
            if s > 0 {
                let pts = trayPoints(s)
                pts[0].press(forDuration: 0.12, thenDragTo: at(0.5, 0.35)); sleep(1)
                for p in pts.dropFirst() { p.tap(); sleep(1) }
            } else {
                for _ in 0..<(-s + 1) { trayPoints(1)[0].tap(); sleep(1) }           // one extra press: must be ignored
            }
            snap("step-\(n + 1)-done")
        }
        sleep(4)                                                                    // finished round is enjoyed, next plan begins
        snap("next-round"); XCTAssertEqual(app.state, .runningForeground)
    }

    /// Home button and back, rotation, then the back button: must land in the game's own library.
    func interruptRotateAndReturn() {
        XCUIDevice.shared.press(.home); sleep(2); app.activate()
        let back = app.descendants(matching: .any)["back"]
        XCTAssertTrue(back.waitForExistence(timeout: 5))
        XCUIDevice.shared.orientation = .landscapeLeft; sleep(1)
        XCTAssertTrue(back.isHittable); snap("landscape")
        XCUIDevice.shared.orientation = .portrait; sleep(1)
        back.press(forDuration: 1.2)
        XCTAssertTrue(app.descendants(matching: .any)["library.\(world)"].waitForExistence(timeout: 5), "did not return to the \(world) library")
        XCTAssertFalse(app.descendants(matching: .any)["library.\(world == "learn" ? "fun" : "learn")"].exists, "landed in the other library")
    }
}

extension XCUIApplication {
    /// Accessibility audit that fails exactly like performAccessibilityAudit(for:), but first prints every issue with
    /// its element (type, identifier, label, frame) so a CI log says WHICH element is too small or undescribed.
    func auditPrintingIssues(_ types: XCUIAccessibilityAuditType, _ where_: String) throws {
        try performAccessibilityAudit(for: types) { issue in
            let e = issue.element
            print("ACCESSIBILITY AUDIT [\(where_)]: \(issue.compactDescription) | \(issue.detailedDescription) | element: "
                  + "\(e.map { "\($0.elementType.rawValue) id='\($0.identifier)' label='\($0.label)' frame=\($0.frame)" } ?? "none")")
            return false                                          // never ignored: the audit still fails on it
        }
    }
    /// Every UI test launches the app through this: OOPSY_SILENT_AUDIO=1 keeps the synth/loop audio engines off,
    /// because on Codemagic's headless simulators the app aborted at launch inside AVAudioEngine.mainMixerNode
    /// (build 6b157436). The app is otherwise unchanged; voices, speech and visuals still run.
    static func oopsy() -> XCUIApplication {
        let app = XCUIApplication()
        app.launchEnvironment["OOPSY_SILENT_AUDIO"] = "1"
        app.launchEnvironment["OOPSY_UI_TESTING"] = "1"   // calm motion: lets XCUITest see the app go idle
        return app
    }
}

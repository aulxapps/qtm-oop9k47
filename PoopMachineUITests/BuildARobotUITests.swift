import XCTest

/// Native QA for `buildARobot` (developer switch only).
final class BuildARobotUITests: GameUITestCase {
    override var gameID: String { "buildARobot" }
    func testPlay() { snap("start"); playSteps([3, -3, 2, -1]); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { trayPoints(3)[0].tap(); interruptRotateAndReturn() }
}

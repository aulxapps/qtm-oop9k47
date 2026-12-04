import XCTest

/// Native QA for `robotWorkshop` (developer switch only).
final class RobotWorkshopUITests: GameUITestCase {
    override var gameID: String { "robotWorkshop" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([1, -3, -1]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(1)[0].tap(); interruptRotateAndReturn() }
}

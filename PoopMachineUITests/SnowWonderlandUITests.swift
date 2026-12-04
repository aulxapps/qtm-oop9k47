import XCTest

/// Native QA for `snowWonderland` (developer switch only).
final class SnowWonderlandUITests: GameUITestCase {
    override var gameID: String { "snowWonderland" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([-3, 3, -2]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(1)[0].tap(); interruptRotateAndReturn() }
}

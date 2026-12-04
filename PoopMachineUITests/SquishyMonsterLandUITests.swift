import XCTest

/// Native QA for `squishyMonsterLand` (developer switch only).
final class SquishyMonsterLandUITests: GameUITestCase {
    override var gameID: String { "squishyMonsterLand" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([-4, 2, -2]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(1)[0].tap(); interruptRotateAndReturn() }
}

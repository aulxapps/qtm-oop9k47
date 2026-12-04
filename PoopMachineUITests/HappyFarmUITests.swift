import XCTest

/// Native QA for `happyFarm` (developer switch only).
final class HappyFarmUITests: GameUITestCase {
    override var gameID: String { "happyFarm" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([2, -3, -1]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(2)[0].tap(); interruptRotateAndReturn() }
}

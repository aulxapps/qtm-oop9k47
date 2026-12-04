import XCTest

/// Native QA for `kineticSand` (developer switch only).
final class KineticSandUITests: GameUITestCase {
    override var gameID: String { "kineticSand" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([-3, 3, -2]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(1)[0].tap(); interruptRotateAndReturn() }
}

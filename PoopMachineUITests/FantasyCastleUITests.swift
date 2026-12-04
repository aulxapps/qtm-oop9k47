import XCTest

/// Native QA for `fantasyCastle` (developer switch only).
final class FantasyCastleUITests: GameUITestCase {
    override var gameID: String { "fantasyCastle" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([1, -2, 2]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(1)[0].tap(); interruptRotateAndReturn() }
}

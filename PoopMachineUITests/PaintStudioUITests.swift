import XCTest

/// Native QA for `paintStudio` (developer switch only).
final class PaintStudioUITests: GameUITestCase {
    override var gameID: String { "paintStudio" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([3, -4, -1]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(3)[0].tap(); interruptRotateAndReturn() }
}

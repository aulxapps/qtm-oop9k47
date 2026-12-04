import XCTest

/// Native QA for `interactiveDollhouse` (developer switch only).
final class InteractiveDollhouseUITests: GameUITestCase {
    override var gameID: String { "interactiveDollhouse" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([3, -1, -3]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(3)[0].tap(); interruptRotateAndReturn() }
}

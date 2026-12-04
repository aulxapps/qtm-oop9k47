import XCTest

/// Native QA for `bubbleUniverse` (developer switch only).
final class BubbleUniverseUITests: GameUITestCase {
    override var gameID: String { "bubbleUniverse" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([2, -4, -3]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(2)[0].tap(); interruptRotateAndReturn() }
}

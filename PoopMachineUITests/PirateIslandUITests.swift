import XCTest

/// Native QA for `pirateIsland` (developer switch only).
final class PirateIslandUITests: GameUITestCase {
    override var gameID: String { "pirateIsland" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([2, -3]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(2)[0].tap(); interruptRotateAndReturn() }
}

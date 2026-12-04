import XCTest

/// Native QA for `miniatureAirport` (developer switch only).
final class MiniatureAirportUITests: GameUITestCase {
    override var gameID: String { "miniatureAirport" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([3, -3, -2]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(3)[0].tap(); interruptRotateAndReturn() }
}

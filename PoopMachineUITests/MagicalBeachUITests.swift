import XCTest

/// Native QA for `magicalBeach` (developer switch only).
final class MagicalBeachUITests: GameUITestCase {
    override var gameID: String { "magicalBeach" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([-3, 3, -3, 1]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(1)[0].tap(); interruptRotateAndReturn() }
}

import XCTest

/// Native QA for `spaceStation` (developer switch only).
final class SpaceStationUITests: GameUITestCase {
    override var gameID: String { "spaceStation" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([2, -3, -1]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(2)[0].tap(); interruptRotateAndReturn() }
}

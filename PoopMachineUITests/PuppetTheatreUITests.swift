import XCTest

/// Native QA for `puppetTheatre` (developer switch only).
final class PuppetTheatreUITests: GameUITestCase {
    override var gameID: String { "puppetTheatre" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([2, -1, -3, -1]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(2)[0].tap(); interruptRotateAndReturn() }
}

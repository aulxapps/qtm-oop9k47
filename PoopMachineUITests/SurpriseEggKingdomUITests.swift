import XCTest

/// Native QA for `surpriseEggKingdom` (developer switch only).
final class SurpriseEggKingdomUITests: GameUITestCase {
    override var gameID: String { "surpriseEggKingdom" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([-3, -2]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(1)[0].tap(); interruptRotateAndReturn() }
}

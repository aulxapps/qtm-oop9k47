import XCTest

/// Native QA for `toyWorkshop` (developer switch only).
final class ToyWorkshopUITests: GameUITestCase {
    override var gameID: String { "toyWorkshop" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([2, -3, -2, 1]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(2)[0].tap(); interruptRotateAndReturn() }
}

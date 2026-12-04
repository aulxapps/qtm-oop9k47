import XCTest

/// Native QA for `iceCreamFactory` (developer switch only).
final class IceCreamFactoryUITests: GameUITestCase {
    override var gameID: String { "iceCreamFactory" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([-3, 3, 2, -1]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(1)[0].tap(); interruptRotateAndReturn() }
}

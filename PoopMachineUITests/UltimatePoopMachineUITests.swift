import XCTest

/// Native QA for `ultimatePoopMachine` (developer switch only).
final class UltimatePoopMachineUITests: GameUITestCase {
    override var gameID: String { "ultimatePoopMachine" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([3, -4, -1, -2]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(3)[0].tap(); interruptRotateAndReturn() }
}

import XCTest

/// Native QA for `animalSpa` (developer switch only).
final class AnimalSpaUITests: GameUITestCase {
    override var gameID: String { "animalSpa" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([-3, 2, -2, 1]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(1)[0].tap(); interruptRotateAndReturn() }
}

import XCTest

/// Native QA for `animalFashionStudio` (developer switch only).
final class AnimalFashionStudioUITests: GameUITestCase {
    override var gameID: String { "animalFashionStudio" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([3, -2, 1, -1]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(3)[0].tap(); interruptRotateAndReturn() }
}

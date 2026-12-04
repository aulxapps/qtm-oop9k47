import XCTest

/// Native QA for `animalOrchestra` (developer switch only).
final class AnimalOrchestraUITests: GameUITestCase {
    override var gameID: String { "animalOrchestra" }
    func testPlay() { snap("start"); playSteps([3, -4]); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { trayPoints(3)[0].tap(); interruptRotateAndReturn() }
}

import XCTest

/// Native QA for `animalDoctor` (developer switch only).
final class AnimalDoctorUITests: GameUITestCase {
    override var gameID: String { "animalDoctor" }
    func testPlay() { snap("start"); playSteps([1, -3, 2, -1]); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { trayPoints(1)[0].tap(); interruptRotateAndReturn() }
}

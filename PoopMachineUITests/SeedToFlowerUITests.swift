import XCTest

/// Native QA for `seedToFlower` (developer switch only).
final class SeedToFlowerUITests: GameUITestCase {
    override var gameID: String { "seedToFlower" }
    func testPlay() { snap("start"); playChoiceRounds(5, choices: 3, share: 0.5); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(3, share: 0.5)[0].tap(); interruptRotateAndReturn() }
}

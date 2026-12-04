import XCTest

/// Native QA for `numberConstruction` (developer switch only).
final class NumberConstructionUITests: GameUITestCase {
    override var gameID: String { "numberConstruction" }
    func testPlayATrip() { snap("one-block"); playChoiceRounds(5, choices: 3); snap("after-five-rounds") }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(3)[0].tap(); interruptRotateAndReturn() }
}

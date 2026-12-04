import XCTest

/// Native QA for `feelingsVillage` (developer switch only).
final class FeelingsVillageUITests: GameUITestCase {
    override var gameID: String { "feelingsVillage" }
    func testPlay() { snap("start"); playChoiceRounds(5, choices: 3, share: 0.5); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(3, share: 0.5)[0].tap(); interruptRotateAndReturn() }
}

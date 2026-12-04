import XCTest

/// Native QA for `oceanLab` (developer switch only).
final class OceanLabUITests: GameUITestCase {
    override var gameID: String { "oceanLab" }
    func testPlay() { snap("start"); playChoiceRounds(5, choices: 2, share: 0.5); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(2, share: 0.5)[0].tap(); interruptRotateAndReturn() }
}

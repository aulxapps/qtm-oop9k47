import XCTest

/// Native QA for `shadowTheatre` (developer switch only).
final class ShadowTheatreUITests: GameUITestCase {
    override var gameID: String { "shadowTheatre" }
    func testPlay() { snap("start"); playChoiceRounds(5, choices: 3, share: 0.5); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(3, share: 0.5)[0].tap(); interruptRotateAndReturn() }
}

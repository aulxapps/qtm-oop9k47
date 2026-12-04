import XCTest

/// Native QA for `oppositesAdventure` (developer switch only).
final class OppositesAdventureUITests: GameUITestCase {
    override var gameID: String { "oppositesAdventure" }
    func testPlay() { snap("start"); playChoiceRounds(5, choices: 3, share: 0.5); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(3, share: 0.5)[0].tap(); interruptRotateAndReturn() }
}

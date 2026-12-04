import XCTest

/// Native QA for `recyclingCentre` (developer switch only).
final class RecyclingCentreUITests: GameUITestCase {
    override var gameID: String { "recyclingCentre" }
    func testPlay() { snap("start"); playChoiceRounds(5, choices: 3, share: 0.5); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(3, share: 0.5)[0].tap(); interruptRotateAndReturn() }
}

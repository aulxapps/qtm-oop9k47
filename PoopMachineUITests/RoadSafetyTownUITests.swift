import XCTest

/// Native QA for `roadSafetyTown` (developer switch only).
final class RoadSafetyTownUITests: GameUITestCase {
    override var gameID: String { "roadSafetyTown" }
    func testPlay() { snap("start"); playChoiceRounds(5, choices: 2, share: 0.5); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(2, share: 0.5)[0].tap(); interruptRotateAndReturn() }
}

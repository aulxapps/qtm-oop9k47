import XCTest

/// Native QA for `weatherScientist` (developer switch only).
final class WeatherScientistUITests: GameUITestCase {
    override var gameID: String { "weatherScientist" }
    func testPlay() { snap("start"); playChoiceRounds(4, choices: 3, share: 0.5); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(3, share: 0.5)[0].tap(); interruptRotateAndReturn() }
}

import XCTest

/// Native QA for `musicalRainbow` (developer switch only).
final class MusicalRainbowUITests: GameUITestCase {
    override var gameID: String { "musicalRainbow" }
    func testPlay() { snap("start"); playChoiceRounds(5, choices: 3, share: 0.5); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(3, share: 0.5)[0].tap(); interruptRotateAndReturn() }
}

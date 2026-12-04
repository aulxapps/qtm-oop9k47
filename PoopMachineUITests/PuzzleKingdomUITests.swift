import XCTest

/// Native QA for `puzzleKingdom` (developer switch only).
final class PuzzleKingdomUITests: GameUITestCase {
    override var gameID: String { "puzzleKingdom" }
    func testPlayATrip() { snap("apple-missing-quarter"); playChoiceRounds(5, choices: 3, share: 0.55); snap("after-five-puzzles") }   // reviewer: each picture becomes whole
    func testInterruptionRotationAndReturnToLearn() { choicePoints(3, share: 0.55)[0].tap(); interruptRotateAndReturn() }
}

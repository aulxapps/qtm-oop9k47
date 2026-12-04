import XCTest

/// Native QA for `bigSmallWorld` (developer switch only): a whole trip (three rounds of two sizes, three of three).
final class BigSmallWorldUITests: GameUITestCase {
    override var gameID: String { "bigSmallWorld" }
    private var round = 0
    func testPlayAWholeTrip() {
        snap("first-round")                                       // reviewer: Panda, size cue with the large circle gold, two apples
        for r in 0..<6 { round = r; playChoiceRounds(1, choices: r < 3 ? 2 : 3, share: 0.42) }
        snap("after-six-rounds")                                  // reviewer: star under the dots, first dot white again
    }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(2, share: 0.42)[0].tap(); interruptRotateAndReturn() }
}

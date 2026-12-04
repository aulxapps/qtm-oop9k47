import XCTest

/// Native QA for `memoryMansion` (developer switch only).
final class MemoryMansionUITests: GameUITestCase {
    override var gameID: String { "memoryMansion" }
    func testPlay() { snap("start"); playChoiceRounds(5, choices: 3, share: 0.5); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(3, share: 0.5)[0].tap(); interruptRotateAndReturn() }
}

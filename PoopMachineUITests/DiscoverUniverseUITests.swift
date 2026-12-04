import XCTest

/// Native QA for `discoverUniverse` (developer switch only).
final class DiscoverUniverseUITests: GameUITestCase {
    override var gameID: String { "discoverUniverse" }
    func testPlay() { snap("start"); playChoiceRounds(5, choices: 3, share: 0.5); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(3, share: 0.5)[0].tap(); interruptRotateAndReturn() }
}

import XCTest

/// Native QA for `wildlifeDiscovery` (developer switch only).
final class WildlifeDiscoveryUITests: GameUITestCase {
    override var gameID: String { "wildlifeDiscovery" }
    func testPlay() { snap("start"); playChoiceRounds(5, choices: 3, share: 0.5); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(3, share: 0.5)[0].tap(); interruptRotateAndReturn() }
}

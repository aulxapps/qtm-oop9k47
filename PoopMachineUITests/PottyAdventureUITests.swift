import XCTest

/// Native QA for `pottyAdventure` (developer switch only).
final class PottyAdventureUITests: GameUITestCase {
    override var gameID: String { "pottyAdventure" }
    func testPlay() { snap("start"); playSteps([-1, -3, 1, -1, 2]); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { trayPoints(1)[0].tap(); interruptRotateAndReturn() }
}

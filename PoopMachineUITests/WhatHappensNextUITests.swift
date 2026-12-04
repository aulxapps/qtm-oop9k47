import XCTest

/// Native QA for `whatHappensNext` (developer switch only).
final class WhatHappensNextUITests: GameUITestCase {
    override var gameID: String { "whatHappensNext" }
    func testPlay() { snap("start"); playChoiceRounds(5, choices: 3, share: 0.5); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { choicePoints(3, share: 0.5)[0].tap(); interruptRotateAndReturn() }
}

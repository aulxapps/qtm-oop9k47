import XCTest

/// Native QA for `healthyHabits` (developer switch only).
final class HealthyHabitsUITests: GameUITestCase {
    override var gameID: String { "healthyHabits" }
    func testPlay() { snap("start"); playSteps([2, -4, 1]); snap("after") }
    func testInterruptionRotationAndReturnToLearn() { trayPoints(2)[0].tap(); interruptRotateAndReturn() }
}

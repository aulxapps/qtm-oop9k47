import XCTest

/// Native QA for `themePark` (developer switch only): the carousel, then the common checks.
final class ThemeParkUITests: GameUITestCase {
    override var gameID: String { "themePark" }
    override var world: String { "fun" }
    func testRideTheCarousel() { snap("carousel"); playSteps([3, -4]) }                   // reviewer: three toys on the ride, then the train plan
    func testInterruptionRotationAndReturnToFun() { trayPoints(3)[1].tap(); interruptRotateAndReturn() }
}

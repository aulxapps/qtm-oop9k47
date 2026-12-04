import XCTest

/// Native QA for `musicalWaterPark` (developer switch only).
final class MusicalWaterParkUITests: GameUITestCase {
    override var gameID: String { "musicalWaterPark" }
    override var world: String { "fun" }
    func testPlay() { snap("start"); playSteps([-4, 2]); snap("after") }
    func testInterruptionRotationAndReturnToFun() { trayPoints(1)[0].tap(); interruptRotateAndReturn() }
}

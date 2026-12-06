import XCTest

/// Native QA for the bespoke `ultimatePoopMachine` (developer switch). Coordinates mirror PoopMachineGame.layout:
/// screen x = 0.5 + scene x / W, screen y = 0.5 − scene y / H.
final class UltimatePoopMachineUITests: GameUITestCase {
    override var gameID: String { "ultimatePoopMachine" }
    override var world: String { "fun" }
    private func pt(_ x: CGFloat, _ y: CGFloat) -> XCUICoordinate { app.coordinate(withNormalizedOffset: CGVector(dx: 0.5 + x, dy: 0.5 - y)) }

    func testFeedCrankPlopFlush() {
        snap("start"); sleep(2)
        let f = app.windows.firstMatch.frame, W = f.width, H = f.height, side = min(W * 0.58, H * 0.42)
        let hopper = pt(0.06, (0.08 * H + 0.39 * side) / H), crank = pt(0.06 + 0.56 * side / W, (0.08 * H - 0.02 * side) / H)
        for x in [0.12, 0.21, 0.30] {                              // drag foods from the floor row into the hopper
            pt(CGFloat(x), -0.44).press(forDuration: 0.15, thenDragTo: hopper); sleep(1)
        }
        snap("fed")
        for _ in 0..<7 { crank.tap(); usleep(300_000) }            // each tap turns the crank a quarter
        sleep(1); snap("plopped")
        pt(-0.10, -0.20).press(forDuration: 0.15, thenDragTo: pt(-0.30, -0.33)); sleep(2)   // poop towards the toilet
        XCTAssertEqual(app.state, .runningForeground, "crashed during feed/crank/plop/flush")
        snap("after")
    }
    func testInterruptionRotationAndReturnToFun() { pt(0.12, -0.44).tap(); interruptRotateAndReturn() }
}

import XCTest
@testable import PoopMachine

/// `ultimatePoopMachine` (bespoke UltimatePoopMachineScene): native twin of scripts/check_ultimatePoopMachine.py.
final class PoopMachineGameTests: XCTestCase {
    func testEmptyMachineNeverPlops() {
        var s = PoopMachineGame.State()
        XCTAssertFalse(s.crank(100)); XCTAssertEqual(s.waiting, 0)
    }
    func testFeedCrankPlopFlushRound() {
        var s = PoopMachineGame.State()
        for p in 0..<PoopMachineGame.poopsPerRound {
            for _ in 0..<PoopMachineGame.capacity { XCTAssertTrue(s.feed()) }
            XCTAssertFalse(s.feed(), "a full tummy refuses more food")
            XCTAssertEqual(s.phase, .full)
            let plops = (0..<6).map { _ in s.crank(-.pi / 2) }                     // either direction counts
            XCTAssertEqual(plops.filter { $0 }.count, 1); XCTAssertTrue(plops.last!)
            XCTAssertEqual(s.phase, .hungry); XCTAssertEqual(s.waiting, 1)
            XCTAssertEqual(s.flush(), p == PoopMachineGame.poopsPerRound - 1)
        }
        XCTAssertEqual(s.rounds, 1); XCTAssertFalse(s.flush(), "nothing waiting, nothing to flush")
    }
    func testChurnProgressAndAngles() {
        var s = PoopMachineGame.State()
        XCTAssertEqual(s.churnProgress, 0)
        for _ in 0..<PoopMachineGame.capacity { _ = s.feed() }
        _ = s.crank(PoopMachineGame.churnNeeded / 2); XCTAssertEqual(s.churnProgress, 0.5, accuracy: 0.001)
        XCTAssertEqual(PoopMachineGame.angleDelta(3.0, -3.0), 2 * .pi - 6, accuracy: 1e-9, "wraps across ±π the short way")
    }
    func testLayoutFitsEveryWindow() {
        for sz in [CGSize(width: 375, height: 667), CGSize(width: 430, height: 932), CGSize(width: 1024, height: 768), CGSize(width: 1366, height: 1024), CGSize(width: 320, height: 1024)] {
            let L = PoopMachineGame.layout(sz)
            let box = CGRect(x: -sz.width / 2, y: -sz.height / 2, width: sz.width, height: sz.height)
            for p in [L.machine, L.crank, L.chute, L.toilet] + L.foodSpawn { XCTAssertTrue(box.contains(p), "\(sz): \(p) off screen") }
            XCTAssertGreaterThanOrEqual(L.crankSide, 44, "\(sz): crank too small to grab")
            XCTAssertFalse(L.hopper.contains(L.toilet), "\(sz): hopper and toilet overlap")
            XCTAssertGreaterThan(hypot(L.toilet.x - L.crank.x, L.toilet.y - L.crank.y), L.crankSide, "\(sz): toilet under the crank")
        }
    }
    /// Regression (ChatGPT source QA of fcf440c): in short landscape windows the hopper sat above the highest point a
    /// dragged food can physically reach (usable 20.25 pt at 667×375, 4.08 pt at 568×320, none at 480×300).
    func testHopperIsPhysicallyReachableInEveryWindow() {
        let sizes = [CGSize(width: 375, height: 667), CGSize(width: 430, height: 932), CGSize(width: 320, height: 568), CGSize(width: 1024, height: 1366),
                     CGSize(width: 768, height: 1024), CGSize(width: 667, height: 375), CGSize(width: 932, height: 430), CGSize(width: 568, height: 320),
                     CGSize(width: 480, height: 300), CGSize(width: 1366, height: 1024), CGSize(width: 1024, height: 768), CGSize(width: 320, height: 1024)]
        for sz in sizes {
            let L = PoopMachineGame.layout(sz)
            let reach = PoopMachineGame.hopperReach(L, sz)
            XCTAssertEqual(reach, L.hopper.height, accuracy: 0.01, "\(sz): only \(reach) of \(L.hopper.height) pt of the hopper is reachable")
            XCTAssertGreaterThanOrEqual(reach, 44, "\(sz): hopper smaller than a fingertip")
            let floor = -sz.height / 2 + PoopMachineGame.playFloorInset
            XCTAssertGreaterThanOrEqual(L.machine.y - L.machineSide / 2, floor - 0.5, "\(sz): machine sinks through the floor")
            XCTAssertGreaterThanOrEqual(L.chute.y, floor, "\(sz): chute below the floor")
            XCTAssertLessThanOrEqual(L.crank.y + L.crankSide / 2, sz.height / 2, "\(sz): crank off the top")
            for p in L.foodSpawn { XCTAssertTrue(p.y > floor && p.y < PoopMachineGame.foodCeiling(sz), "\(sz): food spawns outside the play area") }
        }
    }
    func testTallWindowsKeepTheirLayout() {
        for sz in [CGSize(width: 375, height: 667), CGSize(width: 430, height: 932), CGSize(width: 1024, height: 1366), CGSize(width: 768, height: 1024), CGSize(width: 1366, height: 1024)] {
            let L = PoopMachineGame.layout(sz)
            XCTAssertEqual(L.machine.y, sz.height * 0.08, accuracy: 0.01, "\(sz) moved")
            XCTAssertEqual(L.machineSide, min(sz.width * 0.58, sz.height * 0.42), accuracy: 0.01, "\(sz) resized")
        }
    }
}

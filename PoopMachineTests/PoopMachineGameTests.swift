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

    // MARK: Optional flagship pieces (hopper lid + chomp clip, flush handle)

    private static let allWindows = [CGSize(width: 375, height: 667), CGSize(width: 430, height: 932), CGSize(width: 320, height: 568), CGSize(width: 1024, height: 1366),
                                     CGSize(width: 768, height: 1024), CGSize(width: 667, height: 375), CGSize(width: 932, height: 430), CGSize(width: 568, height: 320),
                                     CGSize(width: 480, height: 300), CGSize(width: 1366, height: 1024), CGSize(width: 1024, height: 768), CGSize(width: 320, height: 1024),
                                     CGSize(width: 340, height: 748), CGSize(width: 700, height: 760), CGSize(width: 760, height: 700), CGSize(width: 507, height: 400)]

    func testChompClipOnlyWhenComplete() {
        XCTAssertTrue(PoopMachineGame.completeClip(8) { _ in true })
        XCTAssertFalse(PoopMachineGame.completeClip(8) { $0 != 5 }, "a gap means no clip (the procedural chomp plays)")
        XCTAssertFalse(PoopMachineGame.completeClip(8) { $0 < 7 }, "the last frame missing means no clip")
        XCTAssertFalse(PoopMachineGame.completeClip(0) { _ in true })
    }

    func testLidSitsInTheHopperAndNeverReachesTheTopBar() {
        for sz in Self.allWindows {
            let L = PoopMachineGame.layout(sz), X = PoopMachineGame.extras(L, sz)
            let k = X.lidSize.width / PoopMachineGame.lidCanvas.width
            let w = (PoopMachineGame.lidCanvas.width - 2 * PoopMachineGame.artMargin) * k, h = (PoopMachineGame.lidCanvas.height - 2 * PoopMachineGame.artMargin) * k
            XCTAssertEqual(w, L.hopper.width, accuracy: 0.01, "\(sz): lid content spans the hopper")
            XCTAssertEqual(X.lidHinge.x, L.hopper.minX, accuracy: 0.01)
            XCTAssertEqual(X.lidHinge.y + h, L.hopper.maxY, accuracy: 0.01, "\(sz): lid fills the hopper's top band, not above it")
            XCTAssertLessThanOrEqual(h, L.hopper.height + 0.01)
            let top = sz.height / 2 - PoopMachineGame.playTopInset
            let openTop = X.lidHinge.y + hypot(w, h) * sin(atan2(h, w) + X.lidOpenAngle)
            XCTAssertLessThanOrEqual(openTop, top + 0.01, "\(sz): the open lid enters the top bar")
            XCTAssertTrue((0...PoopMachineGame.lidMaxOpen).contains(X.lidOpenAngle))
            XCTAssertEqual(PoopMachineGame.hopperReach(L, sz), L.hopper.height, accuracy: 0.01, "\(sz): the lid is visual only, the drop zone is unchanged")
        }
    }

    func testFlushHandleIsReachableAndStealsNothing() {
        for sz in Self.allWindows {
            let L = PoopMachineGame.layout(sz), X = PoopMachineGame.extras(L, sz), R = X.handleHitRadius
            XCTAssertGreaterThanOrEqual(2 * R, PoopMachineGame.minTouch, "\(sz): handle target below 44 pt")
            XCTAssertTrue(X.handle.x - R >= -sz.width / 2 && X.handle.x + R <= sz.width / 2, "\(sz): handle off screen")
            XCTAssertTrue(X.handle.y + R <= sz.height / 2 - PoopMachineGame.playTopInset && X.handle.y >= -sz.height / 2 + PoopMachineGame.playFloorInset, "\(sz): handle off the play area")
            XCTAssertGreaterThan(hypot(X.handle.x - L.crank.x, X.handle.y - L.crank.y), R + L.crankSide * 0.75, "\(sz): handle overlaps the crank")
            XCTAssertFalse(L.hopper.insetBy(dx: -R, dy: -R).contains(X.handle), "\(sz): handle overlaps the hopper")
            XCTAssertGreaterThan(hypot(X.handle.x - L.chute.x, X.handle.y - L.chute.y), R + L.foodSide * 0.6, "\(sz): handle covers the chute")
            for p in L.foodSpawn { XCTAssertGreaterThan(hypot(X.handle.x - p.x, X.handle.y - p.y), R + L.foodSide * 0.6, "\(sz): handle covers a food spawn") }
        }
    }

    func testClipFrameCountsMatchTheAssetSpec() {
        XCTAssertEqual(PoopMachineGame.clipFrames["upm_machine_wobble"], 12)
        XCTAssertEqual(PoopMachineGame.clipFrames["upm_hopper_chomp"], PoopMachineGame.lidChompFrames)
        XCTAssertEqual(PoopMachineGame.clipFrames["upm_poop_plop"], 8)
        XCTAssertEqual(PoopMachineGame.clipFrames["upm_toilet_swirl"], 12)
    }

    func testThe3DBodyChangesTintEveryRound() {
        XCTAssertNil(PoopMachineGame.bodyTint(round: 0), "round 1 shows the art as delivered")
        for r in 1..<PoopMachineGame.bodyTints.count { XCTAssertNotNil(PoopMachineGame.bodyTint(round: r)) }
        XCTAssertNil(PoopMachineGame.bodyTint(round: PoopMachineGame.bodyTints.count), "the cycle repeats")
        XCTAssertNotNil(PoopMachineGame.bodyTint(round: -3), "never traps on an odd round count")
        XCTAssertTrue((0.1...0.35).contains(PoopMachineGame.bodyTintBlend), "a gentle tint, the art stays recognisable")
    }
}

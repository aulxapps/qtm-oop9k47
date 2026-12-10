import XCTest
import CoreGraphics
@testable import PoopMachine

/// ClassicArt: the 19 owner-approved plush pictures in the 10 original learning games (Engine/ClassicArt.swift;
/// scripts/check_classic_art.py). Pure rules here; the look itself is the native on-device gate.
final class ClassicArtTests: XCTestCase {
    func testExactlyTheNineteenApprovedPicturesAcrossTenGames() {
        XCTAssertEqual(ClassicArt.all.count, 10)
        let names = ClassicArt.all.values.flatMap { $0 }
        XCTAssertEqual(names.count, 19)
        XCTAssertEqual(Set(names).count, 19)
        for n in names { XCTAssertTrue(ClassicArt.isApproved(n), n) }
        XCTAssertFalse(ClassicArt.isApproved("obj_plush_penguin"))
        XCTAssertFalse(ClassicArt.isApproved("count_bead_candidate"))
    }

    func testEveryMotionCurveRestsOutsideItsMoment() {
        for t in [-1.0, 0.5, 0.6, 10] {
            XCTAssertEqual(ClassicArt.wiggle(t, degrees: 15, count: 3, duration: 0.5), 0, accuracy: 1e-9)
            XCTAssertEqual(ClassicArt.hop(t, height: 20, duration: 0.5), 0, accuracy: 1e-9)
            XCTAssertEqual(ClassicArt.pulse(t, amount: 0.06, count: 2, duration: 0.5), 1, accuracy: 1e-9)
            XCTAssertEqual(ClassicArt.squash(t, sx: 1.12, sy: 0.85, duration: 0.5), CGSize(width: 1, height: 1))
        }
    }

    func testChatGPTsLimitsAreNeverExceeded() {
        for i in 0..<500 {
            let t = Double(i) / 1000
            XCTAssertLessThanOrEqual(abs(ClassicArt.wiggle(t, degrees: 15, count: 3, duration: 0.5)), 15 * .pi / 180 + 1e-9)
            XCTAssertLessThanOrEqual(ClassicArt.hop(t, height: 8, duration: 0.5, count: 2), 8 + 1e-9)       // hiccup hops
            XCTAssertLessThanOrEqual(ClassicArt.pulse(t, amount: 0.06, count: 2, duration: 0.5), 1.06 + 1e-9) // heartbeat
            let sq = ClassicArt.squash(t, sx: 1.12, sy: 0.85, duration: 0.5)
            XCTAssertGreaterThanOrEqual(sq.height, 0.85 - 1e-9)
            XCTAssertLessThanOrEqual(sq.width, 1.12 + 1e-9)
        }
        XCTAssertGreaterThan(ClassicArt.hop(0.25, height: 18, duration: 0.45), 17)                             // trampoline
    }

    func testBuntingShowsProgressAndNeverOverflows() {
        XCTAssertEqual(ClassicArt.flagsLit(correct: -2, flags: 8), 0)
        XCTAssertEqual(ClassicArt.flagsLit(correct: 3, flags: 8), 3)
        XCTAssertEqual(ClassicArt.flagsLit(correct: 30, flags: 8), 8)
    }

    func testBeadsFitTheRodOnePerNumber() {
        let rod = CGRect(x: 10, y: 0, width: 200, height: 20)
        XCTAssertTrue(ClassicArt.beadSlots(count: 0, rod: rod).isEmpty)
        let five = ClassicArt.beadSlots(count: 5, rod: rod)
        XCTAssertEqual(five.count, 5)
        XCTAssertEqual(ClassicArt.beadSlots(count: 14, rod: rod).count, 10)
        for p in ClassicArt.beadSlots(count: 10, rod: rod) { XCTAssertTrue(rod.contains(p)) }
        XCTAssertEqual(zip(five, five.dropFirst()).allSatisfy { $0.x < $1.x }, true)
    }

    func testCalmShapesFallAtASteadyEightyPointsPerSecond() {
        XCTAssertEqual(ClassicArt.calmFall, 80)
    }

    func testChatGPTsShadows() {
        XCTAssertEqual(ClassicArt.contact, ClassicArt.Shadow(blur: 6, opacity: 0.15, offset: 3))
        XCTAssertEqual(ClassicArt.soft, ClassicArt.Shadow(blur: 5, opacity: 0.15, offset: 3))
        XCTAssertEqual(ClassicArt.cloudShadow, ClassicArt.Shadow(blur: 8, opacity: 0.12, offset: 4))
    }
}

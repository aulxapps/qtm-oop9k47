import XCTest
import CoreGraphics
@testable import PoopMachine

/// Phase 5 of the ChatGPT review: the last 32 games' reactions (Logic/Phase5Polish.swift; scripts/check_phase5_polish.py).
final class Phase5PolishTests: XCTestCase {
    func testThirtyTwoGamesEachWithAReaction() {
        XCTAssertEqual(Phase5Polish.reactions.count, 32)
        for id in ["numberIsland", "memoryMansion", "pirateIsland", "musicalWaterPark", "bath", "monster"] {
            XCTAssertNotNil(Phase5Polish.reactions[id], id)
        }
    }

    func testEveryReactionRestsAndStaysWithinChatGPTsNumbers() {
        for (id, r) in Phase5Polish.reactions {
            for t in [-1.0, r.duration, r.duration + 1] {
                let q = Phase5Polish.pose(r, at: t)
                XCTAssertEqual(q.dx, 0, id); XCTAssertEqual(q.dy, 0, id); XCTAssertEqual(q.rot, 0, id)
                XCTAssertEqual(q.sx, 1, id); XCTAssertEqual(q.sy, 1, id)
            }
            var t = 0.0
            while t < r.duration {
                let q = Phase5Polish.pose(r, at: t)
                XCTAssertLessThanOrEqual(abs(q.rot), r.tilt * .pi / 180 + 1e-9, id)
                XCTAssertLessThanOrEqual(q.dy, r.hop + 1e-9, id)
                XCTAssertGreaterThanOrEqual(q.dy, -r.sink - 1e-9, id)
                XCTAssertLessThanOrEqual(abs(q.dx), r.shakeX + 1e-9, id)
                t += 0.005
            }
        }
    }

    func testCalmOnlyFadesAHighlightInAndOut() {
        let r = Phase5Polish.reactions["pirateIsland"]!
        XCTAssertEqual(Phase5Polish.calmGlow(r, at: -0.1), 0)
        XCTAssertEqual(Phase5Polish.calmGlow(r, at: r.calmFade), 1, accuracy: 1e-9)
        XCTAssertEqual(Phase5Polish.calmGlow(r, at: r.calmFade * 2), 0)
    }

    func testEffectsGateAllowsFourASecondAndThreeAtOnce() {
        var g = Phase5Polish.EffectGate()
        let allowed = stride(from: 0.0, to: 2.0, by: 0.05).filter { g.allow(at: $0, length: 0.4) }
        for start in stride(from: 0.0, to: 1.0, by: 0.1) {
            XCTAssertLessThanOrEqual(allowed.filter { $0 >= start && $0 < start + 1 }.count, 4)
        }
        var h = Phase5Polish.EffectGate()
        XCTAssertTrue(h.allow(at: 0, length: 5)); XCTAssertTrue(h.allow(at: 1.1, length: 5)); XCTAssertTrue(h.allow(at: 2.2, length: 5))
        XCTAssertFalse(h.allow(at: 3.3, length: 5), "three still playing: the fourth is dropped, not queued")
    }

    func testBeachSinksBeforeItPopsUp() {
        let r = Phase5Polish.reactions["magicalBeach"]!
        XCTAssertLessThan(Phase5Polish.pose(r, at: r.duration * 0.12).dy, 0)
        XCTAssertGreaterThan(Phase5Polish.pose(r, at: r.duration * 0.6).dy, 0)
    }

    func testOopsyCompanionUsesThePosesAtMostOnceEveryEightSecondsForUpTo800ms() {
        XCTAssertEqual(MascotState.poses.count, 8)
        XCTAssertEqual(MascotState.clap.pose, "oopsy_pose_claps")
        XCTAssertEqual(MascotState.encourage.pose, "oopsy_pose_big_hug")
        XCTAssertNil(MascotState.idle.pose)
        XCTAssertFalse(MascotCompanion.allows(now: 10, last: 5))
        XCTAssertTrue(MascotCompanion.allows(now: 13, last: 5))
        for s in MascotState.allCases where s != .idle { XCTAssertLessThanOrEqual(MascotCompanion.showFor(s), 0.8) }
    }
}

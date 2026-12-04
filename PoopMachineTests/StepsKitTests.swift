import XCTest
@testable import PoopMachine

/// Shared "make it / care for it" kit (StepsGame, StepsLayout): native twin of scripts/check_steps_kit.py, plus the
/// helper every steps game uses to prove its own plans are playable.
enum StepsProof {
    /// Plays every plan twice round: each thing counts once, other things and extra presses are ignored, mashing waits.
    static func play(_ plans: [[MakeStep]], file: StaticString = #filePath, line: UInt = #line) {
        var g = StepsGame(plans: plans); var now = 0.0
        for r in 0..<(plans.count * 2) {
            let plan = g.plan
            XCTAssertEqual(Set(plan.map(\.id)).count, plan.count, file: file, line: line)
            for (k, s) in plan.enumerated() {
                XCTAssertEqual(g.current, s, file: file, line: line); XCTAssertFalse(g.next(at: now + 99), file: file, line: line)
                let want: StepsGame.Result = k == plan.count - 1 ? .allDone : .stepDone
                switch s.kind {
                case .carry(let items):
                    XCTAssertTrue((1...3).contains(items.count), file: file, line: line)
                    XCTAssertEqual(g.tap(at: now), .ignored, file: file, line: line); XCTAssertEqual(g.carry("nothing", at: now), .ignored, file: file, line: line)
                    for (j, item) in items.reversed().enumerated() {
                        XCTAssertEqual(g.carry(item, at: now), j == items.count - 1 ? want : .more, file: file, line: line)
                        if j < items.count - 1 { XCTAssertEqual(g.carry(item, at: now), .ignored, file: file, line: line) }
                    }
                case .tap(let times):
                    for j in 0..<times {
                        XCTAssertEqual(g.tap(at: now), j == times - 1 ? want : .more, file: file, line: line)
                        if j < times - 1 { XCTAssertEqual(g.tap(at: now + StepsGame.reactionPause / 2), .ignored, file: file, line: line) }
                        now += StepsGame.reactionPause
                    }
                }
            }
            XCTAssertTrue(g.finished, file: file, line: line); XCTAssertNil(g.current, file: file, line: line)
            XCTAssertFalse(g.next(at: g.readyAt - 0.05), file: file, line: line); now = max(now, g.readyAt)
            XCTAssertTrue(g.next(at: now), file: file, line: line); XCTAssertEqual(g.round, r + 1, file: file, line: line)
        }
    }
}

final class StepsKitTests: XCTestCase {
    func testRulesAndPlaced() {
        let plans: [[MakeStep]] = [[.carry("a", ["x", "y", "z"]), .tap("b", 3), .carry("c", ["w"])], [.tap("d", 1), .carry("e", ["p", "q"])]]
        StepsProof.play(plans)
        var g = StepsGame(plans: plans)
        g.carry("y", at: 0); XCTAssertEqual(g.placed, ["y"]); XCTAssertEqual(g.remaining, ["x", "z"])
        g.carry("x", at: 0); g.carry("z", at: 0); XCTAssertEqual(g.placed, ["x", "y", "z"]); XCTAssertEqual(g.completed, ["a"])
    }
    func testLayout() {
        let shapes: [(CGFloat, CGFloat, StageFrame.Insets)] = [
            (320, 568, .init(top: 20, bottom: 0, left: 0, right: 0)), (393, 852, .init(top: 59, bottom: 34, left: 0, right: 0)),
            (852, 393, .init(top: 0, bottom: 21, left: 59, right: 59)), (1366, 1024, .init(top: 24, bottom: 20, left: 0, right: 0)), (320, 1024, .init(top: 24, bottom: 20, left: 0, right: 0)),
        ]
        for (w, h, ins) in shapes {
            let L = StepsLayout.compute(width: w, height: h, insets: ins), safe = L.frame.safe.insetBy(dx: -0.5, dy: -0.5)
            XCTAssertGreaterThanOrEqual(L.itemSize, 72); XCTAssertGreaterThanOrEqual(L.actionRadius * 2, 72); XCTAssertGreaterThanOrEqual(L.hero.height, 120)
            XCTAssertTrue(safe.contains(L.hero)); XCTAssertTrue(safe.contains(L.tray)); XCTAssertFalse(L.hero.intersects(L.tray)); XCTAssertFalse(L.hero.intersects(L.frame.backButton))
            for n in 1...3 { XCTAssertEqual(L.places(n).count, n); for p in L.places(n) { XCTAssertTrue(L.tray.contains(p)) } }
        }
    }
}

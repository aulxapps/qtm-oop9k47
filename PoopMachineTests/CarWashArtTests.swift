import XCTest
@testable import PoopMachine

/// Twin of scripts/check_carwash_mud_brush.py for the pure rules in CarWashArt (complete-only sets, Reduce Motion,
/// follower size, mud stages, splat placement).
final class CarWashArtTests: XCTestCase {
    func testSetsAreAllOrNothing() {
        let all = Set([CarWashArt.rollerStill] + CarWashArt.rollerSpin + CarWashArt.mudStages)
        XCTAssertEqual(CarWashArt.complete(CarWashArt.rollerSpin, load: { all.contains($0) ? $0 : nil })?.count, 8)
        for missing in all {
            let have = all.subtracting([missing])
            let roller = CarWashArt.complete([CarWashArt.rollerStill] + CarWashArt.rollerSpin, load: { have.contains($0) ? $0 : nil })
            let mud = CarWashArt.complete(CarWashArt.mudStages, load: { have.contains($0) ? $0 : nil })
            XCTAssertEqual(roller == nil, CarWashArt.rollerStill == missing || CarWashArt.rollerSpin.contains(missing), missing)
            XCTAssertEqual(mud == nil, CarWashArt.mudStages.contains(missing), missing)
        }
    }

    func testReduceMotionKeepsTheRollerStill() {
        var seen = Set<Int>()
        for k in 0..<240 {
            let t = Double(k) / 120
            XCTAssertNil(CarWashArt.spinFrame(time: t, scrubbing: true, calm: true))
            XCTAssertNil(CarWashArt.spinFrame(time: t, scrubbing: false, calm: false))
            if let f = CarWashArt.spinFrame(time: t, scrubbing: true, calm: false) { seen.insert(f) }
        }
        XCTAssertEqual(seen, Set(0..<8))
    }

    func testFollowerKeepsShapeAndStaysTouchSized() {
        for (w, h) in [(320.0, 568.0), (375.0, 667.0), (667.0, 375.0), (1024.0, 1366.0), (1366.0, 1024.0), (507.0, 1024.0)] {
            let s = CarWashArt.followerSize(width: CGFloat(w), height: CGFloat(h))
            XCTAssertGreaterThanOrEqual(s.width, 44)
            XCTAssertLessThanOrEqual(s.width, CGFloat(w) / 2); XCTAssertLessThanOrEqual(s.height, CGFloat(h) / 2)
            XCTAssertEqual(s.width / s.height, 512.0 / 768.0, accuracy: 1e-9)
        }
    }

    func testMudStagesOnlyGetLighter() {
        var order: [Int?] = []
        for k in 0...1000 {
            let s = CarWashArt.mudStage(1 - Float(k) / 1000)
            if order.last.map({ $0 != s }) ?? true { order.append(s) }
        }
        XCTAssertEqual(order, [0, 1, 2, nil])
    }

    func testSplatsSitOnBodyworkAndApart() {
        let cols = 96, rows = 53
        var solid = Array(repeating: true, count: cols * rows)
        for r in 0..<rows { for c in 0..<cols where c < 20 || r > 45 { solid[r * cols + c] = false } }   // a notch of non-body
        var s = CarWashSurface(cols: cols, rows: rows, solid: solid); s.makeMuddy(seed: 17)
        let spots = CarWashArt.decalSpots(mud: s.mud, solid: s.solid, cols: cols, rows: rows)
        XCTAssertFalse(spots.isEmpty); XCTAssertLessThanOrEqual(spots.count, 5)
        for (i, p) in spots.enumerated() {
            XCTAssertTrue(solid[p.r * cols + p.c])
            XCTAssertGreaterThanOrEqual(CarWashArt.coverage(solid: solid, cols: cols, rows: rows, c: p.c, r: p.r, half: 9), 0.6)
            for q in spots[..<i] { XCTAssertGreaterThanOrEqual(max(abs(q.c - p.c), abs(q.r - p.r)), 14) }
        }
        XCTAssertEqual(spots.map { [$0.c, $0.r] }, CarWashArt.decalSpots(mud: s.mud, solid: s.solid, cols: cols, rows: rows).map { [$0.c, $0.r] })
    }
}

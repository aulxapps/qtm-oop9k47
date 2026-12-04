import XCTest
@testable import PoopMachine

/// `myLittleDragon` (MyLittleDragonScene): native twin of scripts/check_dragon.py.
final class DragonCareTests: XCTestCase {
    func testThreeDaysOfCare() {
        var c = DragonCare(); var now = 0.0
        for day in 0..<3 {
            XCTAssertEqual(Set(DragonCare.order(day: day)), Set(DragonCare.Care.allCases))
            XCTAssertEqual(Array(DragonCare.order(day: day).suffix(2)), [.tidy, .rest])
            for (step, wish) in DragonCare.order(day: day).enumerated() {
                XCTAssertEqual(c.wish, wish); XCTAssertEqual(c.step, step); XCTAssertEqual(c.mode, .idle)
                for other in DragonCare.Care.allCases where other != wish { XCTAssertEqual(c.start(other, at: now), .notNow) }
                XCTAssertEqual(c.feed("apple", at: now), .ignored); XCTAssertEqual(c.play(at: now), .ignored); XCTAssertEqual(c.tidy("ball"), .ignored)
                XCTAssertEqual(c.start(wish, at: now), .started); XCTAssertEqual(c.start(wish, at: now), .busy)
                switch wish {
                case .feed:
                    for (k, f) in DragonCare.foods.enumerated() {
                        XCTAssertEqual(c.feed(f, at: now), k == 2 ? .finished : .more)
                        if k < 2 { XCTAssertEqual(c.feed(DragonCare.foods[k + 1], at: now + DragonCare.reactionPause / 2), .ignored, "mashing") }
                        now += DragonCare.reactionPause
                    }
                case .play:
                    for k in 0..<DragonCare.playsToHappy {
                        XCTAssertEqual(c.play(at: now), k == DragonCare.playsToHappy - 1 ? .finished : .more)
                        if k < DragonCare.playsToHappy - 1 { XCTAssertEqual(c.play(at: now + 0.1), .ignored) }
                        now += DragonCare.reactionPause
                    }
                case .tidy:
                    XCTAssertEqual(c.remaining, DragonCare.toys)
                    for (k, toy) in DragonCare.toys.reversed().enumerated() {
                        XCTAssertEqual(c.tidy("apple"), .ignored)
                        XCTAssertEqual(c.tidy(toy), k == 2 ? .finished : .more); XCTAssertEqual(c.tidy(toy), .ignored)
                    }
                case .rest:
                    XCTAssertFalse(c.wake(at: now + DragonCare.restTime - 0.05)); XCTAssertEqual(c.start(.feed, at: now), .busy)
                    now += DragonCare.restTime
                    XCTAssertTrue(c.wake(at: now)); XCTAssertFalse(c.wake(at: now))
                }
            }
            XCTAssertEqual(c.day, day + 1); XCTAssertEqual(c.daysDone, day + 1); XCTAssertEqual(c.step, 0)
        }
    }

    func testLayoutInPhoneTabletAndNarrowWindows() {
        let shapes: [(CGFloat, CGFloat, DragonLayout.Insets)] = [
            (320, 568, .init(top: 20, bottom: 0, left: 0, right: 0)), (393, 852, .init(top: 59, bottom: 34, left: 0, right: 0)),
            (852, 393, .init(top: 0, bottom: 21, left: 59, right: 59)), (1024, 1366, .init(top: 24, bottom: 20, left: 0, right: 0)),
            (1366, 1024, .init(top: 24, bottom: 20, left: 0, right: 0)), (320, 1024, .init(top: 24, bottom: 20, left: 0, right: 0)),
        ]
        for (w, h, ins) in shapes {
            let L = DragonLayout.compute(width: w, height: h, insets: ins), tag = "\(w)×\(h)"
            let safe = CGRect(x: -w / 2 + ins.left, y: -h / 2 + ins.bottom, width: w - ins.left - ins.right, height: h - ins.top - ins.bottom).insetBy(dx: -0.5, dy: -0.5)
            XCTAssertGreaterThanOrEqual(L.buttonRadius * 2, 72, tag); XCTAssertGreaterThanOrEqual(L.itemSize, 72, tag); XCTAssertGreaterThanOrEqual(L.dragonHeight, 110, tag)
            var rects = L.buttons.map { CGRect(x: $0.x - L.buttonRadius, y: $0.y - L.buttonRadius, width: L.buttonRadius * 2, height: L.buttonRadius * 2) }
            rects += L.spots.map { CGRect(x: $0.x - L.itemSize / 2, y: $0.y - L.itemSize / 2, width: L.itemSize, height: L.itemSize) }
            rects += [L.mouth, L.box]
            for (i, r) in rects.enumerated() {
                XCTAssertTrue(safe.contains(r), "\(tag) part \(i)"); XCTAssertFalse(r.intersects(L.backButton), tag)
                for q in rects[..<i] { XCTAssertFalse(r.intersects(q), "\(tag) parts overlap") }
            }
            for (k, p) in L.buttons.enumerated() { XCTAssertEqual(L.button(at: p), k) }
        }
    }
}

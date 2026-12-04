import XCTest
@testable import PoopMachine

/// `patternRailway` (PatternRailwayScene): native twin of scripts/check_pattern.py.
final class PatternGameTests: XCTestCase {
    func testEveryTrainFollowsItsRuleWithOneAnswerAmongThreeChoices() {
        for trip in 0..<40 {
            for i in 0..<PatternGame.trainsPerTrip {
                let tr = PatternGame.train(trip: trip, index: i)
                XCTAssertEqual(tr, PatternGame.train(trip: trip, index: i))
                XCTAssertEqual(tr.shown.count, 4); XCTAssertEqual(Set(tr.choices).count, 3); XCTAssertTrue(tr.choices.contains(tr.answer))
                var kinds: [Int: String] = [:]
                for (k, w) in zip(PatternGame.rules[i], tr.shown + [tr.answer]) {
                    if let known = kinds[k] { XCTAssertEqual(known, w) } else { kinds[k] = w }
                }
                XCTAssertEqual(Set(kinds.values).count, kinds.count)
                XCTAssertTrue(tr.shown.contains(tr.answer), "the answer must already be on the train")
            }
        }
        XCTAssertNotEqual((0..<5).map { PatternGame.train(trip: 0, index: $0) }, (0..<5).map { PatternGame.train(trip: 1, index: $0) })
    }

    func testPacingHintAndRepeatPlay() {
        var g = PatternGame(); var now = 0.0
        for trip in 0..<3 {
            for i in 0..<PatternGame.trainsPerTrip {
                let tr = g.train, wrongs = tr.choices.filter { $0 != tr.answer }
                XCTAssertEqual(g.advance(at: now), .wait)
                XCTAssertEqual(g.choose("banana", at: now), .ignored)
                XCTAssertEqual(g.choose(wrongs[0], at: now), .tryAgain(hint: false))
                XCTAssertEqual(g.choose(tr.answer, at: now + PatternGame.wrongPause / 2), .ignored, "mashing must not get through")
                now += PatternGame.wrongPause
                XCTAssertEqual(g.choose(wrongs[1], at: now), .tryAgain(hint: true)); XCTAssertTrue(g.showHint)
                now += PatternGame.wrongPause
                XCTAssertEqual(g.choose(tr.answer, at: now), .correct); XCTAssertFalse(g.showHint)
                XCTAssertEqual(g.choose(tr.answer, at: now + 5), .ignored)
                XCTAssertEqual(g.advance(at: now + PatternGame.correctPause - 0.05), .wait)
                now += PatternGame.correctPause
                XCTAssertEqual(g.advance(at: now), i == PatternGame.trainsPerTrip - 1 ? .tripDone : .nextTrain)
                XCTAssertEqual(g.wrong, 0); XCTAssertFalse(g.solved)
            }
            XCTAssertEqual(g.index, 0); XCTAssertEqual(g.trip, trip + 1); XCTAssertEqual(g.tripsDone, trip + 1)
        }
    }

    func testLayoutInPhoneTabletAndNarrowWindows() {
        let shapes: [(CGFloat, CGFloat, PatternLayout.Insets)] = [
            (320, 568, .init(top: 20, bottom: 0, left: 0, right: 0)), (393, 852, .init(top: 59, bottom: 34, left: 0, right: 0)),
            (852, 393, .init(top: 0, bottom: 21, left: 59, right: 59)), (1024, 1366, .init(top: 24, bottom: 20, left: 0, right: 0)),
            (1366, 1024, .init(top: 24, bottom: 20, left: 0, right: 0)), (320, 1024, .init(top: 24, bottom: 20, left: 0, right: 0)),
        ]
        for (w, h, ins) in shapes {
            let L = PatternLayout.compute(width: w, height: h, insets: ins)
            let safe = CGRect(x: -w / 2 + ins.left, y: -h / 2 + ins.bottom, width: w - ins.left - ins.right, height: h - ins.top - ins.bottom)
            XCTAssertGreaterThanOrEqual(L.choiceSize, 76, "\(w)×\(h)")
            XCTAssertGreaterThanOrEqual(L.engine.x - L.unit / 2, safe.minX - 0.5); XCTAssertLessThanOrEqual(L.wagons[4].x + L.unit / 2, safe.maxX + 0.5)
            XCTAssertLessThanOrEqual(L.wagons[0].y + L.unit * 0.75, L.backButton.minY, "the load must stay below the header")
            for (k, p) in L.choices.enumerated() {
                let r = CGRect(x: p.x - L.choiceSize / 2, y: p.y - L.choiceSize / 2, width: L.choiceSize, height: L.choiceSize)
                XCTAssertTrue(safe.insetBy(dx: -0.5, dy: -0.5).contains(r)); XCTAssertFalse(r.intersects(L.slot))
                XCTAssertLessThan(r.maxY, L.wagons[0].y - L.unit / 2); XCTAssertEqual(L.choiceIndex(at: p), k)
            }
            XCTAssertTrue(L.slot.contains(L.wagons[4]))
        }
    }
}

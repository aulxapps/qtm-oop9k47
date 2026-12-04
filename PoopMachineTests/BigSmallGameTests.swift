import XCTest
@testable import PoopMachine

/// `bigSmallWorld` (BigSmallWorldScene) and the shared choice kit: native twin of check_bigsmall.py / check_choice_kit.py.
final class BigSmallGameTests: XCTestCase {
    func testEveryRoundAsksForASizeThatIsThere() {
        for trip in 0..<60 {
            for i in BigSmallGame.rounds.indices {
                let s = BigSmallGame.scene(trip: trip, index: i), r = BigSmallGame.rounds[i]
                XCTAssertEqual(s.ranks.sorted(), Array(0..<r.count)); XCTAssertEqual(s, BigSmallGame.scene(trip: trip, index: i))
                XCTAssertEqual(s.ranks[s.answer], (r.ask == .big || r.ask == .biggest) ? 0 : r.count - 1)
                if i > 0 { XCTAssertNotEqual(BigSmallGame.scene(trip: trip, index: i - 1).thing, s.thing) }
                for rank in 1..<r.count { XCTAssertLessThanOrEqual(BigSmallGame.scale(count: r.count, rank: rank) / BigSmallGame.scale(count: r.count, rank: rank - 1), 0.78) }
            }
        }
        var g = BigSmallGame()
        for k in 1...12 { XCTAssertEqual(g.advance(), k % 6 == 0) }
        XCTAssertEqual(g.trip, 2); XCTAssertEqual(g.index, 0); XCTAssertEqual(g.tripsDone, 2)
    }

    func testSharedPacing() {
        var p = ChoicePacing()
        XCTAssertFalse(p.next(at: 99))
        XCTAssertEqual(p.choose(isRight: false, at: 0), .tryAgain(hint: false))
        XCTAssertEqual(p.choose(isRight: true, at: ChoicePacing.wrongPause / 2), .ignored, "mashing must not get through")
        XCTAssertEqual(p.choose(isRight: false, at: 1), .tryAgain(hint: true)); XCTAssertTrue(p.showHint)
        XCTAssertEqual(p.choose(isRight: true, at: 2), .correct); XCTAssertEqual(p.choose(isRight: true, at: 9), .ignored)
        XCTAssertFalse(p.next(at: 2 + ChoicePacing.correctPause - 0.05)); XCTAssertTrue(p.next(at: 2 + ChoicePacing.correctPause))
        XCTAssertEqual(p.wrong, 0); XCTAssertFalse(p.solved)
    }

    func testSharedChoiceLayout() {
        let shapes: [(CGFloat, CGFloat, StageFrame.Insets)] = [
            (320, 568, .init(top: 20, bottom: 0, left: 0, right: 0)), (393, 852, .init(top: 59, bottom: 34, left: 0, right: 0)),
            (852, 393, .init(top: 0, bottom: 21, left: 59, right: 59)), (1024, 1366, .init(top: 24, bottom: 20, left: 0, right: 0)),
            (1366, 1024, .init(top: 24, bottom: 20, left: 0, right: 0)), (320, 1024, .init(top: 24, bottom: 20, left: 0, right: 0)),
        ]
        for (w, h, ins) in shapes {
            for n in 2...6 {
                let L = ChoiceLayout.compute(width: w, height: h, insets: ins, count: n), tag = "\(w)×\(h), \(n) choices"
                XCTAssertGreaterThanOrEqual(L.choiceSize, 72, tag)
                var rects = L.choices.map { CGRect(x: $0.x - L.choiceSize / 2, y: $0.y - L.choiceSize / 2, width: L.choiceSize, height: L.choiceSize) }
                rects.append(L.prompt)
                for (i, r) in rects.enumerated() {
                    XCTAssertTrue(L.frame.safe.insetBy(dx: -0.5, dy: -0.5).contains(r), tag); XCTAssertFalse(r.intersects(L.frame.backButton), tag)
                    for q in rects[..<i] { XCTAssertFalse(r.intersects(q), tag) }
                }
                for (k, p) in L.choices.enumerated() { XCTAssertEqual(L.choiceIndex(at: p), k, tag) }
            }
        }
    }
}

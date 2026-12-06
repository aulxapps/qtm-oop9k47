import XCTest
@testable import PoopMachine

/// Counting Fun premium rebuild (`counting`): native twin of scripts/check_counting.py.
final class CountingAdventureTests: XCTestCase {
    func testOneToOneNeverDoubleCounts() {
        for t in 1...10 {
            var r = CountingAdventure.Round(target: t)
            for (k, id) in (0..<t).reversed().enumerated() { XCTAssertEqual(r.count(id), k + 1) }
            XCTAssertTrue(r.isComplete)
            XCTAssertNil(r.count(0), "an object in the basket is never counted twice")
            XCTAssertNil(r.count(t), "no object outside the round")
            XCTAssertEqual(r.spokenCount, Array(CountingAdventure.words[1...t]))
            r.reset(); XCTAssertEqual(r.count, 0); XCTAssertEqual(r.spokenCount, [])
        }
        var r = CountingAdventure.Round(target: 3)
        XCTAssertEqual(r.count(1), 1); XCTAssertNil(r.count(1), "tapping the same object again does nothing")
    }
    func testNumbersAreTheRecordedWords() {
        let m = VoiceLibrary.load(Bundle.main)
        for (n, w) in CountingAdventure.words.enumerated() { XCTAssertEqual(m["teach.number.\(n)"]?.text, w) }
    }
    func testAmountsGrowAndCycle() {
        XCTAssertLessThanOrEqual(CountingAdventure.target(round: 0), 3)
        XCTAssertEqual(CountingAdventure.targets.max(), 10)
        XCTAssertEqual(CountingAdventure.target(round: CountingAdventure.targets.count), CountingAdventure.target(round: 0))
    }
    func testLayoutInEveryWindowShape() {
        let sizes = [CGSize(width: 320, height: 568), CGSize(width: 375, height: 667), CGSize(width: 430, height: 932), CGSize(width: 667, height: 375),
                     CGSize(width: 568, height: 320), CGSize(width: 932, height: 430), CGSize(width: 480, height: 300), CGSize(width: 768, height: 1024),
                     CGSize(width: 1024, height: 1366), CGSize(width: 1024, height: 768), CGSize(width: 1366, height: 1024), CGSize(width: 320, height: 1024),
                     CGSize(width: 540, height: 720), CGSize(width: 600, height: 900), CGSize(width: 700, height: 500)]
        for sz in sizes {
            for n in 1...10 {
                let L = CountingAdventure.layout(sz, items: n)
                XCTAssertEqual(L.spots.count, n)
                XCTAssertGreaterThanOrEqual(L.itemSide, 44, "\(sz) n=\(n): too small to touch")
                XCTAssertGreaterThanOrEqual(L.basket.minY, -sz.height / 2 + 20, "\(sz): basket below the floor")
                for b in [L.resetButton, L.repeatButton] {
                    XCTAssertLessThanOrEqual(abs(b.x) + L.buttonSide / 2, sz.width / 2, "\(sz): button off screen")
                    XCTAssertFalse(L.basket.insetBy(dx: -L.buttonSide / 2, dy: -L.buttonSide / 2).contains(b), "\(sz): button on the basket")
                }
                for p in L.spots { XCTAssertGreaterThanOrEqual(p.y - L.basket.maxY, L.itemSide / 2 - 1, "\(sz) n=\(n): object on the basket") }
                for i in 0..<L.spots.count { for j in (i + 1)..<L.spots.count {
                    XCTAssertGreaterThanOrEqual(hypot(L.spots[i].x - L.spots[j].x, L.spots[i].y - L.spots[j].y), L.itemSide * 0.85, "\(sz) n=\(n): objects overlap")
                } }
                for s in L.slots { XCTAssertTrue(L.basket.insetBy(dx: -0.5, dy: -0.5).contains(s), "\(sz): slot outside the basket") }
            }
        }
    }
    func testReversibleAndClassicKept() {
        XCTAssertTrue(CountingAdventure.replacesClassic)
        XCTAssertEqual(GameCatalog.entry(id: "counting")?.world, .learn)
        XCTAssertTrue(ReleaseScope.contains("counting"))
    }
}

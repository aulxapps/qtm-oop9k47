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
    /// Safe-area prototype: the number (label or 1.4 x tile, popped 1.25 x) stays below the status bar / Dynamic Island
    /// and above the waiting objects, clear of the 72 pt back button, in phone, tablet, Split View and (estimated) Duo
    /// windows. Twin of the SAFE table in scripts/check_counting.py.
    func testNumberClearsTheSafeTopTheBackButtonAndTheObjects() {
        let windows: [(CGFloat, CGFloat, CGFloat)] = [(320, 568, 20), (375, 667, 20), (393, 852, 59), (440, 956, 62), (852, 393, 0), (667, 375, 0),
                                                      (744, 1133, 24), (1032, 1376, 24), (1376, 1032, 24), (320, 1032, 24), (507, 1032, 24),
                                                      (340, 740, 44), (820, 900, 32), (900, 820, 24), (480, 300, 0)]
        for (w, h, safe) in windows {
            for n in 1...10 {
                let L = CountingAdventure.layout(CGSize(width: w, height: h), items: n, safeTop: safe)
                let fs = L.numberFont
                let halfH = fs * CountingAdventure.numberVisible * CountingAdventure.numberPop / 2, halfW = fs * 1.25 * CountingAdventure.numberPop / 2
                XCTAssertLessThanOrEqual(L.number.y + halfH, h / 2 - safe + 0.01, "\(w)x\(h) safe \(safe): number under the status bar")
                XCTAssertGreaterThanOrEqual(fs, CountingAdventure.minNumberFont, "\(w)x\(h): number too small")
                XCTAssertLessThanOrEqual(halfW, w / 2 - 8, "\(w)x\(h): number wider than the window")
                let objectsTop = L.spots.map { $0.y + L.itemSide / 2 }.max() ?? -h
                XCTAssertLessThanOrEqual(objectsTop, L.number.y - halfH - 4, "\(w)x\(h) n=\(n): objects reach the number")
                XCTAssertGreaterThanOrEqual(L.itemSide, 44, "\(w)x\(h) n=\(n): objects too small to touch")
                let backRight = -w / 2 + 14 + 72, backBottom = h / 2 - safe - 10 - 72
                XCTAssertTrue(L.number.x - halfW >= backRight + 4 || L.number.y + halfH <= backBottom, "\(w)x\(h): number under the back button")
            }
        }
        // no safe inset given: the layout still works (defaults to the window top)
        let plain = CountingAdventure.layout(CGSize(width: 393, height: 852), items: 10)
        XCTAssertLessThanOrEqual(plain.number.y + plain.numberFont * CountingAdventure.numberPop / 2, 852 / 2)
    }

    func testReversibleAndClassicKept() {
        XCTAssertTrue(CountingAdventure.replacesClassic)
        XCTAssertEqual(GameCatalog.entry(id: "counting")?.world, .learn)
        XCTAssertTrue(ReleaseScope.contains("counting"))
    }
}

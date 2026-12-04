import XCTest
@testable import PoopMachine

/// `littleSupermarket` (LittleSupermarketScene): native twin of scripts/check_supermarket.py.
final class SupermarketGameTests: XCTestCase {
    func testFullLoopForEveryList() {
        var g = SupermarketGame()
        for i in SupermarketGame.lists.indices {
            XCTAssertTrue(g.choose(i)); XCTAssertFalse(g.choose(i))
            let wanted = SupermarketGame.lists[i].items, extras = g.shelf.filter { !wanted.contains($0) }
            XCTAssertEqual(g.shelf.count, 6); XCTAssertEqual(Set(g.shelf).count, 6); XCTAssertEqual(extras.count, 2)
            XCTAssertFalse(g.startTill()); XCTAssertNil(g.scanNext())
            for e in extras { XCTAssertEqual(g.drop(e), .notOnList) }
            for w in wanted.reversed() { XCTAssertEqual(g.drop(w), .added); XCTAssertNotEqual(g.drop(w), .added) }
            XCTAssertEqual(g.stage, .till); XCTAssertTrue(g.stillNeeded.isEmpty); XCTAssertEqual(g.drop(extras[0]), .ignored)
            XCTAssertTrue(g.startTill()); XCTAssertFalse(g.startTill())
            var scanned: [String] = []; while let w = g.scanNext() { scanned.append(w) }
            XCTAssertEqual(scanned, wanted.reversed()); XCTAssertTrue(g.allScanned)
            g.finish(); XCTAssertEqual(g.stage, .choose); XCTAssertEqual(g.trips, i + 1); XCTAssertNil(g.list)
        }
    }

    func testFinishNeedsEverythingScannedAndStartAgainKeepsTrips() {
        var g = SupermarketGame(); g.choose(1); g.drop("bread")
        g.finish(); XCTAssertEqual(g.stage, .shop); XCTAssertEqual(g.basket, ["bread"])
        g.startAgain(); XCTAssertEqual(g.stage, .choose); XCTAssertTrue(g.basket.isEmpty); XCTAssertEqual(g.trips, 0)
    }

    func testManifestMatchesTheGame() {
        var need: Set<String> = ["cover_littleSupermarket", "market_bg", "market_basket", "market_till"]
        for l in SupermarketGame.lists { l.items.forEach { need.insert(PlayObject.slug($0)); XCTAssertNotNil(SupermarketGame.standIns[$0], $0) } }
        XCTAssertEqual(Set(AssetManifest.required["littleSupermarket"] ?? []), need)
    }

    func testLayoutPortraitLandscapeAndSafeAreas() {
        let windows: [(CGFloat, CGFloat, SupermarketLayout.Insets, Bool)] = [
            (402, 874, .init(top: 62, bottom: 34, left: 0, right: 0), false), (874, 402, .init(top: 0, bottom: 21, left: 62, right: 62), true),
            (667, 375, .init(top: 0, bottom: 0, left: 0, right: 0), true), (320, 1032, .init(top: 24, bottom: 20, left: 0, right: 0), false),
            (1376, 1032, .init(top: 24, bottom: 20, left: 0, right: 0), true), (900, 860, .init(top: 24, bottom: 20, left: 24, right: 0), false),
        ]
        for (W, H, ins, wide) in windows {
            let L = SupermarketLayout.compute(width: W, height: H, insets: ins)
            XCTAssertEqual(L.wide, wide, "\(W)×\(H)")
            let safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom).insetBy(dx: -1, dy: -1)
            let till = CGRect(x: L.action.x - 40, y: L.action.y - 40, width: 80, height: 80)
            let parts = [L.strip, L.shelf, L.basket, till]
            for (i, r) in parts.enumerated() {
                XCTAssertTrue(safe.contains(r), "\(W)×\(H) part \(i)"); XCTAssertFalse(r.intersects(L.backButton), "\(W)×\(H) part \(i)")
                for q in parts[(i + 1)...] { XCTAssertFalse(r.intersects(q), "\(W)×\(H) overlap") }
            }
            XCTAssertGreaterThanOrEqual(L.itemSize, 72); XCTAssertGreaterThanOrEqual(L.cardSize, 72); XCTAssertGreaterThanOrEqual(L.slot, 40)
            for (i, p) in L.cards.enumerated() { XCTAssertEqual(L.cardIndex(at: p), i) }
        }
    }
}

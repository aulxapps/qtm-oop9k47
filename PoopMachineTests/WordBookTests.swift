import XCTest
@testable import PoopMachine

/// `first500Words` (FirstWordsScene): native twin of scripts/check_wordbook.py.
final class WordBookTests: XCTestCase {
    func testFiveHundredUniqueWordsInTwentyFiveGroups() {
        XCTAssertEqual(WordBook.categories.count, 25)
        for c in WordBook.categories { XCTAssertEqual(c.words.count, 20, c.id) }
        let words = WordBook.categories.flatMap { $0.words.map(\.word) }
        XCTAssertEqual(WordBook.totalWords, 500); XCTAssertEqual(Set(words).count, 500)
        XCTAssertEqual(Set(words.map(WordBook.slug)).count, 500)
        for w in words { XCTAssertEqual(WordBook.slug(w), PlayObject.slug(w), "art name rule differs for \(w)") }
    }

    func testManifestMatchesTheWordList() {
        let need = Set(AssetManifest.required["first500Words"] ?? [])
        let words = Set(WordBook.categories.flatMap { $0.words.map { WordBook.slug($0.word) } })
        XCTAssertEqual(need, words.union(["cover_first500Words", "words_bg", "words_basket"]))
    }

    func testPagesAndSteps() {
        for c in WordBook.categories.indices {
            XCTAssertEqual(WordBook.pageCount(category: c), 5)
            for p in 0..<5 { XCTAssertEqual(WordBook.page(category: c, page: p).count, 4) }
            XCTAssertEqual(WordBook.next(category: c, after: 3), .page(4)); XCTAssertEqual(WordBook.next(category: c, after: 4), .groupDone)
        }
        XCTAssertTrue(WordBook.page(category: 0, page: 5).isEmpty)
        let p0 = WordBook.page(category: 0, page: 0).map(\.word)
        XCTAssertFalse(WordBook.pageComplete(category: 0, page: 0, inBasket: Array(p0.dropLast())))
        XCTAssertTrue(WordBook.pageComplete(category: 0, page: 0, inBasket: p0.reversed()))
        XCTAssertFalse(WordBook.pageComplete(category: 0, page: 5, inBasket: p0))
    }

    func testProgressIsSavedOnTheDeviceAndIgnoresStaleWords() {
        let d = UserDefaults(suiteName: "WordBookTests")!; d.removePersistentDomain(forName: "WordBookTests")
        var p = WordProgress.load(from: d)
        XCTAssertEqual(p.total, 0)
        XCTAssertTrue(p.hear("cow")); XCTAssertFalse(p.hear("cow"))
        for w in WordBook.categories[0].words { p.hear(w.word) }
        XCTAssertTrue(p.isComplete(category: 0)); XCTAssertFalse(p.isComplete(category: 1))
        p.save(to: d)
        d.set((d.stringArray(forKey: WordProgress.key) ?? []) + ["not-a-word"], forKey: WordProgress.key)
        XCTAssertEqual(WordProgress.load(from: d), p)
        d.removePersistentDomain(forName: "WordBookTests")
    }

    func testLayoutKeepsChildSizedTargetsInsideTheSafeArea() {
        let windows: [(CGFloat, CGFloat, WordBookLayout.Insets)] = [
            (402, 874, .init(top: 62, bottom: 34, left: 0, right: 0)), (874, 402, .init(top: 0, bottom: 21, left: 62, right: 62)),
            (320, 1032, .init(top: 24, bottom: 20, left: 0, right: 0)), (1376, 1032, .init(top: 24, bottom: 20, left: 0, right: 0)),
            (900, 860, .init(top: 24, bottom: 20, left: 24, right: 0)), (667, 375, .init(top: 0, bottom: 0, left: 0, right: 0)),
        ]
        for (W, H, ins) in windows {
            let L = WordBookLayout.compute(width: W, height: H, insets: ins, categories: 25)
            let safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom).insetBy(dx: -1, dy: -1)
            XCTAssertGreaterThanOrEqual(L.cell * 0.88, 56); XCTAssertGreaterThanOrEqual(L.objectSize, 80)
            for (i, c) in L.tiles.enumerated() {
                let r = CGRect(x: c.x - L.cell * 0.44, y: c.y - L.cell * 0.44, width: L.cell * 0.88, height: L.cell * 0.88)
                XCTAssertTrue(safe.contains(r)); XCTAssertFalse(r.intersects(L.backButton)); XCTAssertEqual(L.tileIndex(at: c), i)
            }
            XCTAssertTrue(safe.contains(L.basket)); XCTAssertFalse(L.basket.intersects(L.backButton))
            XCTAssertNil(L.tileIndex(at: CGPoint(x: L.backButton.midX, y: L.backButton.midY)))
        }
    }
}

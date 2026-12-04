import XCTest
@testable import PoopMachine

/// `livingStorybooks` (LivingStorybooksScene): native twin of scripts/check_story.py.
final class StoryBookTests: XCTestCase {
    private let story = StoryBook.stories[0]

    func testFirstStoryUsesOnlyBundledArtAndFitsTheManifest() {
        var need: Set<String> = ["cover_livingStorybooks", story.background]
        for p in story.pages { for a in p.cast { need.insert(PlayObject.slug(a.word)); XCTAssertTrue(ArtLoader.exists(PlayObject.slug(a.word)), a.word) } }
        XCTAssertTrue(ArtLoader.exists(story.background))
        XCTAssertEqual(Set(AssetManifest.required["livingStorybooks"] ?? []), need)
        XCTAssertEqual(story.pages.count, 6); XCTAssertEqual(story.pages.last?.goal, .theEnd)
    }

    func testPlayingEachPageReachesTheEnd() {
        var s = StoryState(story)
        while !s.isLastPage {
            XCTAssertFalse(s.canAdvance); XCTAssertFalse(s.next())
            XCTAssertFalse(s.tapped("nobody")); XCTAssertFalse(s.brought("ant")); XCTAssertFalse(s.fed("ant", to: "apple"))
            switch s.current.goal {
            case .tap(let w): XCTAssertTrue(s.tapped(w)); XCTAssertFalse(s.tapped(w))
            case .bring(let w): XCTAssertTrue(s.brought(w)); XCTAssertFalse(s.brought(w))
            case .feed(let f, let e): XCTAssertTrue(s.fed(f, to: e)); XCTAssertFalse(s.fed(f, to: e))
            case .theEnd: XCTFail("only the last page has no action")
            }
            XCTAssertTrue(s.canAdvance); XCTAssertTrue(s.next())
        }
        XCTAssertEqual(s.page, 5); XCTAssertFalse(s.next()); XCTAssertTrue(s.pageDone)
        XCTAssertTrue(s.previous()); XCTAssertTrue(s.pageDone); XCTAssertTrue(s.next())
        s.restart(); XCTAssertEqual(s.page, 0); XCTAssertFalse(s.pageDone); XCTAssertFalse(s.previous())
    }

    func testHintOnceThenTheArrowArrivesByItself() {
        var s = StoryState(story); var hints = 0, t = 0.0
        while !s.canAdvance { if s.wait(1.0 / 60) { hints += 1 }; t += 1.0 / 60; XCTAssertLessThan(t, 60) }
        XCTAssertEqual(hints, 1); XCTAssertEqual(t, StoryBook.patience, accuracy: 0.1)
        var b = StoryState(story); b.wait(600)
        XCTAssertEqual(b.waited, 0.1, accuracy: 1e-9, "a long gap must count as one small step")
    }

    func testFinishedCountIsSavedOnTheDevice() {
        let d = UserDefaults(suiteName: "StoryBookTests")!; d.removePersistentDomain(forName: "StoryBookTests")
        XCTAssertEqual(StoryProgress.finished(story.id, in: d), 0)
        StoryProgress.recordFinished(story.id, in: d); StoryProgress.recordFinished(story.id, in: d)
        XCTAssertEqual(StoryProgress.finished(story.id, in: d), 2)
        d.removePersistentDomain(forName: "StoryBookTests")
    }

    func testLayoutFitsWordsAndCharactersInEveryWindow() {
        let longest = story.pages.map(\.text).max { $0.count < $1.count }!
        let windows: [(CGFloat, CGFloat, StoryLayout.Insets)] = [
            (402, 874, .init(top: 62, bottom: 34, left: 0, right: 0)), (874, 402, .init(top: 0, bottom: 21, left: 62, right: 62)),
            (667, 375, .init(top: 0, bottom: 0, left: 0, right: 0)), (320, 1032, .init(top: 24, bottom: 20, left: 0, right: 0)),
            (1376, 1032, .init(top: 24, bottom: 20, left: 0, right: 0)), (900, 860, .init(top: 24, bottom: 20, left: 24, right: 0)),
        ]
        for (W, H, ins) in windows {
            let L = StoryLayout.compute(width: W, height: H, insets: ins, longestText: longest)
            let safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom).insetBy(dx: -1, dy: -1)
            let r = StoryLayout.buttonRadius
            let prev = CGRect(x: L.previous.x - r, y: L.previous.y - r, width: 2 * r, height: 2 * r), next = CGRect(x: L.next.x - r, y: L.next.y - r, width: 2 * r, height: 2 * r)
            for rect in [L.caption, L.stage, prev, next] { XCTAssertTrue(safe.contains(rect), "\(W)×\(H)"); XCTAssertFalse(rect.intersects(L.backButton), "\(W)×\(H)") }
            XCTAssertFalse(L.caption.intersects(L.stage)); XCTAssertFalse(prev.intersects(L.stage)); XCTAssertFalse(next.intersects(L.stage))
            XCTAssertGreaterThanOrEqual(L.actorSize, 80); XCTAssertGreaterThanOrEqual(L.fontSize, 20)
            for slot in [StoryBook.Slot.left, .centre, .right, .sky] { XCTAssertTrue(L.stage.insetBy(dx: -1, dy: -1).contains(L.position(slot))) }
        }
    }
}

import SpriteKit
import XCTest
@testable import PoopMachine

/// `Playground.place(_:into:)`: the VoiceOver / switch-control twin of a finger dropping an object into a target.
final class PlaygroundPlaceTests: XCTestCase {
    private final class Spy: PlaygroundDelegate {
        var dropped: [(String, PlayTarget)] = []
        var removed = 0
        func playgroundTapped(_ o: PlayObject) {}
        func playgroundDropped(_ o: PlayObject, into target: PlayTarget) { dropped.append((o.word, target)) }
        func playgroundRemoved(_ o: PlayObject, from target: PlayTarget) { removed += 1 }
        func playgroundFed(_ food: PlayObject, to eater: PlayObject) {}
        func playgroundHatched(_ o: PlayObject) {}
    }

    private func make() -> (Playground, Spy, PlayTarget, PlayTarget) {
        let pg = Playground(area: CGRect(x: -200, y: -300, width: 400, height: 600))
        let spy = Spy(); pg.delegate = spy
        let tub = PlayTarget(rect: CGRect(x: 0, y: -250, width: 150, height: 80), capacity: 1, accepts: { $0.isCreature })
        let nest = PlayTarget(rect: CGRect(x: -180, y: 100, width: 150, height: 80))
        pg.addTarget(tub); pg.addTarget(nest)
        return (pg, spy, tub, nest)
    }

    func testPlacesLikeADropAndTellsTheScene() {
        let (pg, spy, tub, _) = make()
        let baby = pg.add(PlayObject(word: "baby", art: "🦕", behaviour: .eater, size: 60), at: .zero)
        XCTAssertTrue(pg.place(baby, into: tub))
        XCTAssertTrue(tub.contents.contains { $0 === baby })
        XCTAssertTrue(baby.inTarget === tub)
        XCTAssertTrue(tub.rect.contains(baby.position))
        XCTAssertEqual(spy.dropped.count, 1)
        XCTAssertFalse(pg.place(baby, into: tub), "already there: no second drop")
        XCTAssertEqual(spy.dropped.count, 1)
    }

    func testRefusesWhatTheTargetRefuses() {
        let (pg, spy, tub, _) = make()
        let melon = pg.add(PlayObject(word: "melon", art: "🍉", behaviour: .food, size: 40), at: .zero)
        XCTAssertFalse(pg.place(melon, into: tub), "the bath only takes creatures")
        let a = pg.add(PlayObject(word: "a", art: "🦕", behaviour: .eater, size: 60), at: .zero)
        let b = pg.add(PlayObject(word: "b", art: "🦖", behaviour: .eater, size: 60), at: CGPoint(x: 50, y: 0))
        XCTAssertTrue(pg.place(a, into: tub))
        XCTAssertFalse(pg.place(b, into: tub), "a full target refuses")
        XCTAssertEqual(spy.dropped.count, 1)
    }

    func testMovingBetweenTargetsLeavesTheOldOne() {
        let (pg, spy, tub, nest) = make()
        let baby = pg.add(PlayObject(word: "baby", art: "🦕", behaviour: .eater, size: 60), at: .zero)
        XCTAssertTrue(pg.place(baby, into: nest))
        XCTAssertTrue(pg.place(baby, into: tub))
        XCTAssertFalse(nest.contents.contains { $0 === baby })
        XCTAssertEqual(spy.removed, 1)
        XCTAssertEqual(spy.dropped.count, 2)
    }

    func testIgnoresObjectsOutOfPlay() {
        let (pg, _, tub, _) = make()
        let baby = pg.add(PlayObject(word: "baby", art: "🦕", behaviour: .eater, size: 60), at: .zero)
        pg.release(baby)
        XCTAssertFalse(pg.place(baby, into: tub))
    }
}

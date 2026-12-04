import XCTest
@testable import PoopMachine

/// Native twin of scripts/check_play_rules.py (A-room interaction rules on the measured alligator mouth).
final class PlayRulesTests: XCTestCase {
    func testTapVersusDrag() {
        XCTAssertTrue(PlayRules.isTap(moves: 0, heldFor: 0.1)); XCTAssertTrue(PlayRules.isTap(moves: 3, heldFor: 0.4))
        XCTAssertFalse(PlayRules.isTap(moves: 4, heldFor: 0.1)); XCTAssertFalse(PlayRules.isTap(moves: 0, heldFor: 0.5))
    }

    func testAlligatorEatsAtItsMouthNotItsTail() {
        let anchor = ObjectAnchors.shared["alligator"]?.mouth ?? CGPoint(x: 0.88, y: 0.44)
        let size = CGSize(width: 163, height: 75)
        for facing in [CGFloat(1), -1] {
            let m = PlayRules.mouth(position: .zero, size: size, anchor: anchor, facing: facing)
            XCTAssertTrue(PlayRules.canFeed(food: m, mouth: m, feedDistance: size.width * 0.4))
            XCTAssertFalse(PlayRules.canFeed(food: CGPoint(x: -facing * size.width * 0.45, y: 0), mouth: m, feedDistance: size.width * 0.4))
            XCTAssertEqual(m.x > 0, facing > 0, "mouth follows facing")
        }
    }

    func testFlungObjectsComeBack() {
        let area = CGRect(x: -180, y: -300, width: 360, height: 600)
        XCTAssertNil(PlayRules.rescue(position: .zero, area: area, halfSize: 50))
        for p in [CGPoint(x: 900, y: 0), CGPoint(x: 0, y: -2000), CGPoint(x: -500, y: 700)] {
            let q = PlayRules.rescue(position: p, area: area, halfSize: 50)
            XCTAssertNotNil(q); XCTAssertTrue(area.insetBy(dx: 49, dy: 49).contains(q!), "\(p)")
        }
    }

    func testRapidTapsKeepTheOriginalRestAngle() {
        XCTAssertEqual(PlayRules.restRotation(activeMotion: .spin, motionActive: true, currentRotation: 2.1, previousRest: 0), 0)
        XCTAssertEqual(PlayRules.restRotation(activeMotion: .hop, motionActive: true, currentRotation: 0.3, previousRest: 0), 0.3)
        XCTAssertEqual(PlayRules.restRotation(activeMotion: .wiggle, motionActive: false, currentRotation: 0.4, previousRest: 0), 0.4)
    }

    func testFeedingSpeechIsThrottled() {
        XCTAssertNotNil(PlayRules.feedLine(eater: "alligator", food: "apple", count: 0, now: 10, lastSpoken: nil))
        XCTAssertNil(PlayRules.feedLine(eater: "alligator", food: "apple", count: 1, now: 11, lastSpoken: 10))
        XCTAssertNotNil(PlayRules.feedLine(eater: "alligator", food: "apple", count: 2, now: 14.5, lastSpoken: 10))
    }
}

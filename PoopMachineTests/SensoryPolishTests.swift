import XCTest
import CoreGraphics
@testable import PoopMachine

/// Phase 4 of the ChatGPT review: the 14 sensory games' shared rules (Engine/SensoryPolish.swift; scripts/check_phase4_sensory.py).
final class SensoryPolishTests: XCTestCase {
    func testGateNeverLetsMoreThanItsRateThrough() {
        var g = SensoryPolish.Gate(perSecond: 6)
        let allowed = stride(from: 0.0, to: 2.0, by: 0.02).filter { g.allow($0) }
        for start in stride(from: 0.0, to: 1.0, by: 0.1) {
            XCTAssertLessThanOrEqual(allowed.filter { $0 >= start && $0 < start + 1 }.count, 6)
        }
        XCTAssertGreaterThanOrEqual(allowed.count, 10, "a long smear still makes sound")
        var gap = SensoryPolish.Gate(perSecond: 10, minGap: 0.15)
        let spaced = stride(from: 0.0, to: 1.0, by: 0.01).filter { gap.allow($0) }
        for (a, b) in zip(spaced, spaced.dropFirst()) { XCTAssertGreaterThanOrEqual(b - a, 0.15 - 1e-9) }
    }

    func testSquashReachesItsShapeThenSettles() {
        let sq = SensoryPolish.soundboardSquash
        let full = sq.scale(at: sq.down)
        XCTAssertEqual(full.width, 1.18, accuracy: 0.001)
        XCTAssertEqual(full.height, 0.78, accuracy: 0.001)
        XCTAssertEqual(sq.scale(at: sq.total + 0.01), CGSize(width: 1, height: 1))
        XCTAssertEqual(sq.scale(at: -1), CGSize(width: 1, height: 1))
        XCTAssertEqual(SensoryPolish.flushLand.scale(at: 0.08).height, 0.7, accuracy: 0.001)
    }

    func testPentatonicStaysInKeyAndUnderItsTopNote() {
        let notes = SensoryPolish.pentatonic(upTo: 1047)
        XCTAssertEqual(notes.first, 60)
        XCTAssertEqual(notes.last, 84, "C6 = 1,047 Hz")
        for n in notes { XCTAssertTrue([0, 2, 4, 7, 9].contains(n % 12), "\(n) is pentatonic") }
        XCTAssertEqual(SensoryPolish.pentatonic(upTo: 523).last, 72)
        XCTAssertEqual(SensoryPolish.note(0, upTo: 784), 60)
        XCTAssertEqual(SensoryPolish.note(1, upTo: 784), 79)
    }

    func testSweepNeverSkipsMoreThanItsStep() {
        let pts = SensoryPolish.sweep(from: .zero, to: CGPoint(x: 100, y: 0), step: 20)
        XCTAssertEqual(pts.count, 5)
        XCTAssertEqual(pts.last, CGPoint(x: 100, y: 0))
        XCTAssertEqual(SensoryPolish.sweep(from: .zero, to: .zero, step: 20).count, 1)
    }
}

import XCTest
@testable import PoopMachine

final class CarWashSurfaceTests: XCTestCase {
    private func muddy(_ seed: UInt64 = 3) -> CarWashSurface { var s = CarWashSurface(cols: 96, rows: 53); s.makeMuddy(seed: seed); return s }

    func testCleaningIsLocalToTheFinger() {
        var s = muddy()
        let before = s.mud
        s.apply(.soap, u: 0.2, v: 0.4, radius: 0.13, dt: 0.5); s.apply(.brush, u: 0.2, v: 0.4, radius: 0.13, dt: 0.5)
        for i in before.indices where i % s.cols > s.cols / 2 { XCTAssertEqual(before[i], s.mud[i]) }
        XCTAssertLessThan(s.mud.reduce(0, +), before.reduce(0, +))
    }

    func testSoapMakesScrubbingMuchFaster() {
        var dry = muddy(), soapy = muddy()
        soapy.apply(.soap, u: 0.5, v: 0.5, radius: 0.13, dt: 1)
        let a0 = dry.mud.reduce(0, +), b0 = soapy.mud.reduce(0, +)
        dry.apply(.brush, u: 0.5, v: 0.5, radius: 0.13, dt: 0.3); soapy.apply(.brush, u: 0.5, v: 0.5, radius: 0.13, dt: 0.3)
        XCTAssertGreaterThan(b0 - soapy.mud.reduce(0, +), 3 * (a0 - dry.mud.reduce(0, +)))
    }

    func testRinseRunsDownNotUp() {
        var s = CarWashSurface(cols: 96, rows: 53)
        s.apply(.water, u: 0.5, v: 0.6, radius: 0.08, dt: 0.3)
        XCTAssertGreaterThan(s.wet[s.index(48, Int(0.3 * 53))], 0)
        XCTAssertEqual(s.wet[s.index(48, Int(0.85 * 53))], 0)
    }

    func testPolishNeedsCleanDryPaintAndGapsNeverGetMuddy() {
        var solid = Array(repeating: true, count: 96 * 53); for c in 30..<50 { solid[48 * 96 + c] = false }
        var s = CarWashSurface(cols: 96, rows: 53, solid: solid); s.makeMuddy(seed: 5)
        for c in 30..<50 { XCTAssertEqual(s.mud[48 * 96 + c], 0) }
        let muddy = s.mud.indices.filter { s.mud[$0] >= 0.1 }
        s.apply(.polish, u: 0.5, v: 0.5, radius: 0.13, dt: 1)
        for i in muddy { XCTAssertEqual(s.shine[i], 0) }
    }

    func testEachWheelCelebratesOnceWhenClean() {
        var s = muddy(9)
        let wheels: [(u: Float, v: Float, r: Float)] = [(0.22, 0.2, 0.1), (0.77, 0.2, 0.1)]
        XCTAssertEqual(s.newlyCleanRegions(wheels, celebrated: [false, false]), [])
        for _ in 0..<60 { s.apply(.soap, u: 0.22, v: 0.2, radius: 0.13, dt: 1.0 / 30) }
        for _ in 0..<120 { s.apply(.brush, u: 0.22, v: 0.2, radius: 0.13, dt: 1.0 / 30) }
        XCTAssertEqual(s.newlyCleanRegions(wheels, celebrated: [false, false]), [0], "only the scrubbed wheel")
        XCTAssertEqual(s.newlyCleanRegions(wheels, celebrated: [true, false]), [], "never twice")
        XCTAssertLessThan(s.cleanFraction(u: 0.77, v: 0.2, radius: 0.1), 0.95)
    }

    func testCalmFullWashReachesClean() {
        var s = muddy(21)
        for (tool, passes) in [(CarWashSurface.Tool.soap, 2), (.brush, 3), (.water, 2), (.dryer, 2)] {
            for _ in 0..<passes { for vi in 0..<13 { for ui in 0..<24 {
                s.apply(tool, u: 0.02 + Float(ui) * 0.04, v: 0.04 + Float(vi) * 0.0767, radius: 0.13, dt: 1.0 / 30)
            } } }
        }
        XCTAssertTrue(s.isClean, "clean \(s.cleanFraction) dry \(s.dryFraction)")
    }
}

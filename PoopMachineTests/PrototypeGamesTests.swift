import XCTest
import CoreGraphics
@testable import PoopMachine

/// Developer-only prototypes (Logic/PrototypeGames.swift): rules, layouts and that they stay out of the catalogue.
final class PrototypeGamesTests: XCTestCase {
    private let phone = ProtoCanvas.Insets(top: 62, bottom: 34, left: 0, right: 0)

    func testDotToDotJoinsInOrderAndCycles() {
        var g = DotToDotGame(); let L = DotLayout.compute(width: 402, height: 874, insets: phone); var t: TimeInterval = 0
        g.start(at: t)
        for n in 0..<(DotToDotGame.picturesPerSet * 2) {
            let q = L.points(g.picture)
            XCTAssertEqual(g.touch(dot: L.dot(at: q[q.count - 1], in: g.picture), at: t), .notYet)
            for k in q.indices {
                t += 0.5
                XCTAssertEqual(g.touch(dot: L.dot(at: q[k], in: g.picture), at: t), k == q.count - 1 ? .finished : .joined(k))
            }
            XCTAssertEqual(g.advance(at: t + DotToDotGame.celebratePause - 0.01), .wait)
            t += DotToDotGame.celebratePause + 0.001
            XCTAssertEqual(g.advance(at: t), (n + 1) % DotToDotGame.picturesPerSet == 0 ? .setDone : .next)
        }
        XCTAssertEqual(g.setsDone, 2)
        XCTAssertTrue(g.hintDue(at: t + DotToDotGame.hintAfter))
    }

    func testFingerMazeFollowsOnlyThePath() {
        var g = FingerMazeGame(); let L = MazeLayout.compute(width: 390, height: 844, insets: phone); var t: TimeInterval = 0
        for _ in 0..<FingerMazeGame.mazesPerSet {
            let pts = L.points(g.maze)
            XCTAssertEqual(g.drag(to: pts[pts.count - 1], along: pts, corridor: L.corridor, at: t), .waiting)   // no jumping to the end
            var s: CGFloat = 0, r = FingerMazeGame.Move.moved
            while r == .moved { s += L.corridor * 0.8; t += 0.03; r = g.drag(to: FingerMazeGame.point(at: s, on: pts), along: pts, corridor: L.corridor, at: t) }
            XCTAssertEqual(r, .home)
            t += FingerMazeGame.celebratePause + 0.001; _ = g.advance(at: t)
        }
        XCTAssertEqual(g.setsDone, 1)
    }

    func testHeavyAndLight() {
        for r in BalanceGame.rounds { XCTAssertGreaterThanOrEqual(abs((BalanceGame.weights[r.a] ?? 0) - (BalanceGame.weights[r.b] ?? 0)), 2) }
        var g = BalanceGame(); var t: TimeInterval = 0
        let r = g.round
        XCTAssertEqual(g.choose(r.a, at: t), .ignored)
        XCTAssertTrue(g.place(r.a, onLeft: true)); XCTAssertFalse(g.place(r.b, onLeft: true)); XCTAssertLessThan(g.tilt, 0)
        XCTAssertTrue(g.place(r.b, onLeft: false)); XCTAssertEqual(g.tilt > 0, g.heavy == r.b)
        XCTAssertEqual(g.choose(g.light, at: t), .tryAgain(hint: false))
        t += BalanceGame.wrongPause + 0.001; XCTAssertEqual(g.choose(g.light, at: t), .tryAgain(hint: true))
        t += BalanceGame.wrongPause + 0.001; XCTAssertEqual(g.choose(g.heavy, at: t), .correct)
        XCTAssertEqual(g.advance(at: t + BalanceGame.correctPause + 0.001), .next)
    }

    func testLayoutsFitTheSmallestWindows() {
        for (w, h, ins) in [(CGFloat(320), CGFloat(960), ProtoCanvas.Insets(top: 24, bottom: 20, left: 0, right: 0)), (874, 402, .init(top: 0, bottom: 21, left: 62, right: 62))] {
            let d = DotLayout.compute(width: w, height: h, insets: ins)
            XCTAssertGreaterThanOrEqual(d.hitRadius, 34)
            for pic in DotToDotGame.pictures {
                let q = d.points(pic)
                for i in q.indices { for j in q.indices where j > i { XCTAssertGreaterThanOrEqual(hypot(q[i].x - q[j].x, q[i].y - q[j].y), d.hitRadius * 2 + 4) } }
            }
            XCTAssertGreaterThanOrEqual(MazeLayout.compute(width: w, height: h, insets: ins).corridor, 30)
            XCTAssertGreaterThanOrEqual(BalanceLayout.compute(width: w, height: h, insets: ins).itemSize, 64)
        }
    }

    func testPrototypesStayOutOfTheCatalogue() {
        XCTAssertEqual(GameCatalog.all.filter { if case .premium = $0.kind { return true }; return false }.count, 63)
        XCTAssertTrue(GameCatalog.all.allSatisfy { if case .prototype = $0.kind { return false }; return true })
        for e in PrototypeCatalog.all { XCTAssertFalse(GameCatalog.isChildVisible(e)); XCTAssertFalse(e.isFree) }
    }
}

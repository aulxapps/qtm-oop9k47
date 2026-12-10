import XCTest
import CoreGraphics
@testable import PoopMachine

/// Each premium game's two ChatGPT props say hello once when it opens (Logic/GameProps.swift; scripts/check_game_props.py).
final class GamePropsTests: XCTestCase {
    func testEveryListedGameIsPremiumAndItsPropsAreBundled() {
        XCTAssertGreaterThanOrEqual(GameProps.table.count, 25)
        for (game, props) in GameProps.table {
            XCTAssertNotNil(PremiumGame(rawValue: game), "\(game) is not a premium game")
            XCTAssertFalse(props.isEmpty)
            for p in props { XCTAssertTrue(ArtLoader.exists(p), "\(p) is not in the bundle") }
        }
    }

    func testUnknownOrMissingGameHasNoProps() {
        XCTAssertEqual(GameProps.props(for: nil), [])
        XCTAssertEqual(GameProps.props(for: "notAGame"), [])
        XCTAssertEqual(GameProps.props(for: "seedToFlower").count, 2)
    }

    func testPropsStayInsideEveryWindow() {
        for (w, h, inset) in [(375.0, 667.0, 0.0), (390.0, 844.0, 34.0), (744.0, 1133.0, 20.0), (1366.0, 1024.0, 20.0), (320.0, 1024.0, 0.0), (1024.0, 320.0, 0.0)] {
            let s = GameProps.side(width: w, height: h)
            let pts = GameProps.slots(width: w, height: h, bottomInset: inset, count: 2)
            XCTAssertEqual(pts.count, 2)
            for p in pts {
                XCTAssertLessThanOrEqual(abs(p.x) + s / 2, w / 2, "\(w)x\(h)")
                XCTAssertGreaterThanOrEqual(p.y - s / 2, -h / 2 + inset, "\(w)x\(h)")
                XCTAssertLessThanOrEqual(p.y + s / 2, h / 2, "\(w)x\(h)")
            }
            XCTAssertLessThan(pts[0].x, pts[1].x)
        }
        XCTAssertEqual(GameProps.slots(width: 390, height: 844, count: 0), [])
    }

    func testHelloIsShortAndLeaves() {
        XCTAssertLessThanOrEqual(GameProps.total, 3)
        XCTAssertGreaterThan(GameProps.hold, GameProps.fadeIn)
    }
}

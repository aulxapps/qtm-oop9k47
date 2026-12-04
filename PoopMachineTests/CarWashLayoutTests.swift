import XCTest
@testable import PoopMachine

/// Same window shapes as scripts/check_carwash_layout.py (run locally); these run natively in the final review.
final class CarWashLayoutTests: XCTestCase {
    private let windows: [(String, CGFloat, CGFloat, CarWashLayout.Insets)] = [
        ("iPhone portrait", 402, 874, .init(top: 62, bottom: 34, left: 0, right: 0)),
        ("iPhone landscape", 874, 402, .init(top: 0, bottom: 21, left: 62, right: 62)),
        ("iPhone SE", 375, 667, .init(top: 20, bottom: 0, left: 0, right: 0)),
        ("iPad landscape", 1376, 1032, .init(top: 24, bottom: 20, left: 0, right: 0)),
        ("Split View 1/3", 320, 1032, .init(top: 24, bottom: 20, left: 0, right: 0)),
        ("Stage Manager short", 700, 420, .init(top: 0, bottom: 0, left: 0, right: 0)),
        ("iPhone Duo inner", 900, 860, .init(top: 24, bottom: 20, left: 24, right: 0)),
    ]

    func testTouchMappingIsExactAcrossResizes() {
        let body = CGSize(width: 312, height: 312 * 817.0 / 1274), anchor = CGPoint(x: 0.5, y: (817.0 - 761) / 817)
        for (c, k) in [(CGPoint(x: 0, y: -186), CGFloat(1)), (CGPoint(x: 0, y: -94), 1.1), (CGPoint(x: 0, y: -300), 0.6)] {
            for (u, v) in [(Float(0.1), Float(0.1)), (0.5, 0.5), (0.9, 0.8), (0.22, 0.2)] {
                let p = CarWashLayout.scenePoint(u: u, v: v, carPosition: c, carScale: k, bodySize: body, anchor: anchor)
                let back = CarWashLayout.bodyUV(scenePoint: p, carPosition: c, carScale: k, bodySize: body, anchor: anchor)
                XCTAssertEqual(back.u, u, accuracy: 1e-5); XCTAssertEqual(back.v, v, accuracy: 1e-5)
            }
        }
    }

    func testControlsAreReachableAndNeverCoverTheCar() {
        for (name, W, H, ins) in windows {
            let L = CarWashLayout.compute(width: W, height: H, insets: ins, tools: 6, pots: 6, carAspect: 702.0 / 1263, guideAspect: 0.63, hasBackplate: true)
            let car = CGRect(x: -L.carWidth / 2, y: L.groundY, width: L.carWidth, height: L.carHeight)
            let safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom)
            XCTAssertGreaterThanOrEqual(L.toolHitRadius, 22, name)
            for t in L.tools {
                let hit = CGRect(x: t.x - L.toolHitRadius, y: t.y - L.toolHitRadius, width: 2 * L.toolHitRadius, height: 2 * L.toolHitRadius)
                XCTAssertFalse(hit.intersects(car), "\(name): tool covers car")
                XCTAssertFalse(hit.intersects(L.backButton), "\(name): tool under back button")
                let vis = 44 * L.toolScale
                XCTAssertTrue(safe.insetBy(dx: -1, dy: -1).contains(CGRect(x: t.x - vis, y: t.y - vis, width: 2 * vis, height: 2 * vis)), "\(name): tool outside safe area")
            }
            let drive = CGRect(x: L.drive.x - 105, y: L.drive.y - 40, width: 210, height: 80)
            XCTAssertFalse(drive.intersects(car), name); XCTAssertFalse(drive.intersects(L.backButton), name)
            if L.guideHeight > 0 {
                let g = CGRect(x: L.guide.x - L.guideWidth / 2, y: L.guide.y, width: L.guideWidth, height: L.guideHeight)
                XCTAssertFalse(g.intersects(car), "\(name): Panda covers the car")
            }
        }
    }
}

import XCTest
@testable import PoopMachine

/// Native twin of scripts/check_village_layout.py.
final class VillageControlsLayoutTests: XCTestCase {
    private let windows: [(String, CGFloat, CGFloat, VillageControlsLayout.Insets)] = [
        ("iPhone portrait", 402, 874, .init(top: 62, bottom: 34, left: 0, right: 0)),
        ("iPhone landscape", 874, 402, .init(top: 0, bottom: 21, left: 62, right: 62)),
        ("iPhone SE landscape", 667, 375, .init(top: 0, bottom: 0, left: 0, right: 0)),
        ("iPad landscape", 1376, 1032, .init(top: 24, bottom: 20, left: 0, right: 0)),
        ("Split View 1/3", 320, 1032, .init(top: 24, bottom: 20, left: 0, right: 0)),
        ("iPhone Duo inner", 900, 860, .init(top: 24, bottom: 20, left: 24, right: 0)),
    ]

    func testRoomAndControlsRespectSafeAreaAndNeverOverlap() {
        for (name, W, H, ins) in windows {
            let L = VillageControlsLayout.compute(width: W, height: H, insets: ins)
            let safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom).insetBy(dx: -1, dy: -1)
            let exit = CGRect(x: L.exit.x - 42 * L.exitScale, y: L.exit.y - 42 * L.exitScale, width: 84 * L.exitScale, height: 84 * L.exitScale)
            let tw = VillageControlsLayout.titleSize.width * L.roomTitleScale, th = VillageControlsLayout.titleSize.height * L.roomTitleScale
            let title = CGRect(x: L.roomTitle.x - tw / 2, y: L.roomTitle.y - th / 2, width: tw, height: th)
            for (what, r) in [("exit", exit), ("title", title), ("panel", L.panel)] {
                XCTAssertTrue(safe.contains(r), "\(name): \(what) outside safe area")
            }
            XCTAssertFalse(exit.intersects(L.panel), "\(name): exit on room art")
            XCTAssertFalse(title.intersects(L.panel), "\(name): title on room art")
            XCTAssertFalse(L.backButton.intersects(L.panel), "\(name): back button on room art")
            XCTAssertFalse(title.intersects(L.backButton), "\(name): title under back button")
            XCTAssertGreaterThanOrEqual(L.panel.height, 250, name)
            XCTAssertGreaterThanOrEqual(L.objectSize, 88, name)
        }
    }

    /// Twin of scripts/check_village_street_layout.py: street doors keep clear of the back button, the stars and the
    /// mode button; only short landscape windows move the house line, house size never changes.
    func testStreetDoorsClearTheTopBarAndModeButton() {
        typealias V = VillageControlsLayout
        for (name, W, H, ins) in windows {
            let L = V.compute(width: W, height: H, insets: ins)
            let houseW = min(W * 0.56, 340)
            let g = V.streetGroundY(width: W, height: H, insets: ins, houseWidth: houseW)
            let doorTop = g + V.doorTopFraction * houseW, doorBottom = g + V.doorBottomFraction * houseW
            XCTAssertLessThanOrEqual(doorTop, L.backButton.minY - V.doorBackClearance + 0.001, "\(name): door under the back button")
            XCTAssertLessThanOrEqual(doorTop, L.hud.y - V.hudSize.height / 2 - V.doorStarsClearance + 0.001, "\(name): door under the stars")
            XCTAssertGreaterThanOrEqual(doorBottom, L.mode.y + V.modeSize.height / 2 + V.doorModeClearance - 0.001, "\(name): door on the mode button")
            if name != "iPhone SE landscape" { XCTAssertEqual(g, -H * V.groundFraction, accuracy: 0.001, "\(name): house line moved") }
        }
        // the previous line (-0.18 H) put the iPhone SE landscape doors under the stars and the back button
        let se = V.compute(width: 667, height: 375, insets: .init(top: 0, bottom: 0, left: 0, right: 0))
        XCTAssertGreaterThan(-375 * V.groundFraction + V.doorTopFraction * 340, se.hud.y - V.hudSize.height / 2)
        XCTAssertGreaterThan(-375 * V.groundFraction + V.doorTopFraction * 340, se.backButton.minY)
    }

    /// Twin of the resize section of scripts/check_village_street_layout.py: after a live resize the line is recomputed from
    /// scratch (build line / k as `usual`), so 896x390 -> 1344x385 keeps the doors 4 pt above the drawn mode button and a
    /// repeated resize gives exactly the same line (no drift).
    func testStreetLineRecomputedOnResizeWithoutDrift() {
        typealias V = VillageControlsLayout
        let ins = V.Insets(top: 24, bottom: 20, left: 0, right: 0)
        let houseW: CGFloat = min(896 * 0.56, 340), k: CGFloat = max(896 / 1344.0, 390 / 385.0)
        let usual = -390 * V.groundFraction / k
        let a = V.streetGroundY(width: 1344, height: 385, insets: ins, houseWidth: houseW / k, usual: usual)
        let b = V.streetGroundY(width: 1344, height: 385, insets: ins, houseWidth: houseW / k, usual: usual)
        XCTAssertEqual(a, b)
        let L = V.compute(width: 1344, height: 385, insets: ins)
        XCTAssertGreaterThanOrEqual(a + V.doorBottomFraction * houseW / k, L.mode.y + V.modeSize.height / 2 + V.doorModeClearance - 0.001)
        XCTAssertEqual(V.streetGroundY(width: 896, height: 390, insets: ins, houseWidth: houseW, usual: -390 * V.groundFraction),
                       V.streetGroundY(width: 896, height: 390, insets: ins, houseWidth: houseW), accuracy: 0.0001)
    }

    /// Mode button keeps its 70 pt touch circle and always wins on its drawn capsule; a visible door wins off the capsule.
    func testModeTouchPriority() {
        typealias V = VillageControlsLayout
        let m = CGPoint(x: 100, y: -100)
        XCTAssertTrue(V.modeTakesTouch(m, modeCentre: m, onVisibleDoor: true))                          // capsule centre
        XCTAssertTrue(V.modeTakesTouch(CGPoint(x: 100, y: -100 + 37), modeCentre: m, onVisibleDoor: true))   // capsule top edge
        XCTAssertFalse(V.modeTakesTouch(CGPoint(x: 100, y: -100 + 60), modeCentre: m, onVisibleDoor: true))  // circle, off capsule, door
        XCTAssertTrue(V.modeTakesTouch(CGPoint(x: 100, y: -100 + 60), modeCentre: m, onVisibleDoor: false))  // circle, no door
        XCTAssertFalse(V.modeTakesTouch(CGPoint(x: 100, y: -100 + 71), modeCentre: m, onVisibleDoor: false)) // outside circle
        XCTAssertFalse(V.isOnModeSurface(CGPoint(x: 100 + 77, y: -100 + 37), modeCentre: m))           // rounded corner
    }
}

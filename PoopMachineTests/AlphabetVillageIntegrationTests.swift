import SpriteKit
import XCTest
@testable import PoopMachine

/// Integration-only cross-check (house-node fix + street-line resize recompute): a live resize moves the SAME 26 tracked
/// house containers onto the line recomputed for the new window, without drift, and the camera still spans A … Z.
/// Twin of art/review/qa/villageStreetHouseIntegration/cross_feature_audit.py (resize section).
final class AlphabetVillageIntegrationTests: XCTestCase {
    private func containers(_ scene: SKScene) -> [Character: SKNode] {
        var out: [Character: SKNode] = [:]
        scene.enumerateChildNodes(withName: "//*") { node, _ in
            guard let label = node as? SKLabelNode, let text = label.text, text.count == 2, let first = text.lowercased().first,
                  text == String(first).uppercased() + String(first), let door = label.parent as? SKSpriteNode, let box = door.parent else { return }
            out[first] = box
        }
        return out
    }

    func testResizeMovesTheTrackedHousesToTheRecomputedLine() {
        typealias V = VillageControlsLayout
        let built = CGSize(width: 896, height: 390)
        let view = SKView(frame: CGRect(origin: .zero, size: built))
        let scene = AlphabetVillageScene(size: built); scene.scaleMode = .resizeFill
        view.presentScene(scene)
        let ids = containers(scene).mapValues(ObjectIdentifier.init)
        XCTAssertEqual(ids.count, 26)
        let houseW = min(built.width * 0.56, 340), spacing = houseW * 1.18
        let ins = V.Insets(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing)
        let buildLine = V.streetGroundY(width: built.width, height: built.height, insets: ins, houseWidth: houseW)
        for s in [CGSize(width: 667, height: 375), CGSize(width: 1344, height: 385), built, CGSize(width: 667, height: 375), built] {
            view.frame.size = s; scene.size = s
            scene.update(2000); scene.update(2000 + 1.0 / 60)
            let k = max(built.width / s.width, built.height / s.height)
            let want = s == built ? buildLine
                : V.streetGroundY(width: s.width, height: s.height, insets: ins, houseWidth: houseW / k, usual: -built.height * V.groundFraction / k) * k
            let now = containers(scene)
            XCTAssertEqual(now.mapValues(ObjectIdentifier.init), ids, "\(s): houses rebuilt or detached")
            for (i, l) in "abcdefghijklmnopqrstuvwxyz".enumerated() {
                XCTAssertEqual(now[l]?.position.y ?? .nan, want, accuracy: 0.001, "\(s): house \(l) not on the recomputed line")
                XCTAssertEqual(now[l]?.position.x ?? .nan, CGFloat(i) * spacing, accuracy: 0.001)
            }
            guard let cam = scene.camera else { return XCTFail("no camera") }
            cam.position.x = 1e6; scene.update(2001); XCTAssertEqual(cam.position.x, 25 * spacing, accuracy: 0.001, "\(s): camera reaches Z")
            cam.position.x = -1e6; scene.update(2002); XCTAssertEqual(cam.position.x, 0, accuracy: 0.001, "\(s): camera reaches A")
        }
    }
}

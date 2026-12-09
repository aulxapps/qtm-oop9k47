import SpriteKit
import XCTest
@testable import PoopMachine

/// Twin of scripts/check_village_house_nodes.py, run on the real scene: every house is a distinct container placed on the
/// street, and the camera clamp, VoiceOver and "Open this house" follow the VISIBLE houses. Production 49326ac tracked a
/// detached node per house (x 0), so the camera stayed at x 0 and every lookup found house A: these tests fail there.
final class AlphabetVillageHouseNodeTests: XCTestCase {
    private let letters = Array("abcdefghijklmnopqrstuvwxyz")

    private func makeScene(_ size: CGSize) -> (AlphabetVillageScene, SKView) {
        let view = SKView(frame: CGRect(origin: .zero, size: size))
        let scene = AlphabetVillageScene(size: size)
        scene.scaleMode = .resizeFill
        view.presentScene(scene)                         // didMove(to:) builds the street once
        return (scene, view)
    }

    /// The 26 house containers: the node holding each door (whose child label reads "Aa" … "Zz").
    private func containers(_ scene: SKScene) -> [Character: SKNode] {
        var out: [Character: SKNode] = [:]
        scene.enumerateChildNodes(withName: "//*") { node, _ in
            guard let label = node as? SKLabelNode, let text = label.text, text.count == 2,
                  let door = label.parent as? SKSpriteNode, let box = door.parent, let first = text.lowercased().first,
                  text == String(first).uppercased() + String(first) else { return }
            out[first] = box
        }
        return out
    }

    private func spacing(_ size: CGSize) -> CGFloat { min(size.width * 0.56, 340) * 1.18 }

    private func step(_ scene: SKScene, frames: Int = 2) {
        for f in 0..<frames { scene.update(1000 + Double(f) / 60) }
    }

    func testEveryHouseIsADistinctPlacedContainer() {
        let size = CGSize(width: 1366, height: 1024)
        let (scene, _) = makeScene(size)
        let boxes = containers(scene)
        XCTAssertEqual(boxes.count, 26)
        XCTAssertEqual(Set(boxes.values.map(ObjectIdentifier.init)).count, 26, "one container per house")
        XCTAssertEqual(Set(boxes.values.compactMap { $0.parent.map(ObjectIdentifier.init) }).count, 1, "all on the same street node")
        for (i, l) in letters.enumerated() {
            guard let box = boxes[l] else { return XCTFail("no house \(l)") }
            XCTAssertEqual(box.position.x, CGFloat(i) * spacing(size), accuracy: 0.001, "house \(l)")
            XCTAssertEqual(box.children.count, 3, "house \(l): body, door (with letter) and peek in one container")
        }
    }

    func testCameraSpansFirstToLastHouseAndScrolls() {
        let size = CGSize(width: 1366, height: 1024)
        let (scene, _) = makeScene(size)
        guard let cam = scene.camera else { return XCTFail("no camera") }
        step(scene)
        XCTAssertEqual(cam.position.x, spacing(size) * 0.6, accuracy: 0.001, "first frame keeps the build position (production pinned it at 0)")
        cam.position.x = 1e6; step(scene)
        XCTAssertEqual(cam.position.x, 25 * spacing(size), accuracy: 0.001, "camera reaches house Z")
        cam.position.x = -1e6; step(scene)
        XCTAssertEqual(cam.position.x, 0, accuracy: 0.001, "camera stops at house A")
        cam.position.x = 12.3 * spacing(size); step(scene)
        XCTAssertEqual(cam.position.x, 12.3 * spacing(size), accuracy: 0.001, "a dragged position inside the street is kept")
    }

    func testVoiceOverCentredAndOpenFollowTheVisibleHouse() {
        let size = CGSize(width: 1366, height: 1024)
        let (scene, _) = makeScene(size)
        guard let cam = scene.camera else { return XCTFail("no camera") }
        for j in [0, 1, 7, 12, 25] {
            cam.position.x = CGFloat(j) * spacing(size) + 0.2 * spacing(size); step(scene)
            let L = String(letters[j]).uppercased()
            XCTAssertTrue(scene.accessibilitySummary.contains("The \(L) house is in front of you"), "\(j): \(scene.accessibilitySummary)")
            scene.performAccessibilityAction("Open this house")
            XCTAssertTrue(scene.accessibilitySummary.hasPrefix("Inside the \(L) house"), "\(j): \(scene.accessibilitySummary)")
            scene.performAccessibilityAction("Leave the house")
        }
    }

    func testResizeAndRotationKeepTheSameHouses() {
        let size = CGSize(width: 1366, height: 1024)
        let (scene, view) = makeScene(size)
        let before = containers(scene).mapValues(ObjectIdentifier.init)
        for s in [CGSize(width: 1024, height: 1366), CGSize(width: 667, height: 375), CGSize(width: 1366, height: 1024)] {
            view.frame.size = s; scene.size = s; step(scene)
            let after = containers(scene)
            XCTAssertEqual(after.mapValues(ObjectIdentifier.init), before, "resize to \(s) rebuilt or detached houses")
            for (i, l) in letters.enumerated() {
                XCTAssertEqual(after[l]?.position.x ?? -1, CGFloat(i) * spacing(size), accuracy: 0.001)
                XCTAssertNotNil(after[l]?.parent)
            }
        }
    }
}

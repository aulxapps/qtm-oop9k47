import SpriteKit
import XCTest
@testable import PoopMachine

/// PremiumGameHost reads a scene's VoiceOver summary and action names as soon as it draws, BEFORE SpriteKit calls
/// didMove(to:). A scene that unwraps state built in didMove crashes the moment its game opens (Dino Nursery in native
/// run 50228649828, in Release too). Every premium game is read before and after presenting, with the host's own factory.
final class SceneAccessibilityBeforePresentTests: XCTestCase {
    private let size = CGSize(width: 390, height: 844)

    func testEveryPremiumSceneAnswersVoiceOverBeforeAndAfterPresenting() {
        let games: [PremiumGame] = GameCatalog.all.compactMap { if case .premium(let g) = $0.kind { return g }; return nil }
        XCTAssertEqual(games.count, 63, "every premium game in the catalogue")
        for game in games {
            let scene = game.makeScene(size: size)
            scene.gameID = game.rawValue
            scene.scaleMode = .resizeFill
            XCTAssertFalse(scene.accessibilitySummary.isEmpty, "\(game): empty VoiceOver summary before presenting")
            _ = scene.accessibilityActionNames
            let view = SKView(frame: CGRect(origin: .zero, size: size))
            view.presentScene(scene)
            XCTAssertFalse(scene.accessibilitySummary.isEmpty, "\(game): empty VoiceOver summary after presenting")
            _ = scene.accessibilityActionNames
            view.presentScene(nil)
        }
    }

    func testDinoNurseryNamesItsEggsOncePresented() {
        let scene = PremiumGame.dinoNursery.makeScene(size: size)
        XCTAssertTrue(scene.accessibilitySummary.hasPrefix("Dinosaur Nursery."))
        let view = SKView(frame: CGRect(origin: .zero, size: size))
        view.presentScene(scene)
        XCTAssertTrue(scene.accessibilityActionNames.contains("Bounce the ball"))
    }
}

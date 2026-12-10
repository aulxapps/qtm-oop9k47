import SpriteKit
import UIKit

/// Shows the game's two ChatGPT-made props once when a premium game opens (list and layout: Logic/GameProps.swift).
/// They rise in along the bottom edge, hold, and fade away; nothing stays on screen and nothing can be touched.
/// Reduce Motion: they only fade in and out where they stand. No sound: the game's own opening speaks first.
enum GamePropsWelcome {
    static let nodeName = "gameProp"

    static func present(in scene: WonderScene) {
        let names = GameProps.props(for: scene.gameID).filter { ArtLoader.exists($0) }
        guard !names.isEmpty, scene.size.width > 10, scene.size.height > 10 else { return }
        let W = scene.size.width, H = scene.size.height
        let inset = scene.view?.safeAreaInsets.bottom ?? 0
        let side = GameProps.side(width: W, height: H)
        let slots = GameProps.slots(width: W, height: H, bottomInset: inset, count: names.count)
        let calm = CalmMotion.enabled
        for (i, name) in names.enumerated() {
            guard let tex = ArtLoader.texture(name) else { continue }
            let n = SKSpriteNode(texture: tex)
            let k = side / max(tex.size().width, tex.size().height)
            n.size = CGSize(width: tex.size().width * k, height: tex.size().height * k)
            n.name = nodeName
            n.isUserInteractionEnabled = false
            n.zPosition = 950
            n.alpha = 0
            n.position = calm ? slots[i] : CGPoint(x: slots[i].x, y: slots[i].y - 40)
            scene.addChild(n)
            let delay = SKAction.fadeAlpha(to: 0, duration: 0.15 * Double(i))      // a little stagger, never a bare wait
            let arrive: SKAction = calm
                ? .fadeIn(withDuration: GameProps.fadeIn)
                : .group([.fadeIn(withDuration: GameProps.fadeIn), .moveBy(x: 0, y: 40, duration: GameProps.fadeIn)])
            arrive.timingMode = .easeOut
            let hold: SKAction = calm
                ? .fadeAlpha(to: 1, duration: GameProps.hold)
                : .sequence([.scale(to: 1.06, duration: GameProps.hold / 2), .scale(to: 1, duration: GameProps.hold / 2)])
            n.run(.sequence([delay, arrive, hold, .fadeOut(withDuration: GameProps.fadeOut), .removeFromParent()]))
        }
    }
}

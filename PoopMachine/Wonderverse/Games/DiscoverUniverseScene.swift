import SpriteKit
import UIKit

/// LEARN · `discoverUniverse` · Discover the Universe. Table in Logic/UniverseGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. The telescope shows a shape: find what it is in the sky.
final class DiscoverUniverseScene: QuizGameScene {
    override var routeSound: RouteSound { .sparkle }   // discoverUniverse: its own sound for its main action
    override var table: [QuizRound] { UniverseGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "discoverUniverse.trips" }
    override var backdropArt: String { "universe_bg" }
    override var welcomeLine: String { "Look through the telescope!" }
    override var tripLine: String { "You found them all, space explorer!" }
    override func question(_ prompt: String) -> String { UniverseGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { UniverseGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = UniverseGame.arts[key] { return PlayArt.sprite("universe_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: UniverseGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        // the telescope, and in its lens the shape of what to find (so the question can be read without sound)
        let side = min(rect.height * 0.8, rect.width * 0.36, 260)
        let scope = PlayArt.sprite("universe_telescope", standIn: "🔭", side: side); scope.position = CGPoint(x: rect.midX - side * 0.6, y: rect.midY); node.addChild(scope)
        let lens = SKShapeNode(circleOfRadius: side * 0.48); lens.fillColor = UIColor(white: 1, alpha: 0.85); lens.strokeColor = PlayArt.ink; lens.lineWidth = 5
        lens.position = CGPoint(x: rect.midX + side * 0.55, y: rect.midY); node.addChild(lens)
        let shape = pic(prompt, side: side * 0.62); shape.color = PlayArt.ink; shape.colorBlendFactor = 1; shape.position = lens.position; shape.zPosition = 1; node.addChild(shape)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }
}

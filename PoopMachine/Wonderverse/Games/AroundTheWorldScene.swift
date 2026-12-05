import SpriteKit
import UIKit

/// LEARN · `aroundTheWorld` · Around the World. Table in Logic/WorldGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. Visit a place and find the animal that lives there.
final class AroundTheWorldScene: QuizGameScene {
    override var routeSound: RouteSound { .whoosh }   // aroundTheWorld: its own sound for its main action
    override var table: [QuizRound] { WorldGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "aroundTheWorld.trips" }
    override var backdropArt: String { "world_bg" }
    override var welcomeLine: String { "Let's travel around the world!" }
    override var tripLine: String { "You travelled all around the world!" }
    override func question(_ prompt: String) -> String { WorldGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { WorldGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = WorldGame.arts[key] { return PlayArt.sprite("world_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: WorldGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }
}

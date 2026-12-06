import SpriteKit
import UIKit

/// LEARN · `oceanLab` · Ocean Discovery Laboratory. Table in Logic/OceanLabGame.swift; rounds, pacing, layout, hint, progress and
/// VoiceOver come from QuizGameScene. Drop a thing in the water tank: will it float or sink?
final class OceanLabScene: QuizGameScene {
    override var routeSound: RouteSound { .bubbles }   // oceanLab: its own sound for its main action
    override var table: [QuizRound] { OceanLabGame.rounds }
    override var perTrip: Int { 5 }
    override var promptShare: CGFloat { 0.5 }
    override var tripsKey: String { "oceanLab.trips" }
    override var backdropArt: String { "oceanlab_bg" }
    override var welcomeLine: String { "Welcome to the ocean lab!" }
    override var tripLine: String { "Splash! You are a water scientist!" }
    override func question(_ prompt: String) -> String { OceanLabGame.questions[prompt] ?? "" }
    override func spoken(_ choice: String) -> String { OceanLabGame.names[choice] ?? choice }

    /// A key's picture: this game's own art if it has one, otherwise the picture of the word.
    private func pic(_ key: String, side: CGFloat) -> SKSpriteNode {
        if let standIn = OceanLabGame.arts[key] { return PlayArt.sprite("oceanlab_\(key)", standIn: standIn, side: side) }
        return PlayArt.picture(key, standIn: OceanLabGame.standIns[key] ?? "❓", side: side)
    }

    override func drawPrompt(_ prompt: String, in node: SKNode, rect: CGRect) {
        let p = pic(prompt, side: min(rect.height * 0.86, rect.width * 0.6, 340)); p.position = CGPoint(x: rect.midX, y: rect.midY); node.addChild(p)
    }

    override func drawChoice(_ choice: String, side: CGFloat) -> SKNode {
        pic(choice, side: side)
    }
}
